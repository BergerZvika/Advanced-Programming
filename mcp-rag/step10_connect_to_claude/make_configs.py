"""
Step 10c - Print ready-to-paste MCP configuration for different hosts.

Every MCP host stores the same information: a NAME and HOW TO START the server
(command + args) -- or, for a remote server, its URL.

Run:  python step10_connect_to_claude/make_configs.py
"""
import json
import platform
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
python = ROOT / ".venv" / ("Scripts/python.exe" if platform.system() == "Windows" else "bin/python")
server = ROOT / "step8_rag_mcp_server" / "rag_server.py"

stdio = {"mcpServers": {"aps404-handbook": {"command": str(python), "args": [str(server)]}}}
http = {"mcpServers": {"aps404-handbook": {"type": "http", "url": "http://127.0.0.1:8000/mcp"}}}

print("1) Claude Code, project scope -- save as .mcp.json in the folder where you run `claude`:\n")
print(json.dumps(stdio, indent=2))

print("   start it on the local model:  bash step10_connect_to_claude/start_claude_code_local.sh")

print("\n2) Other hosts that run on Ollama (ollama launch opencode | cline | qwen ...) use the")
print("   same mcpServers block in their own config file. Our step 9 agent needs no config at all:")
print("   it starts the server itself (StdioServerParameters in step9_agent/agent.py).")

print("\n3) Remote (HTTP) -- first run:  python step8_rag_mcp_server/rag_server.py --http 8000")
print("   then: claude mcp add --transport http aps404-handbook http://127.0.0.1:8000/mcp")
print("   or in .mcp.json:\n")
print(json.dumps(http, indent=2))

print("\n4) MCP Inspector (a web UI to click through tools/resources/prompts by hand):")
print(f"   npx @modelcontextprotocol/inspector {python} {server}")
