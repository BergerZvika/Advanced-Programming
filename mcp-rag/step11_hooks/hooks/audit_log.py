#!/usr/bin/env python3
"""
Step 11 - PostToolUse hook: an audit log of every call to our MCP server.

Runs AFTER a tool finished. It gets the tool name, its input AND its response,
and appends one JSON line to logs/mcp_audit.jsonl. The model cannot skip this:
the host runs it, not the model.

Read the log:   tail -n 5 logs/mcp_audit.jsonl
"""
import json
import os
import sys
from datetime import datetime
from pathlib import Path

event = json.load(sys.stdin)

# CLAUDE_PROJECT_DIR is set by Claude Code: the folder where `claude` was started.
root = Path(os.environ.get("CLAUDE_PROJECT_DIR", Path(__file__).resolve().parents[2]))
log = root / "logs" / "mcp_audit.jsonl"
log.parent.mkdir(exist_ok=True)

response = json.dumps(event.get("tool_response", ""), ensure_ascii=False)
entry = {
    "time": datetime.now().isoformat(timespec="seconds"),
    "session": event.get("session_id", "?")[:8],
    "tool": event.get("tool_name"),
    "input": event.get("tool_input"),
    "response_chars": len(response),
}
with log.open("a", encoding="utf-8") as f:
    f.write(json.dumps(entry, ensure_ascii=False) + "\n")

sys.exit(0)        # exit 0 with no output: nothing changes for the model
