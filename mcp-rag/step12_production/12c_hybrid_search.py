"""
Step 12c - Hybrid search: keywords AND meaning, fused with Reciprocal Rank Fusion.

Real systems run two retrievers and merge their rankings:
  * keyword search (BM25): exact names, numbers, codes - "Moed A", "lab 9", "-32601"
  * semantic search (dense embeddings): meaning - "test" finds "exam"

BM25 below is the real formula (the classic keyword ranker of search engines).
The semantic retriever uses REAL neural embeddings from Ollama (nomic-embed-text).
Without Ollama it falls back to a toy stand-in: every word becomes a broad topic
("test" -> EXAM) and names and numbers are dropped. The fusion is the same either way.

Reciprocal Rank Fusion (RRF): every retriever votes 1 / (60 + rank) for each chunk.
It uses only ranks, so the two kinds of score never need to be on the same scale.

Run:  python step12_production/12c_hybrid_search.py ["your question"]
"""
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
from rag_core import TfidfEmbedder, VectorIndex, load_documents, tokenize  # noqa: E402


docs = load_documents()
index = VectorIndex.build(docs)
texts = [f"{c.heading}. {c.text}" for c in index.chunks]


# ------------------------------------------------------------------ BM25 (keyword)
class BM25:
    def __init__(self, texts, k1=1.5, b=0.75):
        self.docs = [Counter(tokenize(t)) for t in texts]
        self.len = [sum(d.values()) for d in self.docs]
        self.avg = sum(self.len) / len(self.len)
        n, df = len(texts), Counter(w for d in self.docs for w in d)
        self.idf = {w: math.log(1 + (n - f + 0.5) / (f + 0.5)) for w, f in df.items()}
        self.k1, self.b = k1, b

    def scores(self, query):
        q = tokenize(query)
        out = []
        for d, n in zip(self.docs, self.len):
            s = 0.0
            for w in q:
                tf = d.get(w, 0)                 # term frequency, saturated by k1, normalised by length
                s += self.idf.get(w, 0) * tf * (self.k1 + 1) / (tf + self.k1 * (1 - self.b + self.b * n / self.avg))
            out.append(s)
        return out


# ------------------------------------------------- "semantic" (a toy stand-in)
# A neural embedding captures MEANING: "test", "quiz" and "exam" land close together.
# It is also fuzzy about exact names, numbers and codes. Our toy copies both traits:
# every word is mapped to a broad topic, and words with no topic (names, numbers) are dropped.
TOPICS = {
    "EXAM": "exam test quiz moed",
    "GRADE": "grade score mark pass fail point percent worth weight",
    "TIME": "late due deadline day date when thursday sunday monday wednesday january february march april december hour time",
    "SUBMIT": "submit submission push tag pipeline git gitlab hand",
    "STAFF": "lecturer teacher professor ta assistant staff office responsible forum email",
    "PLACE": "room hall building where zoom",
    "HONESTY": "integrity cheat cheating plagiarism copy ai claude oral explain",
    "PROJECT": "project team teammate demo deliverable",
    "SETUP": "install pip python venv environment docker node setup error",
    "BRING": "bring allowed calculator laptop phone note book",
    "LAB": "lab homework assignment exercise",
}
TOPIC_OF = {w: t for t, words in TOPICS.items() for w in words.split()}


def to_topics(text):
    return " ".join(TOPIC_OF[w] for w in tokenize(text) if w in TOPIC_OF)


NEURAL = llm.embeddings_online()
if NEURAL:          # real embeddings: one 768-number vector per chunk, normalised -> dot = cosine
    sem_matrix = np.array(llm.embed([f"search_document: {t}" for t in texts]))
    sem_matrix /= np.linalg.norm(sem_matrix, axis=1, keepdims=True)
else:               # the toy: the same chunks, embedded as topics
    sem_embedder = TfidfEmbedder().fit([to_topics(t) for t in texts])
    sem_matrix = np.vstack([sem_embedder.embed(to_topics(t)) for t in texts])
bm25 = BM25(texts)


def rank(scores):
    order = sorted(range(len(scores)), key=lambda i: -scores[i])
    return [i for i in order if scores[i] > 0]


def keyword_rank(q):
    return rank(bm25.scores(q))


def semantic_rank(q):
    if NEURAL:
        v = np.array(llm.embed([f"search_query: {q}"])[0])
        return rank(list(sem_matrix @ (v / np.linalg.norm(v))))
    return rank(list(sem_matrix @ sem_embedder.embed(to_topics(q))))


def hybrid_rank(q, c=60):
    fused = Counter()
    for ranking in (keyword_rank(q), semantic_rank(q)):
        for r, i in enumerate(ranking):
            fused[i] += 1 / (c + r + 1)          # Reciprocal Rank Fusion
    return [i for i, _ in fused.most_common()]


SEM = "semantic (nomic)" if NEURAL else "semantic (toy)"
RETRIEVERS = {"keyword (BM25)": keyword_rank, SEM: semantic_rank, "hybrid (RRF)": hybrid_rank}


def show(q):
    print(f"query: {q!r}")
    for name, fn in RETRIEVERS.items():
        top = [index.chunks[i].id for i in fn(q)[:3]]
        print(f"   {name:17} {', '.join(top) or '(nothing)'}")
    print()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        show(" ".join(sys.argv[1:]))
        sys.exit()
    for q in ["Who is Yael Mizrahi?", "Is plagiarism punished?", "When is the test?"]:
        show(q)
    tests = [("When is the test?", "exams.md"),                       # synonyms ...
             ("What score do I need on the quiz to pass?", "grading.md"),
             ("Is plagiarism punished?", "integrity.md"),
             ("When is the homework due?", "deadlines.md"),
             ("Who is Yael Mizrahi?", "office_hours.md"),             # ... names and numbers
             ("When is Dr. Levi available?", "office_hours.md"),
             ("Where is hall 105?", "exams.md"),
             ("How many points do I lose per late day?", "deadlines.md")]
    print(f"hit@1 on {len(tests)} questions (4 with synonyms, 4 with names or numbers):")
    for name, fn in RETRIEVERS.items():
        hits = sum(bool(r := fn(q)) and index.chunks[r[0]].doc == doc for q, doc in tests)
        print(f"   {name:17} {hits}/{len(tests)}")
    print("\nHybrid is not perfect either: the next step is a RERANKER, a model that reads the\n"
          "top ~20 candidates together with the question and sorts them again.")
