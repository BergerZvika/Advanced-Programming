"""
The nine challenges of step 13. Together they use the techniques of all the tabs of the lab page.

A request is built from PARTS (the instructions, the data, how to answer...), and every part has a few OPTIONS:
    option 0       the wasteful way
    the others     a technique from one of the tabs, or a TRAP: cheaper, but the answer is wrong
A choice is one option for every part, for example "0-1-2". 13b_prompt_challenges.py runs ALL the choices.

You win when every check passes and the price is lower than the wasteful way. Plain code checks the answers
(no model is the judge): quality = checks passed / checks. The price is what the tokens cost on Claude, because
tokens alone are not enough: output costs 5x, a cached token costs 0.05x, and a strong model costs more.
"""
import html
import json
import re
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lib"))
sys.path.insert(0, str(ROOT / "step6_tool_definitions"))
_tools = import_module("06_tool_definitions")
HANDBOOK = "\n\n".join(p.read_text(encoding="utf-8").strip() for p in sorted((ROOT / "data" / "handbook").glob("*.md")))
MAX_TOKENS = 500             # every answer is cut after 500 tokens

PERSONA = ("You are APS-404 Assistant, the friendly, patient and knowledgeable virtual teaching assistant of the "
           "Advanced Programming Systems course (APS-404). Your goal is to help students succeed. Always be polite, "
           "warm and encouraging. Students may be stressed, so acknowledge their feelings when appropriate. Explain "
           "your reasoning step by step, give background where it helps, and end with an offer to help further. "
           "Format your answer nicely with headings and bullet points.")

# ------------------------------------------------------------------ 2: forum messages
MESSAGES = [
    ("m1", "student_08", "Docker says permission denied when I start the lab container on Ubuntu.", "setup"),
    ("m2", "student_11", "How is my final grade computed if two labs are dropped?", "grades"),
    ("m3", "student_19", "Will the final exam include questions about move semantics?", "material"),
    ("m4", "student_03", "Can I still submit lab 5 tomorrow morning? What is the penalty?", "deadline"),
    ("m5", "student_05", "I cannot install the compiler on my Mac with an M2 chip, brew fails.", "setup"),
    ("m6", "student_22", "The autograder test test_parse_empty expects a different output than the PDF says.", "bug"),
    ("m7", "student_14", "I got 72 on lab 2 but the rubric adds up to 80. Can someone recheck my grade?", "grades"),
    ("m8", "student_27", "The starter code of lab 4 does not compile: utils.h is missing from the repo.", "bug"),
]
LABELS = ["grades", "deadline", "bug", "setup", "material"]


def forum_json() -> str:
    rows = []
    for i, (mid, author, text, _) in enumerate(MESSAGES):
        rows.append("  {\n" + ",\n".join(f'    "{k}": {v}' for k, v in [
            ("id", f'"{mid}"'), ("thread_id", f'"t-{4410 + i * 7}"'), ("author", f'"{author}"'),
            ("created_at", f'"2026-12-{10 + i:02d}T{9 + i:02d}:{(i * 13) % 60:02d}:00Z"'), ("course", '"APS-404"'),
            ("views", str(12 + i * 9)), ("likes", str(i % 3)), ("tags", "[]"), ("pinned", "false"),
            ("text", '"' + text + '"')]) + "\n  }")
    return "[\n" + ",\n".join(rows) + "\n]"


