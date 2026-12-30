"""
Step 5b - One agent and the four team architectures, on the same job.

After "Towards a Science of Scaling Agent Systems" (Kim et al., 2025/2026, https://arxiv.org/abs/2512.08296).
The paper names them by one question: WHO MAY TALK TO WHOM?

  independent     every agent -> aggregator. No talking, nobody compares the answers
  centralized     orchestrator <-> every agent
  decentralized   every agent <-> every agent, then a vote
  hybrid          orchestrator <-> every agent, plus some talking between agents

The job: "How much did revenue grow in Q3?" Three sources, all say 25%. In the second run agent B misreads its
source as 45%. Where does the mistake stop? The agents are scripted: this shows the mechanism, the paper measured it.

No model needed. Run:  python3 step5b_architectures/05b_architectures.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402
from topology import Room  # noqa: E402

SOURCES = {"A": "news", "B": "filing", "C": "report"}


def read(agent: str, slip: bool) -> int:
    return 45 if slip and agent == "B" else 25


def single(slip: bool) -> Room:
    room, seen = Room("single"), []
    for name, source in SOURCES.items():
        seen.append(read(name, slip))
        room.think("solo", f"{source}: {seen[-1]}%", bad=seen[-1] != 25)
        room.then()
    # everything is in ONE context, so a contradiction is visible
    room.think("solo", "filing does not fit, read it again: 25%" if slip else "all three agree")
    return room.finish("25%")


def independent(slip: bool) -> Room:
    room = Room("independent")
    found = {n: read(n, slip) for n in SOURCES}
    for n, v in found.items():
        room.think(n, f"{SOURCES[n]}: {v}%", bad=v != 25)
    room.then()
    for n, v in found.items():
        room.send(n, "agg", f"{v}%", bad=v != 25)
    room.then()
    room.think("agg", "puts the answers together, compares nothing", bad=slip)
    return room.finish(" / ".join(f"{v}%" for v in found.values()), wrong=slip)


def centralized(slip: bool) -> Room:
    room = Room("centralized")
    found = {n: read(n, slip) for n in SOURCES}
    room.think("orch", "plan: one source for each agent")
    room.then()
    for n, source in SOURCES.items():
        room.send("orch", n, f"read the {source}")
    room.then()
    for n, v in found.items():
        room.think(n, f"{SOURCES[n]}: {v}%", bad=v != 25)
    room.then()
    for n, v in found.items():
        room.send(n, "orch", f"{v}%", bad=v != 25)
    room.then()
    room.think("orch", "B does not fit A and C" if slip else "all three agree")
    if slip:                                                       # a second round, only for B
        room.then()
        room.send("orch", "B", "check the filing again")
        room.then()
        room.think("B", "filing: 25%, I misread it")
        room.then()
        room.send("B", "orch", "25%")
        room.then()
        room.think("orch", "now all three agree")
    return room.finish("25%")


def decentralized(slip: bool) -> Room:
    room = Room("decentralized")
    found = {n: read(n, slip) for n in SOURCES}
    for n, v in found.items():
        room.think(n, f"{SOURCES[n]}: {v}%", bad=v != 25)
    room.then()
    for a in SOURCES:
        for b in SOURCES:
            if a != b:
                room.send(a, b, f"I have {found[a]}%", bad=found[a] != 25)
    room.then()
    for n in SOURCES:                                              # debate round 2: everybody thinks again, needed or not
        room.think(n, "I am alone with 45%, read again: 25%" if slip and n == "B" else "I stay with 25%")
    room.then()
    for n in SOURCES:
        room.send(n, "vote", "25%")
    return room.finish("25%")


def hybrid(slip: bool) -> Room:
    room = Room("hybrid")
    found = {n: read(n, slip) for n in SOURCES}
    room.think("orch", "plan: one source for each agent")
    room.then()
    for n, source in SOURCES.items():
        room.send("orch", n, f"read the {source}")
    room.then()
    for n, v in found.items():
        room.think(n, f"{SOURCES[n]}: {v}%", bad=v != 25)
    room.then()
    room.send("A", "B", "I have 25%")                              # neighbours compare before they report
    room.send("B", "A", f"I have {found['B']}%", bad=slip)
    room.send("C", "B", "I have 25%")
    room.send("B", "C", f"I have {found['B']}%", bad=slip)
    room.then()
    for n in SOURCES:
        room.think(n, "I misread it: 25%" if slip and n == "B" else "I stay with 25%")
    room.then()
    for n in SOURCES:
        room.send(n, "orch", "25%")
    room.then()
    room.think("orch", "all three agree")
    return room.finish("25%")


TEAMS = (single, independent, centralized, decentralized, hybrid)

# ---------------------------------------------------------------- numbers from the paper (v3, April 2026)
PAPER = {
    # Table 5: averages over 260 configurations
    "metrics": {"single": {"success": 0.466, "turns": 7.2, "overhead": 0, "error": 1.0, "per1k": 67.7},
                "independent": {"success": 0.370, "turns": 11.4, "overhead": 58, "error": 17.2, "per1k": 42.4},
                "centralized": {"success": 0.463, "turns": 27.7, "overhead": 285, "error": 4.4, "per1k": 21.5},
                "decentralized": {"success": 0.477, "turns": 26.1, "overhead": 263, "error": 7.8, "per1k": 23.9},
                "hybrid": {"success": 0.452, "turns": 44.3, "overhead": 515, "error": 5.1, "per1k": 13.6}},
    # Figure 2 and section 4.2: change against the single agent, in percent; single = its average success
    "benchmarks": [
        {"name": "Finance Agent", "what": "financial analysis", "single": 0.349, "independent": 57, "centralized": 81, "decentralized": 75, "hybrid": 73},
        {"name": "BrowseComp-Plus", "what": "searching the web", "single": 0.318, "independent": -35, "centralized": 0, "decentralized": 9, "hybrid": 6},
        {"name": "Workbench", "what": "office work with 16 tools", "single": 0.629, "independent": -11, "centralized": -1, "decentralized": 6, "hybrid": -1},
        {"name": "Terminal-Bench", "what": "command line tasks", "single": 0.344, "independent": 2, "centralized": -19, "decentralized": -6, "hybrid": -15},
        {"name": "SWE-bench Verified", "what": "fixing GitHub issues", "single": 0.522, "independent": -15, "centralized": -3, "decentralized": -5, "hybrid": -2},
        {"name": "PlanCraft", "what": "step by step planning", "single": 0.568, "independent": -70, "centralized": -50, "decentralized": -41, "hybrid": -39}]}


def cost(n: int, k: int, r: int, d: int, p: int, m: int) -> dict:
    """Table 2 of the paper: how the work grows. n agents, k steps each, r orchestrator rounds, d debate rounds,
    p peer rounds with m requests each. These are growth rules, not exact bills."""
    return {"single": (k, 0, k), "independent": (n * k + 1, 1, k), "centralized": (r * n * k + r, r * n, r),
            "decentralized": (d * n * k + 1, d * n, d), "hybrid": (r * n * k + r + p, r * n + p * m, r)}


if __name__ == "__main__":
    out = {}
    for slip in (False, True):
        print("\nB misreads its source" if slip else "nobody makes a mistake")
        print(f"  {'team':14} {'model calls':>11} {'messages':>9} {'waiting steps':>14}   answer")
        for team in TEAMS:
            room = team(slip).data()
            out[room["name"] + ("_slip" if slip else "")] = room
            print(f"  {room['name']:14} {room['calls']:>11} {room['messages']:>9} {room['depth']:>14}   {room['answer']}{'   <- the mistake got out' if room['wrong'] else ''}")

    print("\nTable 2 of the paper with 3 agents, 4 steps each, 2 rounds, 1 peer round with 2 requests")
    for name, (calls, messages, depth) in cost(3, 4, 2, 2, 1, 2).items():
        print(f"  {name:14} model calls ~{calls:3}   messages ~{messages:2}")

    print("\nMeasured in the paper, 260 configurations (average success, extra turns, how much errors grow)")
    for name, x in PAPER["metrics"].items():
        print(f"  {name:14} success {x['success']:.3f}   overhead {x['overhead']:>3}%   errors x{x['error']}")
    print("\nChange against one agent, by kind of work")
    for b in PAPER["benchmarks"]:
        best = max(("independent", "centralized", "decentralized", "hybrid"), key=lambda a: b[a])
        print(f"  {b['name']:19} one agent {b['single']:.0%}   best team: {best} {b[best]:+}%" + ("   <- no team beats one agent" if b[best] <= 0 else ""))
    results.save("05b_architectures", {"rooms": out, "paper": PAPER})
