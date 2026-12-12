#!/usr/bin/env bash
# Step 10b - Run Claude Code (the MCP host) on the LOCAL model, with our MCP server.
#
# Claude Code talks the Anthropic Messages API. Ollama speaks the same API at /v1/messages,
# so we only point Claude Code at Ollama instead of the cloud:
#     ANTHROPIC_BASE_URL=http://localhost:11434   ANTHROPIC_AUTH_TOKEN=ollama
# On a computer where the `ollama` command is installed, one line does the same:
#     ollama launch claude --model llama3.2:3b
#
# Honest warning: Claude Code sends a LONG system prompt and many tool definitions
# (tens of thousands of tokens). A 3B model on a laptop CPU reads them slowly (minutes for
# the first answer) and follows them loosely. It works as a demo; for real use pick a larger
# model with a GPU, e.g. qwen3:8b, and give Ollama a big context: OLLAMA_CONTEXT_LENGTH=32768.
# Our own host in step 9 sends only our 5 tools, so it is much faster.
#
# Usage:  bash step10_connect_to_claude/register_claude_code.sh      (once: add the MCP server)
#         bash step10_connect_to_claude/start_claude_code_local.sh [model]
set -euo pipefail
cd "$(dirname "$0")/.."
MODEL=${1:-${OLLAMA_MODEL:-llama3.2:3b}}

# Find Ollama the same way lib/llm.py does (localhost, or the Windows side under WSL).
HOST=$(.venv/bin/python -c 'import sys; sys.path.insert(0, "lib"); import llm; print(llm.host() or "")')
if [ -z "$HOST" ]; then echo "Ollama is not running (https://ollama.com/download)"; exit 1; fi
if ! command -v claude >/dev/null; then echo "Claude Code is not installed (https://claude.com/claude-code)"; exit 1; fi
echo "Claude Code -> $HOST  model $MODEL   (type /mcp to see aps404-handbook)"

export ANTHROPIC_BASE_URL="$HOST" ANTHROPIC_AUTH_TOKEN=ollama ANTHROPIC_API_KEY=""
exec claude --model "$MODEL"
