"""
Step 8 - Test the RAG MCP server like a host would, without any LLM.

Writing a small client test is the fastest way to know your server works
BEFORE you connect it to a model.

Run:  python step8_rag_mcp_server/test_client.py
"""
import asyncio
import sys
from pathlib import Path

from mcp import Client
from mcp.client.stdio import StdioServerParameters

SERVER = StdioServerParameters(command=sys.executable,
                               args=[str(Path(__file__).with_name("rag_server.py"))])


async def main():
    async with Client(SERVER) as client:
        print("server:", client.server_info.name)
        print("instructions:", client.instructions, "\n")

        for t in (await client.list_tools()).tools:
            ro = t.annotations.read_only_hint if t.annotations else None
            print(f"tool {t.name:16} read_only={ro}  {t.description.splitlines()[0]}")

        print("\n--- search_handbook('what can I bring to the exam', k=2)")
        r = await client.call_tool("search_handbook", {"query": "what can I bring to the exam", "k": 2})
        print(r.content[0].text)

        print("\n--- validation: k=50 is out of range (le=10)")
        r = await client.call_tool("search_handbook", {"query": "exam", "k": 50})
        print("isError =", r.is_error, "|", r.content[0].text[:120])

        print("\n--- add_note, then search for it")
        r = await client.call_tool("add_note", {
            "title": "Lab 5 room change",
            "text": "Lab 5 on 12 January 2027 moves to room C7 because of maintenance.",
        })
        print(r.content[0].text)
        r = await client.call_tool("search_handbook", {"query": "where is lab 5", "k": 1})
        print(r.content[0].text)
        r = await client.call_tool("delete_note", {"name": "notes/lab-5-room-change.md"})
        print(r.content[0].text)
        r = await client.call_tool("delete_note", {"name": "grading.md"})
        print("delete grading.md -> isError =", r.is_error, "|", r.content[0].text[-70:])

        print("\n--- resource handbook://exams.md (first 120 chars)")
        r = await client.read_resource("handbook://exams.md")
        print(r.contents[0].text[:120], "...")

        print("\n--- prompt ask_handbook")
        r = await client.get_prompt("ask_handbook", {"question": "When is Moed B?"})
        print(r.messages[0].content.text)


asyncio.run(main())
