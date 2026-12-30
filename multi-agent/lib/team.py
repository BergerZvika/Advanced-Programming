"""
team.py - the few pieces every multi-agent system needs. No framework, about 100 lines.

Agent      a name + a system prompt + a model. Each agent has its OWN context: it sees only what you pass it.
Trace      who said what, in which order, and what it cost (safe to use from several threads)
run_tests  the only judge we trust: run the code
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import threading
from dataclasses import dataclass, field

import llm


@dataclass
class Trace:
    events: list = field(default_factory=list)
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def add(self, agent: str, what: str, reply: llm.Reply | None = None, **extra) -> None:
        e = {"agent": agent, "what": what, **extra}
        if reply:
            e.update(input=reply.input, output=reply.output, seconds=reply.seconds)
        with self._lock:
            self.events.append(e)

    def total(self, key: str) -> float:
        return sum(e.get(key, 0) for e in self.events)

    def cost(self) -> dict:
        return {"calls": sum("input" in e for e in self.events), "input": self.total("input"),
                "output": self.total("output"), "tokens": self.total("input") + self.total("output"),
                "seconds": round(self.total("seconds"), 1)}


@dataclass
class Agent:
    name: str
    system: str
    model: str = llm.SMALL

    def ask(self, prompt: str, trace: Trace, what: str = "answer", fmt: dict | None = None, **kw) -> str:
        """A fresh context every time: system prompt + this one message. Nothing leaks from other agents."""
        reply = llm.chat([{"role": "system", "content": self.system}, {"role": "user", "content": prompt}],
                         self.model, fmt, **kw)
        trace.add(self.name, what, reply, text=reply.text)
        return reply.text

    def ask_json(self, prompt: str, trace: Trace, schema: dict, what: str = "json", **kw) -> dict | None:
        try:
            return json.loads(self.ask(prompt, trace, what, schema, **kw))
        except ValueError:
            return None                # cut off or never recorded: the caller must handle it


def extract_code(text: str) -> str:
    """The python inside ```...```, or the whole answer when there is no fence."""
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)(?:```|\Z)", text, re.S)
    return "\n\n".join(blocks) if blocks else text


_HARNESS = '''
import ast, json, sys
job = json.loads(sys.stdin.read())
env, out = {"__name__": "candidate"}, []
try:
    exec(job["code"], env)
    broken = None
except BaseException as e:
    broken = f"{type(e).__name__}: {e}"
for call, want in job["tests"]:
    if broken:
        out.append([call, False, broken]); continue
    try:
        got = eval(call, env)
        ok = not want.startswith("raises ") and got == ast.literal_eval(want)
        out.append([call, bool(ok), repr(got)[:200]])
    except BaseException as e:
        out.append([call, want == "raises " + type(e).__name__, f"{type(e).__name__}: {e}"[:200]])
print("\\n@@RESULT@@" + json.dumps(out))
'''


def run_tests(code: str, tests: list, timeout: float = 5) -> list[dict]:
    """Run code written by a model in ANOTHER process, in an empty folder, with a time limit.
    That stops an endless loop, not an attacker: for untrusted code use a container without network."""
    with tempfile.TemporaryDirectory() as folder:
        try:
            p = subprocess.run([sys.executable, "-I", "-c", _HARNESS], cwd=folder, capture_output=True, text=True,
                               input=json.dumps({"code": code, "tests": tests}), timeout=timeout)
            rows = json.loads(p.stdout.split("@@RESULT@@")[-1])
        except subprocess.TimeoutExpired:
            rows = [[c, False, f"timeout after {timeout:g} s"] for c, _ in tests]
        except ValueError:
            rows = [[c, False, "the program crashed"] for c, _ in tests]
    return [{"call": c, "ok": ok, "got": got, "want": w} for (c, ok, got), (_, w) in zip(rows, tests)]


def passed(rows: list[dict]) -> bool:
    return bool(rows) and all(r["ok"] for r in rows)


def failures(rows: list[dict]) -> str:
    return "\n".join(f"{r['call']} -> got {r['got']}, expected {r['want']}" for r in rows if not r["ok"])
