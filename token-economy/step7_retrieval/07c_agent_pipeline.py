"""
Step 7c - One request goes through the whole agent, one component after the other.

  you -> answer cache -> RAG -> tool definitions -> compact -> convert -> prefix cache -> LLM

Each component is one small function. It gets the request, makes it smaller (or answers it), and says what it did.
Turn one off and see what the model reads then:

Run:  python step7_retrieval/07c_agent_pipeline.py                  all the components
      python step7_retrieval/07c_agent_pipeline.py rag compact      without these two
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lib"))
import llm  # noqa: E402
from results import DIR, save  # noqa: E402
from search import Index, words  # noqa: E402


def load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


one = load(HERE / "07b_agent.py")       # the same small steps, one by one
TOOLS, INDEX = one.tool_step.TOOLS, Index(one.HANDBOOK)
OFF = set(sys.argv[1:])

SYSTEM = """You are the assistant of the programming course APS-404.
- Answer in one short sentence, in simple English.
- The answer is in the conversation, in the sources or in the data.
- Never invent dates, grades or names."""
TIME = "The time now is 09:41:07."
SUMMARY_ASK = ("Write a summary of this conversation, so we can continue from it. First list the facts about me and my project: "
               "copy every name, number and date exactly. Then write one line about the topics we discussed.")
COMPACT_AFTER = 6       # turns

LIBRARY = """<!DOCTYPE html>
<html><head><title>Library</title><link rel="stylesheet" href="/css/site.a81f.css"><script>window.track=function(e){navigator.sendBeacon('/t',e)}</script></head>
<body class="page theme-light"><nav class="navbar"><ul class="nav"><li class="nav-item"><a class="nav-link" href="/">Home</a></li><li class="nav-item"><a class="nav-link" href="/map">Map</a></li><li class="nav-item"><a class="nav-link" href="/news">News</a></li></ul></nav>
<main class="container mt-4"><h1 class="display-5 fw-bold">Library hours</h1>
<ul class="list-group list-group-flush">
<li class="list-group-item d-flex justify-content-between"><span class="day">Sunday to Thursday</span> <span class="hours badge">08:00 to 22:00</span></li>
<li class="list-group-item d-flex justify-content-between"><span class="day">Friday</span> <span class="hours badge">08:30 to 13:00</span></li>
<li class="list-group-item d-flex justify-content-between"><span class="day">Saturday</span> <span class="hours badge">closed</span></li>
</ul><button class="btn btn-primary" onclick="track('save')">Save</button></main>
<footer class="footer py-3"><span class="text-muted">Campus library, 2027</span></footer></body></html>"""

ORDERS = next(t[4] for t in one.TASKS if t[0] == "csv")
MESSAGES = [    # id, name, the message, the data that came with it
    ("late", "A question asked before", "Hello!!! 👋😊 How many points do I lose if I submit late? Thank you so much!!! 🙏", ""),
    ("moed", "A handbook question", "Hi! 😊 Where is the Moed B exam? Thanks! 🙏", ""),
    ("grade", "A question for a tool", "Hello! What grade did student 3007 get on the exam? 🤞", ""),
    ("order", "With JSON data", "Hey 👋 What is the status of order 5012? 📦 Thank you!", ORDERS),
    ("library", "With a web page", "Hi there! 📚 Please, when is the library open on Friday? 😊", LIBRARY),
    ("team", "About our chat", "Thanks! 🙏 And what is my team number? 😅", ""),
]


# ------------------------------------------------------------------ the components
def answer_cache(r: dict, chat: dict) -> str:
    """Was a question with the same meaning already answered? Then return that answer."""
    q = one.clean_words(r["question"], "")[1]
    vec = llm.embed([q] + [s[0] for s in chat["saved"]])
    r["similar"] = [round(one.cos(vec[0], v), 3) for v in vec[1:]]
    names = lambda text: sorted(re.findall(r"\b(?:[A-HJ-Z]|\d+)\b", text))      # Moed A is not Moed B, 3007 is not 3008
    for sim, (old, answer) in sorted(zip(r["similar"], chat["saved"]), reverse=True):
        if sim >= one.LIMIT and names(q) == names(old) and not r["data"]:
            r["answer"] = answer
            return f"found: {old} ({sim:.2f})"
    return "no saved answer"


def rag(r: dict, chat: dict) -> str:
    """Send the 2 best passages, not the whole handbook."""
    if r["data"]:
        r["docs"] = []
        return "the data came with the message, so no search"
    if re.search(r"\b(my|our)\b", r["question"], re.I):       # the handbook knows nothing about you, and its text can confuse the model
        r["docs"] = []
        return "the question is about you, so the answer is in the conversation"
    r["docs"] = [f"[{c.id}] {c.text}" for score, c in INDEX.search(one.clean_words(r["question"], "")[1], 2) if score >= 0.15]
    return f"{len(r['docs'])} passages"


def tool_definitions(r: dict, chat: dict) -> str:
    """Send only tools that share at least 2 words with the question."""
    q = set(words(r["question"]))
    score = lambda t: len(q & set(words(t["function"]["name"].replace("_", " ") + " " + t["function"]["description"])))
    r["tools"] = [t for t in sorted(TOOLS, key=score, reverse=True)[:3] if score(t) >= 2]
    return ", ".join(t["function"]["name"] for t in r["tools"]) or "no tool is needed"


def compact(r: dict, chat: dict) -> str:
    """After some turns, the model writes a summary once. From then on only the summary and the newer turns are sent."""
    new = chat["turns"][chat["upto"]:]
    note = f"{len(new)} new turns"
    if len(new) >= COMPACT_AFTER:
        old = f"Summary: {chat['summary']}\n" if chat["summary"] else ""
        text = old + "\n".join(f"User: {q}\nAssistant: {a}" for q, a in new)
        s = llm.ask(text + "\n\n" + SUMMARY_ASK, max_tokens=200)
        chat.update(summary=s.text, upto=len(chat["turns"]), cost=[s.usage.input, s.usage.output])
        note, new = f"wrote a summary of {len(new)} turns", []
    r["summary"], r["turns"] = chat["summary"], new
    return note


def convert(r: dict, chat: dict) -> str:
    """The same information in fewer tokens: JSON to CSV, HTML to Markdown, no emojis and polite words."""
    r["question"] = one.clean_words(r["question"], "")[1]
    if r["data"].startswith("["):
        r["data"] = one.json_to_csv("", r["data"])[1]
    elif r["data"].startswith("<"):
        r["data"] = one.html_to_markdown("", r["data"])[1]
    return "smaller text"


def prefix_cache(r: dict, chat: dict) -> str:
    """The fixed text first, the changing text (the clock) last. Then the start is the same as in the last request."""
    r["time_last"] = True
    return "the clock moved to the end"


COMPONENTS = {"answer_cache": answer_cache, "rag": rag, "tools": tool_definitions, "compact": compact, "convert": convert, "prefix": prefix_cache}


# ------------------------------------------------------------------ the request
def messages(r: dict) -> list[dict]:
    out = [{"role": "system", "content": SYSTEM if r["time_last"] else TIME + "\n" + SYSTEM}]
    if r["summary"]:
        out.append({"role": "system", "content": "Summary of the conversation so far:\n" + r["summary"]})
    for q, a in r["turns"]:
        out += [{"role": "user", "content": q}, {"role": "assistant", "content": a}]
    parts = ["Sources:\n" + "\n".join(r["docs"]) if r["docs"] else "", "Data:\n" + r["data"] if r["data"] else "",
             TIME if r["time_last"] else "", "Question: " + r["question"]]
    return out + [{"role": "user", "content": "\n\n".join(p for p in parts if p)}]


def run_tool(name: str, args: dict) -> str:
    grades = dict(x.split(",") for x in one.GRADES.split("\n"))
    student = str(args.get("student_id", ""))
    return f"The exam grade of student {student} is {grades[student]}." if name == "get_exam_grade" and student in grades else ""


def send(r: dict) -> dict:
    a = llm.chat(messages(r), tools=r["tools"] or None, max_tokens=120)
    call = a.tool_calls[0]["function"] if a.tool_calls else None
    asked = f"(No answer. The model asked for the tool {call['name']}.)" if call else "(no answer)"
    return {"answer": (run_tool(call["name"], call["arguments"]) if call else "") or a.text or asked, "call": call,
            "input": a.usage.input, "output": a.usage.output, "seconds": a.usage.seconds}


def new_request(question: str, data: str, chat: dict) -> dict:
    """What an app without an agent sends: everything."""
    return {"question": question, "data": data, "docs": list(one.HANDBOOK.values()), "tools": TOOLS, "summary": "",
            "turns": chat["turns"], "time_last": False, "answer": None}


# ------------------------------------------------------------------ exact token counts for the page, with the tokenizer of step 0
def count_table(texts: list[str]) -> dict[str, int]:
    t0 = load(HERE.parent / "step0_tokenizer" / "00b_real_tokenizer.py")
    vocab, rank = t0.load()
    ids, out = {t: i for i, t in enumerate(vocab)}, {}
    for text in texts:
        units, h = text.encode("utf-16-le"), 0
        for i in range(0, len(units), 2):
            h = (h * 31 + units[i] + 256 * units[i + 1]) % 2**32
        out[f"{len(units) // 2}:{h}"] = len(t0.encode(text, ids, rank))
    return out


if __name__ == "__main__":
    print(llm.mode_banner(), "\n")
    talk = next(t for t in json.loads((DIR / "07b_agent.json").read_text(encoding="utf-8"))["data"] if t["id"] == "compact")["data"]
    lines = re.split(r"\n(?=User: |Assistant: )", talk)
    base = [[lines[i][6:], lines[i + 1][11:]] for i in range(0, 10, 2)]        # the first 5 turns of a real conversation
    chat = {"turns": list(base), "summary": "", "upto": 0, "saved": list(one.SAVED), "cost": None}
    rows, texts, total = [], [SYSTEM, TIME], [0, 0]
    for key, name, question, data in MESSAGES:
        print(f"{name}: {question}")
        one.empty_cache()
        plain = send(new_request(question, data, chat))
        print(f"   {'without the agent':18} {plain['input']:>5} tokens  {plain['seconds']:>5.1f} s   {plain['answer'][:90]}")
        r, notes = new_request(question, data, chat), {}
        for part, work in COMPONENTS.items():
            notes[part] = "off" if part in OFF else work(r, chat)
            print(f"      {part:14} {notes[part]}")
            if r["answer"]:
                break
        if r["answer"]:
            agent = {"answer": r["answer"], "call": None, "input": 0, "output": 0, "seconds": 0}
        else:
            agent = send(r)
        print(f"   {'with the agent':18} {agent['input']:>5} tokens  {agent['seconds']:>5.1f} s   {agent['answer'][:90]}\n", flush=True)
        total = [total[0] + plain["input"], total[1] + agent["input"]]
        clean = one.clean_words(question, "")[1]
        chat["turns"].append([clean, agent["answer"]])
        rows.append({"id": key, "name": name, "question": question, "data": data, "similar": r.get("similar"), "plain": plain, "agent": agent})
        texts += [question, clean, agent["answer"], plain["answer"], data, r["data"]]
    extra = sum(chat["cost"] or [0])
    print(f"All the {len(rows)} messages: {total[0]:,} tokens without the agent, {total[1]:,} with it, and {extra} for the summary.")
    if not OFF:
        texts += [x for t in base for x in t] + [json.dumps(t, separators=(",", ":")) for t in TOOLS] + ["\n".join(one.HANDBOOK.values())] + [f"[{c.id}] {c.text}" for c in INDEX.chunks]
        save("07c_agent_pipeline", {"system": SYSTEM, "time": TIME, "ask": SUMMARY_ASK, "limit": one.LIMIT, "after": COMPACT_AFTER, "saved": one.SAVED, "turns": base,
                                    "messages": rows, "summary": {"text": chat["summary"], "cost": chat["cost"]}, "total": [*total, extra],
                                    "counts": count_table([*texts, chat["summary"]])})
