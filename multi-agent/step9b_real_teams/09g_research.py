"""
Step 9b - A real team with a boss: a research system. One lead agent, helpers that search at the same time.

After "How we built our multi-agent research system" (Anthropic, June 2025,
https://www.anthropic.com/research/multi-agent-research-system). It is the CENTRALIZED architecture of step 5b.
The question and the mistake are from the article: with the short order "research the semiconductor shortage" one
helper looked at the car chips of 2021, and two others did the same search about 2025.

The agents are scripted. No model needed. Run:  python3 step9b_real_teams/09g_research.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402
from topology import Room  # noqa: E402

VAGUE = {n: "research the semiconductor shortage" for n in ("S1", "S2", "S3")}
CLEAR = {"S1": "causes in 2021, cars only; 5 facts with links", "S2": "supply chains in 2025; 5 facts with links",
         "S3": "forecasts after 2025; 5 facts with links"}
FOUND = {"vague": {"S1": "car chips in 2021", "S2": "supply chains in 2025", "S3": "supply chains in 2025"},
         "clear": {"S1": "car chips in 2021", "S2": "supply chains in 2025", "S3": "forecasts after 2025"}}


def research(style: str) -> dict:
    room, orders, found = Room(style), VAGUE if style == "vague" else CLEAR, FOUND[style]
    twice = {s for s in found if list(found.values()).count(found[s]) > 1}
    room.send("user", "lead", "What happened with the semiconductor shortage?")
    room.then()
    room.think("lead", "makes a plan")
    room.then()
    room.send("lead", "memory", "saves the plan: the context may be cut later")
    room.then()
    for s, order in orders.items():
        room.send("lead", s, order)
    room.then()
    for s in orders:
        room.think(s, f"searches: {found[s]}", bad=s in twice)
    room.then()
    for s in orders:
        room.send(s, "lead", found[s], bad=s in twice)
    room.then()
    room.think("lead", "two answers are the same, forecasts are missing" if twice else "enough to answer", bad=bool(twice))
    if twice:                                                      # another round: more time, more tokens
        room.then()
        room.send("lead", "S3", CLEAR["S3"])
        room.then()
        room.think("S3", "searches: forecasts after 2025")
        room.then()
        room.send("S3", "lead", "forecasts after 2025")
        room.then()
        room.think("lead", "enough to answer")
    room.then()
    room.send("lead", "cite", "report without sources")
    room.then()
    room.think("cite", "finds the source of every sentence")
    room.then()
    room.send("cite", "user", "report with sources")
    return room.finish("report with sources").data()


if __name__ == "__main__":
    out = {s: research(s) for s in ("vague", "clear")}
    print(f"{'orders':8} {'model calls':>11} {'messages':>9} {'waiting steps':>14}")
    for s, r in out.items():
        print(f"{s:8} {r['calls']:>11} {r['messages']:>9} {r['depth']:>14}")
    print("\nThe four parts of a good order, from the article: goal, output format, tools and sources, limits of the task.")
    results.save("09g_research", out)
