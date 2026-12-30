"""
Step 9b - Deadlock: everybody waits, nobody works.

Two agents need two files. A takes parser.py and wants report.py; B takes report.py and wants parser.py.
Agents have a second kind: each waits for a MESSAGE from the other ("send me your API first").

Fixes: take locks in one global order, or give up after a timeout and release what you hold;
for messages, draw who waits for whom and look for a cycle.

Run:  python3 step9_concurrency/09b_deadlock.py
"""
import threading
import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402


def two_agents(ordered: bool) -> dict:
    locks = {"parser.py": threading.Lock(), "report.py": threading.Lock()}
    meet, log, t0 = threading.Barrier(2), [], time.perf_counter()

    def say(text):
        log.append(f"{1000 * (time.perf_counter() - t0):4.0f} ms  {text}")

    def agent(name, wants):
        if ordered:
            wants = sorted(wants)                               # the whole fix: one global order
        first, second = wants
        if not ordered:
            locks[first].acquire()
            say(f"{name} holds {first}")
            meet.wait()                                         # make the unlucky timing happen every time
            say(f"{name} wants {second}")
            if not locks[second].acquire(timeout=0.3):
                say(f"{name} gave up after 300 ms")
                locks[first].release()
                return
        else:
            locks[first].acquire()
            locks[second].acquire()
            say(f"{name} holds both, works")
            time.sleep(0.02)
        locks[second].release()
        locks[first].release()
        say(f"{name} done")
    ts = [threading.Thread(target=agent, args=a) for a in (("A", ["parser.py", "report.py"]), ("B", ["report.py", "parser.py"]))]
    [t.start() for t in ts]
    [t.join() for t in ts]
    return {"ordered": ordered, "log": sorted(log)}


def find_cycle(waits: dict[str, str]) -> list[str] | None:
    """waits[x] = y means x waits for a message from y. Follow the arrows until one repeats."""
    for start in waits:
        path, now = [], start
        while now in waits and now not in path:
            path.append(now)
            now = waits[now]
        if now in path:
            return path[path.index(now):] + [now]
    return None


out = [two_agents(False), two_agents(True)]
for r in out:
    print("\nlocks in one global order" if r["ordered"] else "each agent in its own order (a timeout breaks the deadlock)")
    print("  " + "\n  ".join(r["log"]))
WAITS = {"frontend": "api", "api": "database", "database": "frontend", "docs": "api"}
print("\nwaiting for messages:", ", ".join(f"{a} -> {b}" for a, b in WAITS.items()))
print("  cycle:", " -> ".join(find_cycle(WAITS)))
print("  fix: the lead writes the interface FIRST, then nobody has to wait for anybody")
results.save("09b_deadlock", {"runs": out, "cycle": find_cycle(WAITS)})
