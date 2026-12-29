"""
Step 1a - What is a token, and why does the same meaning cost different amounts?

A model never sees letters. A TOKENIZER cuts the text into pieces from a fixed vocabulary
(llama3.2 has about 128,000 of them): common English words are one piece, rare words, numbers,
other alphabets and emoji are cut into many small pieces. Every price, every limit and every
second of a model is counted in these pieces.

We count with the real tokenizer of our local model (see llm.count_tokens).

Run:  python step1_tokens/01a_count_tokens.py ["your own text"]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
import meter  # noqa: E402
from results import save  # noqa: E402

SAMPLES = [
    ("English sentence", "Late work loses 5 points for every day it is late, up to a maximum of 3 days."),
    ("Same, in Hebrew", "עבודה שמוגשת באיחור מאבדת 5 נקודות על כל יום איחור, עד 3 ימים לכל היותר."),
    ("Python code", "def late_penalty(days: int) -> int:\n    return min(days, 3) * 5"),
    ("Pretty JSON", '{\n    "late_penalty": {\n        "points_per_day": 5,\n        "max_days": 3\n    }\n}'),
    ("Compact JSON", '{"late_penalty":{"points_per_day":5,"max_days":3}}'),
    ("A long number", "3.14159265358979323846264338327950288419716939937510"),
    ("A UUID", "7f3e9c2a-41b8-4d6e-9a0f-5c2b8e1d7a34"),
    ("Emoji", "🎉🎉🎉 great job 👍"),
    ("16 spaces of indentation", "                return x"),
]

if __name__ == "__main__":
    print(llm.mode_banner(), "\n")
    if len(sys.argv) > 1:
        SAMPLES = [("your text", " ".join(sys.argv[1:]))]
    price = meter.PRICES[meter.DEFAULT]["input"]
    rows = []
    print(f"   {'text':26} {'chars':>6} {'tokens':>7} {'chars/token':>12}   cost of 1M such inputs on {meter.DEFAULT}")
    for name, text in SAMPLES:
        n = llm.count_tokens(text)
        rows.append({"name": name, "text": text, "chars": len(text), "tokens": n})
        print(f"   {name:26} {len(text):>6} {n:>7} {len(text) / n:>12.1f}   {meter.money(n * price):>10}")
    save("01a_count_tokens", rows)
    if len(rows) > 2:
        en, he = rows[0]["tokens"], rows[1]["tokens"]
        print(f"\n   The Hebrew sentence says the same thing in {he / en:.1f}x the tokens: {he / en:.1f}x the price,")
        print("   the time and the share of the context window. Tokenizers are trained mostly on English.")
        print("   Pretty JSON pays for every space and newline; the compact form says the same for less.")
