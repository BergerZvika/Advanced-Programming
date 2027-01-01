"""
Step 7b - One board, step by step: what is on it, who reads what, and who may change what.

The board is a plain Python object, not a model. Every section has ONE owner, a short text and a version number.
An agent gets only the sections that it asks for, and the code refuses a write from anybody who is not the owner.
The agents are scripted, the board is real code.

No model needed. Run:  python3 step7_shared_state/07b_board.py
"""
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402


class Board:
    def __init__(self, owners: dict[str, str]):
        self.sections = {name: {"owner": owner, "version": 0, "text": ""} for name, owner in owners.items()}

    def write(self, agent: str, name: str, text: str) -> None:
        section = self.sections[name]
        if section["owner"] != agent:
            raise PermissionError(f"{agent} may not write '{name}' (owner: {section['owner']})")
        section["text"] = text                     # replaces the old text, so the board stays short
        section["version"] += 1

    def read(self, *names: str) -> dict[str, str]:
        return {name: self.sections[name]["text"] for name in names}


board = Board({"plan": "lead", "decisions": "lead", "code": "coder", "test_report": "tester"})
steps = []


def write(agent: str, name: str, text: str, why: str) -> None:
    try:
        board.write(agent, name, text)
        error = ""
    except PermissionError as e:
        error = str(e)
    steps.append({"who": agent, "act": "refused" if error else "write", "on": [name], "why": why, "error": error,
                  "code": f'board.write("{agent}", "{name}",\n            "{text}")', "board": copy.deepcopy(board.sections)})
    print(f"{agent:7} {'REFUSED' if error else 'writes':8} {name:22} {error or text}")


def read(agent: str, *names: str, why: str) -> None:
    board.read(*names)
    steps.append({"who": agent, "act": "read", "on": list(names), "why": why, "error": "",
                  "code": "board.read(" + ", ".join(f'"{n}"' for n in names) + ")", "board": copy.deepcopy(board.sections)})
    print(f"{agent:7} {'reads':8} {' + '.join(names):22} {why}")


write("lead", "plan", "now: parse_line. next: total_by_category", "The lead says what happens now, and what comes after.")
write("lead", "decisions", "amounts are in cents, never floats", "A decision that everybody needs. Without it, every agent guesses for itself.")
read("coder", "plan", "decisions", why="The coder asks for two sections. It does not get the rest.")
write("coder", "code", "parse_line is in parser.py", "Only the place of the code, not the code itself. Who needs it opens the file.")
read("tester", "decisions", "code", why="The tester needs to know what to test, and what is correct.")
write("tester", "test_report", "code v1: 2 of 4 tests fail, comments are not skipped", "The result in one line, and for which version it is true.")
write("coder", "test_report", "all tests pass", "The coder tries to repair the report and not the code. It is not the owner, so the program says no.")
read("coder", "test_report", why="So it reads the report, and now it knows what is wrong.")
write("coder", "code", "parse_line is in parser.py, comments are skipped", "The new text replaces the old one, and the version goes from 1 to 2.")
read("tester", "code", why="The tester sees version 2. Its report was about version 1, so it tests again.")
write("tester", "test_report", "code v2: 4 of 4 tests pass", "The old report is gone. Nobody can read a result that is no longer true.")
read("lead", "test_report", why="One line is enough for the lead. It never saw the code or the long test log.")
write("lead", "plan", "done: parse_line. now: total_by_category", "The plan moves on, and the next round starts.")
results.save("07b_board", steps)
