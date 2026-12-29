"""
The tools of step 12a: a tiny made-up CI server for 12 student team repositories.

    list_repos()      -> ["team-01", ..., "team-12"]
    get_ci(repo)      -> {"repo", "status", "duration_s", "log": [25 lines]}

The data is the same every run, so the right answer is known: 4 repos failed, each with one failing test.
"""
import random

REPOS = [f"team-{i:02d}" for i in range(1, 13)]
FAILED = {"team-03": "test_parser.py::test_empty_file", "team-07": "test_bank.py::test_transfer_negative",
          "team-08": "test_cache.py::test_eviction_order", "team-11": "test_graph.py::test_shortest_path_cycle"}


def list_repos() -> list[str]:
    """The names of all team repositories."""
    return list(REPOS)


def get_ci(repo: str) -> dict:
    """The latest CI run of one repository: status ('passed' or 'failed'), duration and the full log."""
    if repo not in REPOS:
        return {"error": f"no repository named {repo!r}; call list_repos() for the names"}
    rnd = random.Random(repo)
    tests = [f"tests/test_{w}.py::test_{v}" for w, v in
             [("parser", "basic"), ("parser", "unicode"), ("bank", "deposit"), ("bank", "overdraft"), ("cache", "hit"),
              ("cache", "ttl"), ("graph", "bfs"), ("graph", "dfs"), ("cli", "help"), ("cli", "version")]]
    log = [f"[ci] {repo}: checkout ok (commit {rnd.randrange(16**7):07x})", "[ci] python 3.12.3, pytest 8.3.4",
           "[ci] installing requirements ... done in 14.2s"]
    for t in rnd.sample(tests, 8):
        log.append(f"{t} PASSED  [{rnd.randint(1, 99):3d}%]")
    if repo in FAILED:
        log.append(f"tests/{FAILED[repo]} FAILED")
    log += ["[ci] coverage: " + f"{rnd.randint(61, 94)}%", "[ci] lint: 0 errors, " + f"{rnd.randint(0, 9)} warnings"]
    while len(log) < 23:
        log.append(f"[ci] cache restore key=pip-{rnd.randrange(16**8):08x} hit")
    status = "failed" if repo in FAILED else "passed"
    log += [f"========== {'1 failed, ' if status == 'failed' else ''}{8} passed in {rnd.uniform(3, 30):.2f}s ==========",
            f"[ci] result: {status.upper()}"]
    return {"repo": repo, "status": status, "duration_s": round(rnd.uniform(40, 200), 1), "log": log}
