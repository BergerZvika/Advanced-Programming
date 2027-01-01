"""
Step 9h - How can a team choose the best idea, when no test can say which one is right? It plays a tournament.

After the Ranking agent of Google's Co-Scientist (https://arxiv.org/abs/2502.18864): two ideas meet, a debate decides which
one is better, and both get a new Elo rating, like chess players. Every new idea starts with 1200 points.

This is a SIMULATION. Each idea has a hidden quality, and the better one usually wins, but not always: a judge can be wrong.
No model needed. Run:  python3 step9b_real_teams/09h_idea_tournament.py
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

START, K = 1200, 32                                  # 1200 is from the paper; K = 32 is the usual value in chess clubs
QUALITY = {"idea A": 4, "idea B": 7, "idea C": 2, "idea D": 6, "idea E": 3, "idea F": 5}   # hidden: the judge never sees it


def expected(a: float, b: float) -> float:
    """The chance that a wins, if the ratings are right."""
    return 1 / (1 + 10 ** ((b - a) / 400))


def play(rating: dict, quality: dict, a: str, b: str, rnd: random.Random) -> dict:
    p = 1 / (1 + 2.718 ** (quality[b] - quality[a]))               # the better idea usually wins the debate
    winner, loser = (a, b) if rnd.random() < p else (b, a)
    gain = K * (1 - expected(rating[winner], rating[loser]))       # a surprise moves more points
    rating[winner] += gain
    rating[loser] -= gain
    return {"a": a, "b": b, "winner": winner, "gain": round(gain, 1), "upset": quality[winner] < quality[loser]}


rnd = random.Random(11)
rating, quality, frames = {name: START for name in QUALITY}, dict(QUALITY), []
names = list(QUALITY)
rounds = [(a, b) for i, a in enumerate(names) for b in names[i + 1:]]
rnd.shuffle(rounds)
for a, b in rounds:
    m = play(rating, quality, a, b, rnd)
    frames.append({**m, "rating": {n: round(r) for n, r in rating.items()}})

first, second = sorted(rating, key=rating.get, reverse=True)[:2]   # the Evolution agent combines the two best ideas
child = f"{first[-1]} + {second[-1]}"
quality[child], rating[child] = max(quality[first], quality[second]) + 1, START
frames.append({"new": child, "from": [first, second], "rating": {n: round(r) for n, r in rating.items()}})
for other in sorted([n for n in rating if n != child], key=rating.get):
    m = play(rating, quality, child, other, rnd)
    frames.append({**m, "rating": {n: round(r) for n, r in rating.items()}})

for f in frames:
    print(f"new idea {f['new']}: made from {' and '.join(f['from'])}" if "new" in f else
          f"{f['a']:7} against {f['b']:7} -> {f['winner']:7} +{f['gain']:<5}{'  a surprise!' if f['upset'] else ''}")
print("\nratings at the end")
for n in sorted(rating, key=rating.get, reverse=True):
    print(f"   {n:7} {rating[n]:6.0f}   hidden quality {quality[n]}")
results.save("09h_idea_tournament", {"start": START, "frames": frames, "quality": quality})
