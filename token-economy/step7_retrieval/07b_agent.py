"""
Step 7b - An agent works BEFORE it calls the model.

The same questions are answered in two ways:

  just call the LLM   the question and ALL the data go to the model
  agent               a program around the model first does some cheap work, and sends only the result:

      answer instead of the LLM    a saved answer (answer cache), a value from a table
      send only what is needed     search (RAG), filter, compute, only the change (diff), fewer tool definitions
      make the text smaller        JSON to CSV, HTML to Markdown, repeated lines once, no emojis / hello / please
      shorten the conversation     a summary instead of the whole history

Run:  python step7_retrieval/07b_agent.py
"""
import difflib
import importlib.util
import json
import math
import random
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
from results import save  # noqa: E402
from search import Index, load_documents  # noqa: E402


def step(path: str):
    """Import a program of another step (its file name starts with a digit, so a normal import cannot)."""
    spec = importlib.util.spec_from_file_location("other_step", Path(__file__).resolve().parents[1] / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


tool_step = step("step6_tool_definitions/06_tool_definitions.py")

rnd = random.Random(7)

# ------------------------------------------------------------------ the data
HANDBOOK = load_documents()


def make_log() -> str:
    paths = ["/courses", "/grades", "/login", "/labs/3", "/exams"]
    lines = [f"09:{i // 2:02d}:{30 * (i % 2):02d} INFO  web      GET {rnd.choice(paths)} 200 in {rnd.randint(20, 90)} ms" for i in range(60)]
    lines[33] = "09:16:30 WARN  disk     91 percent full"
    lines[41] = "09:20:30 ERROR disk     100 percent full, cannot write"
    lines[42] = "09:21:00 ERROR web      POST /submit 500, the file was not saved"
    return "\n".join(lines)


def make_grades() -> str:
    return "student,grade\n" + "\n".join(f"{3001 + i},{rnd.randint(41, 99)}" for i in range(40))


LOG, GRADES = make_log(), make_grades()


def make_orders() -> str:
    names = ["Dana", "Omar", "Noa", "Yossi", "Lina", "Amir", "Maya", "Tal"]
    rows = [{"order_id": 5001 + i, "customer": rnd.choice(names), "city": rnd.choice(["Haifa", "Eilat", "Jaffa", "Acre"]),
             "status": rnd.choice(["shipped", "waiting", "delivered"]), "total": rnd.randint(20, 400)} for i in range(25)]
    return json.dumps(rows, indent=2)


def make_repeats() -> str:
    kinds = ["ERROR db    connection refused"] * 6 + ["ERROR mail  timeout after 30 s"] * 2 + ["WARN  disk  91 percent full"]
    return "\n".join(f"09:{i // 2:02d}:{30 * (i % 2):02d} {rnd.choice(kinds)}" for i in range(60))


PAGE = """<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>Exams</title>
<link rel="stylesheet" href="/static/css/main.4f2a91.css">
<script>window.dataLayer=window.dataLayer||[];function track(e){dataLayer.push({event:e,time:Date.now()})}</script></head>
<body class="page page--exams theme-light">
<nav class="navbar navbar-expand-lg"><ul class="navbar-nav"><li class="nav-item"><a class="nav-link" href="/home">Home</a></li><li class="nav-item"><a class="nav-link" href="/labs">Labs</a></li><li class="nav-item"><a class="nav-link active" href="/exams">Exams</a></li></ul></nav>
<main class="container mt-4" id="content">
<h1 class="display-5 fw-bold mb-3">Exams</h1>
<div class="alert alert-info rounded-3 p-3"><p class="mb-0">Bring your student card.</p></div>
<h2 class="h4 mt-4">Dates and rooms</h2>
<ul class="list-group list-group-flush">
<li class="list-group-item d-flex"><span class="badge bg-primary me-2">Moed A</span> <span>10 March 2027, 09:00, hall 201</span></li>
<li class="list-group-item d-flex"><span class="badge bg-secondary me-2">Moed B</span> <span>7 April 2027, 09:00, hall 105</span></li>
</ul>
<h2 class="h4 mt-4">Rules</h2>
<ul class="list-group list-group-flush"><li class="list-group-item">The exam takes 3 hours.</li><li class="list-group-item">One page of notes is allowed.</li></ul>
<button type="button" class="btn btn-primary btn-lg mt-3" onclick="track('calendar')">Add to calendar</button>
</main>
<footer class="footer mt-auto py-3 bg-light"><div class="container"><span class="text-muted">APS-404, 2027</span></div></footer>
<script src="/static/js/bundle.9c81d0.js" defer></script>
</body></html>"""

OLD = '''"""Late submission rules of the course."""
from datetime import date

FULL_GRADE = 100
POINTS_PER_DAY = 5
MAX_LATE_DAYS = 3


def days_late(due: date, sent: date) -> int:
    """How many days after the deadline the work was sent."""
    return max(0, (sent - due).days)


def penalty(days: int) -> int:
    """How many points are lost."""
    return days * POINTS_PER_DAY


def final_grade(grade: int, due: date, sent: date) -> int:
    """The grade after the penalty. Too late means 0."""
    days = days_late(due, sent)
    if days > MAX_LATE_DAYS:
        return 0
    return max(0, grade - penalty(days))


def report(name: str, grade: int, due: date, sent: date) -> str:
    """One line for the grades page."""
    return f"{name}: {final_grade(grade, due, sent)} of {FULL_GRADE}"'''
VERSIONS = "--- the old file ---\n" + OLD + "\n--- the new file ---\n" + OLD.replace("MAX_LATE_DAYS = 3", "MAX_LATE_DAYS = 7")

POLITE = ("Hello!!! 👋😊 I hope you are having a wonderful day! ☀️🌸 Thank you so much for your help yesterday!!! 🙏🎉 "
          "I was wondering if you could please, please explain one small thing 😅: what is the difference between a stack and a queue? 🤔 "
          "Thank you very much in advance!!! 💖✨")

SAVED = [   # questions that were already answered, and the answers
    ("How many points do I lose per late day?", "You lose 5 points for every late day."),
    ("How long is the exam?", "The exam lasts 3 hours."),
    ("How many students are in a team?", "A team has 2 or 3 students."),
]
LIMIT = 0.75     # from this similarity on, two questions count as the same


# ------------------------------------------------------------------ what the agent does before the model: plain code
def search(question: str, data: str) -> tuple[list[str], str]:
    index = Index(HANDBOOK)
    hits = [c for _, c in index.search(question, 2)]
    return ([f"Cuts the handbook into {len(index.chunks)} short passages.", f"Searches them, and keeps the best 2: {', '.join(c.id for c in hits)}."],
            "\n".join(f"[{c.id}] {c.text}" for c in hits))


def keep_problems(question: str, data: str) -> tuple[list[str], str]:
    lines = data.split("\n")
    bad = [x for x in lines if re.search(r"WARN|ERROR", x)]
    return [f"Reads all the {len(lines)} lines of the log.", f"Keeps only WARN and ERROR: {len(bad)} lines."], "\n".join(bad)


def compute(question: str, data: str) -> tuple[list[str], str]:
    rows = [(s, int(g)) for s, g in (x.split(",") for x in data.split("\n")[1:])]
    failed = [s for s, g in rows if g < 60]
    best = max(rows, key=lambda r: r[1])
    return (["Reads the table, and computes the numbers in code.", f"{len(rows)} rows become 4 short lines."],
            f"students: {len(rows)}\naverage grade: {sum(g for _, g in rows) / len(rows):.1f}\nstudents with a grade below 60: {len(failed)}\nhighest grade: {best[1]} (student {best[0]})")


def look_up(question: str, data: str) -> tuple[list[str], str | None]:
    student = re.search(r"\d{4}", question).group()
    grade = dict(x.split(",") for x in data.split("\n"))[student]
    return [f"Finds the number {student} in the question.", "Looks it up in the table. The answer is there, so the model is not called."], None if grade is None else f"The grade of student {student} is {grade}."


def cos(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b)) / math.sqrt(sum(x * x for x in a) * sum(y * y for y in b))


