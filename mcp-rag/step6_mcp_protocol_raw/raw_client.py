"""
Step 6 - An MCP client written BY HAND: starts the server and prints every message.

This is exactly what a host (Claude Code, Claude Desktop, an IDE) does under the hood:
  1. start the server as a child process,
  2. initialize  (agree on a protocol version, exchange capabilities),
  3. notifications/initialized,
  4. tools/list  (learn which tools exist -> these are shown to the LLM),
  5. tools/call  (when the LLM decides to use a tool).

Run:  python step6_mcp_protocol_raw/raw_client.py
"""
import itertools
import json
import subprocess
import sys
from pathlib import Path

SERVER = Path(__file__).with_name("raw_server.py")
ids = itertools.count(1)

proc = subprocess.Popen(
    [sys.executable, str(SERVER)],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1,
)


def send(method, params=None, notify=False):
    msg = {"jsonrpc": "2.0", "method": method}
    if params is not None:
        msg["params"] = params
    if not notify:
        msg["id"] = next(ids)
    print("\n>>> client -> server\n" + json.dumps(msg, indent=2))
    proc.stdin.write(json.dumps(msg) + "\n")
    proc.stdin.flush()
    if notify:
        return None
    reply = json.loads(proc.stdout.readline())
    print("<<< server -> client\n" + json.dumps(reply, indent=2)[:1200])
    assert reply["id"] == msg["id"], "responses are matched to requests by id"
    return reply


print("=" * 20, "1. handshake", "=" * 20)
send("initialize", {
    "protocolVersion": "2025-11-25",
    "capabilities": {},
    "clientInfo": {"name": "raw-client", "version": "0.1"},
})
send("notifications/initialized", notify=True)

print("\n" + "=" * 20, "2. discover tools", "=" * 20)
tools = send("tools/list")["result"]["tools"]
print("\nTool names the LLM would see:", [t["name"] for t in tools])

print("\n" + "=" * 20, "3. call a tool", "=" * 20)
send("tools/call", {"name": "search_handbook",
                    "arguments": {"query": "late submission penalty", "k": 2}})

print("\n" + "=" * 20, "4. errors", "=" * 20)
send("tools/call", {"name": "no_such_tool", "arguments": {}})    # tool error: isError=true
send("resources/list")                                            # protocol error: -32601

proc.stdin.close()
proc.wait(timeout=5)
