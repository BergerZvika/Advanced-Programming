"""
Step 2 - The meter: read the bill of every request.

Every Ollama answer carries its own bill (prompt_eval_count, eval_count and two durations), and
every cloud API returns the same thing as "usage". Rule one of saving tokens: MEASURE, per call
and per task, before you change anything.

Two facts to see here:
  1. writing a token is much slower than reading one (locally) and 5x the price (cloud)
  2. the question is small; the answer and the "packaging" (chat template, system prompt) are not

Run:  python step2_meter/02_meter.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
import meter  # noqa: E402
from results import save  # noqa: E402

QUESTION = "What is a prompt cache in a language model API?"

if __name__ == "__main__":
    print(llm.mode_banner(), "\n")
    llm.warm_up()
    bill = meter.Meter()
    q_tokens = llm.count_tokens(QUESTION)
    print(f"   The question alone is {q_tokens} tokens: {QUESTION!r}\n")

    short = llm.ask(QUESTION + " Answer in one sentence.")
    bill.add("ask for one sentence", short.usage)
    long = llm.ask(QUESTION + " Explain in detail.", max_tokens=300)
    bill.add("ask for detail", long.usage)

    for name, r in [("one sentence", short), ("detail", long)]:
        u = r.usage
        print(f"   {name}: {u.input} tokens in ({u.input - q_tokens} of them are the chat template and instruction), "
              f"{u.output} tokens out")
        if u.read_s and u.write_s:
            print(f"      reading {u.input / u.read_s:6.1f} tokens/s, writing {u.output / u.write_s:5.1f} tokens/s")
    print()
    for model in meter.PRICES:
        print(bill.table(model, title=f"   priced as {model}:"))
        print()
    u = long.usage
    if u.read_s and u.write_s:
        ratio = (u.input / u.read_s) / (u.output / u.write_s)
        print(f"   Locally one output token took the time of {ratio:.0f} input tokens; in the cloud it costs 5 input tokens.")
    print("   Shorter ANSWERS are the cheapest saving there is: ask for them (step 8).")
    save("02_meter", {"question_tokens": q_tokens, "calls": [
        {"label": l.label, "input": l.usage.input, "output": l.usage.output, "read_s": l.usage.read_s,
         "write_s": l.usage.write_s} for l in bill.lines], "answers": [short.text, long.text]})
