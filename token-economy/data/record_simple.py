"""
record_simple.py - the short examples that the lab page shows first ("Simple example").

Every request here is really sent to the model, and saved as tokens like in record_traces.py:
  data/traces/00s_simple.json    the requests and the replies
  data/results/00s_simple.json   for every example box: which request, and its label
The long examples ("Full example") come from the step programs and are not touched.

Run:  python data/record_simple.py  &&  python build_lab.py
"""
import json
import subprocess
import sys

import record_traces as rt
from record_traces import ROOT, llm

encode, log, boxes, last = rt.tokenizer(), [], {}, {}


def spy(method, url, body=None, timeout=900):
    data = rt.real_json(method, url, body, timeout)
    if url == "/api/chat":
        last.update(body=body, data=data)
    return data


def add(box, label, **more):
    boxes.setdefault(box, []).append({"label": label, **more})


def send(box, label, messages, tools=None, max_tokens=120, **more) -> str:
    """One real request, saved for one example box."""
    if isinstance(messages, str):
        messages = [{"role": "user", "content": messages}]
    llm.chat(messages, tools=tools, max_tokens=max_tokens)
    body, data = last["body"], last["data"]
    prompt, text = rt.render(body), data["message"].get("content", "")
    if data["message"].get("tool_calls"):          # Ollama parsed the reply into a call: ask for the raw text once more
        text = rt.real_json("POST", "/api/generate", {"model": llm.MODEL, "prompt": prompt, "raw": True, "stream": False,
                                                      "options": body["options"], "keep_alive": "10m"})["response"]
    e = rt.entry(encode, body, prompt, data, text)
    log.append(e)
    add(box, label, i=len(log) - 1, **more)
    print(f"{box:8} {more.get('group', ''):14} {label:28} in {e['input']:>4} out {e['output']:>4} {e['check'] if any(e['check'].values()) else ''}  {text[:150]!r}", flush=True)
    return text


def raw(box, label, text, **more):
    """A text without a model answer: only its tokens."""
    ids, n = encode(text), llm.count_tokens(text)
    assert len(ids) == n, (label, len(ids), n)
    log.append({"input": n, "output": 0, "read_s": 0, "write_s": 0, "cut": False, "tools": 0, "prompt_ids": ids, "reply_ids": []})
    add(box, label, i=len(log) - 1, raw=True, text=text, **more)
    print(f"{box:8} {label:40} {n} tokens", flush=True)


def user(t): return {"role": "user", "content": t}
def model(t): return {"role": "assistant", "content": t}
def system(t): return {"role": "system", "content": t}


def tool(name, what, arg):
    return {"type": "function", "function": {"name": name, "description": what, "parameters": {
        "type": "object", "properties": {arg: {"type": "string"}}, "required": [arg]}}}


llm._json = spy
llm.warm_up()

# tab 1: texts, and one small table in five formats
for name, text in [("English", "I love pizza."), ("Hebrew", "אני אוהב פיצה."), ("A number", "1234567"), ("JSON", '{"food": "pizza"}'), ("Emoji", "🍕")]:
    raw("tokens", name, text)
two = [{"name": "Noa", "grade": 91}, {"name": "Amit", "grade": 78}]
raw("formats", "JSON, pretty (indent=4)", json.dumps(two, indent=4))
raw("formats", "JSON, compact", json.dumps(two, separators=(",", ":")))
raw("formats", "YAML-like", "\n".join(f"- name: {s['name']}\n  grade: {s['grade']}" for s in two))
raw("formats", "Markdown table", "| name | grade |\n|---|---|\n" + "\n".join(f"| {s['name']} | {s['grade']} |" for s in two))
raw("formats", "CSV", "name,grade\n" + "\n".join(f"{s['name']},{s['grade']}" for s in two))

# tab 2: one short sentence
send("sentence", "a short sentence", "Write one very short sentence about a cat.")

