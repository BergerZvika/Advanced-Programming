"""
Step 9 - Long conversations: forget on purpose, but forget the RIGHT things.

Step 3 showed the history grows every turn. Four ways to keep it small, one test: a fact the
user says in the first message ("my team number is 17") is asked about at the end.

  full      send everything (the baseline: correct, and the most expensive)
  window    keep only the last 4 messages (cheap, and it forgets the fact)
  summary   when the history gets long, the MODEL writes a short summary of the old part
            (that summary is an extra call: it is on the bill too)
  pinned    keep the last 4 messages plus a short list of facts the APP saved on the way

Run:  python step9_compaction/09_compaction.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
import meter  # noqa: E402
from results import save  # noqa: E402

SYSTEM = {"role": "system", "content": "You are a teaching assistant for a programming course. Answer briefly."}
TURNS = [
    "Hi! My team number is 17 and our project is a chess engine in C++.",
    "In one sentence: what is a unit test?",
    "In one sentence: what does git rebase do?",
    "In one sentence: what is a Docker image?",
    "In one sentence: what is a race condition?",
    "In one sentence: what is a hash map?",
    "In one sentence: what does CI mean?",
    "What is my team number? Answer with the number only.",
]


def answer(strategy: str, bill: meter.Meter) -> str:
    history, summary, facts, last = [], "", [], ""
    for i, user in enumerate(TURNS, 1):
        if strategy == "pinned" and "team number is" in user:
            facts.append(user)                                  # the app keeps it, the model does not have to
        history.append({"role": "user", "content": user})
        if strategy == "summary" and len(history) > 6:
            old, history = history[:-2], history[-2:]
            text = "\n".join(f"{m['role']}: {m['content']}" for m in old)
            s = llm.ask(f"Earlier summary: {summary}\n{text}\n\nSummarize the conversation above in at most "
                        f"40 words. Keep names, numbers and facts about the user.", max_tokens=60)
            bill.add(f"{strategy}: summarize", s.usage)
            summary = s.text
        if strategy == "window":
            sent = [SYSTEM] + history[-4:]
        elif strategy == "pinned":
            sent = [SYSTEM, {"role": "system", "content": "Facts about the user: " + " ".join(facts)}] + history[-4:]
        elif strategy == "summary" and summary:
            sent = [SYSTEM, {"role": "system", "content": "Summary of the conversation so far: " + summary}] + history
        else:
            sent = [SYSTEM] + history
        r = llm.chat(sent, max_tokens=40)
        bill.add(f"{strategy}: turn {i}", r.usage)
        history.append({"role": "assistant", "content": r.text})
        last = r.text
    return last


if __name__ == "__main__":
    print(llm.mode_banner(), "\n")
    llm.warm_up()
    rows = []
    for strategy in ("full", "window", "summary", "pinned"):
        bill = meter.Meter()
        final = answer(strategy, bill)
        t = bill.total
        ok = "17" in final
        rows.append({"strategy": strategy, "input": t.input, "output": t.output, "seconds": t.seconds,
                     "calls": len(bill.lines), "dollars": bill.cost(), "correct": ok, "final": final,
                     "per_call": [l.usage.input for l in bill.lines]})
        print(f"   {strategy:8} {len(bill.lines):>2} calls  input {t.input:>5}  output {t.output:>4}  "
              f"{t.seconds:6.1f}s  {meter.money(bill.cost()):>10}   last answer: {final[:30]!r} "
              f"{'RIGHT' if ok else 'FORGOT'}")
    print("\n   With 8 turns the savings are small; with 100 turns 'full' grows like a triangle and the")
    print("   others stay flat. 'summary' costs extra calls and may drop a detail; 'pinned' is cheap and")
    print("   exact, but the app must know what to keep. Real agents combine them (and save files: memory).")
    save("09_compaction", rows)
