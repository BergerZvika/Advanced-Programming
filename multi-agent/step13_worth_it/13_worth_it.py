"""
Step 13 - Was the team worth it? The same eight tasks, the same hidden tests, every setup, both models.
It makes no model call: it only compares what steps 2 and 3 measured.

Run:  python3 step13_worth_it/13_worth_it.py     (after steps 2 and 3)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

one, two = results.load("02_baseline"), results.load("03_writer_reviewer")["grades"]
base, out = None, []
print(f"{'model':12} {'setup':16} {'solved':>7} {'better':>7} {'worse':>6} {'tokens':>7} {'cost':>6} {'s':>5}")
for model in one:
    for g in one[model] + two[model]:
        base = base or g                                   # the small model, one call
        pairs = list(zip(base["rows"], g["rows"]))         # paired: the same task in both setups
        better = [b["task"] for a, b in pairs if b["ok"] and not a["ok"]]
        worse = [b["task"] for a, b in pairs if a["ok"] and not b["ok"]]
        print(f"{model[:12]:12} {g['arm']:16} {g['solved']:>5}/{g['of']} {'+' + str(len(better)):>7} {'-' + str(len(worse)):>6} {g['tokens']:>7}"
              f" {g['tokens'] / base['tokens']:>5.1f}x {g['seconds']:>5.0f}")
        out.append({**{k: g[k] for k in ("arm", "model", "solved", "of", "tokens", "calls", "seconds")}, "better": better, "worse": worse,
                    "tasks": {r["task"]: r["ok"] for r in g["rows"]}})
print("\n'better' and 'worse' compare each task with the first line. Tokens of a big model cost more than tokens of a small one."
      "\nEight tasks is a demo, not a proof: see the LLM Evals lab.")
results.save("13_worth_it", out)
