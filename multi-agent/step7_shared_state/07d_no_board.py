"""
Step 7d - The same team WITHOUT a board: every message goes to everybody, and stays in every context window.

Before an agent speaks, the model reads its whole window again. Turn 2 reads 1 message, turn 3 reads 2, turn 4 reads 3 ...
  one window                 grows in a straight line   (one more message per turn)
  everything the team reads  grows with the SQUARE      (0 + 1 + 2 + ... messages)

With a board, a turn reads two short entries, no matter how long the work already takes.
The agents are scripted. The sizes are examples: 300 tokens for a message, 60 for a board entry.

No model needed. Run:  python3 step7_shared_state/07d_no_board.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

MESSAGE, ENTRY, NEEDS = 300, 60, 2
TALK = [("A", "amounts: 12.50 and 12,50"), ("B", "parser skips bad lines"), ("C", "maybe it rounds wrong?"),
        ("A", "12,50 is the bad line!"), ("B", "tested: A is right"), ("C", "rounding is correct"),
        ("A", "so it is the parser"), ("B", "yes, I agree"), ("C", "I agree too"),
        ("A", "B, can you repair it?"), ("B", "yes, I start now"), ("C", "great, thank you")]

windows = {"A": [], "B": [], "C": []}          # the context window of every agent
steps, total, board_total = [], 0, 0
print(f"{'turn':>4}  {'who':3} {'reads again':>12} {'team, until now':>16} {'with a board':>13}   says")
for turn, (agent, text) in enumerate(TALK, 1):
    reads = len(windows[agent])                # the model has no memory: it reads the whole window again
    total += reads * MESSAGE
    board_total += NEEDS * ENTRY
    for window in windows.values():            # no board, so the message is copied into every window
        window.append((agent, text))
    steps.append({"who": agent, "text": text, "reads": reads, "total": total, "board": board_total})
    print(f"{turn:>4}  {agent:3} {reads * MESSAGE:>12,} {total:>16,} {board_total:>13,}   {text}")

assert windows["A"] == windows["B"] == windows["C"]
print(f"\nAll three windows now hold the same {len(TALK)} messages: {len(TALK) * MESSAGE:,} tokens, stored three times.")

print("\nTwice as many turns")
for turns in (12, 24, 48, 96):
    print(f"{turns:>4} turns   one window {turns * MESSAGE:>7,}   team reads {MESSAGE * turns * (turns - 1) // 2:>10,}   with a board {turns * NEEDS * ENTRY:>7,}")
results.save("07d_no_board", {"message": MESSAGE, "entry": ENTRY, "needs": NEEDS, "steps": steps})
