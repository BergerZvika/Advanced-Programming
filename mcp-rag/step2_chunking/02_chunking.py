"""
Step 2 - Chunking: cut documents into small pieces before embedding them.

Why not embed a whole document as one vector?
  * one vector for 20 topics is a blurry average of all of them,
  * we want to send the model the ONE paragraph that answers the question.

Strategy used here (see lib/rag_core.py -> chunk_document):
  1. split on '## ' headings  -> a chunk never mixes two topics,
  2. long sections -> windows of `max_words` words with `overlap` words repeated,
     so a sentence cut at a border still appears whole in one of the chunks.

Run:  python step2_chunking/02_chunking.py [max_words] [overlap]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from rag_core import chunk_document, load_documents  # noqa: E402

max_words = int(sys.argv[1]) if len(sys.argv) > 1 else 80
overlap = int(sys.argv[2]) if len(sys.argv) > 2 else 20

docs = load_documents()
text = docs["deadlines.md"]
chunks = chunk_document("deadlines.md", text, max_words, overlap)

print(f"deadlines.md: {len(text.split())} words -> {len(chunks)} chunks "
      f"(max_words={max_words}, overlap={overlap})\n")
for c in chunks:
    print(f"[{c.id}]  heading: {c.heading}  ({len(c.text.split())} words)")
    print("   ", c.text[:160] + ("..." if len(c.text) > 160 else ""), "\n")

total = sum(len(chunk_document(n, t, max_words, overlap)) for n, t in docs.items())
print(f"Whole handbook: {len(docs)} documents -> {total} chunks")
print("\nTry: python step2_chunking/02_chunking.py 15 5   (tiny chunks, see the overlap)")
