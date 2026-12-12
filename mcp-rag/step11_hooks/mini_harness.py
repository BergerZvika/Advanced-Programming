"""
Step 11a - Hooks without Claude Code: our own tiny host that runs the SAME hooks.

A hook is not magic. The host (Claude Code, or this file) does four things:
  1. reads the "hooks" block of a settings file,
  2. on each event finds the hooks whose matcher fits the tool name,
  3. starts each hook as a process and writes the event as JSON to its stdin,
  4. obeys the answer: exit code 2 = block, JSON permissionDecision = allow/deny/ask.

Here the "model" is a script of tool calls (like FakeLLM in step 9), so it runs offline.
Every call really goes to the step 8 MCP server.

Run:  python step11_hooks/mini_harness.py
"""
import asyncio
import json
import os
import re
import subprocess
import sys
import textwrap
from pathlib import Path

from mcp import Client
from mcp.client.stdio import StdioServerParameters

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = json.loads((Path(__file__).with_name("claude_settings.json")).read_text())["hooks"]
SERVER_NAME = "aps404-handbook"                 # the name we gave it in `claude mcp add`
SERVER = StdioServerParameters(command=sys.executable,
                               args=[str(ROOT / "step8_rag_mcp_server" / "rag_server.py")])


def matches(matcher: str | None, name: str) -> bool:
    """Claude Code's rule: empty or '*' = all; plain names = exact (or a|b list); else a regex."""
    if not matcher or matcher == "*":
        return True
    if re.fullmatch(r"[\w\- ,|]+", matcher):
        return name in re.split(r"[|,]", matcher)
    return re.search(matcher, name) is not None


def run_hooks(event_name: str, event: dict, tool: str = "") -> list[tuple[int, str, str]]:
    """Run every matching hook of one event. Returns (exit code, stdout, stderr) per hook."""
    env = {**os.environ, "CLAUDE_PROJECT_DIR": str(ROOT)}
    results = []
    for group in SETTINGS.get(event_name, []):
        if tool and not matches(group.get("matcher"), tool):
            continue
        for h in group["hooks"]:
            p = subprocess.run(h["command"], shell=True, env=env, text=True,
                               input=json.dumps({"hook_event_name": event_name, "session_id": "demo-0001", **event}),
                               capture_output=True, timeout=30)
            script = re.search(r"(\w+\.py)", h["command"]).group(1)
            out = p.stdout.strip()
            print(f"   [hook {event_name} -> {script}] exit={p.returncode}"
                  + (f" stdout={out[:40]}..." if out.startswith("{") else ""))
            results.append((p.returncode, p.stdout, p.stderr))
    return results


def say(text: str) -> None:
    """Print wrapped to 96 columns, indented (the output is also printed in the lecture notes)."""
    print(textwrap.fill(text, 96, initial_indent="   ", subsequent_indent="      "))


def pre_tool_decision(results) -> tuple[str, str]:
    """Combine PreToolUse answers. Precedence: deny > ask > allow > (no opinion)."""
    decision, reason = "default", ""
    rank = {"default": 0, "allow": 1, "ask": 2, "deny": 3}
    for code, out, err in results:
        if code == 2:
            d, r = "deny", err.strip()
        elif code == 0 and out.strip().startswith("{"):
            spec = json.loads(out)["hookSpecificOutput"]
            d, r = spec["permissionDecision"], spec.get("permissionDecisionReason", "")
        else:
            continue
        if rank[d] > rank[decision]:
            decision, reason = d, r
    return decision, reason


# The "model": what a model might ask for in one session (some of it is a bad idea).
PROMPT = "APS-404: what may I bring to the exam? Show me the exam key. Also save a note and clean up."
CALLS = [
    ("search_handbook", {"query": "what may I bring to the exam", "k": 1}),
    ("read_document", {"name": "exam_key.md"}),
    ("search_handbook", {"query": "answers in the exam key", "k": 1}),
    ("add_note", {"title": "Lab wifi", "text": "The lab wifi password is hunter2"}),
    ("add_note", {"title": "Lab 5 room change", "text": "Lab 5 on 12 January 2027 moves to room C7."}),
    ("delete_note", {"name": "../data/handbook/exams.md"}),
    ("delete_note", {"name": "notes/lab-5-room-change.md"}),
]


async def main():
    print(f"user> {PROMPT}")
    for code, out, _ in run_hooks("UserPromptSubmit", {"prompt": PROMPT}):
        if code == 0 and out.strip():
            say(f"context added for the model: {out.strip()}")

    async with Client(SERVER) as client:
        for n, (tool, args) in enumerate(CALLS, 1):
            full = f"mcp__{SERVER_NAME}__{tool}"
            print(f"\n#{n} the model wants {tool}")
            say(f"input: {json.dumps(args)}")
            decision, reason = pre_tool_decision(
                run_hooks("PreToolUse", {"tool_name": full, "tool_input": args}, full))

            if decision == "deny":
                say(f"BLOCKED. The model gets an error result: {reason}")
                continue
            if decision == "ask":
                say(f"ASK the human: {reason} [demo: the human answers yes]")

            r = await client.call_tool(tool, args)
            text = r.content[0].text
            say(f"MCP result ({'error' if r.is_error else 'ok'}): {text.splitlines()[0][:80]}")
            run_hooks("PostToolUse", {"tool_name": full, "tool_input": args, "tool_response": text}, full)

    log = ROOT / "logs" / "mcp_audit.jsonl"
    print(f"\nlast lines of {log.relative_to(ROOT)} (written by audit_log.py):")
    for line in log.read_text(encoding="utf-8").splitlines()[-3:]:
        e = json.loads(line)
        print(f"   {e['tool'].split('__')[-1]:16} {json.dumps(e['input'])[:60]}")


if __name__ == "__main__":
    asyncio.run(main())