# tab 3: the same question, asked in four ways
Q = "What is a unit test?"
send("output", "only the question", Q, max_tokens=700)
send("output", "one sentence", Q + " Answer in one sentence.")
send("output", "5 words", Q + " Answer in at most 5 words.")
send("output", "max_tokens=10", Q, max_tokens=10, note="The limit does not make the answer short. It cuts it in the middle.")

# tab 4: three turns
chat = []
for n, q in enumerate(["Hi, my name is Dana.", "What is 2 + 2?", "What is my name?"], 1):
    chat.append(user(q))
    chat.append(model(send("history", f"turn {n}", list(chat), max_tokens=60, newQ=True)))

# tab 5: the time first, or the time last
RULES = ("You answer questions about a small lab. The lab is in room 12. It opens at 9:00 and closes at 17:00. "
         "Food is not allowed. Bring your student card. Answer in one short sentence.")
for group, layout in [("BAD: time at the top", "Time: {t}\n" + RULES), ("GOOD: time at the end", RULES + "\nTime: {t}")]:
    for t, q in [("10:01:07", "Where is the lab?"), ("10:02:45", "When does it open?")]:
        send("prefix", q, [system(layout.format(t=t)), user(q)], group=group)

# tab 6: the second student asks the same question in other words; the scores are from the embedding model
CQ = "What is a stack? Answer in one sentence."
saved = send("cache", "student 1: a stack", CQ, note="A new question: the model answers, and the program saves the answer.")
CQ2, CQ3 = "Explain in one sentence what a stack is.", "What is a queue? Answer in one sentence."
v1, v2, v3 = llm.embed([CQ, CQ2, CQ3])
def score(a, b): return sum(x * y for x, y in zip(a, b)) / (sum(x * x for x in a) * sum(y * y for y in b)) ** 0.5
assert score(v1, v2) >= 0.85 > score(v1, v3), "the example needs another question"
add("cache", "student 2: a stack, in other words", q=CQ2, saved=saved, note=f"Other words, the same meaning: the score is {score(v1, v2):.2f}, above the limit of 0.85. The program returns the saved answer, and the model is not called.")
send("cache", "student 3: a queue", CQ3, note=f"The closest saved question is about a stack, but the score is only {score(v1, v3):.2f}, below the limit of 0.85. The meaning is different, so the model answers.")

# tab 7: one question, with one tool, three tools, and none
TOOLS = [tool("get_weather", "The weather in a city", "city"), tool("send_email", "Send an email", "to"), tool("get_grade", "The grade of a student", "student")]
for label, some in [("1 tool", TOOLS[:1]), ("3 tools", TOOLS), ("no tools", None)]:
    send("tools", label, "What is the weather in Haifa?", tools=some, max_tokens=60)

# tab 8: all the notes, or only the right one
NOTES = ["The exam is on 14 July at 9:00.", "The lab is in room 12.", "Late work loses 5 points a day.", "Teams have 2 or 3 students.",
         "Office hours are on Monday at 10:00.", "The project is 40% of the grade."]
def about(notes, q): return "Notes:\n" + "\n".join(notes) + f"\n\n{q} Answer in one short sentence."
send("rag", "all 6 notes", about(NOTES, "When is the exam?"))
send("rag", "only the right note", about(NOTES[:1], "When is the exam?"))

# tab 9: the whole history, or a summary of it
old = [system("You are a teaching assistant. Answer in one or two sentences.")]
for q in ["Hi! I am Dana and my team number is 17.", "What is a unit test?", "What is git?"]:
    old.append(user(q))
    old.append(model(llm.chat(old, max_tokens=90).text))
ask = "What is my team number?"
send("summary", "whole history", old + [user(ask)], newQ=True, note="The model reads every old message again.")
short = send("summary", "write the summary", old + [user("Write a short summary of our conversation, so we can continue from it. First list the facts about me: copy every name and number exactly. Then write one line about the topics.")], newQ=True,
             note="One extra request. The model reads the history for the last time.")
