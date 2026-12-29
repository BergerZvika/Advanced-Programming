"""
Step 9b - Write a summary of the history, and from then on read ONLY the summary.

One conversation of 10 turns. Then the same 8 new questions are asked in two ways:

  full      every turn sends the whole history again
  summary   one extra request: the model reads the history and writes a summary of it.
            Every later turn sends the summary and the messages after it, not the old messages.

Three of the new questions ask for a fact from the first message, so we also see what the summary kept.

Run:  python step9_compaction/09b_summary.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
import meter  # noqa: E402
from results import save  # noqa: E402

SYSTEM = {"role": "system", "content": "You are a teaching assistant for a programming course. Answer in two or three sentences."}
BEFORE = [
    "Hi! My team number is 17, our project is a chess engine in C++, and we submit it on 25 February.",
    "What is a unit test?",
    "What does git rebase do?",
    "What is a Docker image?",
    "What is a race condition?",
    "What is a hash map?",
    "What does CI mean?",
    "What is a memory leak?",
    "What is a design pattern?",
    "What is a REST API?",
]
AFTER = [   # (question, what a right answer must contain)
    ("What is my team number?", ["17"]),
    ("What is a deadlock?", []),
    ("What is our project?", ["chess"]),
    ("What is a binary search?", []),
    ("When do we submit?", ["25", "feb"]),
    ("What is a linked list?", []),
    ("What is a compiler?", []),
    ("What is a pointer?", []),
]
ASK = ("Write a summary of our conversation, so we can continue from it. First list the facts about me and my project: "
       "copy every name, number and date exactly. Then write one line about the topics we discussed.")


def turn(history: list[dict], question: str, bill: meter.Meter, label: str) -> str:
    history.append({"role": "user", "content": question})
    r = llm.chat(history, max_tokens=100)
    bill.add(label, r.usage)
    history.append({"role": "assistant", "content": r.text})
    return r.text


def go_on(history: list[dict], name: str) -> dict:
    """Ask the new questions on top of this history, and check the facts."""
    bill, right, answers = meter.Meter(), 0, []
    for i, (question, must) in enumerate(AFTER, len(BEFORE) + 1):
        text = turn(history, question, bill, f"{name}: turn {i}")
        ok = all(m in text.lower() for m in must) if must else None
        right += ok is True
        answers.append({"question": question, "answer": text, "ok": ok})
    t = bill.total
    return {"input": t.input, "output": t.output, "seconds": t.seconds, "dollars": bill.cost(), "right": right,
            "facts": sum(1 for _, m in AFTER if m), "per_turn": [line.usage.input for line in bill.lines], "answers": answers}


if __name__ == "__main__":
    print(llm.mode_banner(), "\n")
    llm.warm_up()
    start, history = meter.Meter(), [SYSTEM]
    for n, q in enumerate(BEFORE, 1):
        turn(history, q, start, f"turn {n}")

    full = go_on(list(history), "full")

    s = llm.chat(history + [{"role": "user", "content": ASK}], max_tokens=220)      # the one extra request
    short = [SYSTEM, {"role": "system", "content": "Summary of the conversation so far:\n" + s.text}]
    summary = go_on(short, "summary")

    write = {"input": s.usage.input, "output": s.usage.output, "seconds": s.usage.seconds, "text": s.text, "ask": ASK}
    print(f"   The conversation: {len(BEFORE)} turns. The summary request read {write['input']} tokens and wrote {write['output']}.\n")
    print("   " + s.text.replace("\n", "\n   ") + "\n")
    print(f"   {'turn':>4} {'whole history':>14} {'summary':>8}   question")
    for i, (a, b) in enumerate(zip(full["per_turn"], summary["per_turn"])):
        print(f"   {i + len(BEFORE) + 1:>4} {a:>14} {b:>8}   {AFTER[i][0]}")
    total = summary["input"] + write["input"]
    print(f"\n   input of the {len(AFTER)} new turns: whole history {full['input']}, summary {summary['input']}"
          f" (with the summary request {total}): {full['input'] / total:.1f}x fewer")
    print(f"   facts right: whole history {full['right']}/{full['facts']}, summary {summary['right']}/{summary['facts']}")
    save("09b_summary", {"before": [line.usage.input for line in start.lines], "write": write, "full": full, "summary": summary})
