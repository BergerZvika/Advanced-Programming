"""
The two assistants of the challenge. Both answer handbook questions in one session of questions.

wasteful()  makes the mistakes of this lab on purpose (each one is marked with its step), but answers well
lean()      fixes them

wasteful() does NOT send tool definitions, although that is a mistake too (step 6): when it sent 12 unused
tools, llama3.2 answered 7 of 8 questions with a tool call instead of an answer. Unneeded tools cost tokens
AND confuse a small model. Try it: add  tools=TOOLS[:12]  to the llm.chat() call below.

An assistant is a function: (question, session) -> llm.Reply.  "session" is a dict that lives for
the whole run: use it for history, caches, anything you like.
"""
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lib"))
sys.path.insert(0, str(ROOT / "step6_tool_definitions"))
import llm  # noqa: E402
from search import Index, load_documents, rag_prompt  # noqa: E402
from importlib import import_module  # noqa: E402

TOOLS = import_module("06_tool_definitions").TOOLS
HANDBOOK = "\n\n".join(load_documents().values())

PERSONA = """You are APS-404 Assistant, the friendly, patient and knowledgeable virtual teaching assistant of the
Advanced Programming Systems course (APS-404). Your goal is to help students succeed. Always be polite, warm and
encouraging. Students may be stressed, so acknowledge their feelings when appropriate. Explain your reasoning
step by step, give background where it helps, and end with an offer to help further. Use the course handbook
below as your source of truth. If the handbook does not contain the answer, say "I don't know" and suggest that
the student contacts the course staff. Never invent dates, rooms or grades. Format your answer nicely."""


def wasteful(question: str, session: dict) -> llm.Reply:
    history = session.setdefault("history", [])
    system = (f"Current time: {time.strftime('%H:%M:%S')}.{int(time.time() * 1000) % 1000:03d}\n"  # step 4: time at the TOP
              f"{PERSONA}\n\nThe handbook:\n{HANDBOOK}")                                          # step 7: everything
    history.append({"role": "user", "content": question})                                         # step 3/9: all history
    r = llm.chat([{"role": "system", "content": system}] + history,
                 max_tokens=200)                                                                   # step 8: long answers
    history.append({"role": "assistant", "content": r.text})
    return r


_index = Index()


def lean(question: str, session: dict) -> llm.Reply:
    cache = session.setdefault("cache", {})                                       # step 10: exact answer cache
    key = " ".join(question.lower().replace("?", "").split())
    if key in cache:
        return llm.Reply(cache[key], llm.Usage())
    r = llm.ask(rag_prompt(question, _index.search(question, 2)), max_tokens=40)   # steps 7 + 8
    cache[key] = r.text
    return r