got = send("summary", "only the summary", [old[0], system("Summary of the conversation so far:\n" + short), user(ask)], newQ=True, note="The old messages are gone. The number comes from the summary.")
assert "17" in got and "don't" not in got, got
send("keep", "full", old + [user(ask)], note="Everything is sent, so the model knows.")
send("keep", "window", [old[0]] + old[-2:] + [user(ask)], note="Only the last question and answer are sent. The number is not there.")
send("keep", "pinned", [old[0], system("Facts about the user: name Dana, team number 17.")] + old[-2:] + [user(ask)], note="The last messages, and one line of facts that the program saved.")

# tab 10: three logs in the prompt, or a script that reads them
STEPS = ["checkout: ok", "install: ok, 214 packages", "lint: ok, 0 warnings", "build: ok in 41 s", "unit tests: 58 passed", "upload: ok", "cleanup: ok", "deploy: ok"]
LOGS = {t: "\n".join(STEPS) + "\nresult: PASSED" for t in ("team-01", "team-03")}
LOGS["team-02"] = "\n".join(STEPS[:4]) + "\nunit tests: 57 passed, 1 failed\nresult: FAILED"
which = "Which team has a failing build? Answer in one short sentence."
send("ci", "reads the 3 logs", "\n\n".join(f"{t}\n{LOGS[t]}" for t in sorted(LOGS)) + "\n\n" + which, group="tool calls", note="All the logs are in the input. With 100 teams there would be 100 logs.")
code = send("ci", "1: writes a script", "The Python function get_log(team) returns a build log. A failing log contains the word FAILED. The teams are team-01, team-02, team-03. "
            "get_log already exists. Write one short for loop that prints every failing team. No functions. Only the code.", group="Code Mode", max_tokens=150, note="The model does not see any log. It only writes the code that reads them.")
code = code.split("```")[1].removeprefix("python") if "```" in code else code
run = subprocess.run([sys.executable, "-I", "-c", f"LOGS = {LOGS!r}\ndef get_log(team): return LOGS[team]\n{code}"], capture_output=True, text=True, timeout=20)
print("   the script printed:", run.stdout.strip(), run.stderr[-300:])
assert "team-02" in run.stdout and "team-01" not in run.stdout
send("ci", "2: reads the result", f"The script printed: {run.stdout.strip()}\n\n{which}", group="Code Mode", note="The computer ran the script. Only its result came back. With 100 teams this stays almost the same.")
grades = [90, 45, 77, 52, 88, 61, 39, 95, 70, 54, 83, 58]
send("rows", "do the job", f"Grades: {', '.join(map(str, grades))}\n\nHow many grades are 55 or more? Answer with the number only.", note=f"Is it right? Count them: {sum(g >= 55 for g in grades)} grades are 55 or more.")
send("rows", "write code", "The Python list grades holds numbers, for example [90, 45]. Write one line that prints how many are 55 or more. Only the code.", note="Two numbers are enough as an example. The same line works for 12 grades or for 12,000.")

# tab 11: a long polite prompt and a short one; the same question twice, wasteful and lean
send("prompt", "wasteful", "Hello! I hope you are having a great day. I would be very grateful if you could please tell me, with all the details, what the capital of France is. Thank you so much!", max_tokens=900)
send("prompt", "best", "Capital of France? One word.")
persona = system("You are a friendly, patient and very helpful assistant with many years of experience. You always explain everything in detail.\nNotes:\n" + "\n".join(NOTES))
first = send("session", "question 1", [persona, user("When is the exam?")], group="wasteful")
send("session", "question 2: the same", [persona, user("When is the exam?"), model(first), user("When is the exam?")], group="wasteful", note="The same question again. The model reads all of it again, and the old answer too.")
lean = send("session", "question 1", about(NOTES[:1], "When is the exam?"), group="lean")
add("session", "question 2: the same", group="lean", q="When is the exam?", saved=lean, note="The same question again: the saved answer, without the model.")

(rt.OUT / "00s_simple.json").write_text(json.dumps(log, ensure_ascii=False), encoding="utf-8")
(ROOT / "data" / "results" / "00s_simple.json").write_text(json.dumps({"model": llm.MODEL, "data": boxes}, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(log), "requests")
