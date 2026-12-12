"""
llm.py - a small client for a LOCAL model served by Ollama (https://ollama.com).

Ollama runs open models on your own computer and exposes a tiny HTTP API:
    POST /api/chat    {model, messages, tools?, stream?, options?} -> {message, ...stats}
    POST /api/embed   {model, input: [texts]}                      -> {embeddings: [[...]]}
No account, no API key, no cost per token, and your documents never leave the machine.

Setup (once):
    install Ollama from https://ollama.com/download
    ollama pull llama3.2:3b          # the chat model (2 GB, supports tool calling)
    ollama pull nomic-embed-text     # the embedding model (0.3 GB)

Every lesson also works WITHOUT Ollama: in offline mode we print what WOULD be sent
and compute a simple answer locally. Force offline mode:  export RAG_OFFLINE=1
Other settings:  OLLAMA_HOST (default http://localhost:11434), OLLAMA_MODEL, OLLAMA_EMBED_MODEL
"""
from __future__ import annotations

import json
import os
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2:3b")
EMBED_MODEL = os.environ.get("OLLAMA_EMBED_MODEL", "nomic-embed-text")

# temperature 0 + a fixed seed: the same question gives the same answer (good for a classroom).
# num_ctx: the context window Ollama allocates. Its default is small; text beyond it is CUT.
OPTIONS = {"temperature": 0, "seed": 42, "num_ctx": 8192}

_host: str | None = None


def _http(method: str, url: str, body: dict | None = None, timeout: float = 600):
    """One HTTP request with a JSON body (standard library only). Returns the open response."""
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=timeout)


def _json(method: str, path: str, body: dict | None = None, timeout: float = 600) -> dict:
    with _http(method, f"{host()}{path}", body, timeout) as r:
        return json.loads(r.read())
last_stats: dict = {}          # token counts and timings of the last call (see 12d)


def _candidates() -> list[str]:
    env = os.environ.get("OLLAMA_HOST")
    if env:
        url = env if env.startswith("http") else f"http://{env}"
        return [url.replace("0.0.0.0", "localhost").rstrip("/")]
    hosts = ["http://localhost:11434"]
    # WSL: Ollama often runs on the Windows side, reachable at the default gateway.
    if "microsoft" in Path("/proc/version").read_text(errors="ignore").lower():
        try:
            gw = subprocess.run(["ip", "route"], capture_output=True, text=True).stdout.split()
            hosts.append(f"http://{gw[gw.index('via') + 1]}:11434")
        except (OSError, ValueError, IndexError):
            pass
    return hosts


def host() -> str | None:
    """The URL of a running Ollama server, or None.
    If several answer (e.g. one in WSL and one on Windows), prefer the one that has our models."""
    global _host
    if _host is None:
        running = []
        for url in _candidates():
            try:
                with _http("GET", f"{url}/api/tags", timeout=2) as r:
                    names = {m["name"] for m in json.loads(r.read()).get("models", [])}
                running.append((url, names))
            except (urllib.error.URLError, OSError, ValueError):
                continue
        wanted = {MODEL, EMBED_MODEL, f"{EMBED_MODEL}:latest"}
        best = [u for u, names in running if names & wanted]
        _host = (best or [u for u, _ in running] or [""])[0]
    return _host or None


def has_model(name: str) -> bool:
    if not host():
        return False
    names = [m["name"] for m in _json("GET", "/api/tags", timeout=5).get("models", [])]
    return any(n == name or n.split(":")[0] == name for n in names)


def online() -> bool:
    """True when we should call the real local model."""
    return os.environ.get("RAG_OFFLINE") != "1" and has_model(MODEL)


def embeddings_online() -> bool:
    return os.environ.get("RAG_OFFLINE") != "1" and has_model(EMBED_MODEL)


def mode_banner() -> str:
    if online():
        return f"[mode: ONLINE - local model {MODEL} via Ollama at {host()}]"
    why = "RAG_OFFLINE=1" if os.environ.get("RAG_OFFLINE") == "1" else \
        "Ollama not running" if not host() else f"model {MODEL} not pulled"
    return f"[mode: OFFLINE ({why}) - showing the request instead]"


def chat(messages: list[dict], tools: list[dict] | None = None, system: str | None = None) -> dict:
    """POST /api/chat (no streaming). Returns the assistant message:
    {"role": "assistant", "content": "...", "tool_calls": [{"function": {"name", "arguments"}}]}"""
    if system:
        messages = [{"role": "system", "content": system}, *messages]
    body = {"model": MODEL, "messages": messages, "stream": False, "options": OPTIONS, "keep_alive": "10m"}
    if tools:
        body["tools"] = tools
    data = _json("POST", "/api/chat", body)
    last_stats.clear()
    last_stats.update({k: data.get(k, 0) for k in ("prompt_eval_count", "eval_count", "load_duration",
                                                   "prompt_eval_duration", "eval_duration", "total_duration")})
    return data["message"]


def ask(prompt: str, system: str | None = None) -> str:
    """Send one user message, return the text answer."""
    return chat([{"role": "user", "content": prompt}], system=system).get("content", "").strip()


def stream(prompt: str, system: str | None = None):
    """Like ask(), but yields the answer piece by piece while the model writes it."""
    messages = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    body = {"model": MODEL, "messages": messages, "stream": True, "options": OPTIONS, "keep_alive": "10m"}
    with _http("POST", f"{host()}/api/chat", body) as r:
        for line in r:                              # one JSON object per line
            if line.strip():
                yield json.loads(line).get("message", {}).get("content", "")


def embed(texts: list[str]) -> list[list[float]]:
    """POST /api/embed: one vector per text, from the embedding model."""
    return _json("POST", "/api/embed", {"model": EMBED_MODEL, "input": texts, "keep_alive": "10m"})["embeddings"]
