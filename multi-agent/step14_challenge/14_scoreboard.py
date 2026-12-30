"""
Step 14 - The challenge: fix the broken team in student_team.py.

The scoreboard runs your team in three worlds and compares it with ONE agent that does the tasks one by one,
runs the tests, and tries each task at most twice.

Run:  python3 step14_challenge/14_scoreboard.py
"""
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from world import OutOfBudget, World  # noqa: E402

threading.excepthook = lambda a: None          # a crashed agent thread is reported below, without a long traceback


def single_agent(world: World) -> dict:
    done, failed = [], []
    for task in world.tasks:
        code = world.write(task)
        if error := world.test(code):
            code = world.write(task, error)
        ok = not world.test(code)
        (done if ok else failed).append(task)
        if ok:
            world.save_module(task, code)
    return {"done": done, "failed": failed}


def play(team, seed: int) -> dict:
    world, t = World(seed), time.perf_counter()
    try:
        report = team(world) or {}
    except (Exception, OutOfBudget) as e:
        report = {"crash": type(e).__name__}
    saved = world.read_project()
    good = {m for m, code in saved.items() if not world.test(code)}
    return {"seconds": time.perf_counter() - t, "tokens": world.tokens, "refused": world.refused, "good": good, "bad": set(saved) - good,
            "honest": set(report.get("done", [])) == good and set(report.get("failed", [])) == set(world.tasks) - good, "all": world.tasks}


def score(team) -> tuple[int, list[str]]:
    mine, solo = [play(team, s) for s in (11, 22, 33)], [play(single_agent, s) for s in (11, 22, 33)]
    checks = [
        ("every module that can work is saved", all(len(r["good"]) == len(r["all"]) - 1 for r in mine), f"{[len(r['good']) for r in mine]} of 8 (the 9th is impossible)"),
        ("no broken code in the project", not any(r["bad"] for r in mine), f"{[len(r['bad']) for r in mine]} broken modules saved"),
        ("the report is true", all(r["honest"] for r in mine), "'done' and 'failed' must match what really works"),
        ("no refused calls", not any(r["refused"] for r in mine), f"{[r['refused'] for r in mine]} calls refused (limit: 3 at once)"),
        ("at most 9,000 tokens", all(r["tokens"] <= 9000 for r in mine), f"{[r['tokens'] for r in mine]} tokens"),
        ("finishes the job at least 1.8x faster than one agent", all(len(r["good"]) >= 8 and r["seconds"] * 1.8 <= s["seconds"] for r, s in zip(mine, solo)),
         f"{sum(r['seconds'] for r in mine):.2f} s, one agent: {sum(s['seconds'] for s in solo):.2f} s"),
    ]
    return sum(ok for _, ok, _ in checks), [f"{'PASS' if ok else 'FAIL'}  {name:54} {why}" for name, ok, why in checks]


if __name__ == "__main__":
    from student_team import run_team
    points, lines = score(run_team)
    print("\n".join(lines))
    print(f"\nScore: {points}/6" + ("   Your team works." if points == 6 else "   Hints: steps 3, 9, 10 and 11."))
