"""
Step 3b - TF-IDF weights and cosine similarity.

TF  (term frequency)          : how often a word appears in this text.
IDF (inverse document freq.)  : log((1+N)/(1+df)) + 1 -- a word that appears in
                                every document (like "course") gets a low weight,
                                a rare word (like "grace") gets a high weight.
Cosine similarity             : the angle between two vectors.
                                1.0 = same direction, 0.0 = nothing in common.

Run:  python step3_embeddings/03b_tfidf_and_cosine.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from rag_core import TfidfEmbedder, cosine, tokenize  # noqa: E402

sentences = [
    "Late work loses 5 points for every day it is late.",
    "The exam is closed-book; bring one A4 page of notes.",
    "Each student has 4 grace days for labs.",
    "Teams of 2 or 3 students build the final project.",
]
query = "What is the penalty for submitting late?"

print("Tokenizing removes stopwords and plural 's':")
print(" ", query, "->", tokenize(query), "\n")

emb = TfidfEmbedder().fit(sentences)
print(f"Vocabulary size = vector length = {len(emb.vocab)}")
print("Some IDF weights (higher = rarer = more informative):")
for w in ("late", "student", "exam", "grace"):
    print(f"  {w:8} idf = {emb.idf[emb.vocab[w]]:.2f}")

q = emb.embed(query)
print(f"\nQuery: {query!r}")
print("Non-zero entries of the query vector:",
      {w: round(float(q[i]), 2) for w, i in emb.vocab.items() if q[i]})
print("\nCosine similarity between the query and each sentence:")
for s in sentences:
    print(f"  {cosine(q, emb.embed(s)):.3f}  {s}")

# The similarity matrix: every sentence against every sentence.
m = np.vstack([emb.embed(s) for s in sentences])
print("\nSentence-to-sentence similarity matrix:")
print(np.round(m @ m.T, 2))
