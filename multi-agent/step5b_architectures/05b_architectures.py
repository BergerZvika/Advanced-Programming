"""
Step 5b - One agent and the four team architectures, on the same job.

After "Towards a Science of Scaling Agent Systems" (Kim et al., 2025/2026, https://arxiv.org/abs/2512.08296).
The paper names them by one question: WHO MAY TALK TO WHOM?

  independent     every agent -> aggregator. No talking, nobody compares the answers
  decentralized   every agent <-> every agent, then a vote
  centralized     orchestrator <-> every agent
  hybrid          orchestrator <-> every agent, plus some talking between agents

Five jobs for the same five setups. Four are the limits of tab 1 (step 2b): 30 contracts, one answer in 20 documents, 8 suppliers,
a program with 5 bugs. The last one is a question with three sources. Each runs twice; in the second run agent B makes a mistake.
Where does the mistake stop? The agents are scripted: this shows the mechanism, the paper measured it.

No model needed. Run:  python3 step5b_architectures/05b_architectures.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402
from topology import Room  # noqa: E402

AGENTS = ("A", "B", "C")
WINDOW_FITS = 13                                                    # contracts of 15,000 tokens in a window of 200,000, as in step 2b


def nums(a: int, b: int) -> list[int]:
    return list(range(a, b + 1))


def work(docs, say, reply, hits=(), missed=(), false=(), ask="") -> dict:
    """What one agent does: reads docs, thinks `say`, sends `reply`. ask = the message that made it read again."""
    return {"docs": docs, "say": say, "reply": reply, "hits": hits, "missed": missed, "false": false, "ask": ask}


# parts: what each agent does when all goes well.   slip: what B does in the second run.
# notice: how the others see that something is wrong.   ask_again: what the orchestrator sends out.   peers: what the agents do after talking.
TASKS = {
    "contracts": {
        "parts": {"A": work(nums(1, 10), "2, 5 and 9 allow it", "2, 5, 9", [2, 5, 9]), "B": work(nums(11, 20), "14 and 17 allow it", "14, 17", [14, 17]),
                  "C": work(nums(21, 30), "21, 26 and 29 allow it", "21, 26, 29", [21, 26, 29])},
        "slip": work(nums(11, 20), "only 17 allows it", "17", [17], missed=[14]),
        "notice": "14 has no quote, is B sure?",
        "ask_again": {"B": work([14], "14 does allow it", "14, 17", [14], ask="show me 14")},
        "peers": {"B": work([14], "they ask for a quote: 14 allows it", "14, 17", [14])},
        "answer": "2, 5, 9, 14, 17, 21, 26, 29", "wrong": "2, 5, 9, 17, 21, 26, 29"},
    "middle": {
        "parts": {"A": work(nums(1, 7), "nothing in my part", "nothing"), "B": work(nums(8, 14), "document 10 has it", "Röntgen", [10]),
                  "C": work(nums(15, 20), "nothing in my part", "nothing")},
        "slip": work(nums(8, 14), "nothing in my part", "nothing", missed=[10]),
        "notice": "one of them must have it, read again",
        "ask_again": {"A": work(nums(1, 7), "really nothing", "nothing", ask="read again"), "B": work(nums(8, 14), "I missed it: document 10", "Röntgen", [10], ask="read again"),
                      "C": work(nums(15, 20), "really nothing", "nothing", ask="read again")},
        "peers": {"A": work(nums(8, 14), "I read B's part: document 10", "Röntgen", [10]), "B": work(nums(15, 20), "I read C's part: nothing", "Röntgen"),
                  "C": work(nums(1, 7), "I read A's part: nothing", "Röntgen")},
        "answer": "Röntgen (document 10)", "wrong": "nothing found"},
    "suppliers": {
        "parts": {"A": work(nums(1, 3), "best of mine: 2, for 610 €", "2: 610 €", [2]), "B": work(nums(4, 6), "best of mine: 4, for 720 €", "4: 720 €", [4]),
                  "C": work(nums(7, 8), "best of mine: 7, for 680 €", "7: 680 €", [7])},
        "slip": work(nums(4, 6), "best of mine: 5, for 94 €", "5: 94 €", false=[5]),
        "notice": "94 € is far too low, check it",
        "ask_again": {"B": work([5], "it is 940 €. My best is 4", "4: 720 €", ask="check 5 again")},
        "peers": {"B": work([5], "mine is far too low: it is 940 €", "4: 720 €")},
        "answer": "supplier 2, 610 €", "wrong": "supplier 5, 94 €"},
    "bugs": {
        "parts": {"A": work(nums(1, 6), "I wrote it. I see 1 and 2", "1, 2", [1, 2], [3, 4, 5]), "B": work(nums(1, 6), "fresh eyes: 1, 2, 3 and 4", "1 to 4", [1, 2, 3, 4], [5]),
                  "C": work(nums(1, 6), "my tests fail for 1 to 5", "1 to 5", [1, 2, 3, 4, 5])},
        "slip": work(nums(1, 6), "1, 2, 3, 4, and 6 looks wrong", "1 to 4, 6", [1, 2, 3, 4], [5], [6]),
        "notice": "only B says 6, let C test it",
        "ask_again": {"C": work([6], "the test passes, 6 is fine", "6 is fine", ask="test place 6")},
        "peers": {"C": work([6], "I tested 6, it is fine", "1 to 5")},
        "answer": "bugs 1, 2, 3, 4, 5", "wrong": "bugs 1, 2, 3, 4, 5, and 6 (not a bug)"},
    "revenue": {
        "parts": {"A": work([1], "news: 25%", "25%"), "B": work([2], "filing: 25%", "25%"), "C": work([3], "report: 25%", "25%")},
        "slip": work([2], "filing: 45%", "45%", false=[2]),
        "notice": "B does not fit A and C",
        "ask_again": {"B": work([2], "filing: 25%, I misread it", "25%", ask="check the filing")},
        "peers": {"B": work([2], "I am alone with 45%, read again: 25%", "25%")},
        "answer": "25%", "wrong": "25% / 45% / 25%"}}


def read(room: Room, who: str, w: dict) -> None:
    room.read(who, w["docs"], w["say"], w["hits"], w["missed"], w["false"], bad=bool(w["false"]))


def first_look(room: Room, task: dict, slip: bool) -> dict:
    """All three read their own part at the same time."""
    found = {**task["parts"], **({"B": task["slip"]} if slip else {})}
    for n in AGENTS:
        read(room, n, found[n])
    room.then()
    return found


def single(name: str, task: dict, slip: bool) -> Room:
    """Everything goes through one context. That helps (a contradiction is visible) and hurts (the four limits of step 2b)."""
    room = Room("single")
    docs = sorted({d for w in task["parts"].values() for d in w["docs"]})
    hits = sorted({h for w in task["parts"].values() for h in w["hits"]})
    if name == "contracts":
        room.read("solo", docs, "only 18 to 30 are still here", hits, keep=WINDOW_FITS)
        room.then()
        room.think("solo", "answers from what is left", bad=True)
        return room.finish("21, 26, 29", wrong=True)
    if name == "middle":
        room.read("solo", docs, "I do not see it" if slip else "document 10 has it", () if slip else hits, hits if slip else ())
        room.then()
        room.think("solo", "writes the answer", bad=slip)
        return room.finish(task["wrong"] if slip else task["answer"], wrong=slip)
    if name == "bugs":                                              # the writer checks itself: step 2b, 2 of 5
        room.read("solo", docs, "I wrote it. I see 1 and 2" + (", and 6" if slip else ""), [1, 2], [3, 4, 5], [6] if slip else ())
        room.then()
        room.think("solo", "the rest looks right to me", bad=True)
        return room.finish("bugs 1, 2" + (", and 6 (not a bug)" if slip else ""), wrong=True)
    false = task["slip"]["false"] if slip else ()
    room.read("solo", docs, "one number does not fit" if slip else "I have all of them", [2] if name == "suppliers" else (), false=false)
    room.then()
    if slip:                                                        # everything is in ONE context, so a contradiction is visible
        room.read("solo", false, "I read it again, now it fits")
    else:
        room.think("solo", "compares them in one context")
    return room.finish(task["answer"])


def independent(name: str, task: dict, slip: bool) -> Room:
    room = Room("independent")
    found = first_look(room, task, slip)
    for n in AGENTS:
        room.send(n, "agg", found[n]["reply"], bad=slip and n == "B")
    room.then()
    room.think("agg", "puts the answers together, checks nothing", bad=slip)
    return room.finish(task["wrong"] if slip else task["answer"], wrong=slip)


def talk_then_look_again(room: Room, task: dict, slip: bool) -> None:
    """After talking, every agent thinks again, needed or not. In the second run somebody notices the mistake."""
    for n in AGENTS:
        if slip and n in task["peers"]:
            read(room, n, task["peers"][n])
        else:
            room.think(n, "I stay with my answer" if not slip else "something does not fit")
    room.then()


def decentralized(name: str, task: dict, slip: bool) -> Room:
    room = Room("decentralized")
    found = first_look(room, task, slip)
    for a in AGENTS:
        for b in AGENTS:
            if a != b:
                room.send(a, b, found[a]["reply"], bad=slip and a == "B")
    room.then()
    talk_then_look_again(room, task, slip)
    for n in AGENTS:
        room.send(n, "vote", "my vote")
    return room.finish(task["answer"])


def give_out(room: Room, task: dict) -> None:
    room.think("orch", "plan: one part for each agent")
    room.then()
    for n in AGENTS:
        d = task["parts"][n]["docs"]
        room.send("orch", n, f"read {d[0]} to {d[-1]}" if len(d) > 1 else f"read {d[0]}")
    room.then()


def centralized(name: str, task: dict, slip: bool) -> Room:
    room = Room("centralized")
    give_out(room, task)
    found = first_look(room, task, slip)
    for n in AGENTS:
        room.send(n, "orch", found[n]["reply"], bad=slip and n == "B")
    room.then()
    room.think("orch", task["notice"] if slip else "all parts are here, they fit")
    if slip:                                                       # a second round, only for the agents it has a question for
        again = task["ask_again"]
        room.then()
        for n, w in again.items():
            room.send("orch", n, w["ask"])
        room.then()
        for n, w in again.items():
            read(room, n, w)
        room.then()
        for n, w in again.items():
            room.send(n, "orch", w["reply"])
        room.then()
        room.think("orch", "now it fits, writes the answer")
    return room.finish(task["answer"])


def hybrid(name: str, task: dict, slip: bool) -> Room:
    room = Room("hybrid")
    give_out(room, task)
    found = first_look(room, task, slip)
    for a, b in (("A", "B"), ("B", "A"), ("C", "B"), ("B", "C")):  # neighbours compare before they report
        room.send(a, b, found[a]["reply"], bad=slip and a == "B")
    room.then()
    talk_then_look_again(room, task, slip)
    for n in AGENTS:
        room.send(n, "orch", (task["peers"].get(n, found[n]) if slip else found[n])["reply"])
    room.then()
    room.think("orch", "all parts are here, they fit")
    return room.finish(task["answer"])


TEAMS = (single, independent, decentralized, centralized, hybrid)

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
    for key, task in TASKS.items():
        out[key] = {}
        for slip in (False, True):
            print(f"\n{key}: " + ("B makes a mistake" if slip else "nobody makes a mistake"))
            print(f"  {'team':14} {'model calls':>11} {'messages':>9} {'waiting steps':>14}   answer")
            for team in TEAMS:
                room = team(key, task, slip).data()
                out[key][room["name"] + ("_slip" if slip else "")] = room
                print(f"  {room['name']:14} {room['calls']:>11} {room['messages']:>9} {room['depth']:>14}   {room['answer']}{'   <- wrong' if room['wrong'] else ''}")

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
    results.save("05b_architectures", {"tasks": out, "paper": PAPER})
