"""
Step 15a - Vote or debate? Many agents answer the same question.

  vote     ask n agents, take the majority. It helps when their mistakes are INDEPENDENT.
           If they think alike (same model, same prompt), they are wrong together and the vote adds little.
  debate   the agents see each other's answers and may change their own.
           "follow"  an agent that is alone against the others usually gives in. Agreement grows, truth does not.
           "check"   an agent that can CHECK its answer (a test, a source) keeps it, and the others can check it too.

After "More Agents Is All You Need" (https://arxiv.org/abs/2402.05120), "Debate or Vote" (https://arxiv.org/abs/2508.17536)
and "Talk Isn't Always Cheap" (https://arxiv.org/abs/2509.05396). The agents here are coins with a seed: this shows the
mechanism, the papers measured real models.

No model needed. Run:  python3 step15_frontier/15a_vote_debate.py
"""
import random
import sys
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

AGENTS, QUESTIONS, ROUNDS, P_RIGHT, GIVE_IN = 5, 400, 3, 0.6, 0.7


def most(n: int, q: float) -> float:
    return sum(comb(n, k) * q ** k * (1 - q) ** (n - k) for k in range(n // 2 + 1, n + 1))


def majority(n: int, p: float, alike: float = 0.0) -> float:
    """Chance that most of n agents are right. One agent is right with chance p. With chance `alike` an agent gives
    the answer that the shared model, prompt and training suggest (the same for everybody); otherwise it thinks alone."""
    return p * most(n, alike + (1 - alike) * p) + (1 - p) * most(n, (1 - alike) * p)


def debate(rule: str, seed: int = 7) -> dict:
    rnd = random.Random(seed)
    answers = [[rnd.random() < P_RIGHT for _ in range(AGENTS)] for _ in range(QUESTIONS)]      # True = right
    frames, to_wrong, to_right = [], 0, 0
    for r in range(ROUNDS + 1):
        vote = sum(sum(a) > AGENTS / 2 for a in answers) / QUESTIONS
        same = sum(len(set(a)) == 1 for a in answers) / QUESTIONS
        frames.append({"round": r, "vote": vote, "agree": same, "to_wrong": to_wrong, "to_right": to_right,
                       "grid": [[int(x) for x in a] for a in answers[:40]]})
        if r == ROUNDS:
            break
        new = []
        for a in answers:
            row = []
            for i, mine in enumerate(a):
                others = a[:i] + a[i + 1:]
                against = sum(o != mine for o in others)
                if rule == "follow":                               # peer pressure: 3 or 4 of the 4 others disagree
                    change = against >= 3 and rnd.random() < GIVE_IN
                else:                                              # a right answer comes with a check that passes
                    change = (not mine) and against >= 1 and rnd.random() < 0.5
                row.append(mine != change)
                to_wrong += change and mine
                to_right += change and not mine
            new.append(row)
        answers = new
    return {"rule": rule, "frames": frames}


if __name__ == "__main__":
    print(f"one agent is right in {P_RIGHT:.0%} of the questions. Chance that the MAJORITY is right:")
    print(f"  {'agents':>6} {'independent':>12} {'half alike':>11}")
    table = []
    for n in (1, 3, 5, 9, 15, 41):
        table.append({"n": n, "independent": majority(n, P_RIGHT), "alike": majority(n, P_RIGHT, 0.5)})
        print(f"  {n:>6} {table[-1]['independent']:>12.1%} {table[-1]['alike']:>11.1%}")
    print("  agents that think alike are wrong together: the vote stays near the accuracy of one agent")

    runs = {rule: debate(rule) for rule in ("follow", "check")}
    print(f"\n{AGENTS} agents, {QUESTIONS} questions, {ROUNDS} rounds of debate")
    print(f"  {'rule':8} {'vote before':>11} {'vote after':>11} {'all agree':>10} {'right->wrong':>13} {'wrong->right':>13}")
    for rule, run in runs.items():
        a, z = run["frames"][0], run["frames"][-1]
        print(f"  {rule:8} {a['vote']:>11.1%} {z['vote']:>11.1%} {z['agree']:>10.1%} {z['to_wrong']:>13} {z['to_right']:>13}")
    print("\nfollow: the debate made the agents AGREE, not right. check: evidence moves answers in one direction only.")
    results.save("15a_vote_debate", {"agents": AGENTS, "p": P_RIGHT, "table": table, "runs": runs})
