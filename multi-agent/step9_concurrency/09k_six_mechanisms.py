"""
Step 9k - Six ways to protect shared data, on the same small story

The story (from https://tacnode.io/post/multi-agent-concurrency-control): 5 units of product A-1 are in stock.
Agent 1 needs 3, agent 2 needs 4. Both read "5", both think for seconds, both write.

  none          read, think, write: 7 units promised, 5 exist
  lock          nobody else may even read before I have written
  lease         a lock with an end time, and a ticket number (fencing token) that the store checks
  version       write only if the version is still the one I read; if not, think again
  conditional   the rule is inside the write:  ... SET qty = qty - 3 WHERE qty >= 3
  serializable  think first, then one short transaction that checks again; on an error repeat the transaction, not the model
  queue         agents send a request; one writer does them one by one

The database is real (SQLite). The clock is not: "thinking" only moves the time forward, so every run gives the same result.

Run:  python3 step9_concurrency/09k_six_mechanisms.py
"""
import heapq
import sqlite3
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

WAYS = ["none", "lock", "lease", "version", "conditional", "serializable", "queue"]
LEASE = 60                                                      # seconds; nobody is slower than this here


class Shop:
    """One row of stock, and a counter for everything we want to compare."""

    def __init__(self, folder, qty):
        self.path = str(Path(folder) / "shop.db")
        self.db = self.connect()
        self.db.execute("PRAGMA journal_mode=WAL")              # a reader sees one fixed picture during its transaction
        self.db.execute("CREATE TABLE stock(sku TEXT, qty INT, version INT, token INT, owner TEXT, until REAL)")
        self.db.execute("INSERT INTO stock VALUES ('A-1', ?, 1, 0, NULL, 0)", (qty,))
        self.now, self.calls, self.waited, self.promised, self.retries, self.end = 0.0, 0, 0.0, 0, 0, 0.0
        self.inbox = []

    def connect(self):
        return sqlite3.connect(self.path, isolation_level=None, timeout=0)

    def one(self, sql, *args):
        return self.db.execute(sql, args).fetchone()

    def change(self, sql, *args):
        return self.db.execute(sql, args).rowcount == 1


def agent(shop, way, me, need, think):
    """A generator: 'yield 7.1' means that 7.1 seconds pass. Other agents run in that time."""
    while need > 0:
        if way in ("lock", "lease"):
            start = shop.now
            until = shop.now + LEASE if way == "lease" else 1e9
            while not (got := shop.db.execute("UPDATE stock SET owner=?, until=?, token=token+1 WHERE owner IS NULL OR until<=? "
                                              "RETURNING token", (me, until, shop.now)).fetchall()):
                yield 0.01
                until = shop.now + LEASE if way == "lease" else 1e9
            token = got[0][0]
            shop.waited += shop.now - start
        qty, version = shop.one("SELECT qty, version FROM stock")
        take = min(need, qty)                                   # the "decision" of the model: take what there is
        if take == 0:                                           # sold out: nothing to decide
            if way in ("lock", "lease"):
                shop.change("UPDATE stock SET owner=NULL")
            break
        shop.calls += 1
        yield think                                             # the model call: no transaction is open here

        if way == "none":
            ok = shop.change("UPDATE stock SET qty=?", qty - take)
        elif way == "lock":
            ok = shop.change("UPDATE stock SET qty=?, owner=NULL WHERE owner=?", qty - take, me)
        elif way == "lease":
            ok = shop.change("UPDATE stock SET qty=?, owner=NULL WHERE token=?", qty - take, token)
        elif way == "version":
            ok = shop.change("UPDATE stock SET qty=?, version=version+1 WHERE version=?", qty - take, version)
        elif way == "conditional":
            ok = shop.change("UPDATE stock SET qty=qty-? WHERE qty>=?", take, take)
        elif way == "serializable":
            ok = yield from short_transaction(shop, take)
        else:
            answer = []
            shop.inbox.append((take, answer))
            while not answer:
                yield 0.01
            ok = answer[0]
        if ok:
            shop.promised += take
            shop.end = shop.now
            return


def short_transaction(shop, take):
    """Read again and write, in one transaction. SQLite refuses the write if somebody changed the data after our read."""
    while True:
        db = shop.connect()
        try:
            db.execute("BEGIN")
            enough = db.execute("SELECT qty FROM stock").fetchone()[0] >= take
            yield 0.01                                          # the transaction takes a moment: others may be inside one too
            if enough:
                db.execute("UPDATE stock SET qty=qty-?", (take,))
            db.execute("COMMIT")
            return enough
        except sqlite3.OperationalError:                        # PostgreSQL says: SQLSTATE 40001, could not serialize access
            shop.retries += 1
        finally:
            db.close()


def writer(shop, busy):
    """The only one who writes, one request after the other."""
    while busy():
        if shop.inbox:
            take, answer = shop.inbox.pop(0)
            answer.append(shop.change("UPDATE stock SET qty=qty-? WHERE qty>=?", take, take))
        yield 0.01


def run(way, qty, agents):
    """agents: a list of (start second, units needed, seconds of thinking)"""
    with tempfile.TemporaryDirectory() as folder:
        shop, left = Shop(folder, qty), len(agents)
        line = [(start, i, agent(shop, way, f"agent {i + 1}", need, think)) for i, (start, need, think) in enumerate(agents)]
        if way == "queue":
            line.append((0.0, len(agents), writer(shop, lambda: left > 0)))
        heapq.heapify(line)
        while line:
            shop.now, i, who = heapq.heappop(line)
            try:
                heapq.heappush(line, (round(shop.now + next(who), 4), i, who))
            except StopIteration:
                left -= i < len(agents)
        stored = shop.one("SELECT qty FROM stock")[0]
        shop.db.close()
    return {"way": way, "promised": shop.promised, "stored": stored, "calls": shop.calls, "waited": round(shop.waited, 1),
            "end": round(shop.end, 1), "retries": shop.retries, "right": shop.promised + stored == qty}


if __name__ == "__main__":
    print("5 units. Agent 1 needs 3 (thinks 7.1 s), agent 2 needs 4 (starts at 0.4 s, thinks 9.4 s)\n")
    print(f"{'':14}{'promised':>9}{'stock says':>12}{'model calls':>13}{'blocked':>9}{'finished':>10}")
    story = [run(w, 5, [(0.0, 3, 7.1), (0.4, 4, 9.4)]) for w in WAYS]
    for r in story:
        print(f"{r['way']:14}{r['promised']:>9}{r['stored']:>12}{r['calls']:>13}{r['waited']:>7.1f} s{r['end']:>8.1f} s  {'' if r['right'] else '<- wrong'}")

    print("\nMany agents, each takes 1 unit, enough for everybody, 10 s of thinking, all start together\n")
    print(f"{'':14}" + "".join(f"{str(n) + ' agents':>20}" for n in (2, 4, 8)))
    crowd = {w: [run(w, 100, [(0.0, 1, 10.0)] * n) for n in range(1, 13)] for w in WAYS}
    for w in WAYS:
        cells = [crowd[w][n - 1] for n in (2, 4, 8)]
        print(f"{w:14}" + "".join(f"{c['end']:>7.0f} s, {c['calls']:>2} calls" + ("  " if c["right"] else " x") for c in cells))
    print("\nx = units are lost. Lock and lease: one after the other. Version: everybody thinks again after every conflict.")
    results.save("09k_six_mechanisms", {"think": 10, "story": story, "crowd": crowd})
