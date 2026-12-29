"""
Step 12c - Turn by turn: what is in the context window, without code and with code.

Six small tasks, each done in two ways:

  without code     the model asks for ONE tool call per turn and reads the result. The result stays in the
                   conversation, so every later turn reads it again. 5 files = 5 tool calls = 6 turns.
  with code        the model writes ONE script that makes all the tool calls and prints only what the
                   answer needs. Our computer runs it. The model reads what was printed, and answers.

For every turn we save the tokens the model really read, and what was new in the conversation.
Two of the tasks are here to be fair: in "every word matters" the script must print everything, and in
"one short file" there is nothing to save.

Run:  python step12_write_code/12c_turns.py            all six
      python step12_write_code/12c_turns.py files      only one (nothing is saved)
"""
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lib"))
import llm  # noqa: E402
from results import save  # noqa: E402

WINDOW = 4096      # the context window we give the model in this step
FENCE = chr(96) * 3
FINISH = "Now do the task with the text you just read. Reply in plain text, no code."


# ------------------------------------------------------------------ the files the tools can read
def report(n, project, status, problem, nxt, log):
    lines = "\n".join(f"- {d}: {t}" for d, t in log)
    return f"# Team {n}: {project}\nStatus: {status}\nProblem: {problem}\nNext: {nxt}\n\n## Work log\n{lines}\n"


DAYS = ["Sunday morning", "Sunday afternoon", "Monday morning", "Monday afternoon", "Tuesday morning",
        "Tuesday afternoon", "Wednesday morning", "Wednesday afternoon", "Thursday morning", "Thursday afternoon"]
WORK = ["we met for one hour and divided the open tasks between the four of us", "wrote three new unit tests and fixed one old test that was wrong",
        "read the comments on the last pull request and changed the names of two functions", "moved the constants to one file, nothing else changed",
        "helped a new team member to install the tools and run the project", "looked for a slow function with the profiler, but did not find one",
        "updated the README with the new commands and one picture", "merged two small branches after a short review",
        "talked with the teaching assistant about the next milestone", "cleaned the build folder and ran all the tests again, all passed"]


def log_for(n):
    return [(d, WORK[(i * 3 + n) % 10]) for i, d in enumerate(DAYS)]


REPORTS = {
    "team1.md": report(1, "chess engine", "on time", "the engine is slow when it looks 6 moves ahead", "add a cache for positions", log_for(1)),
    "team2.md": report(2, "photo gallery", "late by one week", "large photos crash the server", "limit the photo size", log_for(2)),
    "team3.md": report(3, "bus tracker", "on time", "the bus company API is down every night", "save the last known data", log_for(3)),
    "team4.md": report(4, "music player", "late by two days", "the sound stops when the phone is locked", "use a background service", log_for(4)),
    "team5.md": report(5, "recipe search", "finished", "none", "prepare the presentation", log_for(5)),
}

STORIES = {
    "ana.txt": "Ana lost her bag on the train. Inside was the only copy of her final project. She called the station, but nobody answered. In the evening a boy knocked on her door. He had found the bag, read the address on the first page of the project, and walked an hour to bring it back.",
    "ben.txt": "Ben wanted to win the city race. For a year he ran every morning before school. On the day of the race his friend Omer fell near the end. Ben stopped, helped him stand up, and they crossed the line together, in last place. The crowd stood and clapped for a long time.",
    "carmel.txt": "Carmel opened a small bakery, and for a month nobody came in. One night she forgot to close the window. The smell of fresh bread filled the whole street, and in the morning there was a line of people at the door. Since then she never closes that window.",
    "dan.txt": "Dan was afraid to speak in front of people. His teacher asked him to talk to an empty room first, then to one friend, then to three. Every week she added two chairs. At the end of the year he spoke to two hundred people, and only then she told him about the chairs.",
    "ella.txt": "Ella planted a lemon seed in a cup when she was six. The family moved house four times, and each time she carried the cup, then the pot, then the big pot. When she was twenty she got married under that tree, and every guest went home with a lemon.",
}

STATUS_LOG = ["GET /health 200 in 3 ms", "GET /orders 200 in 41 ms", "user session refreshed", "GET /products 200 in 27 ms", "cache hit for key home-page",
              "POST /login 200 in 88 ms", "background job finished, 0 items", "GET /cart 200 in 19 ms"]


def server_log(k, error=None):
    rows = [f"2027-01-12 09:{10 + i:02}:{(i * 7 + k * 5) % 60:02} INFO  {STATUS_LOG[(i + k) % 8]}" for i in range(14)]
    if error:
        rows[9] = f"2027-01-12 09:19:{(63 + k * 5) % 60:02} ERROR {error}"
    return "\n".join(rows) + "\n"


