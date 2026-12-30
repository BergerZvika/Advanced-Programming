"""
Step 9b - A real team: 16 agents wrote a C compiler. This SIMULATES how they shared the work.

After Nicholas Carlini, "Building a C compiler with a team of parallel Claudes"
(https://www.anthropic.com/research/building-c-compiler, February 2026). In that project there is no boss and there
are no messages. An agent takes a task by writing a file into current_tasks/ and pushing it with git. If two agents
take the same task, the second push fails, and that agent takes something else.

  many small tests   hundreds of failing tests: everybody finds a different one
  one giant task     compiling the Linux kernel: everybody hits the SAME bug, and they overwrite each other
  with an oracle     GCC compiles most of the files, our compiler only a few: now everybody has a different bug again

The times are invented. The three situations are the ones from the article.
No model needed. Run:  python3 step9b_real_teams/09f_c_compiler.py
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

AGENTS, BUGS, TICKS = 16, 48, 24


def simulate(mode: str, seed: int = 4) -> dict:
    rnd = random.Random(seed)
    fixed, locks, wasted, refused = set(), {}, 0, 0            # locks: bug -> agent (the files in current_tasks/)
    agents = [{"bug": None, "left": 0} for _ in range(AGENTS)]
    frames = []
    for _ in range(TICKS):
        note = ""
        for i, a in enumerate(agents):
            if a["bug"] is None:                               # look for work
                todo = [b for b in range(BUGS) if b not in fixed]
                if not todo:
                    continue
                if mode == "giant":                            # one build, it stops at the first bug: the same for everybody
                    a["bug"], a["left"] = todo[0], rnd.randint(3, 6)
                    continue
                pick = rnd.choice(todo)
                if all(b in locks for b in todo):              # every open bug is taken: nothing to do
                    continue
                if pick in locks:                              # git refuses the second push
                    refused += 1
                    note = f"agent {i + 1}: push refused, bug {pick + 1} is locked by agent {locks[pick] + 1}, taking another"
                    pick = next(b for b in todo if b not in locks)
                locks[pick] = i
                a["bug"], a["left"] = pick, rnd.randint(3, 6) + (mode == "oracle")     # the oracle run costs time too
            else:
                a["left"] -= 1
                if a["left"] <= 0:                             # pull, merge, push, remove the lock
                    if a["bug"] in fixed:
                        wasted += 1
                        note = f"agent {i + 1}: bug {a['bug'] + 1} was already fixed, my work is thrown away"
                    else:
                        fixed.add(a["bug"])
                        note = note or f"agent {i + 1}: bug {a['bug'] + 1} fixed, pushed, lock removed"
                    locks.pop(a["bug"], None)
                    a["bug"] = None
        frames.append({"at": [a["bug"] for a in agents], "fixed": sorted(fixed), "wasted": wasted, "refused": refused, "note": note})
    done = next((t + 1 for t, f in enumerate(frames) if len(f["fixed"]) == BUGS), None)       # when was everything fixed?
    return {"mode": mode, "frames": frames, "fixed": len(fixed), "wasted": wasted, "refused": refused, "done": done}


if __name__ == "__main__":
    print(f"{AGENTS} agents, {BUGS} bugs, {TICKS} units of time (simulated)\n")
    print(f"{'situation':18} {'bugs fixed':>10} {'thrown away':>12} {'refused locks':>14} {'all fixed at':>13}")
    runs = {m: simulate(m) for m in ("many", "giant", "oracle")}
    for name, m in (("many small tests", "many"), ("one giant task", "giant"), ("with an oracle", "oracle")):
        print(f"{name:18} {runs[m]['fixed']:>7}/{BUGS} {runs[m]['wasted']:>12} {runs[m]['refused']:>14} {str(runs[m]['done'] or 'never'):>13}")
    print("\nThe agents did not change. The WORK changed: parallel agents need work that can be split.")
    results.save("09f_c_compiler", {"agents": AGENTS, "bugs": BUGS, "runs": runs})
