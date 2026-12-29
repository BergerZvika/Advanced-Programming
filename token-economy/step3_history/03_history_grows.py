"""
Step 3 - A conversation sends EVERYTHING again, every turn.

The model has no memory between requests. A chat app (and every agent loop) sends the whole
history each time: turn 1 sends 1 message, turn 10 sends all 10 questions and 9 answers.
So input tokens per turn grow in a line, and the TOTAL grows like a triangle: 1+2+3+...+n.
Double the length of a conversation and you pay about four times as much.

What saves us: the PREFIX CACHE. Turn n starts with exactly the text of turn n-1, so Ollama
(and every cloud API with prompt caching) does not read that part again. Watch the "read s".

Run:  python step3_history/03_history_grows.py [turns]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
import meter  # noqa: E402
from results import save  # noqa: E402

QUESTIONS = [
    "In one sentence: what is a token?",
    "In one sentence: why does Hebrew text use more tokens than English?",
    "In one sentence: what is a context window?",
    "In one sentence: what is a system prompt?",
    "In one sentence: why are output tokens more expensive?",
    "In one sentence: what is prompt caching?",
    "In one sentence: what is a tool call?",
    "In one sentence: what is RAG?",
    "In one sentence: what does an agent loop do?",
    "In one sentence: what is a vector embedding?",
]

if __name__ == "__main__":
    turns = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    print(llm.mode_banner(), "\n")
    llm.warm_up()
    system = {"role": "system", "content": "You are a teaching assistant for a programming course. Be brief."}
    history = [system]
    rows, total, prev = [], 0, 0
    print(f"   {'turn':>4} {'messages':>9} {'input':>7} {'total input':>12} {'read s':>7} {'cache could reuse':>18}")
    for i, q in enumerate(QUESTIONS[:turns], 1):
        history.append({"role": "user", "content": q})
        r = llm.chat(history, max_tokens=60)
        history.append({"role": "assistant", "content": r.text})
        total += r.usage.input
        reusable = prev              # everything the previous request read and wrote is the start of this one
        rows.append({"turn": i, "messages": len(history) - 1, "input": r.usage.input, "output": r.usage.output,
                     "read_s": r.usage.read_s, "write_s": r.usage.write_s, "total_input": total, "reusable": reusable})
        print(f"   {i:>4} {len(history) - 2:>9} {r.usage.input:>7} {total:>12} {r.usage.read_s:>7.2f} {reusable:>18}")
        prev = r.usage.input + r.usage.output

    print("\n   The input per turn grows by about one question and one answer each time. The total is a triangle.")
    n, per_turn = len(rows), (rows[-1]["input"] - rows[0]["input"]) / max(1, len(rows) - 1)
    for t in (10, 50, 100):
        est = sum(rows[0]["input"] + per_turn * (k - 1) for k in range(1, t + 1))
        print(f"   {t:>3} turns: about {est:>10,.0f} input tokens in total  ({est / t:>7,.0f} per turn on average)")

    no_cache = sum(meter.dollars(llm.Usage(r["input"], r["output"])) for r in rows)
    with_cache = sum(meter.cached_dollars(llm.Usage(r["input"], r["output"]), r["reusable"]) for r in rows)
    print(f"\n   The same {n} turns on {meter.DEFAULT}: {meter.money(no_cache)} without caching, "
          f"{meter.money(with_cache)} with prompt caching")
    print(f"   (The cloud caches only prompts of at least {meter.CACHE_MIN} tokens: short turns pay full price.)")
    first = rows[0]["input"]
    long_rows = [(int(first + per_turn * (k - 1)), int(first + per_turn * (k - 2)) if k > 1 else 0) for k in range(1, 51)]
    nc = sum(meter.dollars(llm.Usage(i, 40)) for i, _ in long_rows)
    wc = sum(meter.cached_dollars(llm.Usage(i, 40), p) for i, p in long_rows)
    print(f"   Projected to 50 turns: {meter.money(nc)} without caching, {meter.money(wc)} with it ({nc / wc:.1f}x cheaper).")
    print("   Locally the cache shows up as time: the read seconds stay small although the input keeps growing.")
    save("03_history", rows)
