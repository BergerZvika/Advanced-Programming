"""
Step 10d - Talk to the RAG server over HTTP instead of stdio.

stdio: the host STARTS the server; one user, same machine, no network.
HTTP : the server is ALREADY RUNNING somewhere; many clients connect by URL.
       That is how companies publish MCP servers (with authentication in front).

The tools are identical -- only the transport changed. The client code changes one line.

Run (two terminals):
    python step8_rag_mcp_server/rag_server.py --http 8000
    python step10_connect_to_claude/http_client.py
"""
import asyncio

from mcp import Client

URL = "http://127.0.0.1:8000/mcp"


async def main():
    async with Client(URL) as client:          # a URL string -> Streamable HTTP transport
        print("connected over HTTP to", client.server_info.name, "| protocol", client.protocol_version)
        r = await client.call_tool("search_handbook", {"query": "Moed B date", "k": 1})
        print(r.content[0].text)


asyncio.run(main())
