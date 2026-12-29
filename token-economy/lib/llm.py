"""
llm.py - a small client for a LOCAL model served by Ollama, that MEASURES every call.

Ollama returns, with every answer, the numbers this whole lab is about:
    prompt_eval_count      input tokens   (what a cloud API bills as "input")
    eval_count             output tokens  (billed as "output", usually 5x the price)
    prompt_eval_duration   time to READ the input   (nanoseconds)
    eval_duration          time to WRITE the output (nanoseconds)
A local model costs no money per token, it costs TIME on your CPU/GPU. The same token counts
turn into dollars on a cloud API: see meter.py.

Setup (once):  install Ollama from https://ollama.com/download, then
    ollama pull llama3.2:3b          # the chat model (2 GB)
    ollama pull nomic-embed-text     # the embedding model, used in step 10 (0.3 GB)

Without Ollama every step still runs in OFFLINE mode: token counts are ESTIMATED from the text
(about 4 English characters per token) and answers are replaced by a placeholder.
Force it:  export TOKENS_OFFLINE=1      Other settings: OLLAMA_HOST, OLLAMA_MODEL, OLLAMA_EMBED_MODEL
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2:3b")
EMBED_MODEL = os.environ.get("OLLAMA_EMBED_MODEL", "nomic-embed-text")
ROOT = Path(__file__).resolve().parent.parent

# temperature 0 + a fixed seed: the same question gives the same answer (good for a classroom).
OPTIONS = {"temperature": 0, "seed": 42, "num_ctx": 8192}


@dataclass
class Usage:
    """What one request cost. Input and output tokens, and the seconds the model spent."""
    input: int = 0             # prompt_eval_count
    output: int = 0            # eval_count
    read_s: float = 0.0        # prompt_eval_duration
    write_s: float = 0.0       # eval_duration
    estimated: bool = False    # True in offline mode (counted from characters, not by the model)

    def __add__(self, o: "Usage") -> "Usage":
        return Usage(self.input + o.input, self.output + o.output, self.read_s + o.read_s,
                     self.write_s + o.write_s, self.estimated or o.estimated)

    @property
    def seconds(self) -> float:
        return self.read_s + self.write_s


@dataclass
class Reply:
    text: str
    usage: Usage
    tool_calls: list = field(default_factory=list)


# ------------------------------------------------------------------ connection
_host: str | None = None


def _http(method: str, url: str, body: dict | None = None, timeout: float = 900):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=timeout)


def _json(method: str, path: str, body: dict | None = None, timeout: float = 900) -> dict:
    with _http(method, f"{host()}{path}", body, timeout) as r:
        return json.loads(r.read())


def _candidates() -> list[str]:
    env = os.environ.get("OLLAMA_HOST")
    if env:
        url = env if env.startswith("http") else f"http://{env}"
        return [url.replace("0.0.0.0", "localhost").rstrip("/")]
    hosts = ["http://localhost:11434"]
    # WSL: Ollama often runs on the Windows side, reachable at the default gateway.
    try:
        if "microsoft" in Path("/proc/version").read_text(errors="ignore").lower():
            gw = subprocess.run(["ip", "route"], capture_output=True, text=True).stdout.split()
            hosts.append(f"http://{gw[gw.index('via') + 1]}:11434")
    except (OSError, ValueError, IndexError):
        pass
    return hosts


def host() -> str | None:
    """The URL of a running Ollama that has our model (or any running Ollama), else None."""
    global _host
    if _host is None:
        running = []
        for url in _candidates():
            try:
                with _http("GET", f"{url}/api/tags", timeout=2) as r:
                    running.append((url, {m["name"] for m in json.loads(r.read()).get("models", [])}))
            except (urllib.error.URLError, OSError, ValueError):
                continue
        best = [u for u, names in running if MODEL in names]
        _host = (best or [u for u, _ in running] or [""])[0]
    return _host or None


def has_model(name: str) -> bool:
    if not host():
        return False
    names = [m["name"] for m in _json("GET", "/api/tags", timeout=5).get("models", [])]
    return any(n == name or n.split(":")[0] == name or n == f"{name}:latest" for n in names)


def online() -> bool:
    return os.environ.get("TOKENS_OFFLINE") != "1" and has_model(MODEL)


def embeddings_online() -> bool:
    return os.environ.get("TOKENS_OFFLINE") != "1" and has_model(EMBED_MODEL)


def mode_banner() -> str:
    if online():
        return f"[mode: ONLINE - local model {MODEL} via Ollama at {host()}]"
    why = "TOKENS_OFFLINE=1" if os.environ.get("TOKENS_OFFLINE") == "1" else \
        "Ollama not running" if not host() else f"model {MODEL} not pulled"
    return f"[mode: OFFLINE ({why}) - token counts are estimates, answers are placeholders]"


# ------------------------------------------------------------------ counting
def estimate_tokens(text: str) -> int:
    """Offline guess: ~4 ASCII characters per token; letters of other alphabets (Hebrew, Arabic,
    emoji) are much more expensive, about 1 token each. The real tokenizer is in the model."""
    ascii_chars = sum(1 for c in text if ord(c) < 128)
    return max(1, math.ceil(ascii_chars / 4) + (len(text) - ascii_chars))


_COUNTS = ROOT / "data" / "token_counts.json"     # counted once, then remembered (counting takes time)
_count_cache: dict | None = None


def count_tokens(text: str) -> int:
    """How many tokens the model's tokenizer makes of this text.
    Ollama has no "tokenize" endpoint, so we send the text RAW (no chat template) and ask for one
    output token: prompt_eval_count is then the text's size, plus 1 start-of-text token."""
    global _count_cache
    if not online():
        return estimate_tokens(text)
    if _count_cache is None:
        _count_cache = json.loads(_COUNTS.read_text()) if _COUNTS.exists() else {}
    key = f"{MODEL}:" + hashlib.sha1(text.encode()).hexdigest()
    if key not in _count_cache:
        data = _json("POST", "/api/generate", {"model": MODEL, "prompt": text, "raw": True, "stream": False,
                                               "options": {**OPTIONS, "num_predict": 1}, "keep_alive": "10m"})
        _count_cache[key] = data.get("prompt_eval_count", 1) - 1
        _COUNTS.write_text(json.dumps(_count_cache, indent=0))
    return _count_cache[key]


