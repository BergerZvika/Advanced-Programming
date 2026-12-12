"""
Step 3a - Turning text into numbers: bag of words.

A computer cannot compare meanings, but it can compare lists of numbers.
Bag of words: build a vocabulary of every word, then represent each text
by counting how often every vocabulary word appears in it.

Run:  python step3_embeddings/03a_bag_of_words.py
"""
import re

texts = [
    "late work loses points",
    "the exam is closed book",
    "late submission loses five points per day",
]


def words(t):
    return re.findall(r"[a-z]+", t.lower())


vocab = sorted({w for t in texts for w in words(t)})
print("Vocabulary (one dimension per word):")
print(" ", vocab, "\n")

for t in texts:
    vec = [words(t).count(w) for w in vocab]
    print(f"{t!r:48}\n  -> {vec}\n")

print("Texts that share words get similar vectors (look at sentence 1 vs 3).")
print("Problem: 'the' counts as much as 'late'. Step 3b fixes that with TF-IDF.")
