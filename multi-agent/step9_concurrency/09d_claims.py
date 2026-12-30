"""
Step 9d - Two workers, one task: who takes it?

  look, then take    both see 'open', both take it: the work is done twice, and paid twice
  atomic claim       one SQL UPDATE ... WHERE state='open': the database lets exactly one win
  lease              a claim with an end time: if the worker dies, the task becomes free again
  fencing token      a number that grows with every claim: a worker that wakes up late cannot overwrite newer work

Run:  python3 step9_concurrency/09d_claims.py
"""
import sqlite3
import tempfile
import threading
import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

TASKS, WORKERS = 12, 4


def board(folder: str) -> str:
    path = str(Path(folder) / "board.db")
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE task(id INTEGER PRIMARY KEY, state TEXT, owner TEXT, until REAL DEFAULT 0, token INTEGER DEFAULT 0, result TEXT)")
        db.executemany("INSERT INTO task(id, state) VALUES (?, 'open')", [(i,) for i in range(TASKS)])
    db.close()
    return path


def look_then_take(db, me):
    row = db.execute("SELECT id FROM task WHERE state='open' ORDER BY id LIMIT 1").fetchone()
    if not row:
        return None
    time.sleep(0.01)                                           # the agent is deciding...
    db.execute("UPDATE task SET state='taken', owner=? WHERE id=?", (me, row[0]))
    return row[0]


def atomic_claim(db, me):
    row = db.execute("UPDATE task SET state='taken', owner=?, token=token+1 WHERE id=(SELECT id FROM task WHERE state='open' "
                     "ORDER BY id LIMIT 1) AND state='open' RETURNING id", (me,)).fetchone()
    return row[0] if row else None


def run(claim) -> dict:
    done, start = [], threading.Barrier(WORKERS)
    with tempfile.TemporaryDirectory() as folder:
        path = board(folder)

        def worker(me):
            db = sqlite3.connect(path, timeout=10, isolation_level=None)        # each worker has its own connection
            start.wait()
            while (t := claim(db, me)) is not None:
                time.sleep(0.01)                               # the work itself
                done.append(t)
            db.close()
        ts = [threading.Thread(target=worker, args=(f"w{i}",)) for i in range(WORKERS)]
        [t.start() for t in ts]
        [t.join() for t in ts]
    return {"way": claim.__name__, "tasks": TASKS, "executions": len(done), "wasted": len(done) - len(set(done))}


rows = [run(look_then_take), run(atomic_claim)]
for r in rows:
    print(f"{r['way']:15} {r['tasks']} tasks, executed {r['executions']} times, wasted {r['wasted']}")

print("\nA lease and a fencing token (a clock we move by hand)")
db, log = sqlite3.connect(":memory:"), []
db.execute("CREATE TABLE task(owner TEXT, until REAL, token INTEGER, result TEXT)")
db.execute("INSERT INTO task VALUES (NULL, 0, 0, NULL)")


def lease(me, now, seconds=30):
    row = db.execute("UPDATE task SET owner=?, until=?, token=token+1 WHERE until<=? RETURNING token", (me, now + seconds, now)).fetchone()
    return row[0] if row else None


def write(me, token, text):
    return db.execute("UPDATE task SET result=? WHERE token=?", (f"{text} by {me}", token)).rowcount == 1


def say(text):
    log.append(text)
    print("  " + text)


a = lease("A", now=0)
say(f"t= 0  A claims for 30 s, token {a}. Then A hangs in a very long model call.")
say(f"t=10  B asks: {'gets it' if lease('B', 10) else 'refused, the lease is still valid'}")
b = lease("B", now=31)
say(f"t=31  the lease is over. B claims, token {b}")
say(f"t=40  B writes: {'accepted' if write('B', b, 'v2') else 'refused'}")
say(f"t=45  A wakes up and writes with token {a}: {'accepted' if write('A', a, 'v1') else 'REFUSED, the token is old'}")
say(f"      final result: {db.execute('SELECT result FROM task').fetchone()[0]}")
results.save("09d_claims", {"rows": rows, "log": log})