LOGS = {"web1.log": server_log(1), "web2.log": server_log(2, "disk is full on /var/data"), "web3.log": server_log(3),
        "web4.log": server_log(4, "payment service did not answer in 30 s"), "web5.log": server_log(5), "web6.log": server_log(6)}


def orders(seed, n=16):
    names = ["Dana", "Omar", "Maya", "Tal", "Noa", "Amir", "Lina", "Yossi"]
    rows, x = [], seed
    for i in range(n):
        x = (x * 73 + 41) % 997
        rows.append(f"{seed * 100 + i},{names[x % 8]},{20 + x % 380}")
    return "order_id,customer,price\n" + "\n".join(rows) + "\n"


ORDERS = {"haifa.csv": orders(3), "acre.csv": orders(5), "eilat.csv": orders(7), "jaffa.csv": orders(9)}
TOTAL = sum(int(line.split(",")[2]) for text in ORDERS.values() for line in text.strip().split("\n")[1:])

CONFIG = {f"{name}.ini": f"[server]\nname = {name}\nhost = old-server.example.com\nport = {port}\ntimeout = 30\nretries = 3\n\n[log]\nlevel = info\nfolder = /var/log/{name}\nkeep_days = 14\n"
          for name, port in [("shop", 8001), ("login", 8002), ("search", 8003), ("mail", 8004)]}

NOTE = {"note.txt": "The exam is on 10 March at 09:00, in hall 201. Bring a pencil and your student card.\n"}


# ------------------------------------------------------------------ the tools, for the model and for its scripts
def tool(tool_name, about, **params):
    return {"type": "function", "function": {"name": tool_name, "description": about, "parameters": {
        "type": "object", "properties": {k: {"type": "string", "description": v} for k, v in params.items()}, "required": list(params)}}}


READ = tool("read_file", "Read one text file. Returns the whole text.", name="the file name")
EDIT = tool("edit_file", "Replace a text in one file, everywhere it appears.", name="the file name", old="the text to find", new="the new text")
API = {"read_file": 'def read_file(name: str) -> str:\n    """Read one text file. Returns the whole text."""',
       "edit_file": 'def edit_file(name: str, old: str, new: str) -> str:\n    """Replace a text in one file, everywhere it appears. Returns a short message."""'}


def has(*groups):
    """right when every group has at least one of its words in the answer"""
    return lambda a, files: all(any(w in a.lower() for w in g) for g in groups)


def reads(files):
    return [("read_file", {"name": f}) for f in files]


def names(files):
    return ", ".join(files)


SCENARIOS = [
    {"id": "files", "title": "Summarize 5 files", "files": REPORTS, "tools": [READ], "calls": reads(REPORTS),
     "task": f"Summarize these 5 weekly reports, one short line for each team, like this: 'Team N: status, problem'. Files: {names(REPORTS)}. "
             "The first three lines of every file are the title, a line that starts with 'Status:' and a line that starts with 'Problem:'. A long work log comes after them.",
     "check": has(["slow"], ["large photo", "photos", "crash"], ["api", "bus company"], ["sound", "locked"], ["finished"], ["on time"], ["late"])},
    {"id": "logs", "title": "Find errors in 6 logs", "files": LOGS, "tools": [READ], "calls": reads(LOGS),
     "task": f"Which servers had an error, and what was it? One short line for each server with an error. Files: {names(LOGS)}. "
             "A line in a file looks like: '2027-01-12 09:10:05 INFO  text'. In an error line the word ERROR comes instead of INFO.",
     "check": lambda a, f: "web2" in a and "disk" in a.lower() and "web4" in a and "payment" in a.lower() and not re.search(r"web[1356]", a)},
    {"id": "sum", "title": "Add up 4 tables", "files": ORDERS, "tools": [READ], "calls": reads(ORDERS),
     "task": f"What is the total price of all the orders in these 4 files together? Answer with one number. Files: {names(ORDERS)}. "
             "The first line of every file is: order_id,customer,price",
     "check": lambda a, f: str(TOTAL) in a.replace(",", "")},
    {"id": "edit", "title": "Change 4 files", "files": CONFIG, "tools": [READ, EDIT],
     "calls": [c for f in CONFIG for c in (("read_file", {"name": f}), ("edit_file", {"name": f, "old": "old-server.example.com", "new": "new-server.example.com"}))],
     "task": f"In these 4 files, change the host old-server.example.com to new-server.example.com. Then say in one short sentence what you changed. Files: {names(CONFIG)}.",
     "check": lambda a, f: all("old-server" not in t and "new-server" in t for t in f.values())},
    {"id": "words", "free_text": True, "title": "5 stories, every word matters", "files": STORIES, "tools": [READ], "calls": reads(STORIES),
     "task": f"Summarize these 5 short stories, one short sentence for each story. Files: {names(STORIES)}. "
             "The files are free text, so you must read all of it.",
     "check": lambda a, f: has(["ana"], ["ben"], ["carmel"], ["dan"], ["ella"], ["bag", "project"], ["race"], ["bakery", "bread"], ["speak", "spoke"], ["lemon"])(a, f)
     and not re.search(r"\bwon (the|a) (city )?race|\bwins\b|ben won", a.lower())},
    {"id": "one", "free_text": True, "title": "One short file", "files": NOTE, "tools": [READ], "calls": reads(NOTE),
     "task": "In which hall is the exam? Answer in one short sentence. File: note.txt. It is free text, so you must read all of it.",
     "check": has(["201"])},
]


