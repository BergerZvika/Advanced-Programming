"""
Step 8 - Control the OUTPUT: the most expensive tokens.

Output tokens cost 5x input tokens in the cloud and are written one by one, slowly, on your CPU.
Four ways to ask the same question, then two ways to ask for a code fix.

  default       just ask
  one sentence  say how long the answer should be
  max_tokens    a hard limit (num_predict): cheap, but the answer is CUT in the middle
  JSON schema   structured output: only the fields you need, and your code can read them

Run:  python step8_output/08_control_output.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
import meter  # noqa: E402
from results import save  # noqa: E402
from search import load_documents  # noqa: E402

POLICY = load_documents()["deadlines.md"]
Q = f"{POLICY}\n\nHow does the late submission policy work?"
SCHEMA = {"type": "object", "properties": {"points_per_day": {"type": "integer"}, "max_days": {"type": "integer"}},
          "required": ["points_per_day", "max_days"]}

CODE = '''def average(grades):
    """The average of a list of grades, 0 for an empty list."""
    total = 0
    for g in grades:
        total += g
    return total / len(grades)


def passed(exam, labs):
    """A student passes with an exam grade of at least 55 and a lab average of at least 60."""
    return exam >= 55 and average(labs) >= 60


def final_grade(exam, labs):
    """70% exam, 30% labs, rounded."""
    return round(0.7 * exam + 0.3 * average(labs))


def report(students):
    for name, exam, labs in students:
        status = "passed" if passed(exam, labs) else "failed"
        print(f"{name}: {final_grade(exam, labs)} ({status})")
'''
BUG = "average() crashes on an empty list (ZeroDivisionError); its docstring says it should return 0."

if __name__ == "__main__":
    print(llm.mode_banner(), "\n")
    llm.warm_up()
    rows, bill = [], meter.Meter()
    ways = [
        ("default", Q, {}),
        ("one sentence", Q + " Answer in one sentence.", {}),
        ("max_tokens=20", Q, {"max_tokens": 20}),
        ("JSON schema", Q + " Answer as JSON.", {"fmt": SCHEMA}),
    ]
    for name, prompt, kw in ways:
        r = llm.ask(prompt, **kw)
        bill.add(name, r.usage)
        rows.append({"way": name, "input": r.usage.input, "output": r.usage.output, "write_s": r.usage.write_s,
                     "answer": r.text})
        print(f"   {name:14} {r.usage.output:>4} output tokens  {r.usage.write_s:6.1f}s   {r.text[:90]!r}")
    print()
    fixes = [
        ("whole file", f"{CODE}\nFix this bug: {BUG}\nReturn the whole corrected file."),
        ("only the change", f"{CODE}\nFix this bug: {BUG}\nReturn ONLY the lines to change, as:\n"
                            f"OLD:\n<the old lines>\nNEW:\n<the new lines>"),
    ]
    for name, prompt in fixes:
        r = llm.ask(prompt, max_tokens=400)
        bill.add("fix: " + name, r.usage)
        rows.append({"way": "fix: " + name, "input": r.usage.input, "output": r.usage.output,
                     "write_s": r.usage.write_s, "answer": r.text})
        print(f"   fix, {name:15} {r.usage.output:>4} output tokens  {r.usage.write_s:6.1f}s")
    print()
    print(bill.table(title="   the bill:"))
    print("\n   Ask for the length you need, ask for a structure your code reads, ask for a diff, not a file.")
    print("   max_tokens is a safety limit, not a style: a cut answer is a wasted answer.")
    save("08_output", rows)
