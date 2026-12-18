"""
Step 9b - the same MCP server with Claude Code as the agent: it brings its own loop and its own model.

Claude Code gets only our tools: --tools "" removes its shell and file tools, --strict-mcp-config ignores other servers.
It uses your Claude Code login, so it counts against your plan.

Run:  python step9_agent/claude_code.py HighErrorRate
"""
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agent import MAX_TURNS, SYSTEM, ops, pick_alert, repo, save, server_for, short, task_text  # noqa: E402


def run_claude_code(alert: dict, quiet=False) -> dict:
    say = (lambda *a: None) if quiet else print
    branch = f"fix-{alert['name'].lower()}-{time.strftime('%H%M%S')}"
    server = server_for(repo.new_worktree(branch), branch, alert["name"])
    before, begin, events, names, model = len(repo.pull_requests()), time.time(), [], {}, "claude code"
    keep = {k: v for k, v in server.env.items() if k.startswith("FACTORY_")}
    config = {"mcpServers": {"shop-ops": {"command": server.command, "args": server.args, "env": keep}}}
    with tempfile.TemporaryDirectory() as empty:                       # no project files, no CLAUDE.md
        p = subprocess.Popen(["claude", "-p", task_text(alert), "--system-prompt", SYSTEM, "--mcp-config", json.dumps(config),
                              "--strict-mcp-config", "--tools", "", "--allowedTools", "mcp__shop-ops", "--max-turns", str(MAX_TURNS),
                              "--no-session-persistence", "--output-format", "stream-json", "--verbose"],
                             cwd=empty, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, text=True)
        turn = 0
        for line in p.stdout:
            e = json.loads(line)
            if e["type"] == "system" and e.get("subtype") == "init":
                model = e["model"]
            if e["type"] == "assistant":
                turn += 1
            for block in (e.get("message") or {}).get("content", []) if e["type"] in ("assistant", "user") else []:
                if block["type"] == "text" and block["text"].strip():
                    events.append({"turn": turn, "type": "text", "text": block["text"].strip()})
                    say(f"\n[{turn}] {block['text'].strip()}")
                elif block["type"] == "tool_use":
                    names[block["id"]] = {"turn": turn, "type": "tool", "name": block["name"].split("__")[-1], "args": block["input"],
                                          "result": "", "error": False}
                    events.append(names[block["id"]])
                    say(f"    -> {names[block['id']]['name']} {short(json.dumps(block['input'], ensure_ascii=False), 200)}")
                elif block["type"] == "tool_result":
                    content = block["content"]
                    text = content if isinstance(content, str) else "\n".join(c.get("text", "") for c in content)
                    names[block["tool_use_id"]].update(result=text, error=bool(block.get("is_error")))
                    say("       " + short(text).replace("\n", "\n       "))
            if e["type"] == "result" and e.get("is_error"):
                say("[claude code]", e.get("result") or e.get("subtype"))
        p.wait()
    opened = repo.pull_requests()[before:]
    return {"alert": alert["name"], "pr": opened[-1]["number"] if opened else None, "turns": turn,
            "seconds": round(time.time() - begin, 1), "model": model, "events": events}


if __name__ == "__main__":
    incident = pick_alert(sys.argv[1] if len(sys.argv) > 1 else "HighErrorRate")
    print(ops.banner())
    outcome = run_claude_code(incident)
    print(f"\n[factory] pull request: {outcome['pr']}, {outcome['turns']} turns, {outcome['seconds']} s, {outcome['model']}")
    if "--save" in sys.argv:
        save(outcome)
