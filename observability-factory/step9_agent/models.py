"""
The models the agent can use. Each has one method:

    next(results) -> (text, [(call id, tool name, arguments)])

results are the answers to the calls of the turn before: [(call id, text, is_error)].
No calls in the reply = the agent is done.

  FACTORY_LLM=offline   the playbook, no model (the default)
  FACTORY_LLM=ollama    a local model, free.        FACTORY_MODEL=qwen3:8b
  FACTORY_LLM=claude    the Claude API, costs money. FACTORY_MODEL=claude-opus-5-5
                        sign in with `ant auth login`, or set ANTHROPIC_API_KEY
"""
import json
import os
import urllib.request


class Ollama:
    def __init__(self, system: str, task: str, tools: list[dict]):
        self.name = os.environ.get("FACTORY_MODEL", "qwen3:8b")
        self.url = os.environ.get("OLLAMA_HOST", "http://localhost:11434") + "/api/chat"
        self.messages = [{"role": "system", "content": system}, {"role": "user", "content": task}]
        self.tools = [{"type": "function", "function": {"name": t["name"], "description": t["description"], "parameters": t["schema"]}}
                      for t in tools]

    def next(self, results):
        self.messages += [{"role": "tool", "content": text} for _, text, _ in results]
        body = {"model": self.name, "messages": self.messages, "tools": self.tools, "stream": False,
                "options": {"temperature": 0, "num_ctx": 32768}}
        req = urllib.request.Request(self.url, json.dumps(body).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=1800) as r:
            reply = json.loads(r.read())["message"]
        self.messages.append(reply)
        calls = [(str(i), c["function"]["name"], c["function"]["arguments"]) for i, c in enumerate(reply.get("tool_calls") or [])]
        return reply.get("content", ""), calls


class Claude:
    def __init__(self, system: str, task: str, tools: list[dict]):
        import anthropic
        self.name = os.environ.get("FACTORY_MODEL", "claude-opus-5-5")
        self.client, self.system = anthropic.Anthropic(), system
        self.messages = [{"role": "user", "content": task}]
        self.tools = [{"name": t["name"], "description": t["description"], "input_schema": t["schema"]} for t in tools]

    def next(self, results):
        if results:                                  # all results of one turn go back in ONE user message
            self.messages.append({"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": i, "content": text, "is_error": error} for i, text, error in results]})
        reply = self.client.beta.messages.create(
            model=self.name, max_tokens=16000, system=self.system, messages=self.messages, tools=self.tools,
            output_config={"effort": "high"},
            cache_control={"type": "ephemeral"},     # every turn repeats the whole conversation: read it from the cache
            betas=["server-side-fallback-2026-07-01"], fallbacks="default")    # if a safety filter declines, another model answers
        if reply.stop_reason in ("refusal", "max_tokens"):
            raise RuntimeError(f"the model stopped: {reply.stop_reason}")
        self.messages.append({"role": "assistant", "content": reply.content})     # unchanged, with the thinking blocks
        return ("".join(b.text for b in reply.content if b.type == "text"),
                [(b.id, b.name, b.input) for b in reply.content if b.type == "tool_use"])
