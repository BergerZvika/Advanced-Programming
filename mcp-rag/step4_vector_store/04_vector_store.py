"""
Step 4 - A vector store: index every chunk once, search many times.

Indexing (offline, once):   chunks -> vectors -> matrix  (saved to index.json)
Searching (online, per question):
    query -> vector -> scores = matrix @ query_vector -> top-k chunks

Real vector databases (Chroma, pgvector, Qdrant, Pinecone ...) do the same thing,
plus approximate-nearest-neighbour tricks so it stays fast for millions of vectors.

Run:  python step4_vector_store/04_vector_store.py ["your question"]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from rag_core import VectorIndex, load_documents  # noqa: E402

INDEX_FILE = Path(__file__).with_name("index.json")

# 1. Build and save the index (in a real system this runs when documents change).
index = VectorIndex.build(load_documents())
index.save(INDEX_FILE)
print(f"Indexed {len(index.chunks)} chunks into a {index.matrix.shape[0]} x "
      f"{index.matrix.shape[1]} matrix -> {INDEX_FILE.name}")

# 2. Load it back (e.g. inside a server process) and search.
index = VectorIndex.load(INDEX_FILE)

questions = sys.argv[1:] or [
    "What do I need to pass the course?",
    "What can I bring to the exam?",
    "Who should I ask about lab 9?",
]
for q in questions:
    print(f"\nQ: {q}")
    for rank, hit in enumerate(index.search(q, k=3), 1):
        print(f"  #{rank}  score={hit.score:.3f}  {hit.chunk.id:20} ({hit.chunk.heading})")
        print(f"       {hit.chunk.text[:110]}...")
