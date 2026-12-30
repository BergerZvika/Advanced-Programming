"""
Step 10 - How teams fail, and the few lines of code that notice.

loop           the same action with the same arguments, again and again
ping-pong      two agents hand the task back and forth
false done     "all tests pass", and they do not
error spread   every step is 95% right; ten steps in a row are not

The agents here are scripted, so every failure happens every time.
No model needed. Run:  python3 step10_failures/10_failures.py
"""
from collections import Counter
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402
from team import failures, passed, run_tests  # noqa: E402


def find_loop(actions: list[tuple], limit: int = 3) -> str | None:
    action, n = Counter(actions).most_common(1)[0]
    return f"{action} repeated {n} times" if n >= limit else None


def find_ping_pong(handoffs: list[str], limit: int = 4) -> str | None:
    """A B A B A B: the last 'limit' handoffs use only two agents, and nothing else happened."""
    last = handoffs[-limit:]
    return f"{last[0]} <-> {last[1]}, {limit} handoffs without progress" if len(last) == limit and len(set(last)) == 2 \
        and all(a != b for a, b in zip(last, last[1:])) else None


def check_done(claim: str, code: str, tests: list) -> str | None:
    """Never ask an agent whether it is done. Look at the world."""
    rows = run_tests(code, tests)
    return None if passed(rows) else f"claimed '{claim}', but {failures(rows)}"


found = {
    "loop": find_loop([("read", "parser.py"), ("run_tests", ""), ("read", "parser.py"), ("run_tests", ""), ("read", "parser.py"), ("run_tests", "")]),
    "ping-pong": find_ping_pong(["lead", "coder", "tester", "coder", "tester", "coder"]),
    "false done": check_done("all tests pass", "def add(a, b):\n    return a - b", [["add(2, 0)", "2"], ["add(2, 2)", "4"]]),
}
for name, what in found.items():
    print(f"{name:11} {what}")
print("\nnormal work gives no alarm:", find_loop([("read", "a.py"), ("read", "b.py"), ("run_tests", "")]),
      find_ping_pong(["lead", "coder", "tester", "lead"]), check_done("done", "def add(a, b):\n    return a + b", [["add(2, 2)", "4"]]))

print("\nerror spread: the chance that a whole chain is right, if errors are independent")
print("steps      " + "".join(f"{n:>6}" for n in (1, 3, 5, 10, 20)))
table = {}
for p in (0.99, 0.95, 0.90):
    table[str(p)] = [round(p ** n, 3) for n in range(1, 21)]
    print(f"{p:.0%} each   " + "".join(f"{p ** n:>6.0%}" for n in (1, 3, 5, 10, 20)))
print("A check after every step stops the error where it happens. That is why step 3 runs tests.")
results.save("10_failures", {"found": found, "chain": table})
