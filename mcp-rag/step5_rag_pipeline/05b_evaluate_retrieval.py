"""
Step 5b - Measure your retriever. "It looks fine" is not an evaluation.

We write test questions together with the document that contains the answer,
then measure hit@k = the fraction of questions where the right document is in
the top k results. Change chunk size, overlap, or the embedder, and re-run:
now you KNOW whether the change helped.

Run:  python step5_rag_pipeline/05b_evaluate_retrieval.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from rag_core import VectorIndex, load_documents  # noqa: E402

TESTS = [
    ("How many points do I lose per late day?", "deadlines.md"),
    ("What is the minimum grade in the exam to pass?", "grading.md"),
    ("How much is the final project worth?", "grading.md"),
    ("Where is the Moed A exam?", "exams.md"),
    ("Can I bring a calculator?", "exams.md"),
    ("When are Dr. Levi's office hours?", "office_hours.md"),
    ("Who is responsible for lab 9?", "office_hours.md"),
    ("How many students in a final project team?", "projects.md"),
    ("Is it allowed to use AI to write code?", "integrity.md"),
    ("pip says externally-managed-environment", "lab_setup.md"),
    ("How do I submit a lab?", "deadlines.md"),
    ("When is the test?", "exams.md"),          # synonym trap: "test" vs "exam"
]

docs = load_documents()
for max_words, overlap in ((8, 0), (15, 5), (80, 20)):   # tiny -> small -> section-sized
    index = VectorIndex.build(docs, max_words, overlap)
    print(f"\nchunks: max_words={max_words}, overlap={overlap} -> {len(index.chunks)} chunks")
    for k in (1, 3):
        hits = sum(any(h.chunk.doc == doc for h in index.search(q, k)) for q, doc in TESTS)
        print(f"  hit@{k} = {hits}/{len(TESTS)} = {hits / len(TESTS):.0%}")

index = VectorIndex.build(docs)
print("\nMisses at k=1 with the default settings:")
for q, doc in TESTS:
    top = index.search(q, 1)
    got = top[0].chunk.doc if top else "(nothing)"
    if got != doc:
        print(f"  {q!r}: expected {doc}, got {got}")