def run_tool(files, name, args):
    if args["name"] not in files:
        return "no such file"
    if name == "read_file":
        return files[args["name"]]
    count = files[args["name"]].count(args["old"])
    files[args["name"]] = files[args["name"]].replace(args["old"], args["new"])
    return f"{args['name']}: replaced {count} time(s)"


def call_text(name, args):
    return f"{name}({', '.join(json.dumps(v) for v in args.values())})"


def what_is_new(turns, system, task, first, call, result):
    """Which blocks each turn added to the conversation. Their sizes add up exactly to what the model read."""
    task_tokens = llm.count_tokens(task)
    turns[0]["new"] = [["tools", first, turns[0]["input"] - task_tokens, system], ["task", "Your task", task_tokens, task]]
    for before, t in zip(turns, turns[1:]):
        t["new"] = [["call", call, before["output"], before["does"]],
                    ["result", result, t["input"] - before["input"] - before["output"], before["returns"]]]


# ------------------------------------------------------------------ way 1: one tool call per turn
def without_code(s):
    """As in 12a: our program makes the calls a careful agent makes, because a 3B model cannot plan them reliably.
    Every turn is a real request, so the tokens the model reads are measured. The last answer is the model's own."""
    files = dict(s["files"])
    # the definitions stand in the instructions, so they stay at the start of every request, as in a cloud API
    system = ("Use the tools to do the task. Answer in simple English.\n\nTools:\n"
              + "\n".join(json.dumps(t["function"]) for t in s["tools"]))
    messages = [{"role": "system", "content": system}, {"role": "user", "content": s["task"]}]
    turns = []
    for name, args in s["calls"] + [(None, None)]:
        last = name is None
        if last:                                           # both ways get the same last message
            messages.append({"role": "user", "content": FINISH})
        r = llm.chat(messages, max_tokens=300 if last else 1, num_ctx=WINDOW)
        turn = {"input": r.usage.input, "output": r.usage.output, "seconds": r.usage.seconds}
        if last:
            turns.append({**turn, "kind": "answer", "does": r.text.strip(), "returns": ""})
            break
        call = {"function": {"name": name, "arguments": args}}
        result = run_tool(files, name, args)
        turns.append({**turn, "kind": "call", "does": call_text(name, args), "returns": result, "call": json.dumps(call)})
        messages += [{"role": "assistant", "content": "", "tool_calls": [call]}, {"role": "tool", "content": result, "tool_name": name}]
    for t in turns[:-1]:                                   # counted at the end, so that it does not disturb the prefix cache
        t["output"] = llm.count_tokens(t.pop("call"))
    what_is_new(turns, system, s["task"], "Instructions and tool definitions", "Tool call", "Tool result")
    return turns, files


# ------------------------------------------------------------------ way 2: the model writes a script
HARNESS = '''import json, socket, sys, types
def _no_network(*a, **k):
    raise OSError("no network in this sandbox")
socket.socket.connect = _no_network; socket.create_connection = _no_network; socket.getaddrinfo = _no_network
_files = json.load(open("files.json"))
_calls = []
def read_file(name):
    _calls.append(["read_file", name]); return _files[name]
def edit_file(name, old, new):
    _calls.append(["edit_file", name]); n = _files[name].count(old); _files[name] = _files[name].replace(old, new); return f"{name}: replaced {n} time(s)"
sys.modules["tools"] = types.SimpleNamespace(read_file=read_file, edit_file=edit_file)
import atexit
atexit.register(lambda: json.dump([_files, _calls], open("after.json", "w")))
'''


