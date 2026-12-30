"""
Step 3 - Two agents: a writer and a reviewer, with separate prompts and separate contexts.

First the reviewer only READS the code. Then the same reviewer also gets the output of real tests.
Same models, same tasks, same hidden tests as step 2.

Run:  python3 step3_two_agents/03_writer_reviewer.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import arms, llm, results  # noqa: E402,E401
from tasks import TASKS  # noqa: E402
from team import extract_code, passed, run_tests  # noqa: E402


def judge_reviewer(grade: dict) -> dict:
    """How good is the reviewer's opinion? Compare every verdict of the reading-only reviewer with the hidden tests."""
    seen = {"approved good code": 0, "approved BAD code": 0, "rejected good code": 0, "rejected bad code": 0}
    for row, task in zip(grade["rows"], TASKS):
        code = ""
        for e in row["events"]:
            if e["agent"] == "writer":
                code = extract_code(e["text"])
            elif e["agent"] == "reviewer":
                good = passed(run_tests(code, task["visible"] + task["hidden"]))
                try:
                    approve = json.loads(e["text"])["approve"]
                except (ValueError, KeyError):
                    continue                               # cut off: no verdict
                seen[("approved " if approve else "rejected ") + ("good code" if good else "BAD code" if approve else "bad code")] += 1
    return seen


print(llm.banner())
grades, verdicts = {}, {}
for model in (llm.SMALL, llm.STRONG):
    grades[model] = []
    for arm in (arms.writer_reviewer, arms.tested_review):
        print(f"\n{arm.__name__}, {model}")
        grades[model].append(arms.grade(arm, TASKS, model))
    verdicts[model] = judge_reviewer(grades[model][0])
before = results.load("02_baseline") or {}
for model, gs in grades.items():
    print(f"\n{model}   reading-only reviewer: {verdicts[model]}")
    for g in before.get(model, []) + gs:
        print(arms.summary(g))
results.save("03_writer_reviewer", {"grades": grades, "verdicts": verdicts})
