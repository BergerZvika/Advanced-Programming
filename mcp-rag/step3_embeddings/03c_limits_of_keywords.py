"""
Step 3c - Where keyword vectors fail, and why real systems use neural embeddings.

TF-IDF only matches EXACT words. "test" and "exam" mean the same thing,
but they are different dimensions, so their similarity is 0.

A neural embedding model (Voyage AI, OpenAI, sentence-transformers, ...) maps text
to ~1000 dense dimensions learned from billions of sentences, so texts with the
same MEANING land close together, even with no shared word.

Swapping the embedder is the only change: chunking, the index and the prompt stay the same.

Run:  python step3_embeddings/03c_limits_of_keywords.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from rag_core import VectorIndex, load_documents  # noqa: E402

index = VectorIndex.build(load_documents())

for query in ("When is the final exam?", "When is the final test?"):
    print(f"\nQuery: {query}")
    hits = index.search(query, k=2)
    for h in hits:
        print(f"  {h.score:.2f}  {h.chunk.id:18} {h.chunk.heading}")
    if hits and hits[0].chunk.doc == "exams.md":
        print("  -> found exams.md: the word 'exam' appears in the query AND the chunk.")
    else:
        print("  -> missed exams.md! 'test' never appears in the handbook, so it scores 0.")

print("""
Fixes used in practice:
  1. Dense (neural) embeddings  -- capture meaning, not just spelling.
  2. Hybrid search              -- keyword score + dense score together.
  3. Query rewriting            -- ask the LLM to rephrase the question first.
""")
