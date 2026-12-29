"""
Step 2b - Why does an output token cost more than an input token?

The same text, twice: first the model WRITES it, then we send exactly that text back and the model
READS it. Same tokens, same model, same computer. Only the direction changes.

Three measurements:
  1. the time to write N tokens and the time to read N tokens
  2. when every written token arrives (they come one by one)
  3. why they cannot come all together: change the first word, and everything after it changes

Run:  python step2_meter/02b_read_vs_write.py
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
from results import save  # noqa: E402

TOPICS = {50: "a lighthouse", 100: "a train journey", 200: "a school of robots", 400: "an old library"}
REPEATS = 3
SENTENCE = "What is a hash table? Answer in one sentence."
START = "My favorite animal is the"


def generate(prompt: str, n: int, **extra) -> dict:
    """The prompt goes in raw: exactly this text, no chat template around it."""
    return llm._json("POST", "/api/generate", {"model": llm.MODEL, "prompt": prompt, "raw": True, "stream": False,
                                               "options": {**llm.OPTIONS, "num_predict": n}, "keep_alive": "10m", **extra})


def middle(values: list[float]) -> float:
    return sorted(values)[len(values) // 2]


def write_then_read(n: int, topic: str) -> dict:
    writes, reads, text, count = [], [], "", 0
    for i in range(REPEATS):
        w = generate(f"A long story about {topic}, in many chapters.\n\nChapter 1\n\n", n)
        text = w["response"]
        writes.append(w["eval_duration"] / 1e9 / w["eval_count"] * n)
        new = f"{time.time_ns() % 1_000_003} copy {i}\n"   # a new first line, or the prefix cache (step 4) skips the reading
        r = generate(new + text, 1)                       # num_predict 1: read everything, write almost nothing
        count = r["prompt_eval_count"]
        reads.append(r["prompt_eval_duration"] / 1e9)
    return {"tokens": n, "read_tokens": count, "write_s": middle(writes), "read_s": middle(reads)}


def arrivals(question: str) -> dict:
    """Stream one answer and note the moment every piece arrives."""
    body = {"model": llm.MODEL, "messages": [{"role": "user", "content": question}], "stream": True,
            "options": llm.OPTIONS, "keep_alive": "10m"}
    pieces, start, last = [], time.perf_counter(), {}
    with llm._http("POST", f"{llm.host()}/api/chat", body) as r:
        for line in r:
            last = json.loads(line)
            piece = last.get("message", {}).get("content", "")
            if piece:
                pieces.append([piece, round(time.perf_counter() - start, 3)])
    return {"question": question, "pieces": pieces, "input": last["prompt_eval_count"], "output": last["eval_count"],
            "read_s": last["prompt_eval_duration"] / 1e9, "write_s": last["eval_duration"] / 1e9}


def branches(start: str, how_many: int = 4) -> dict:
    """The model's favourite next tokens, and what it writes after each one."""
    first = generate(start, 1, logprobs=True, top_logprobs=how_many)
    top = first["logprobs"][0]["top_logprobs"][:how_many]
    out = []
    for t in top:
        rest = generate(start + t["token"], 14)["response"].split("\n")[0]
        out.append({"token": t["token"], "percent": round(100 * 2.718281828 ** t["logprob"], 1), "rest": rest})
    return {"start": start, "options": out}


if __name__ == "__main__":
    print(llm.mode_banner(), "\n")
    if not llm.online():
        sys.exit("   This step measures time, so it needs the model. Start Ollama and run it again.")
    llm.warm_up()

    print("1. The same text: written by the model, then read by the model")
    print(f"   {'tokens':>7} {'write':>9} {'read':>9}   one written token = this many read tokens")
    rows = []
    for n, topic in TOPICS.items():
        row = write_then_read(n, topic)
        rows.append(row)
        ratio = (row["write_s"] / row["tokens"]) / (row["read_s"] / row["read_tokens"])
        print(f"   {n:7} {row['write_s']:8.1f}s {row['read_s']:8.1f}s   {ratio:.1f}")

    print("\n2. When does every token arrive?")
    live = arrivals(SENTENCE)
    gaps = [b[1] - a[1] for a, b in zip(live["pieces"], live["pieces"][1:])]
    print(f"   {SENTENCE}")
    print("   " + "".join(p for p, _ in live["pieces"]))
    print(f"   first token after {live['pieces'][0][1]:.2f}s, then one about every {1000 * middle(gaps):.0f} ms, {live['output']} in all")

    print("\n3. Why not all at once? The next word depends on the word before it")
    print(f"   {START} ...")
    tree = branches(START)
    for o in tree["options"]:
        print(f"   {o['percent']:5.1f}%  {o['token']!r:12} -> {o['rest']}")

    size = next((m["size"] for m in llm._json("GET", "/api/tags")["models"] if m["name"] == llm.MODEL), 0)
    save("02b_read_vs_write", {"rows": rows, "live": live, "tree": tree, "model_bytes": size})
