"""
Step 9a - The lost update. Agents make this bug much worse than ordinary threads.

Every agent does: READ the shared plan -> THINK -> WRITE it back. A normal program thinks for nanoseconds,
so the bug is rare. An agent thinks for SECONDS, so everybody works on an old copy, every time.

Four ways to share one file, with 8 agents that each add one line:
  no protection     read, think, write
  one big lock      hold the lock while thinking: correct, and no longer parallel
  version check     think without a lock; at write time check that nobody changed the file, else read and think again
  own section       every agent writes its own part, and one merge step joins them

Run:  python3 step9_concurrency/09a_lost_update.py
"""
import threading
import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

AGENTS, THINK = 8, 0.05          # a fake model call: 50 ms


class SharedFile:
    def __init__(self):
        self.lines, self.version, self.lock, self.calls = [], 0, threading.Lock(), 0

    def think(self):
        with self.lock_calls:
            self.calls += 1
        time.sleep(THINK)
    lock_calls = threading.Lock()


def no_protection(f, me):
    copy = list(f.lines)
    f.think()
    f.lines = copy + [me]                                # overwrites whatever the others wrote


def big_lock(f, me):
    with f.lock:
        copy = list(f.lines)
        f.think()                                        # everybody else waits for OUR model call
        f.lines = copy + [me]


def version_check(f, me):
    while True:
        with f.lock:
            copy, seen = list(f.lines), f.version
        f.think()                                        # no lock while thinking
        with f.lock:                                     # a lock for microseconds
            if f.version == seen:                        # compare-and-swap
                f.lines, f.version = copy + [me], seen + 1
                return


def own_section(f, me):
    f.think()
    with f.lock:
        f.lines.append(me)                               # nothing was read, so nothing can be stale


def run(how):
    f = SharedFile()
    threads = [threading.Thread(target=how, args=(f, f"agent {i}")) for i in range(AGENTS)]
    t = time.perf_counter()
    [x.start() for x in threads]
    [x.join() for x in threads]
    return {"way": how.__name__, "kept": len(f.lines), "of": AGENTS, "ms": round(1000 * (time.perf_counter() - t)), "calls": f.calls}


print(f"{AGENTS} agents, each adds one line; one model call takes {THINK * 1000:.0f} ms\n")
print(f"{'way':14} {'lines kept':>10} {'time':>8} {'model calls':>12}")
rows = [run(h) for h in (no_protection, big_lock, version_check, own_section)]
for r in rows:
    print(f"{r['way']:14} {r['kept']:>8}/{r['of']} {r['ms']:>5} ms {r['calls']:>12}")
print("\nversion_check is correct, but with many writers it pays for repeated model calls.\nBest of all: split the work so that no two agents write the same thing.")
results.save("09a_lost_update", rows)
