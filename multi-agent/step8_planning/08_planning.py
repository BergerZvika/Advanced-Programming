"""
Step 8 - Planning: what can run at the same time, and what to do when a task fails.

A plan is a graph: tasks + dependencies. Three questions, all answered by plain code:
  what is ready now?      every dependency is done
  how long at best?       the critical path: the longest chain of dependencies
  what if a task fails?   everything that depends on it is blocked, the rest goes on

No model needed. Run:  python3 step8_planning/08_planning.py
"""
import heapq
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

#        task        (minutes, depends on)
PLAN = {"spec": (2, []), "parser": (4, ["spec"]), "totals": (3, ["spec"]), "format": (3, ["spec"]), "tests": (4, ["spec"]),
        "docs": (2, ["format"]), "integrate": (3, ["parser", "totals", "format"]), "verify": (2, ["integrate", "tests"])}


def critical_path(plan) -> tuple[int, list]:
    best = {}

    def finish(t):
        if t not in best:
            before = max((finish(d) for d in plan[t][1]), default=(0, []), key=lambda x: x[0])
            best[t] = (before[0] + plan[t][0], before[1] + [t])
        return best[t]
    return max((finish(t) for t in plan), key=lambda x: x[0])


def schedule(plan, workers: int, broken: str | None = None):
    """Greedy scheduler: a free worker takes the ready task with the longest chain behind it."""
    def tail(t):
        return plan[t][0] + max((tail(o) for o in plan if t in plan[o][1]), default=0)
    done, running, rows, waiting, now, free = set(), [], [], set(plan), 0, list(range(workers))
    while waiting or running:
        for t in sorted((t for t in waiting if set(plan[t][1]) <= done), key=lambda t: (-tail(t), t)):
            if free:
                w = free.pop(0)
                heapq.heappush(running, (now + plan[t][0], t, w))
                rows.append({"task": t, "worker": w, "start": now, "end": now + plan[t][0], "failed": t == broken})
                waiting.discard(t)
        if not running:
            break                                                  # what is left can never start
        now, t, w = heapq.heappop(running)
        free = sorted(free + [w])
        if t != broken:
            done.add(t)
    return rows, sorted(waiting)


if __name__ == "__main__":
    work = sum(m for m, _ in PLAN.values())
    length, path = critical_path(PLAN)
    print(f"total work {work} minutes; critical path {length} minutes: {' -> '.join(path)}\n")
    out = {"plan": {t: {"min": m, "deps": d} for t, (m, d) in PLAN.items()}, "work": work, "critical": length, "path": path, "runs": []}
    for k in (1, 2, 3, 4, 8):
        rows, _ = schedule(PLAN, k)
        end = max(r["end"] for r in rows)
        out["runs"].append({"workers": k, "minutes": end})
        print(f"{k} worker(s): {end:2} minutes, {work / end:.1f}x faster than one" + ("   <- more workers cannot beat the critical path" if end == length else ""))

    print("\n'parser' fails:")
    rows, blocked = schedule(PLAN, 3, broken="parser")
    print(f"  still finished: {[r['task'] for r in rows if not r['failed']]}\n  blocked:        {blocked}")
    print("  replan, in this order:\n    1. retry once, with the error message in the prompt\n    2. split it: 'parse one line' + 'skip comments and blank lines'"
          "\n    3. give it to a stronger model\n    4. stop and ask a person. Keep the finished work.")
    split = {**PLAN, "parse one line": (2, ["spec"]), "skip comments": (1, ["spec"]), "parser": (1, ["parse one line", "skip comments"])}
    rows, blocked = schedule(split, 3)
    print(f"  with option 2 the plan has {len(split)} tasks and takes {max(r['end'] for r in rows)} minutes, blocked: {blocked or 'nothing'}")
    results.save("08_planning", out)
