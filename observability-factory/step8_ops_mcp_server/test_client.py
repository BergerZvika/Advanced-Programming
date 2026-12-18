"""
Step 8 - call the monitoring tools over MCP, without any model.

Run:  python step8_ops_mcp_server/test_client.py
"""
import asyncio
import os
import sys
from pathlib import Path

from mcp import Client
from mcp.client.stdio import StdioServerParameters

SERVER = StdioServerParameters(command=sys.executable, args=[str(Path(__file__).with_name("ops_server.py"))], env=dict(os.environ))


async def main():
    async with Client(SERVER) as client:
        tools = (await client.list_tools()).tools
        for t in tools:
            kind = "read " if t.annotations.read_only_hint else "WRITE"
            print(f"{kind} {t.name:18} {t.description.splitlines()[0]}")
        for name, args in (("list_alerts", {}), ("query_metrics", {"promql": "up"}), ("search_logs", {"level": "ERROR", "limit": 1}),
                           ("find_traces", {"service": "orders", "limit": 2}), ("read_file", {"path": "orders.py"})):
            r = await client.call_tool(name, args)
            text = r.content[0].text if r.content else "(empty)"
            print(f"\n> {name} {args}{'   (error)' if r.is_error else ''}\n{text[:500]}")


asyncio.run(main())
