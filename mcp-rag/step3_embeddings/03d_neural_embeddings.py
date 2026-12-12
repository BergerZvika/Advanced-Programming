"""
Step 3d - Real (neural) embeddings from a local model: they understand MEANING.

TF-IDF gives "When is the test?" and the exam passage a similarity of 0: they share
no word. A neural embedding model (here nomic-embed-text, run by Ollama) was trained on
huge amounts of text so that texts with similar MEANING get vectors that point the same
way - "test" lands next to "exam".

    POST /api/embed  {"model": "nomic-embed-text", "input": ["text 1", "text 2", ...]}
    -> {"embeddings": [[0.01, -0.03, ...768 numbers...], ...]}

nomic-embed-text expects a short task prefix: "search_query: " for questions and
"search_document: " for the passages we index. (Other models have other conventions -
read the model card.)

Run:  python step3_embeddings/03d_neural_embeddings.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
from rag_core import TfidfEmbedder, cosine  # noqa: E402

QUERY = "When is the test?"
PASSAGES = {
    "exam dates": "Final Exam. Moed A: 10 March 2027, 09:00, in the Kaplan building, hall 201.",
    "late work": "Late work loses 5 points for every day it is late, up to a maximum of 3 days.",
    "unit tests": "The project must include unit tests with at least 70% line coverage.",
}

tfidf = TfidfEmbedder().fit([QUERY, *PASSAGES.values()])
q_tfidf = tfidf.embed(QUERY)

print(f"query: {QUERY!r}\n")
if llm.embeddings_online():
    vecs = np.array(llm.embed([f"search_query: {QUERY}"] + [f"search_document: {t}" for t in PASSAGES.values()]))
    print(f"[{llm.EMBED_MODEL}: {vecs.shape[1]} numbers per text]\n")
    q_neural, p_neural = vecs[0], vecs[1:]
else:
    print("[offline: Ollama or nomic-embed-text not available - only TF-IDF is shown]\n")
    p_neural = None

print(f"{'passage':12} {'TF-IDF':>8} {'neural':>8}")
for i, (name, text) in enumerate(PASSAGES.items()):
    neural = f"{cosine(q_neural, p_neural[i]):8.3f}" if p_neural is not None else "       -"
    print(f"{name:12} {cosine(q_tfidf, tfidf.embed(text)):8.3f} {neural}")

print("\nTF-IDF only sees the shared word 'test' (in 'unit tests'), so it picks the wrong passage.")
print("The neural model ranks the exam passage first: it knows a test and an exam are the same idea.")
print("Neural scores are never exactly 0 - every text is a little similar to every other text.")