def saved_answer(question: str, data: str) -> tuple[list[str], str]:
    """The answer cache of step 10: compare the meaning of the question with the questions that were already answered."""
    v = llm.embed([question] + [q for q, _ in SAVED])
    best, i = max((cos(v[0], x), i) for i, x in enumerate(v[1:]))
    if best < LIMIT:
        raise ValueError(f"no saved answer is close enough ({best:.2f})")
    return [f'Compares the question with {len(SAVED)} saved ones. The closest: "{SAVED[i][0]}", similarity {best:.2f}.',
            "The meaning is the same, so it returns the saved answer. The LLM is not called."], SAVED[i][1]


def only_change(question: str, data: str) -> tuple[list[str], str]:
    old, new = data.removeprefix("--- the old file ---\n").split("\n--- the new file ---\n")
    a, b = old.split("\n"), new.split("\n")
    diff = [x for x in difflib.unified_diff(a, b, n=1, lineterm="") if not x.startswith(("---", "+++", "@@"))]
    return [f"Compares the two files, {len(a)} lines each.", f"Keeps only the change: {len(diff)} lines."], "\n".join(diff)


def fewer_tools(question: str, data: str) -> tuple[list[str], str]:
    keep = tool_step.route(question)
    return ([f"Compares the question with the {len(tool_step.TOOLS)} tool descriptions.", f"Sends only the best 3: {', '.join(t['function']['name'] for t in keep)}."],
            "\n".join(json.dumps(t) for t in keep))


