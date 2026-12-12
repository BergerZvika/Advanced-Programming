"""
Step 7 - The same idea with the official MCP Python SDK (pip install mcp).

The SDK writes all the JSON-RPC code from step 6 for you. You write plain
Python functions; type hints become the JSON Schema, docstrings become the
descriptions the LLM reads.

An MCP server can offer three kinds of things:

  TOOLS      -> functions the MODEL decides to call         (like POST: may act / compute)
  RESOURCES  -> data the APPLICATION reads into context      (like GET: read-only, has a URI)
  PROMPTS    -> reusable prompt templates the USER picks      (like a slash command)

Run the client:     python step7_mcp_sdk/hello_client.py
Or inspect it:      npx @modelcontextprotocol/inspector .venv/bin/python step7_mcp_sdk/hello_server.py
"""
from datetime import date

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("hello-server", instructions="A tiny demo server for the MCP lecture.")


# ---------------------------------------------------------------- TOOLS
@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b


@mcp.tool()
def days_until(iso_date: str) -> str:
    """How many days from today until the given date (format YYYY-MM-DD)."""
    try:
        target = date.fromisoformat(iso_date)
    except ValueError:
        # ToolError -> the client gets isError=true with THIS message.
        # Write it for the LLM: say what was wrong and how to fix it.
        raise ToolError(f"'{iso_date}' is not a date. Use the format YYYY-MM-DD, e.g. 2027-03-10.")
    delta = (target - date.today()).days
    return f"{delta} days until {iso_date}"


# ------------------------------------------------------------ RESOURCES
@mcp.resource("info://server", mime_type="text/plain")
def server_info() -> str:
    """Static resource: a fixed URI."""
    return "hello-server v1 - built in the MCP + RAG lecture."


@mcp.resource("greeting://{name}")
def greeting(name: str) -> str:
    """Resource TEMPLATE: {name} is filled in by the client."""
    return f"Shalom, {name}!"


# -------------------------------------------------------------- PROMPTS
@mcp.prompt()
def explain_like_im_new(topic: str) -> str:
    """A prompt template the user can pick from a menu."""
    return (f"Explain {topic} to a first-year computer science student. "
            "Use one everyday analogy and one short Python example.")


if __name__ == "__main__":
    mcp.run()          # default transport: stdio