def run_script(code, files):
    """A separate Python process: an empty folder, a time limit, and no network (in an early run a script the model
    wrote tried to download the files from a website). In production use a real container."""
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "files.json").write_text(json.dumps(files))
        (Path(tmp) / "script.py").write_text(HARNESS + "\n" + code + "\n")
        t0 = time.perf_counter()
        try:
            p = subprocess.run([sys.executable, "-I", "script.py"], capture_output=True, text=True, timeout=20, cwd=tmp)
        except subprocess.TimeoutExpired:
            return "ERROR: the script ran for more than 20 seconds", files, [], 20000
        ms = round((time.perf_counter() - t0) * 1000)
        after, calls = json.loads((Path(tmp) / "after.json").read_text())
    out = p.stdout.strip()
    if p.returncode:
        out = (out + "\nERROR: " + (p.stderr.strip().splitlines() or ["the script stopped"])[-1]).strip()
        return out, files, calls, ms                      # a failed script changes nothing
    return out or "(the script printed nothing)", after, calls, ms


def with_code(s):
    files = dict(s["files"])
    system = "Do the task. Answer in simple English."
    api = "\n\n".join(API[t["function"]["name"]] for t in s["tools"])
    rules = (f"You can write a Python script. The module tools has these functions:\n\n{api}\n\n"
             f"Start the script with this line: from tools import {', '.join(t['function']['name'] for t in s['tools'])}\n"
             "Only these functions can reach the files; open() cannot. "
             "Write one short script that makes all the calls in a loop and prints only the lines that are needed for the task, "
             f"with the file name before them. {'These files are free text, so print all of it. ' if s.get('free_text') else ''}Reply with one {FENCE}python block and nothing else.")
    first = f"{s['task']}\n\n{rules}"
    messages = [{"role": "system", "content": system}, {"role": "user", "content": first}]
    turns = []
    while True:
        last_chance = len(turns) >= 3
        r = llm.chat(messages, max_tokens=320, num_ctx=WINDOW)
        turn = {"input": r.usage.input, "output": r.usage.output, "seconds": r.usage.seconds}
        ready = turns and not turns[-1]["failed"]
        if ready or last_chance:
            turns.append({**turn, "kind": "answer", "does": r.text.strip(), "returns": ""})
            what_is_new(turns, system + "\n\n" + rules, s["task"], "Instructions and functions", "The script", "What the script printed")
            return turns, files
        m = re.search(FENCE + r"(?:python)?\n(.*?)" + FENCE, r.text, re.S)
        code = (m.group(1) if m else r.text).strip()
        out, files, calls, ms = run_script(code, files)
        failed = "ERROR: " in out.splitlines()[-1] and not re.match(r"\S+\.log|20\d\d-", out.splitlines()[-1]) or out.startswith("(the script")
        turns.append({**turn, "kind": "script", "does": code, "returns": out, "calls": len(calls), "ms": ms, "failed": failed})
        ask = "Fix the script. Reply with one python block." if failed else FINISH
        messages += [{"role": "assistant", "content": r.text}, {"role": "user", "content": f"The script printed:\n{out}\n\n{ask}"}]


# ------------------------------------------------------------------
if __name__ == "__main__":
    print(llm.mode_banner(), "\n")
    if not llm.online():
        sys.exit("   This step needs the model: every number here is a real request.")
    only = sys.argv[1:]
    out = []
    for s in SCENARIOS:
        if only and s["id"] not in only:
            continue
        print(f"   {s['title']}")
        row = {k: s[k] for k in ("id", "title", "task", "files")}
        for way, fn in (("loop", without_code), ("code", with_code)):
            turns, files = fn(s)
            right = bool(s["check"](turns[-1]["does"], files))
            row[way] = {"turns": turns, "right": right, "seconds": sum(t["seconds"] for t in turns), "input": sum(t["input"] for t in turns), "output": sum(t["output"] for t in turns)}
            print(f"      {'without code' if way == 'loop' else 'with code':13} {len(turns)} turns, context window {' -> '.join(str(t['input']) for t in turns)}")
            print(f"      {'':13} read {row[way]['input']}, wrote {row[way]['output']} tokens, {'right' if right else 'WRONG'}")
            if only:
                for t in turns:
                    if way == "code" or t["kind"] == "answer":
                        print("        | " + (t["does"] + ("\n=> " + t["returns"] if t["returns"] else "")).replace("\n", "\n        | "))
        print()
        out.append(row)
    if not only:
        save("12c_turns", {"window": WINDOW, "scenarios": out})
