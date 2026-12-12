#!/usr/bin/env bash
# Step 10a - Plug our RAG MCP server into Claude Code (stdio transport).
#
# After this, start Claude Code on the local model (start_claude_code_local.sh) and ask:
#   "In APS-404, when is Moed B and what may I bring?"
# The model will call search_handbook from OUR server and cite the passages.
# Inside Claude Code, type /mcp to see the server, its status and its tools.
#
# Usage:  bash step10_connect_to_claude/register_claude_code.sh          (add)
#         bash step10_connect_to_claude/register_claude_code.sh remove   (remove)
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT=$(pwd)
PY="$ROOT/.venv/bin/python"
SERVER="$ROOT/step8_rag_mcp_server/rag_server.py"

if ! command -v claude >/dev/null; then
    echo "Claude Code is not installed (https://claude.com/claude-code). Commands to run later:"
    echo "  claude mcp add aps404-handbook -- \"$PY\" \"$SERVER\""
    exit 0
fi

if [ "${1:-}" = "remove" ]; then
    claude mcp remove aps404-handbook
    exit 0
fi

# name ---------------- command (everything after -- is how to START the server)
claude mcp add aps404-handbook -- "$PY" "$SERVER"
echo
claude mcp list
echo "Next: bash step10_connect_to_claude/start_claude_code_local.sh"
