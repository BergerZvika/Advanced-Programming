"""
Step 2b - Where one agent stops. Four limits, and what a team changes about each.

  1. too much to read    30 contracts of 15,000 tokens do not fit into a window of 200,000. The oldest fall out.
                         A team gives every helper its own window; the lead reads only short summaries.
  2. lost in the middle  even when everything fits, a fact in the middle of a long context is used badly.
                         Numbers from "Lost in the Middle" (Liu et al., 2023, https://arxiv.org/abs/2307.03172).
  3. one thing at a time 8 independent parts, 3 minutes each: one agent needs 24 minutes, helpers work side by side.
  4. checking itself     the context that produced a mistake also explains why it looked right.

Parts 1, 3 and 4 are calculated or scripted: they show the mechanism. Part 2 is measured in the paper.
No model needed. Run:  python3 step2b_limits/02b_limits.py
"""
import sys
from math import ceil
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

WINDOW, DOC, SUMMARY, TASK = 200_000, 15_000, 1_500, 5_000
FIT = (WINDOW - TASK) // DOC                                       # documents that fit next to the task: 13


def billed(docs: int) -> int:
    """Input tokens paid by one agent that reads `docs` documents: every step sends the whole context again."""
    return sum(TASK + min(i, FIT) * DOC for i in range(1, docs + 1))


def alone(n: int) -> dict:
    return {"facts": min(n, FIT), "used": TASK + min(n, FIT) * DOC, "billed": billed(n), "rounds": n}


def team(n: int, helpers: int) -> dict:
    shares = [n // helpers + (j < n % helpers) for j in range(helpers)]
    return {"facts": sum(min(m, FIT) for m in shares),                         # a helper can overflow too
            "used": TASK + helpers * SUMMARY,                                  # the lead's window: task + summaries
            "billed": TASK + TASK + helpers * SUMMARY + sum(billed(m) for m in shares),
            "rounds": max(shares) + 2, "shares": shares}                       # plan, read side by side, merge


def race(parts: int, helpers: int, minutes: int = 3) -> dict:
    return {"alone": parts * minutes, "team": 1 + ceil(parts / helpers) * minutes + 1}       # 1 to plan, 1 to merge


# GPT-3.5-Turbo, 20 documents, the answer is in document 1, 2, 3 ... 20. Figure 1 of the paper; the values are read from
# the curve in its PDF, and places 1, 5, 10, 15 and 20 agree with the numbers printed in Table 6. The rest: Table 1.
MIDDLE = {"model": "GPT-3.5-Turbo (2023)", "docs": 20, "position": list(range(1, 21)),
          "accuracy": [75.8, 66.4, 65.7, 60.7, 57.2, 56.5, 55.2, 54.4, 54.8, 53.8,
                       54.3, 54.5, 55.0, 55.2, 55.4, 55.1, 56.7, 58.0, 59.4, 63.2],
          "no_documents": 56.1, "only_the_right_one": 88.3}

BUGS = [("off-by-one in a loop", "slip"), ("a typo in a variable name", "slip"),
        ("amounts treated as dollars; the spec says cents", "assumption"),
        ("dates read as month/day; the spec says day/month", "assumption"),
        ("0.29 becomes 28 cents: float rounding", "hidden")]
CHECKERS = {
    "self": {"sees": ["the spec", "my reading: amounts are dollars", "my reading: dates are month/day", "the code", "my reasoning: it works"], "finds": ["slip"]},
    "fresh": {"sees": ["the spec", "the code"], "finds": ["slip", "assumption"]},
    "test": {"sees": ["the code", "expected results for 40 inputs"], "finds": ["slip", "assumption", "hidden"]}}


if __name__ == "__main__":
    print(f"1. too much to read: window {WINDOW:,}, one document {DOC:,} tokens, so {FIT} documents fit\n")
    print(f"   {'documents':>9} {'setup':18} {'facts in the answer':>20} {'main window used':>17} {'input tokens paid':>18} {'rounds':>7}")
    table = []
    for n in (10, 30, 60):
        for name, r in (("one agent", alone(n)), ("lead + 4 helpers", team(n, 4)), ("lead + 6 helpers", team(n, 6))):
            table.append({"n": n, "setup": name, **r})
            print(f"   {n:>9} {name:18} {r['facts']:>17}/{n:<2} {r['used'] / WINDOW:>16.0%} {r['billed']:>18,} {r['rounds']:>7}")
    print("   60 documents and 4 helpers: 15 each, and a helper's window overflows too. The split must fit the windows.")

    print(f"\n2. lost in the middle ({MIDDLE['model']}, {MIDDLE['docs']} documents)")
    for p, a in zip(MIDDLE["position"], MIDDLE["accuracy"]):
        print(f"   answer in document {p:>2}: {a}%")
    print(f"   no documents at all: {MIDDLE['no_documents']}%    only the right document: {MIDDLE['only_the_right_one']}%")

    print("\n3. one thing at a time: 8 parts of 3 minutes")
    for h in (2, 4, 8):
        r = race(8, h)
        print(f"   {h} helpers: {r['team']} minutes, one agent {r['alone']} minutes")

    print("\n4. checking itself: 5 planted bugs")
    for name, c in CHECKERS.items():
        print(f"   {name:6} finds {sum(kind in c['finds'] for _, kind in BUGS)}/5   sees: {', '.join(c['sees'])}")
    results.save("02b_limits", {"window": WINDOW, "doc": DOC, "summary": SUMMARY, "task": TASK, "table": table, "middle": MIDDLE,
                                "bugs": [{"text": t, "kind": k} for t, k in BUGS], "checkers": CHECKERS})
