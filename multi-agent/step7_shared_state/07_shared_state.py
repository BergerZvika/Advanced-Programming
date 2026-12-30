"""
Step 7 - Shared state: how do agents know what the others did?

transcript  everybody reads every message           simple, and the cost explodes
board       a shared board; each agent reads only the sections it needs, and writes only its own
notes       a file of short facts that survives after the run (long-term memory)

No model needed. Run:  python3 step7_shared_state/07_shared_state.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

MESSAGE = 300          # tokens in one agent message
ENTRY = 60             # tokens in one short board entry


def transcript_tokens(agents: int, rounds: int) -> int:
    """Every turn re-reads everything said so far: 0 + 1 + 2 + ... messages."""
    turns = agents * rounds
    return MESSAGE * turns * (turns - 1) // 2


def board_tokens(agents: int, rounds: int, needs: int = 2) -> int:
    """Every turn reads only the sections it needs (at most as many as there are other agents)."""
    return ENTRY * agents * rounds * min(needs, agents - 1)


class Board:
    """Shared state with an owner per section. The rule is in the code, not in the prompt."""

    def __init__(self, owners: dict[str, str]):
        self.owners, self.sections, self.log = owners, {}, []

    def write(self, agent: str, section: str, text: str) -> None:
        if self.owners.get(section) != agent:
            self.log.append(f"REFUSED {agent} -> {section}")
            raise PermissionError(f"{agent} may not write '{section}' (owner: {self.owners.get(section)})")
        self.sections[section] = text
        self.log.append(f"{agent} wrote {section}")

    def read(self, *sections: str) -> dict:
        return {s: self.sections.get(s, "(empty)") for s in sections}


print("Tokens READ by a team, 3 rounds of work")
print(f"{'agents':>6} {'transcript':>11} {'board':>7} {'ratio':>6}")
rows = []
for n in (2, 3, 5, 8):
    t, b = transcript_tokens(n, 3), board_tokens(n, 3)
    rows.append({"agents": n, "transcript": t, "board": b})
    print(f"{n:>6} {t:>11,} {b:>7,} {t / b:>5.0f}x")

print("\nA board with owners")
board = Board({"plan": "lead", "code": "coder", "test_report": "tester"})
board.write("lead", "plan", "parse_line first, then total_by_category")
board.write("coder", "code", "parse_line v1")
board.write("tester", "test_report", "2 of 4 tests fail: comments are not skipped")
try:
    board.write("coder", "test_report", "all tests pass")          # the coder 'fixes' the report instead of the code
except PermissionError as e:
    print("  refused:", e)
print("  the coder reads:", board.read("plan", "test_report"))

print("\nWhat goes into long-term notes?")
for fact, keep, why in (("Amounts are stored in cents, never floats", True, "a decision every later agent needs"),
                        ("Run the tests with: python3 -m unittest", True, "short, stable, and expensive to rediscover"),
                        ("I am now opening parse_line.py", False, "true for one minute"),
                        ("Here is the full 400-line test log", False, "store it in a file, note only its path")):
    print(f"  {'KEEP' if keep else 'drop'}  {fact:46} {why}")
results.save("07_shared_state", rows)
