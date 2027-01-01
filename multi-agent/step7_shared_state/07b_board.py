"""
Step 7b - One board, step by step: what is on it, who reads what, and who may change what.

The board is a plain Python object, not a model. Every section has ONE owner, a short text and a version number.
An agent gets only the sections that it asks for, and the code refuses a write from anybody who is not the owner.
The agents are scripted, the board is real code.

Two teams use the same kind of board:
  centralized    an orchestrator writes the plan, a coder and a tester do the work
  decentralized  A, B and C are equal. Each one has its own section, reads the others, and votes. Plain code counts the votes.

No model needed. Run:  python3 step7_shared_state/07b_board.py
"""
import copy
import re
import sys
from collections import Counter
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


print("CENTRALIZED: an orchestrator, a coder and a tester")
board = Board({"plan": "orchestrator", "decisions": "orchestrator", "code": "coder", "test_report": "tester"})
steps = []


def write(agent: str, name: str, text: str, why: str) -> None:
    try:
        board.write(agent, name, text)
        error = ""
    except PermissionError as e:
        error = str(e)
    steps.append({"who": agent, "act": "refused" if error else "write", "on": [name], "why": why, "error": error,
                  "code": f'board.write("{agent}", "{name}",\n            "{text}")', "board": copy.deepcopy(board.sections)})
    print(f"{agent:12} {'REFUSED' if error else 'writes':8} {name:22} {error or text}")


def read(agent: str, *names: str, why: str) -> None:
    board.read(*names)
    steps.append({"who": agent, "act": "read", "on": list(names), "why": why, "error": "",
                  "code": "board.read(" + ", ".join(f'"{n}"' for n in names) + ")", "board": copy.deepcopy(board.sections)})
    print(f"{agent:12} {'reads':8} {' + '.join(names):22} {why}")


write("orchestrator", "plan", "now: parse_line. next: total_by_category", "The orchestrator says what happens now, and what comes after.")
write("orchestrator", "decisions", "amounts are in cents, never floats", "A decision that everybody needs. Without it, every agent guesses for itself.")
read("coder", "plan", "decisions", why="The coder asks for two sections. It does not get the rest.")
write("coder", "code", "parse_line is in parser.py", "Only the place of the code, not the code itself. Who needs it opens the file.")
read("tester", "decisions", "code", why="The tester needs to know what to test, and what is correct.")
write("tester", "test_report", "code v1: 2 of 4 tests fail, comments are not skipped", "The result in one line, and for which version it is true.")
write("coder", "test_report", "all tests pass", "The coder tries to repair the report and not the code. It is not the owner, so the program says no.")
read("coder", "test_report", why="So it reads the report, and now it knows what is wrong.")
write("coder", "code", "parse_line is in parser.py, comments are skipped", "The new text replaces the old one, and the version goes from 1 to 2.")
read("tester", "code", why="The tester sees version 2. Its report was about version 1, so it tests again.")
write("tester", "test_report", "code v2: 4 of 4 tests pass", "The old report is gone. Nobody can read a result that is no longer true.")
read("orchestrator", "test_report", why="One line is enough for the orchestrator. It never saw the code or the long test log.")
write("orchestrator", "plan", "done: parse_line. now: total_by_category", "The plan moves on, and the next round starts.")
central = steps

print("\nDECENTRALIZED: nobody is the boss. Question: why is the total of the report too small?")
board = Board({"A": "A", "B": "B", "C": "C", "decision": "count"})
steps = []


def count_votes() -> str:
    """No model: read the last vote of every agent, and count."""
    votes = Counter(re.search(r"vote: (\w+)", text).group(1) for text in board.read("A", "B", "C").values())
    winner, n = votes.most_common(1)[0]
    return f"{winner} has {n} of {sum(votes.values())} votes" if n * 2 > sum(votes.values()) else "no majority yet"


write("A", "A", "data.csv has amounts like 12.50 and like 12,50. vote: data", "Each agent looks at another file. A looks at the data, and writes what it found in its own section.")
write("B", "B", "parser.py skips a line that it cannot read, without an error. vote: parser", "B works at the same time, on the parser. It does not ask anybody for permission.")
write("C", "C", "report.py adds the lines. maybe it rounds wrong? vote: report", "C has only a guess. Three agents, three different votes.")
read("A", "B", "C", why="A reads what the others found. No message was sent: the notes wait on the board.")
write("A", "A", "12,50 cannot be read, so the parser skips it: 3 of 40 lines. vote: parser", "A puts two facts together: its own, and the one from B. Alone, neither of them could see the reason.")
read("B", "A", "C", why="B reads the new text of A, not the old one.")
write("B", "B", "tested: parse('12,50') gives nothing. vote: parser", "B checks the idea of A with a test. Now there is a proof on the board, not only an opinion.")
write("C", "decision", "the rounding is wrong", "C tries to decide for everybody. In this team nobody may do that, so the program says no.")
read("C", "A", "B", why="So C reads the board like everybody else, and finds the proof of B.")
write("C", "C", "the rounding is correct, I checked. vote: parser", "C changes its mind because of a proof, not because the others are more.")
# the last step: the vote counter was switched off until now. It reads the three notes, counts, and writes the decision
print(f"{'count':12} {'reads':8} {'A + B + C':22} the last step: switched on, it reads the last vote in every note")
write("count", "decision", count_votes(), "Until now it was switched off. It is not an agent, only a few lines of code: it reads the last vote in every note, "
      "counts, and writes the result. No boss was needed, and everybody can read the decision.")
steps[-1]["reads"] = ["A", "B", "C"]
steps[-1]["code"] = 'votes = board.read("A", "B", "C")\n' + steps[-1]["code"]

results.save("07b_board", {"decentralized": steps, "centralized": central})
