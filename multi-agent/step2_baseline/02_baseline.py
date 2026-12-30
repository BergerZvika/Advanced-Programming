"""
Step 2 - The baseline. Before building a team, measure ONE agent on work you can check.

Eight small functions, graded with hidden tests: one call, against one agent that may run the visible tests.
Twice: with a small model and with a strong one.

Run:  python3 step2_baseline/02_baseline.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import arms, llm, results  # noqa: E402,E401
from tasks import TASKS  # noqa: E402

print(llm.banner())
grades = {}
for model in (llm.SMALL, llm.STRONG):
    grades[model] = []
    for arm in (arms.one_call, arms.agent_loop):
        print(f"\n{arm.__name__}, {model}")
        grades[model].append(arms.grade(arm, TASKS, model))
for model, gs in grades.items():
    print(f"\n{model}")
    for g in gs:
        print(arms.summary(g))
results.save("02_baseline", grades)
