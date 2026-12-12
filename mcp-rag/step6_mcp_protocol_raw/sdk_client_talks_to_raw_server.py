"""
Step 6c - Proof that the protocol is the contract.

The OFFICIAL MCP Python SDK client talks to OUR hand-written server.
Neither side knows how the other was written; they only agree on the JSON messages.
That is the whole point of a protocol: any client x any server.

Run:  python step6_mcp_protocol_raw/sdk_client_talks_to_raw_server.py
"""
import asyncio
import sys
from pathlib import Path

from mcp import Client
from mcp.client.stdio import StdioServerParameters

SERVER = StdioServerParameters(command=sys.executable,
                               args=[str(Path(__file__).with_name("raw_server.py"))])


async def main():
    # mode="legacy" = the initialize handshake, which is what our raw server speaks.
    async with Client(SERVER, mode="legacy") as client:
        print("connected to:", client.server_info.name, "| protocol", client.protocol_version)
        tools = await client.list_tools()
        print("tools:", [t.name for t in tools.tools])
        result = await client.call_tool("word_count", {"text": "MCP is just JSON over a pipe"})
        print("word_count ->", result.content[0].text)


asyncio.run(main())