# ------------------------------------------------------------------ chatting
def _usage(data: dict) -> Usage:
    return Usage(data.get("prompt_eval_count", 0), data.get("eval_count", 0),
                 data.get("prompt_eval_duration", 0) / 1e9, data.get("eval_duration", 0) / 1e9)


def _offline_usage(messages: list[dict], tools: list | None, answer: str) -> Usage:
    text = "".join(m.get("content", "") for m in messages) + (json.dumps(tools) if tools else "")
    return Usage(estimate_tokens(text) + 8 * len(messages) + 20, estimate_tokens(answer), estimated=True)


def chat(messages: list[dict], tools: list | None = None, max_tokens: int | None = None,
         fmt: dict | str | None = None, num_ctx: int | None = None) -> Reply:
    """POST /api/chat (no streaming). Returns the answer AND its usage.
    max_tokens -> Ollama's num_predict (the model is cut off after that many tokens)
    fmt        -> Ollama's "format": "json" or a JSON schema (structured output)"""
    if not online():
        answer = "(offline: no model) " + (messages[-1].get("content", "")[:60] if messages else "")
        return Reply(answer, _offline_usage(messages, tools, answer))
    options = dict(OPTIONS)
    if max_tokens:
        options["num_predict"] = max_tokens
    if num_ctx:
        options["num_ctx"] = num_ctx
    body = {"model": MODEL, "messages": messages, "stream": False, "options": options, "keep_alive": "10m"}
    if tools:
        body["tools"] = tools
    if fmt:
        body["format"] = fmt
    data = _json("POST", "/api/chat", body)
    msg = data.get("message", {})
    return Reply(msg.get("content", "").strip(), _usage(data), msg.get("tool_calls", []))


def ask(prompt: str, system: str | None = None, **kw) -> Reply:
    messages = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    return chat(messages, **kw)


def warm_up() -> None:
    """Load the model into memory, so the first measurement does not include loading time."""
    if online():
        chat([{"role": "user", "content": "Say OK."}], max_tokens=2)


def embed(texts: list[str]) -> list[list[float]]:
    """POST /api/embed: one vector per text."""
    return _json("POST", "/api/embed", {"model": EMBED_MODEL, "input": texts, "keep_alive": "10m"})["embeddings"]
