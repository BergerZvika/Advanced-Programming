"""
Step 4 - Three fixed patterns. The PROGRAM decides who works next, not a model.

chain      A -> B           the output of one agent is the input of the next
router     A -> B or C      a cheap call picks the specialist
parallel   A, B, C -> merge several agents look at the same thing with different eyes

Run:  python3 step4_patterns/04_patterns.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import arms, llm, results  # noqa: E402,E401
from tasks import TASKS  # noqa: E402
from team import Agent, Trace, extract_code, run_tests  # noqa: E402

print(llm.banner())
out = {}

# ---------------------------------------------------------------- chain
task = next(t for t in TASKS if t["name"] == "parse_duration")
trace = Trace()
cases = Agent("tester", "You list edge cases for a function: input and expected result, one per line, at most 6.").ask(task["spec"], trace, "edge cases")
code = extract_code(Agent("writer", arms.WRITE).ask(f"{arms._spec(task)}\n\nEdge cases from the tester:\n{cases}", trace, "write"))
alone, _ = arms.one_call(task)
score = {k: sum(r["ok"] for r in run_tests(c, task["visible"] + task["hidden"])) for k, c in (("writer alone", alone), ("chain", code))}
print(f"\nCHAIN tester -> writer. The tester wrote:\n{cases}\ntests passed of 7: {score}")
out["chain"] = {"cases": cases, "score": score, "of": 7, **trace.cost()}

# ---------------------------------------------------------------- router
ROUTES = {"type": "object", "properties": {"to": {"type": "string", "enum": ["coder", "tester", "writer"]}}, "required": ["to"]}
router = Agent("router", "Send each request to one specialist. coder: write or change code. tester: write tests or find bugs. "
                         "writer: documentation, README, comments, explanations.")
REQUESTS = [("Add a --json flag to the report command", "coder"), ("Explain in the README how to install it", "writer"),
            ("Check what happens when the input file is empty", "tester"), ("Rename the function total to total_cents", "coder"),
            ("Write test cases for negative amounts", "tester"), ("Write a docstring for build_report", "writer")]
trace, routes = Trace(), []
for text, want in REQUESTS:
    got = (router.ask_json(text, trace, ROUTES, "route", max_tokens=20) or {}).get("to")
    routes.append({"text": text, "want": want, "got": got})
print("\nROUTER")
for r in routes:
    print(f"  {'ok ' if r['got'] == r['want'] else 'BAD'} {r['got']!s:7} <- {r['text']}")
out["router"] = {"routes": routes, **trace.cost()}

# ---------------------------------------------------------------- parallel
BUGGY = '''def average_order(orders, api_key="sk-demo-123"):
    total = 0
    for i in range(len(orders)):
        for j in range(i, i + 1):
            total += eval(orders[j]["amount"])
    return total / len(orders)'''
LENSES = {"security": "You look ONLY for security problems in Python code.", "correctness": "You look ONLY for inputs that crash the code or give a wrong result.",
          "simplicity": "You look ONLY for needless complexity."}
PLANTED = {"eval on input": ["eval"], "key in the code": ["api_key", "api key", "hardcoded", "hard-coded", "sk-demo"],
           "empty list": ["empty", "zero", "len(orders) == 0", "division"], "useless inner loop": ["inner loop", "nested loop", "range(i"]}
trace, notes = Trace(), {}
for name, lens in {**LENSES, "one general reviewer": "You review Python code and list every problem you find."}.items():
    notes[name] = Agent(name, lens + " At most 4 short bullet points.").ask(f"```python\n{BUGGY}\n```", trace, "review", max_tokens=250)
found = {n: [bug for bug, words in PLANTED.items() if any(w in t.lower() for w in words)] for n, t in notes.items()}
merged = sorted({b for n in LENSES for b in found[n]})
print("\nPARALLEL: three reviewers, one lens each. Four bugs were planted.")
for n, bugs in found.items():
    print(f"  {n:21} mentions {bugs}")
print(f"  {'merged (3 lenses)':21} {len(merged)}/4 {merged}")
out["parallel"] = {"code": BUGGY, "notes": notes, "found": found, "merged": merged, "planted": list(PLANTED), **trace.cost()}
results.save("04_patterns", out)
