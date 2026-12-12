"""
Step 7 - An MCP client with the SDK: discover and use tools, resources and prompts.

`Client` starts the server as a subprocess (stdio), performs the handshake,
and gives us one async method per protocol request.

Run:  python step7_mcp_sdk/hello_client.py
"""
import asyncio
import json
import sys
from pathlib import Path

from mcp import Client
from mcp.client.stdio import StdioServerParameters

SERVER = StdioServerParameters(command=sys.executable,
                               args=[str(Path(__file__).with_name("hello_server.py"))])


async def main():
    async with Client(SERVER) as client:
        print(f"Connected to {client.server_info.name!r}, protocol {client.protocol_version}")
        print("Server instructions:", client.instructions)

        print("\n--- tools/list ---")
        for tool in (await client.list_tools()).tools:
            print(f"* {tool.name}: {tool.description}")
            print("  inputSchema:", json.dumps(tool.input_schema))

        print("\n--- tools/call ---")
        r = await client.call_tool("add", {"a": 20, "b": 22})
        print("add(20, 22) ->", r.content[0].text, "| structured:", r.structured_content)
        r = await client.call_tool("days_until", {"iso_date": "2027-03-10"})
        print("days_until ->", r.content[0].text)
        r = await client.call_tool("days_until", {"iso_date": "not a date"})
        print("bad input  -> isError =", r.is_error, "|", r.content[0].text[:80])

        print("\n--- resources ---")
        for res in (await client.list_resources()).resources:
            print("static  :", res.uri)
        for tpl in (await client.list_resource_templates()).resource_templates:
            print("template:", tpl.uri_template)
        r = await client.read_resource("greeting://Dana")
        print("read greeting://Dana ->", r.contents[0].text)

        print("\n--- prompts ---")
        for p in (await client.list_prompts()).prompts:
            print(f"* {p.name}({', '.join(a.name for a in p.arguments or [])})")
        r = await client.get_prompt("explain_like_im_new", {"topic": "RAG"})
        print("rendered:", r.messages[0].content.text)


asyncio.run(main())
