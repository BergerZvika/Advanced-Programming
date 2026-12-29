"""
Step 13 - The challenge: the same questions, three assistants, one scoreboard.

Every assistant answers the same session of handbook questions (a repeated question included).
We grade every answer with plain code and add up the bill. Two numbers per assistant, always:
QUALITY and COST. A cheaper assistant that answers worse has not saved anything.

Run:  python step13_challenge/13_scoreboard.py               (all three; wasteful and student take ~15 min each on a CPU)
      python step13_challenge/13_scoreboard.py wasteful lean  (only some of them)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
from assistants import lean, wasteful  # noqa: E402
import meter  # noqa: E402
from results import save  # noqa: E402
from search import CASES, correct  # noqa: E402
from student import student  # noqa: E402

SESSION = CASES + [CASES[0]]          # a student asks the first question again at the end
ASSISTANTS = {"wasteful": wasteful, "lean": lean, "student": student}

if __name__ == "__main__":
    names = sys.argv[1:] or list(ASSISTANTS)
    print(llm.mode_banner(), "\n")
    llm.warm_up()
    board = []
    for name in names:
        bill, right, session = meter.Meter(), 0, {}
        print(f"   {name}")
        for q, must, _ in SESSION:
            r = ASSISTANTS[name](q, session)
            ok = correct(r.text, must)
            right += ok
            bill.add(q, r.usage)
            print(f"      {'ok   ' if ok else 'WRONG'} in {r.usage.input:>5} out {r.usage.output:>4} {r.usage.seconds:6.1f}s  "
                  f"{q[:40]:40} -> {r.text[:50]!r}")
        t = bill.total
        board.append({"name": name, "right": right, "of": len(SESSION), "input": t.input, "output": t.output,
                      "seconds": t.seconds, "dollars": bill.cost(), "per_million": bill.cost() / len(SESSION) * 1e6})
        print()
    print(f"   {'assistant':10} {'right':>6} {'input':>7} {'output':>7} {'local s':>8} {'per 1M questions':>18}")
    for b in board:
        print(f"   {b['name']:10} {b['right']:>3}/{b['of']} {b['input']:>7} {b['output']:>7} {b['seconds']:>8.1f} "
              f"{meter.money(b['per_million']):>18}")
    base = next((b for b in board if b["name"] == "wasteful"), None)
    if base:
        for b in board:
            if b is base or not b["dollars"]:
                continue
            x = base["dollars"] / b["dollars"]
            goal = b["right"] >= base["right"] and x >= 5
            print(f"   {b['name']}: {x:.1f}x cheaper than wasteful, {b['right'] - base['right']:+d} correct answers"
                  f"  -> {'GOAL REACHED' if goal else 'not yet (goal: 5x cheaper, no fewer correct answers)'}")
    save("13_scoreboard", board)
