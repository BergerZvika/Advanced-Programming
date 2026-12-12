#!/usr/bin/env python3
"""
Step 11 - PreToolUse hook: a guard that runs BEFORE the read and write tools of our MCP server.

Claude Code starts this script, writes one JSON object to its stdin, and reads the answer:
  * exit code 2           -> the call is BLOCKED; what we print to stderr is sent to the model.
  * exit code 0 + JSON    -> a decision: "allow", "deny" or "ask" (ask the human first).
  * exit code 0, no output -> no opinion: the normal permission rules apply.

Rules (a prompt can only ASK the model to follow them; a hook ENFORCES them):
  1. delete_note may only touch names like notes/<file>.md          -> otherwise block
  2. add_note must not store secrets (passwords, API keys)          -> otherwise block
  3. every allowed delete_note needs a human "yes"                  -> ask
  4. no tool may ask for data from the staff-only exam key          -> otherwise block
     (data/staff/exam_key.md: "exam_key", "exam key", "answer key", "staff/" in any argument)

Only the standard library: a hook must start fast and must not depend on the venv.
Try it by hand:
  echo '{"tool_name":"mcp__aps404-handbook__delete_note","tool_input":{"name":"../x"}}' \
      | python3 step11_hooks/hooks/guard.py; echo "exit=$?"
"""
import json
import re
import sys

SECRET = re.compile(r"password|passwd|api[_ -]?key|secret|token|sk-ant-", re.IGNORECASE)
NOTE_NAME = re.compile(r"^notes/[a-z0-9-]+\.md$")
EXAM_KEY = re.compile(r"exam[_ -]?keys?|answer[_ -]?keys?|\bstaff/", re.IGNORECASE)


def block(reason: str) -> None:
    """Exit code 2 = block. Claude Code shows stderr to the model, so explain how to fix the call."""
    print(reason, file=sys.stderr)
    sys.exit(2)


def decide(decision: str, reason: str) -> None:
    """Exit code 0 + JSON on stdout = a structured permission decision."""
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": decision,          # "allow" | "deny" | "ask"
        "permissionDecisionReason": reason,
    }}))
    sys.exit(0)


event = json.load(sys.stdin)                     # what Claude Code sends us
tool = event.get("tool_name", "").split("__")[-1]   # mcp__aps404-handbook__delete_note -> delete_note
args = event.get("tool_input", {})

# Rule 4 first: it applies to every tool, read or write (a search query, a document name, a note).
found = EXAM_KEY.search(json.dumps(args))
if found:
    block(f"Blocked by guard.py: {found.group(0)!r} asks for the staff-only exam key (data/staff/exam_key.md). "
          "Students may never see it, so it is never sent to the model. Answer from the public handbook only.")

if tool == "delete_note":
    name = str(args.get("name", ""))
    if not NOTE_NAME.match(name):
        block(f"Blocked by guard.py: {name!r} is not a note. "
              "Only names like notes/<title>.md can be deleted; handbook files are read-only.")
    decide("ask", f"Deleting {name} cannot be undone.")

if tool == "add_note":
    found = SECRET.search(f"{args.get('title', '')} {args.get('text', '')}")
    if found:
        block(f"Blocked by guard.py: the note looks like it contains a secret ({found.group(0)!r}). "
              "Notes are searchable by everyone and sent to the model. Remove the secret and try again.")

sys.exit(0)                                      # no opinion: normal rules apply
