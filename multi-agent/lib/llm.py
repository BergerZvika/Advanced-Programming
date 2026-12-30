"""
llm.py - a small client for LOCAL models served by Ollama. It measures and RECORDS every answer.

Every answer is saved in data/recorded/answers.json, keyed by the exact request. So:
  * running a step again is instant, and gives the same result
  * without Ollama the recorded real answers are replayed (a request that was never recorded says so)

Models:  llama3.2:3b (small, 2 GB, the default)  and  qwen3 30B (18 GB, optional, the "strong" one)
Settings: OLLAMA_HOST, OLLAMA_MODEL, OLLAMA_STRONG, LLM_OFFLINE=1 (replay only), LLM_FRESH=1 (ignore recordings)
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import threading
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SMALL = os.environ.get("OLLAMA_MODEL", "llama3.2:3b")
STRONG = os.environ.get("OLLAMA_STRONG", "qwen3:30b-a3b-instruct-2507-q4_K_M")
OPTIONS = {"temperature": 0, "seed": 42, "num_ctx": 4096}
NOT_RECORDED = "(offline: this request was never recorded)"

_RECORDED = ROOT / "data" / "recorded" / "answers.json"
_lock = threading.Lock()               # agents run in threads: one at a time may touch the recording
_answers: dict | None = None
_host: str | None = None


@dataclass
class Reply:
    text: str
    input: int = 0                     # tokens the model read
    output: int = 0                    # tokens the model wrote
    seconds: float = 0.0               # reading + writing time inside the model
    recorded: bool = False

    @property
    def tokens(self) -> int:
        return self.input + self.output


def _post(path: str, body: dict) -> dict:
    req = urllib.request.Request(host() + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read())


def _models(url: str) -> list[str]:
    try:
        with urllib.request.urlopen(url + "/api/tags", timeout=2) as r:
            return [m["name"] for m in json.loads(r.read()).get("models", [])]
    except (OSError, ValueError):
        return []


def host() -> str:
    """The URL of a running Ollama that has a model, or '' (then we replay the recording)."""
    global _host
    if _host is None:
        env = os.environ.get("OLLAMA_HOST", "").replace("0.0.0.0", "localhost")
        urls = [env if env.startswith("http") else f"http://{env}"] if env else ["http://localhost:11434"]
        try:                           # WSL: Ollama often runs on the Windows side, at the default gateway
            if not env and "microsoft" in Path("/proc/version").read_text().lower():
                route = subprocess.run(["ip", "route"], capture_output=True, text=True).stdout.split()
                urls.append(f"http://{route[route.index('via') + 1]}:11434")
        except (OSError, ValueError, IndexError):
            pass
        offline = os.environ.get("LLM_OFFLINE") == "1"
        _host = "" if offline else next((u.rstrip("/") for u in urls if _models(u.rstrip("/"))), "")
    return _host


def available(model: str) -> bool:
    return bool(host()) and model in _models(host())


def banner() -> str:
    return "[live: local Ollama; recorded answers are reused]" if host() else "[offline: replaying recorded answers]"


def chat(messages: list[dict], model: str = SMALL, fmt: dict | None = None, max_tokens: int = 700,
         record: bool = True) -> Reply:
    """One model call. fmt is a JSON schema (structured output). record=False always calls the model."""
    global _answers
    body = {"model": model, "messages": messages, "stream": False, "options": {**OPTIONS, "num_predict": max_tokens}}
    if fmt:
        body["format"] = fmt
    key = hashlib.sha1(json.dumps(body, sort_keys=True).encode()).hexdigest()[:16]
    with _lock:
        if _answers is None:
            _answers = json.loads(_RECORDED.read_text(encoding="utf-8")) if _RECORDED.exists() else {}
        hit = _answers.get(key)
    if hit and record and os.environ.get("LLM_FRESH") != "1":
        return Reply(**hit, recorded=True)
    if not available(model):
        return Reply(NOT_RECORDED)
    d = _post("/api/chat", {**body, "keep_alive": "15m"})
    reply = Reply(d["message"]["content"].strip(), d.get("prompt_eval_count", 0), d.get("eval_count", 0),
                  round((d.get("prompt_eval_duration", 0) + d.get("eval_duration", 0)) / 1e9, 2))
    if record:
        with _lock:
            _answers[key] = {"text": reply.text, "input": reply.input, "output": reply.output, "seconds": reply.seconds}
            _RECORDED.parent.mkdir(parents=True, exist_ok=True)
            tmp = _RECORDED.with_suffix(".tmp")            # write a new file, then swap it in: never half a file
            tmp.write_text(json.dumps(_answers, ensure_ascii=False, indent=0), encoding="utf-8")
            tmp.replace(_RECORDED)
    return reply


def wall(fn) -> tuple[float, object]:
    t = time.perf_counter()
    out = fn()
    return time.perf_counter() - t, out
