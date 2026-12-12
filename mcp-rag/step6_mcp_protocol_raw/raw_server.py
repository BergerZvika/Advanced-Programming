"""
Step 6 - An MCP server written BY HAND, with no SDK.

The goal is to see that MCP is just JSON messages. There is no magic:

  * transport  : stdio. The host starts this program as a child process,
                 writes requests to our stdin and reads responses from our stdout,
                 one JSON object per line.
  * format     : JSON-RPC 2.0.
                   request      {"jsonrpc":"2.0", "id":1, "method":"tools/list", "params":{...}}
                   response     {"jsonrpc":"2.0", "id":1, "result":{...}}      (same id!)
                   error        {"jsonrpc":"2.0", "id":1, "error":{"code":-32601,"message":"..."}}
                   notification {"jsonrpc":"2.0", "method":"notifications/initialized"}  (no id, no reply)
  * lifecycle  : initialize -> notifications/initialized -> tools/list -> tools/call ...

IMPORTANT: stdout belongs to the protocol. Any debug print() must go to stderr,
or it corrupts the stream.

This server speaks the "handshake" protocol revision 2025-11-25.
Run it through the client:   python step6_mcp_protocol_raw/raw_client.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from rag_core import VectorIndex, load_documents  # noqa: E402

PROTOCOL_VERSION = "2025-11-25"
INDEX = VectorIndex.build(load_documents())

# The tool catalogue. inputSchema is JSON Schema: it tells the LLM which arguments exist.
TOOLS = [
    {
        "name": "search_handbook",
        "description": "Search the APS-404 course handbook. Returns the most relevant passages.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "What to look for"},
                "k": {"type": "integer", "description": "How many passages", "default": 3},
            },
            "required": ["query"],
        },
    },
    {
        "name": "word_count",
        "description": "Count the words in a text.",
        "inputSchema": {
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
        },
    },
]


def log(*args):
    print("[server]", *args, file=sys.stderr, flush=True)   # stderr, never stdout!


def call_tool(name: str, args: dict) -> dict:
    """Run a tool and wrap its output in the MCP 'content' format."""
    if name == "search_handbook":
        hits = INDEX.search(args["query"], int(args.get("k", 3)))
        text = "\n\n".join(f"[{h.chunk.id}] (score {h.score:.2f}) {h.chunk.text}" for h in hits)
        return {"content": [{"type": "text", "text": text or "No results."}], "isError": False}
    if name == "word_count":
        return {"content": [{"type": "text", "text": str(len(args["text"].split()))}], "isError": False}
    # A failing TOOL is not a protocol error: we answer normally with isError=true,
    # so the LLM can read the message and try something else.
    return {"content": [{"type": "text", "text": f"Unknown tool: {name}"}], "isError": True}


def handle(msg: dict) -> dict | None:
    method, params = msg.get("method"), msg.get("params") or {}

    if "id" not in msg:                       # a notification: never answer it
        log("notification:", method)
        return None

    if method == "initialize":
        log("client says hello:", params.get("clientInfo"))
        result = {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {"tools": {}},          # "I offer tools" (no resources/prompts here)
            "serverInfo": {"name": "raw-handbook-server", "version": "0.1"},
            "instructions": "Use search_handbook for any question about course APS-404.",
        }
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        log("calling tool", params["name"], params.get("arguments"))
        result = call_tool(params["name"], params.get("arguments") or {})
    else:
        return {"jsonrpc": "2.0", "id": msg["id"],
                "error": {"code": -32601, "message": f"Method not found: {method}"}}

    return {"jsonrpc": "2.0", "id": msg["id"], "result": result}


def main():
    log("started, waiting for JSON-RPC on stdin")
    for line in sys.stdin:                    # one JSON message per line
        if not line.strip():
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        else:
            reply = handle(msg)
        if reply is not None:
            sys.stdout.write(json.dumps(reply) + "\n")
            sys.stdout.flush()
    log("stdin closed, bye")


if __name__ == "__main__":
    main()