def json_to_csv(question: str, data: str) -> tuple[list[str], str]:
    rows = json.loads(data)
    text = "\n".join([",".join(rows[0])] + [",".join(str(v) for v in r.values()) for r in rows])
    return [f"Reads the JSON: {len(rows)} orders, and the same {len(rows[0])} names in each one.", "Writes a CSV: the names appear once, in the first line."], text


def html_to_markdown(question: str, data: str) -> tuple[list[str], str]:
    t = re.sub(r"<(head|script|style|nav|footer|button)\b[\s\S]*?</\1>", "", data)
    t = re.sub(r"<h1[^>]*>", "\n# ", t)
    t = re.sub(r"<h[2-6][^>]*>", "\n## ", t)
    t = re.sub(r"<li[^>]*>", "\n- ", t)
    t = re.sub(r"<[^>]+>", "", t)
    lines = [re.sub(r"\s+", " ", x).strip() for x in t.split("\n")]
    text = "\n".join(x for x in lines if x)
    return ["Removes the menu, the scripts, the styles and all the tags.", f"Keeps the text as Markdown: {len(data):,} characters become {len(text):,}."], text


def repeats_once(question: str, data: str) -> tuple[list[str], str]:
    seen: dict[str, list[str]] = {}
    for line in data.split("\n"):
        seen.setdefault(line[9:], []).append(line[:8])
    text = "\n".join(f"{len(t)} times: {k} (first {t[0]}, last {t[-1]})" for k, t in seen.items())
    return [f"Reads all the {len(data.splitlines())} lines, and compares them without the time.", f"Writes every different line once, with a count: {len(seen)} lines."], text


EMOJI = f"[{chr(0x1F000)}-{chr(0x1FAFF)}{chr(0x2600)}-{chr(0x27BF)}{chr(0x2B50)}]"
INVISIBLE = f"[{chr(0xFE0F)}{chr(0x200D)}]"      # characters that join or color emojis
POLITE_WORDS = [r"\b(hello|hi|hey)\b( there| all| everyone)?[!,. ]*", r"\bi hope you[^.!?]*[.!?]+", r"\b(thank you|thanks)\b[^.!?]*[.!?]+",
                r"\bi was wondering if you could\b", r"\b(could|can|would) you\b(?= (please|kindly))", r"\b(please|kindly)\b[, ]*"]


def clean_words(question: str, data: str) -> tuple[list[str], str]:
    emojis = len(re.findall(EMOJI, question))
    text = re.sub(INVISIBLE, "", re.sub(EMOJI, "", question))
    for p in POLITE_WORDS:
        text = re.sub(p, "", text, flags=re.I)
    text = re.sub(r"\s+([:,.!?])", r"\1", re.sub(r"\s+", " ", text)).strip()
    return [f"Removes {emojis} emojis.", "Removes hello, I hope you, please and thank you. The question stays."], text


def conversation() -> tuple[str, dict]:
    """A real conversation of 10 questions (the one of step 9b), and the summary that the model writes of it, once."""
    s = step("step9_compaction/09b_summary.py")
    history = [s.SYSTEM]
    for q in s.BEFORE:
        history.append({"role": "user", "content": q})
        history.append({"role": "assistant", "content": llm.chat(history, max_tokens=90).text})
    text = "\n".join(("User: " if m["role"] == "user" else "Assistant: ") + m["content"] for m in history[1:])
    r = llm.ask(text + "\n\nWrite a summary of this conversation, so we can continue from it. First list the facts about me and my project: "
                "copy every name, number and date exactly. Then write one line about the topics we discussed.", max_tokens=200)
    return text, {"text": r.text, "input": r.usage.input, "output": r.usage.output}


def compact(question: str, data: str) -> tuple[list[str], str]:
    return ([f"Asked the model once for a summary: {SUMMARY['input']:,} tokens in, {SUMMARY['output']} out.",
             "From now on it sends only the summary."], SUMMARY["text"])


ALL_TOOLS = "\n".join(json.dumps(t) for t in tool_step.TOOLS)
BOOK = "\n\n".join(HANDBOOK.values())
CHAT, SUMMARY = "", {}      # filled when the program runs

