#!/usr/bin/env bash
# Step 11b - Turn the hooks on in Claude Code, for THIS project only.
#
# Claude Code reads hooks from .claude/settings.json in the folder where you start `claude`.
# This script copies step11_hooks/claude_settings.json there (it never overwrites an existing file).
# Then:  cd mcp-rag && claude     -> type /hooks to see them, and ask:
#   "Add a note: the lab wifi password is hunter2"   (guard.py blocks it)
#   "Delete the note notes/lab-5-room-change.md"     (guard.py asks you first)
#   then:  tail logs/mcp_audit.jsonl                 (audit_log.py recorded every call)
#
# Usage:  bash step11_hooks/install_hooks.sh          (install)
#         bash step11_hooks/install_hooks.sh remove   (remove)
set -euo pipefail
cd "$(dirname "$0")/.."
TARGET=.claude/settings.json

if [ "${1:-}" = "remove" ]; then
    if cmp -s step11_hooks/claude_settings.json "$TARGET"; then rm "$TARGET"; echo "removed $TARGET"
    else echo "$TARGET is not ours (or missing): left unchanged."; fi
    exit 0
fi

if [ -e "$TARGET" ]; then
    echo "$TARGET already exists: merge the \"hooks\" block of step11_hooks/claude_settings.json into it by hand."
    exit 1
fi
mkdir -p .claude
cp step11_hooks/claude_settings.json "$TARGET"
echo "installed $TARGET:"
cat "$TARGET"
echo
echo "Hooks need the MCP server too:  bash step10_connect_to_claude/register_claude_code.sh"