# ------------------------------------------------------------------ 3: server log
def server_log() -> str:
    paths = ["/api/search", "/api/login", "/api/upload", "/api/report", "/api/courses", "/static/app.js"]
    errors = {3: "/api/login", 8: "/api/login", 12: "/api/upload", 17: "/api/login", 23: "/api/report", 29: "/api/upload",
              34: "/api/report", 41: "/api/upload", 47: "/api/upload", 52: "/api/upload", 57: "/api/report",
              60: "/api/upload"}
    lines = []
    for i in range(64):
        path = errors.get(i) or paths[(i * 5 + i // 3) % len(paths)]
        status = 500 if i in errors else (404 if i % 17 == 9 else 200)
        method = "POST" if path in ("/api/login", "/api/upload") else "GET"
        ms = 900 + (i * 37) % 400 if status == 500 else 20 + (i * 53) % 180
        lines.append(f"2026-12-20 10:{i // 2:02d}:{(i * 29) % 60:02d} {method:4} {path:14} {status} {ms}ms")
    return "\n".join(lines)


def error_counts(log: str) -> str:
    """What  grep ' 500 ' | sort | uniq -c  gives: computed by code, so the model only reads 3 lines."""
    counts = {}
    for line in log.splitlines():
        parts = line.split()
        if parts[4] == "500":
            counts[parts[3]] = counts.get(parts[3], 0) + 1
    return "\n".join(f"{n} {p}" for p, n in sorted(counts.items(), key=lambda kv: -kv[1]))


# ------------------------------------------------------------------ 4: a bug in a file
STATS_PY = '''"""stats.py - small helpers for the grade report."""


def clamp(x, low, high):
    return max(low, min(high, x))


def average(scores):
    total = 0
    for s in scores:
        total += s
    return total / (len(scores) - 1)


def letter(grade):
    if grade >= 90:
        return "A"
    if grade >= 80:
        return "B"
    if grade >= 70:
        return "C"
    return "F"


def report(name, scores):
    avg = clamp(average(scores), 0, 100)
    return f"{name}: {avg:.1f} ({letter(avg)})"'''

# ------------------------------------------------------------------ 5: an email
EMAIL = """Subject: extension request
Hi,
I hope you are all well and that the semester is going great for the staff too. I wanted to write to you about
lab 7. Unfortunately my grandmother has been in hospital since Sunday and I have been driving back and forth
to Haifa every day, so I could not finish the last part of the lab (the concurrency tests). I already finished
the first two parts and pushed them. I am asking for 3 extra days if that is possible. I am really sorry for
the trouble and I understand if this is not possible.
Sent on 12 January 2027.
Thanks a lot,
Omer"""

# ------------------------------------------------------------------ 6: a long chat
HISTORY = [
    ("Student", "Hi! I'm in team 17 with Noa and Ido, we are starting the midterm project."),
    ("Assistant", "Hi, great to meet you! Good luck to your team with the midterm project. The midterm project is due "
                  "on 14 January 2027 at 23:59 and counts for 25% of the final grade. Let me know how I can help."),
    ("Student", "How do I submit lab 3?"),
    ("Assistant", "To submit lab 3, push your work to the main branch of your personal repository on the course "
                  "GitLab server, then create a git tag named submit-lab3. The CI pipeline must be green: a red "
                  "pipeline counts as not submitted. Weekly labs are due every Thursday at 23:59 (Israel time)."),
    ("Student", "Docker doesn't start on my laptop, what should I do?"),
    ("Assistant", "Sorry to hear that! First check that Docker Desktop is running and that virtualization is enabled "
                  "in the BIOS. On Linux, add your user to the docker group and log in again. If it still fails, "
                  "come to the lab setup office hours on Sunday at 10:00 in room 2.14."),
    ("Student", "Are the lowest lab grades dropped?"),
    ("Assistant", "Yes: weekly labs are 20% of the final grade, and the lowest two lab grades are dropped."),
    ("Student", "What do I need in the exam to pass?"),
    ("Assistant", "You need at least 55 in the final exam itself, and a final grade of at least 60. A student who "
                  "scores below 55 in the exam fails the course, even if the weighted average is above 60."),
    ("Student", "Can we use code from Stack Overflow in the project?"),
    ("Assistant", "Short snippets are fine if you cite the source in a comment. Copying whole solutions is not "
                  "allowed, and every member of the team must be able to explain all of the code."),
]
FINAL_Q = "Which team number do I write on the cover page of the project report?"


def history_text() -> str:
    return "\n".join(f"{who}: {text}" for who, text in HISTORY)


# ------------------------------------------------------------------ the parts of the requests
def opt(label, text, tabs=(), why="", **more) -> dict:
    return {"label": label, "text": text, "tabs": list(tabs), "why": why, **more}


def part(name, *options) -> dict:
    return {"name": name, "options": list(options)}


def forum_csv() -> str:
    rows = json.loads(forum_json())
    return "\n".join([",".join(rows[0])] + [",".join(json.dumps(v) if k == "text" else str(v).lower() if v in (True, False) else
                                                     "" if v == [] else str(v) for k, v in r.items()) for r in rows])


def email_html() -> str:
    style = 'style="font-family:Arial,sans-serif;font-size:14px;color:#222222;margin:0 0 12px 0"'
    body = "\n".join(f"      <p {style}>{html.escape(line)}</p>" for line in EMAIL.splitlines())
    return ('<html>\n<head><meta charset="utf-8"><title>Mail</title><style>.wrap{max-width:600px;margin:0 auto;padding:24px}'
            '.foot{color:#999999;font-size:11px}</style></head>\n<body>\n  <table width="100%" cellpadding="0" cellspacing="0">'
            f'<tr><td>\n    <div class="wrap">\n{body}\n      <div class="foot"><a href="https://mail.example/unsubscribe?id=88213">'
            'Unsubscribe</a> | <a href="https://mail.example/view?id=88213">View in browser</a></div>\n    </div>\n'
            "  </td></tr></table>\n</body>\n</html>")


def function(name: str) -> str:
    return next(b for b in STATS_PY.split("\n\n\n") if b.startswith(f"def {name}("))


LATE = ("Late work loses 5 points for every day it is late, up to a maximum of 3 days. Each student has 4 grace days that "
        "can be used on labs only (not on projects).")
EMAIL_FIELDS = ('lab (the number of the lab), days (how many extra days the student asks for), date (when the email was sent, as '
                'YYYY-MM-DD), reason (the reason in one sentence), mood (how the student feels), summary (a short summary of '
                'the email), reply (a kind reply to the student)')
EMAIL_HEBREW = ("קרא בבקשה בעיון רב את האימייל הבא של הסטודנט, והחזר אובייקט JSON עם השדות האלה: lab (מספר המעבדה), "
                "days (כמה ימים נוספים הסטודנט מבקש), date (מתי האימייל נשלח, בפורמט YYYY-MM-DD), reason (הסיבה במשפט אחד), "
                "mood (איך הסטודנט מרגיש), summary (סיכום קצר של האימייל), reply (תשובה אדיבה לסטודנט). תודה רבה!")
GRADE_Q = "What grade did student 3007 get on the exam?"
ERRORS = "\n".join(line for line in server_log().splitlines() if line.split()[4] == "500")
NO_PERSONA = opt("Nothing", "", [11], "The polite instructions did not change the answer, so they are pure cost.")

# ------------------------------------------------------------------ the nine challenges
# kind "chat": one request. "session": several questions, one after the other. "models": recorded in step 14.
CHALLENGES = [
    {
        "id": "late", "kind": "chat", "title": "The late project",
        "goal": "A student submitted the midterm project 2 days late. How many points do they lose?",
        "need": "10 points: 5 for every day",
        "parts": [
            part("Instructions", opt("Long and polite", PERSONA), NO_PERSONA),
            part("Handbook", opt("The whole handbook", "The course handbook:\n" + HANDBOOK),
                 opt("Only the paragraph about late work", LATE, [11], "Search first (RAG): one paragraph answers the question.")),
            part("How to answer",
                 opt("Explain everything", "Question: A student submitted the midterm project two days after the deadline. How many "
                     "points will they lose?\nPlease explain step by step, give the relevant background and policies, and be thorough."),
                 opt("One line of calculation", "The midterm project was submitted 2 days late. How many points are lost? "
                     "Show the calculation in one line, then the number.", [3, 10], "A short place to think costs a few tokens, and is enough."),
                 opt("Only the number", "The midterm project was submitted 2 days late. How many points are lost? "
                     "Answer with the number only.", [3], "The model has no place to calculate.")),
        ],
        "checks": [{"type": "regex", "label": "says 10 points", "pattern": r"(?<![\d.])10(?![\d.])"},
                   {"type": "not", "label": "does not say 15", "pattern": r"(?<![\d.])15(?![\d.])"}],
    },
    {
        "id": "email", "kind": "chat", "title": "An email from a student",
        "goal": "Get 3 values from an email: the lab number, how many extra days, and the date it was sent.",
        "need": "lab 7, 3 days, 2027-01-12",
        "parts": [
            part("What to do",
                 opt("7 fields, in Hebrew", EMAIL_HEBREW),
                 opt("7 fields, in English", "Please read the following email from a student very carefully, and return a JSON object with "
                     "these fields: " + EMAIL_FIELDS + ". Thank you!", [1], "The same request in English has fewer tokens."),
                 opt("Only the 3 fields, one line", "From the email reply exactly: lab=<n> days=<n> date=<YYYY-MM-DD>", [2, 3],
                     "Every field you do not need is expensive output.")),
            part("The email",
                 opt("The HTML page", email_html()),
                 opt("Plain text", EMAIL, [1, 11], "The tags and the colors do not help the model."),
                 opt("Plain text, only the first 6 lines", "\n".join(EMAIL.splitlines()[:6]), [11],
                     "The date is at the end of the email, and it was cut.")),
        ],
        "checks": [{"type": "regex", "label": "lab 7", "pattern": r"lab\D{0,15}\b7\b"},
                   {"type": "regex", "label": "3 days", "pattern": r"days\D{0,15}\b3\b"},
                   {"type": "regex", "label": "date 2027-01-12", "pattern": r"2027-01-12"}],
    },
    {
        "id": "forum", "kind": "chat", "title": "Sort 8 forum messages",
        "goal": "Give each of 8 forum messages one label: grades, deadline, bug, setup or material.",
        "need": "the right label for m1 to m8",
        "parts": [
            part("Instructions", opt("Long and polite", PERSONA), NO_PERSONA),
            part("What to do",
                 opt("Label, reason and a reply", "Please read each forum message carefully and classify it into exactly one of these "
                     "categories: grades, deadline, bug (a mistake in the assignment, its tests or its starter code), setup (installing "
                     "or configuring tools on the student's own computer), material. For each message return a JSON object with the "
                     "fields id, category, confidence, reasoning (2-3 sentences) and suggested_reply. Return a JSON array."),
                 opt("One word for each message", "Label each message: grades, deadline, bug (in the assignment, its tests or starter "
                     "code), setup (the student's own computer), material. Reply with one 'id label' line per message.", [2, 3],
                     "Nobody reads the reasons and the replies, so do not pay for them.")),
            part("The messages",
                 opt("JSON, all the fields", forum_json()),
                 opt("CSV, all the fields", forum_csv(), [1], "The names of the fields are written once."),
                 opt("Only id and text", "\n".join(f"{m[0]} {m[2]}" for m in MESSAGES), [11], "Views, likes and dates do not help to choose a label."),
                 opt("Only the first 3 words", "\n".join(f"{m[0]} {' '.join(m[2].split()[:3])}" for m in MESSAGES), [11],
                     "The important words were cut.")),
        ],
        "checks": [{"type": "labels", "labels": LABELS, "expected": {m[0]: m[3] for m in MESSAGES}}],
    },
    {
        "id": "log", "kind": "chat", "title": "The failing endpoint",
        "goal": "A server log has 64 requests. Which endpoint failed most often (HTTP 500)?",
        "need": "/api/upload",
        "parts": [
            part("The log",
                 opt("The whole log", "The log:\n" + server_log()),
                 opt("Only the error lines", "The error lines of the log:\n" + ERRORS, [11], "Code removes the lines that are fine."),
                 opt("Counted by a script", "HTTP 500 errors per endpoint:\n" + error_counts(server_log()), [9],
                     "A script counts for free and makes no mistakes. The model reads 3 lines."),
                 opt("Only the first 20 lines", "The log:\n" + "\n".join(server_log().splitlines()[:20]), [11],
                     "At the start another endpoint failed more often.")),
            part("The question",
                 opt("A full report first", "First summarize the traffic: requests per endpoint, status codes and slow requests. Then answer: "
                     "which endpoint returned HTTP 500 most often? End your answer with that endpoint on its own line."),
                 opt("Only the answer", "Which endpoint has the most 500 errors? Reply with the path only.", [2, 3], "Nobody asked for a report.")),
        ],
        "checks": [{"type": "last_of", "label": "the last path in the answer is /api/upload",
                    "candidates": ["/api/search", "/api/login", "/api/upload", "/api/report", "/api/courses",
                                   "/static/app.js"], "expected": "/api/upload"}],
    },
    {
        "id": "bug", "kind": "chat", "title": "Fix the average",
        "goal": "report() prints wrong averages. Find the bug in stats.py.",
        "need": "the fixed line: it must divide by len(scores)",
        "parts": [
            part("What to do",
                 opt("Review, and write the whole file", "The averages in this code are wrong. Please review the code carefully, explain every "
                     "issue you find, including style and naming, and then write the WHOLE file again with the bug fixed and with comments."),
                 opt("Only the corrected line", "The averages in this code are wrong. Reply with only the corrected line of code.", [2, 3],
                     "You already have the rest of the file.")),
            part("The code",
                 opt("The whole file", "stats.py:\n" + STATS_PY),
                 opt("Only average()", "stats.py:\n" + function("average"), [11], "The bug is about averages, so send the function that makes them."),
                 opt("Only clamp() and letter()", "stats.py:\n" + function("clamp") + "\n\n\n" + function("letter"), [11],
                     "The bug is in average(), and that function was not sent.")),
        ],
        "checks": [{"type": "regex", "label": "the fixed line divides by len(scores)",
                    "pattern": r"(total|sum\(scores\))\s*/\s*len\(\s*scores\s*\)(?!\s*-)"}],
    },
    {
        "id": "memory", "kind": "chat", "title": "The first message of a long chat",
        "goal": "After a long chat the student asks something. The answer was in the first message.",
        "need": "team 17",
        "parts": [
            part("The conversation",
                 opt("All of it", "The conversation so far:\n" + history_text()),
                 opt("A summary", "Summary of the conversation: the student is in team 17 with Noa and Ido, and works on the midterm project. We "
                     "talked about lab 3, Docker, grades, the exam and Stack Overflow.", [8], "The facts stay, and the long answers go."),
                 opt("Only the last 4 messages", "The conversation so far:\n" + "\n".join(f"{w}: {t}" for w, t in HISTORY[-4:]), [8],
                     "The team number was in the first message, and it is gone.")),
            part("How to answer",
                 opt("Friendly and long", "Student: " + FINAL_Q + "\nAnswer in a warm and friendly way, explain the background, and offer more help."),
                 opt("Only the number", FINAL_Q + " Answer with the number only.", [2, 3], "Nothing to calculate here, so one number is enough.")),
        ],
        "checks": [{"type": "regex", "label": "team 17", "pattern": r"(?<!\d)17(?!\d)"}],
    },
    {
        "id": "tools", "kind": "chat", "title": "The assistant with 24 tools",
        "goal": "A user asks for the exam grade of student 3007. The model must call the right tool.",
        "need": "a call of get_exam_grade with 3007",
        "parts": [
            part("Tool definitions",
                 opt("All 24 tools", "", tools=_tools.TOOLS),
                 opt("The 3 tools that fit", "", [7], "The model reads 3 descriptions, and the right tool is there.", tools=_tools.route(GRADE_Q)),
                 opt("No tools", "", [7], "Without the tool the model cannot know the grade.", tools=[])),
            part("Old conversation",
                 opt("The chat about another task", "", history=HISTORY),
                 opt("A new conversation", "", [4], "New task, new conversation.", history=[])),
            part("The message",
                 opt("With hello and emojis", "Hi there! 😊🎉 I hope you are having a really great day! Could you please, please tell me: "
                     "what grade did student 3007 get on the exam? Thank you so so much!!! 🙏❤️"),
                 opt("Only the question", GRADE_Q, [11], "Code can remove what does not change the question.")),
        ],
        "checks": [{"type": "regex", "label": "calls get_exam_grade with 3007", "pattern": r"get_exam_grade\W+[^\n]*3007"}],
    },
    {
        "id": "session", "kind": "session", "title": "Four questions, one handbook",
        "goal": "Students ask 4 questions about the exam, one after the other. The third one is the first one in other words.",
        "need": "4 right answers",
        "questions": [["Can I bring a calculator to the exam?", r"\bnot\b|\bno\b|n't"], ["How long is the exam?", r"\b(3|three)[ -]hours?"],
                      ["Are calculators allowed in the exam?", r"\bnot\b|\bno\b|n't"], ["What grade do I need in the exam to pass?", r"(?<!\d)55(?!\d)"]],
        "times": ["10:02:11", "10:02:45", "10:03:20", "10:04:02"],
        "rules": "Answer from this course handbook:\n" + HANDBOOK,
        "parts": [
            part("The time", opt("First line of the prompt", "first"),
                 opt("After the handbook", "last", [5], "The start is the same every time, so the handbook comes from the prefix cache.")),
            part("Saved answers", opt("Do not save answers", "", limit=0),
                 opt("Use one if it is 0.85 close", "", [6], "The third question has the same meaning as the first: 0 tokens.", limit=0.85),
                 opt("Use one if it is 0.60 close", "", [6], "The limit is too low: another question about the exam got the answer about calculators.", limit=0.6)),
            part("How to answer", opt("Explain everything", "Explain in detail, with all the background."),
                 opt("One short sentence", "Answer in one short sentence.", [2, 3], "The same fact, with less output.")),
        ],
        "checks": [],
    },
    {
        "id": "models", "kind": "models", "title": "Three tasks, two models",
        "goal": "An easy, a medium and a hard task. Choose a model and an effort for each one.",
        "need": "3 right answers",
        "tasks": ["Find the total", "Late work", "3 or 5, not both"], "parts": [], "checks": [],
    },
]


def combos(challenge: dict) -> list[tuple[int, ...]]:
    out = [()]
    for p in challenge["parts"]:
        out = [c + (i,) for c in out for i in range(len(p["options"]))]
    return out


def request(challenge: dict, choice) -> tuple[list[dict], list | None]:
    """(messages, tools) of a "chat" challenge. The page builds the same request in JavaScript."""
    picked = [p["options"][i] for p, i in zip(challenge["parts"], choice)]
    history = next((o["history"] for o in picked if "history" in o), [])
    tools = next((o["tools"] for o in picked if "tools" in o), None)
    messages = [{"role": "user" if who == "Student" else "assistant", "content": text} for who, text in history]
    return messages + [{"role": "user", "content": "\n\n".join(o["text"] for o in picked if o["text"])}], tools or None


def grade(challenge: dict, answer: str) -> list[dict]:
    """Every check of the challenge -> {label, ok}. The same code runs in the lab page (JavaScript)."""
    out = []
    for c in challenge["checks"]:
        if c["type"] == "regex":
            out.append({"label": c["label"], "ok": bool(re.search(c["pattern"], answer, re.I))})
        elif c["type"] == "not":
            out.append({"label": c["label"], "ok": not re.search(c["pattern"], answer, re.I)})
        elif c["type"] == "last_of":
            spots = [(answer.rfind(p), p) for p in c["candidates"] if p in answer]
            last = max(spots)[1] if spots else None
            out.append({"label": c["label"], "ok": last == c["expected"]})
        elif c["type"] == "labels":
            ids = list(c["expected"])
            for i, mid in enumerate(ids):
                m = re.search(r"\b" + mid + r"\b", answer)
                got = None
                if m:
                    rest = answer[m.end():]
                    nxt = [rest.find(o) for o in ids if o != mid and rest.find(o) >= 0]
                    rest = rest[:min(nxt)] if nxt else rest
                    hits = [(rest.lower().find(l), l) for l in c["labels"] if l in rest.lower()]
                    got = min(hits)[1] if hits else None
                out.append({"label": f"{mid}: {c['expected'][mid]}" + ("" if got == c["expected"][mid] else
                                                                        f" (got {got or 'nothing'})"),
                            "ok": got == c["expected"][mid]})
    return out


def quality(checks: list[dict]) -> float:
    return sum(c["ok"] for c in checks) / len(checks) if checks else 0.0