ANSWER, NEEDED, SMALLER, SHORTEN = "Answer instead of the LLM", "Send only what is needed", "Make the text smaller", "Shorten the conversation"
TASKS = [   # id, group, name, question, data, what the agent does, what a right answer contains (None: computed from the data)
    ("cache", ANSWER, "Answer cache", "How many points do I lose if I submit late?", BOOK, saved_answer, ["5"]),
    ("lookup", ANSWER, "Look in a table", "What is the grade of student 3007?", GRADES, look_up, None),
    ("search", NEEDED, "Search (RAG)", "Where is the Moed A exam?", BOOK, search, ["201"]),
    ("filter", NEEDED, "Filter a log", "Why was the file not saved?", LOG, keep_problems, ["disk", "full"]),
    ("compute", NEEDED, "Compute on a table", "What is the average grade, and how many students are below 60?", GRADES, compute, None),
    ("diff", NEEDED, "Only the change", "What changed in the new file?", VERSIONS, only_change, ["late", "3", "7"]),
    ("tools", NEEDED, "Fewer tool definitions", "What grade did student 3007 get on the exam?", ALL_TOOLS, fewer_tools, ["get_exam_grade", "3007"]),
    ("csv", SMALLER, "JSON to CSV", "What is the status of order 5012, and in which city is it?", make_orders(), json_to_csv, None),
    ("html", SMALLER, "HTML to Markdown", "Where and when is Moed B?", PAGE, html_to_markdown, ["105", "april"]),
    ("repeats", SMALLER, "Repeated lines", "Which error happened the most, and how many times?", make_repeats(), repeats_once, None),
    ("clean", SMALLER, "Emojis, hello, please", POLITE, "", clean_words, ["stack", "queue"]),
    ("compact", SHORTEN, "Compact the context window", "What is our project, and when do we submit it?", None, compact, ["chess", "25"]),
]
NO_MODEL = {"cache", "lookup"}


def right_answer(key: str, data: str, small: str) -> list[str]:
    """What the answer must contain, computed from the data."""
    if key == "compute":
        return re.findall(r"(?:average grade|below 60): ([\d.]+)", small)
    if key == "csv":
        row = next(r for r in json.loads(data) if r["order_id"] == 5012)
        return [row["status"], row["city"].lower()]
    if key == "repeats":
        n = max(int(x.split()[0]) for x in small.split("\n") if "ERROR" in x)
        return ["refused", str(n)]
    return [re.findall(r"\d+", small)[-1]]


def prompt(data: str, question: str) -> str:
    if not data:
        return f"{question}\nAnswer in one short sentence."
    return f"{data}\n\nQuestion: {question}\nAnswer in one short sentence, only from the text above."


def empty_cache() -> None:
    """Unload the model, so no text is still in its prefix cache (step 4) and the times are fair."""
    if llm.online():
        llm._json("POST", "/api/generate", {"model": llm.MODEL, "keep_alive": 0})
        time.sleep(2)
    llm.warm_up()


def ask(key: str, data: str, question: str, must: list[str]) -> dict:
    empty_cache()
    if key == "tools":      # the definitions go to the model in the "tools" field of the request
        r = llm.chat([{"role": "user", "content": question}], tools=[json.loads(x) for x in data.split("\n")], max_tokens=80)
        text = ", ".join(f"{c['function']['name']}({json.dumps(c['function']['arguments'])})" for c in r.tool_calls) or r.text
    else:
        r = llm.chat([{"role": "user", "content": prompt(data, question)}], max_tokens=80)
        text = r.text
    return {"sent": data, "answer": text, "input": r.usage.input, "output": r.usage.output, "seconds": r.usage.seconds,
            "ok": all(m in text.lower() for m in must)}


if __name__ == "__main__":
    print(llm.mode_banner(), "\n")
    CHAT, SUMMARY = conversation()
    out, group = [], ""
    for key, part, name, question, data, work, must in TASKS:
        data = CHAT if data is None else data
        steps, small = work(question, data)
        must = must or right_answer(key, data, small)
        plain = ask(key, data, question, must)
        if key in NO_MODEL:
            agent = {"sent": "", "answer": small, "input": 0, "output": 0, "seconds": 0, "ok": all(m in small.lower() for m in must)}
        elif key == "clean":        # here the message itself gets shorter
            agent = {**ask(key, "", small, must), "question": small}
        else:
            agent = ask(key, small, question, must)
        row = {"id": key, "group": part, "name": name, "question": question, "data": data, "must": must, "steps": steps, "plain": plain, "agent": agent}
        if key == "cache":
            row |= {"saved": SAVED, "limit": LIMIT}
        if key == "compact":
            row["summary"] = SUMMARY
        out.append(row)
        if part != group:
            print(f"{part.upper()}\n")
            group = part
        print(f"   {name}: {question}   (right: {', '.join(must)})")
        for way, r in (("just call the LLM", plain), ("agent", agent)):
            print(f"      {way:18} {r['input']:>5} tokens in {r['seconds']:>6.1f} s  {'right' if r['ok'] else 'WRONG'}  {r['answer'][:110]}")
        print("      the agent: " + " ".join(steps) + "\n", flush=True)
    save("07b_agent", out)
