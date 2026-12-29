"""
Step 14 - Which model, how much thinking, and what does one SOLVED task cost?

12 small tasks with a known answer: 4 easy, 4 medium, 4 hard. Two models, three levels of effort:

  low      only the answer (a JSON schema leaves no place for thinking)
  medium   one short line of calculation, then the answer
  high     think step by step, check, then the answer

These models have no effort setting, so the prompt plays its part. On Claude it is a real setting: output_config.effort.
The price: we count the tokens here, and use the prices of a cheap and a strong Claude model (see PRICED_AS).

  price per solved task = the price of ALL the runs, also the wrong ones / the number of right answers

The last part tries a policy: everything goes to the cheap way first, and only the failures go to the strong one.
It needs a way to see that an answer is wrong. Here we know the answers; in real work: tests, a schema, a sum that must fit.

Run:  python step14_model_effort/14_model_effort.py          (the strong model is 18 GB; about 20 minutes on a CPU)
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lib"))
import llm  # noqa: E402
import meter  # noqa: E402
from results import save  # noqa: E402

SMALL, STRONG = "llama3.2:3b", "qwen3:30b-a3b-instruct-2507-q4_K_M"
PRICED_AS = {SMALL: "claude-haiku-5-5", STRONG: "claude-opus-5-6"}
LIMIT = 700        # output tokens

TASKS = [   # level, name, the task, the right number
    ("easy", "Sort an email", "A student writes: 'Docker says permission denied when I run the setup script.' What is it about? 1 = more time, 2 = a grade, 3 = a technical problem, 4 = something else. Answer with the number.", 3),
    ("easy", "Find the total", "Order 4471, 12 March: 3 boxes of paper, 2 pens, total 126 shekels, paid by card. How many shekels was the order?", 126),
    ("easy", "Count tests", "A team has 4 students. Every student writes 3 tests. How many tests are there?", 12),
    ("easy", "End of the exam", "An exam starts at 9:00 and takes 3 hours. At what hour does it end?", 12),
    ("medium", "Before the discount", "After a discount of 20%, a shirt costs 80 shekels. How many shekels did it cost before the discount?", 100),
    ("medium", "Late work", "Late work loses 5 points for every day. Ana's work is worth 88 points, and it is 3 days late. How many points does Ana get?", 73),
    ("medium", "Printer", "A printer prints 3 pages in 12 seconds. How many pages does it print in 5 minutes?", 75),
    ("medium", "Final grade", "The final grade is 20% labs, 25% midterm, 35% project and 20% exam. Dan got 100 in the labs, 80 in the midterm, 60 in the project and 50 in the exam. What is the final grade?", 71),
    ("hard", "Two trains", "A train leaves at 14:50 and drives 2 hours and 35 minutes. Then you wait 20 minutes, and a second train drives 1 hour and 25 minutes. When do you arrive? Write the time as 4 digits without a colon, for example 0930.", 1910),
    ("hard", "3 or 5, not both", "How many whole numbers from 1 to 100 can be divided by 3 or by 5, but not by both?", 41),
    ("hard", "The snail", "A snail is at the bottom of a well of 10 meters. Every day it climbs 3 meters, and every night it slides back 2 meters. On which day does it get out?", 8),
    ("hard", "Handshakes", "5 people are in a room, and everyone shakes hands once with everyone else. Then 2 more people come in. They shake hands with each other and with everyone in the room. How many handshakes were there in all?", 21),
]
SCHEMA = {"type": "object", "properties": {"answer": {"type": "integer"}}, "required": ["answer"]}
EFFORT = {   # the text after the task, and the shape of the answer
    "low": ("Give only the answer.", SCHEMA),
    "medium": ("Write the calculation in one short line. Then write a last line: ANSWER: the number", None),
    "high": ("Think step by step, and check your result. Then write a last line: ANSWER: the number", None),
}


def number(text: str):
    """The number the model gave: from the JSON, or after the last 'ANSWER:'."""
    if text.startswith("{"):
        found = re.findall(r"-?\d+", text)
    else:
        found = re.findall(r"ANSWER\W*(-?\d[\d,:]*)", text, re.I)
    return int(re.sub(r"[,:]", "", found[-1])) if found else None


def run(model: str, effort: str, task: str, truth: int) -> dict:
    llm.MODEL = model
    how, shape = EFFORT[effort]
    a = llm.ask(f"{task}\n{how}", fmt=shape, max_tokens=LIMIT)
    return {"text": a.text, "number": number(a.text), "ok": number(a.text) == truth, "input": a.usage.input, "output": a.usage.output,
            "seconds": round(a.usage.seconds, 2), "dollars": meter.dollars(a.usage, PRICED_AS[model])}


def total(name: str, runs: list[dict], solved: int) -> dict:
    cost = sum(r["dollars"] for r in runs)
    return {"name": name, "solved": solved, "calls": len(runs), "input": sum(r["input"] for r in runs), "output": sum(r["output"] for r in runs),
            "seconds": round(sum(r["seconds"] for r in runs), 1), "dollars": cost, "per_solved": cost / solved if solved else None}


if __name__ == "__main__":
    print(llm.mode_banner())
    print(f"small  = {SMALL}, priced as {PRICED_AS[SMALL]}\nstrong = {STRONG}, priced as {PRICED_AS[STRONG]}\n")
    runs = {}
    for who, model in (("small", SMALL), ("strong", STRONG)):
        llm.MODEL = model
        if not llm.online():
            sys.exit(f"This step needs the model {model}:  ollama pull {model}")
        llm.warm_up()
        for effort in EFFORT:
            key = f"{who}/{effort}"
            runs[key] = [run(model, effort, text, truth) for _, _, text, truth in TASKS]
            marks = " ".join("ok" if r["ok"] else "--" for r in runs[key])
            print(f"   {key:14} {marks}   {sum(r['ok'] for r in runs[key]):>2}/{len(TASKS)}", flush=True)

    ways = [total(k, v, sum(r["ok"] for r in v)) for k, v in runs.items()]
    policies = []
    for first in ("small/low", "small/medium", "small/high"):
        for then in ("strong/low", "strong/medium", "strong/high"):
            again = [i for i, r in enumerate(runs[first]) if not r["ok"]]
            solved = len(TASKS) - len(again) + sum(runs[then][i]["ok"] for i in again)
            policies.append(total(f"{first} > {then}", runs[first] + [runs[then][i] for i in again], solved) | {"first": first, "then": then, "again": again})

    print(f"\n   {'way':30} {'solved':>7} {'tokens out':>11} {'seconds':>8} {'all runs':>11} {'per solved task':>16}")
    for w in ways + policies:
        print(f"   {w['name']:30} {w['solved']:>4}/{len(TASKS)} {w['output']:>11} {w['seconds']:>8.1f} {meter.money(w['dollars']):>11} {meter.money(w['per_solved'] or 0):>16}")
    llm.MODEL = SMALL
    save("14_model_effort", {"small": SMALL, "strong": STRONG, "priced_as": {"small": PRICED_AS[SMALL], "strong": PRICED_AS[STRONG]}, "limit": LIMIT,
                             "effort": {k: v[0] for k, v in EFFORT.items()}, "schema": SCHEMA,
                             "tasks": [{"level": l, "name": n, "text": t, "truth": a} for l, n, t, a in TASKS],
                             "runs": runs, "ways": ways, "policies": policies})
