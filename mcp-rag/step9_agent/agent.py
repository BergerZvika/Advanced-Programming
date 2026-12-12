"""
Step 9 - Our own AI agent: a local model + MCP + RAG, the agent loop written by hand.

This is what every MCP host (Claude Code, Claude Desktop, IDEs) does internally:

  1. connect to the MCP server, tools/list
  2. convert each MCP tool into the model's tool format
     (Ollama: {"type": "function", "function": {name, description, parameters}})
  3. loop:
       send the conversation + tools to the model (POST /api/chat)
       if the reply has tool_calls -> run each one via MCP tools/call,
                                      append the results as {"role": "tool"} messages
       if the reply is plain text   -> done, that is the final answer

Without Ollama, a tiny scripted "FakeLLM" plays the model's part, so the whole loop
(and every MCP call) still runs and prints the same trace.

Run:  python step9_agent/agent.py "When is Moed A and what may I bring?"
"""
from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
from mcp import Client  # noqa: E402
from mcp.client.stdio import StdioServerParameters  # noqa: E402

SERVER = StdioServerParameters(
    command=sys.executable,
    args=[str(Path(__file__).resolve().parents[1] / "step8_rag_mcp_server" / "rag_server.py")],
)
SYSTEM = ("You are the APS-404 teaching assistant. You know NOTHING about the course yourself: "
          "always call search_handbook first, then answer only from what it returns, "
          "and cite passage ids like [exams.md#1]. Be brief.")
MAX_TURNS = 8          # safety net: an agent loop must always be able to stop


def mcp_tool_to_ollama(tool) -> dict:
    """MCP and Ollama describe tools almost identically -- only the wrapping and key names differ."""
    return {"type": "function",
            "function": {"name": tool.name, "description": tool.description or "",
                         "parameters": tool.input_schema}}


class FakeLLM:
    """Offline stand-in for the model. Same reply shape as Ollama's "message".
    Its 'reasoning' is a fixed script: search once with the question, then quote the best passage."""

    def chat(self, messages, tools):
        last = messages[-1]
        if last["role"] == "user":                                   # a new question
            call = {"function": {"name": "search_handbook", "arguments": {"query": last["content"], "k": 2}}}
            return {"role": "assistant", "content": "", "tool_calls": [call]}
        first = last["content"].split("\n\n")[0]                    # our tool result
        cid = first[first.find("[") + 1:first.find("]")]
        body = first.split("\n", 1)[-1]
        return {"role": "assistant", "content": f"(FakeLLM, offline) According to the handbook: {body} [{cid}]"}


def call_model(messages, tools):
    if llm.online():
        return llm.chat(messages, tools=tools, system=SYSTEM)
    return FakeLLM().chat(messages, tools)


async def run_agent(question: str) -> str:
    async with Client(SERVER) as mcp:
        tools = [mcp_tool_to_ollama(t) for t in (await mcp.list_tools()).tools]
        print(f"[mcp] connected to {mcp.server_info.name}; tools: {[t['function']['name'] for t in tools]}")

        messages = [{"role": "user", "content": question}]
        for turn in range(1, MAX_TURNS + 1):
            reply = call_model(messages, tools)
            calls = reply.get("tool_calls") or []
            print(f"\n[llm] turn {turn}: {len(calls)} tool call(s)" if calls else f"\n[llm] turn {turn}: final text")

            if not calls:
                return reply.get("content", "").strip()

            messages.append(reply)                       # keep the assistant turn as returned
            for call in calls:
                name, args = call["function"]["name"], call["function"]["arguments"]
                print(f"[llm] wants tool {name}({json.dumps(args)})")
                r = await mcp.call_tool(name, args)                      # MCP tools/call
                text = "\n".join(c.text for c in r.content if c.type == "text")
                print(f"[mcp] result{' (ERROR)' if r.is_error else ''}: {text[:150]!r}...")
                # One "tool" message per call; the model reads errors too and can retry.
                messages.append({"role": "tool", "tool_name": name, "content": text})

        return f"Stopped after {MAX_TURNS} turns without a final answer."


if __name__ == "__main__":
    print(llm.mode_banner())
    question = " ".join(sys.argv[1:]) or "What do I need to pass the course?"
    print("QUESTION:", question)
    answer = asyncio.run(run_agent(question))
    print("\nFINAL ANSWER:\n" + answer)
