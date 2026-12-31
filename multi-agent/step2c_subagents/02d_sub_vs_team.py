"""
Step 2d - Subagents or a team? The same two jobs, done both ways.

"Multi-agent system" is the name for everything with more than one agent. Subagents are ONE kind of it:

  subagents   one main agent calls helpers. A helper answers the main agent and nobody else
  a team      the members also talk to each other, directly

  job 1  summarise three reports     the parts do not need each other
  job 2  show a price in a shop      the API, the page and the tests must agree on ONE field name

Job 2 has a third way: subagents, but the main agent decides the field name BEFORE it calls them.
The agents are scripted: this shows the mechanism. No model needed.
Run:  python3 step2c_subagents/02d_sub_vs_team.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402
from topology import Room  # noqa: E402

TEAM = ("A", "B", "C")


def start(room: Room, plan: str, tasks: dict) -> None:
    room.think("main", plan)
    room.then()
    for a, text in tasks.items():
        room.send("main", a, text)
    room.then()


def report(room: Room, texts: dict, bad: tuple = ()) -> None:
    room.then()
    for a, text in texts.items():
        room.send(a, "main", text, bad=a in bad)
    room.then()


def reports_sub() -> Room:
    room = Room("reports_sub")
    start(room, "one report for each helper", {a: f"summarise report {i}" for i, a in enumerate(TEAM, 1)})
    for i, a in enumerate(TEAM, 1):
        room.think(a, f"reads report {i}")
    report(room, {a: f"summary {i}" for i, a in enumerate(TEAM, 1)})
    room.think("main", "writes the overview")
    return room.finish("the overview")


def reports_team() -> Room:
    room = Room("reports_team")
    start(room, "one report for each member", {a: f"summarise report {i}" for i, a in enumerate(TEAM, 1)})
    for i, a in enumerate(TEAM, 1):
        room.think(a, f"reads report {i}")
    room.then()
    for i, a in enumerate(TEAM, 1):
        for b in TEAM:
            if a != b:
                room.send(a, b, f"summary {i}")
    room.then()
    for a in TEAM:
        room.think(a, "nothing to change")                         # everybody read everything, for nothing
    report(room, {a: f"summary {i}" for i, a in enumerate(TEAM, 1)})
    room.think("main", "writes the overview")
    return room.finish("the overview")


PARTS = {"A": "write the API", "B": "write the page", "C": "write the tests"}


def shop_sub() -> Room:
    room = Room("shop_sub")
    start(room, "three parts, three helpers", PARTS)
    room.think("A", "I call the field price_cents")
    room.think("B", "I guess the field is price", bad=True)        # B cannot ask A
    room.think("C", "I guess the field is price", bad=True)
    report(room, {"A": "API: price_cents", "B": "page: price", "C": "tests: price"}, bad=("B", "C"))
    room.think("main", "the parts do not fit together")
    room.then()
    for a in ("B", "C"):
        room.send("main", a, "the field is price_cents")
    room.then()
    for a in ("B", "C"):
        room.think(a, "changes it to price_cents")
    report(room, {"B": "page: price_cents", "C": "tests: price_cents"})
    room.think("main", "now all parts fit")
    return room.finish("all parts fit, after a second round")


def shop_first() -> Room:
    room = Room("shop_first")
    start(room, "I decide first: the field is price_cents", {a: f"{t}: price_cents" for a, t in PARTS.items()})
    for a in TEAM:
        room.think(a, "uses price_cents")
    report(room, {"A": "API: price_cents", "B": "page: price_cents", "C": "tests: price_cents"})
    room.think("main", "all parts fit")
    return room.finish("all parts fit")


def shop_team() -> Room:
    room = Room("shop_team")
    start(room, "three parts, three members", PARTS)
    room.think("A", "I call the field price_cents")
    room.then()
    for b in ("B", "C"):
        room.send("A", b, "the field is price_cents")              # directly, without the main agent
    room.then()
    for b in ("B", "C"):
        room.think(b, "uses price_cents")
    report(room, {"A": "API: price_cents", "B": "page: price_cents", "C": "tests: price_cents"})
    room.think("main", "all parts fit")
    return room.finish("all parts fit")


if __name__ == "__main__":
    out = {}
    for title, rooms in (("summarise three reports", (reports_sub, reports_team)), ("show a price in a shop", (shop_sub, shop_first, shop_team))):
        print(f"\n{title}\n   {'way':14} {'model calls':>11} {'messages':>9} {'waiting steps':>14}   result")
        for make in rooms:
            r = make().data()
            out[r["name"]] = r
            print(f"   {r['name']:14} {r['calls']:>11} {r['messages']:>9} {r['depth']:>14}   {r['answer']}")
    print("\nParts that do not need each other: subagents. The team only reads more.")
    print("Parts that must agree: decide the interface first, and subagents are still the cheapest.")
    print("Only when the agreement grows DURING the work do the members have to talk to each other.")
    results.save("02d_sub_vs_team", out)
