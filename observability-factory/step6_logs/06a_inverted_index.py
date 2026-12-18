"""
Step 6a - why Elasticsearch is fast: the inverted index, by hand.

grep reads every line for every question. An inverted index is built once, while the lines come in:
word -> the numbers of the lines that contain it. A search is then a few lookups.

Run:  python step6_logs/06a_inverted_index.py
"""
import math
import re
from collections import Counter, defaultdict

LINES = ["order 51 accepted, total 3900",
         "order 52 accepted, total 700",
         "POST /orders failed: ZeroDivisionError: division by zero",
         "order 51 paid",
         "payment failed on attempt 1, will retry: BankTimeout: no answer from the bank",
         "order 52 paid",
         "POST /orders failed: ZeroDivisionError: division by zero"]


def analyze(text):                              # what a "text" field goes through; a "keyword" field stays whole
    return re.findall(r"[a-z0-9]+", text.lower())


index = defaultdict(Counter)                    # word -> {line number: how often}
for n, line in enumerate(LINES):
    for word in analyze(line):
        index[word][n] += 1
for word in ("order", "failed", "zerodivisionerror", "paid"):
    print(f"{word:18} -> lines {sorted(index[word])}")


def search(query):
    """Every word must appear. Rare words count more (a simple form of the BM25 score)."""
    words = analyze(query)
    hits = set.intersection(*(set(index[w]) for w in words))
    score = {n: sum(index[w][n] * math.log(1 + len(LINES) / len(index[w])) for w in words) for n in hits}
    return sorted(score.items(), key=lambda x: -x[1])


for query in ("failed", "failed bank"):
    print(f"\nsearch {query!r}")
    for n, score in search(query):
        print(f"  {score:.2f}  line {n}: {LINES[n]}")
