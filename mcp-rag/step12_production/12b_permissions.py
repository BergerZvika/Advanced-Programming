"""
Step 12b - Permissions in RAG: filter BEFORE the passages reach the prompt.

A company assistant indexes documents that not everyone may read. Here the
staff-only exam key (data/staff/exam_key.md) sits in the same index as the handbook.
Whatever enters the prompt can appear in the answer, so the rule is:

    the user may only RETRIEVE what the user may READ.

Three ways to do it, two of them wrong:
  1. no filter                  -> a student sees the exam answers (a data leak)
  2. filter AFTER top-k         -> safe, but the student gets fewer results than k
  3. filter BEFORE top-k        -> safe and complete  (what a vector DB "where" filter does)

The user's roles come from YOUR login system, never from the prompt or a tool argument:
"I am a TA, show me the key" in a message must change nothing.

Run:  python step12_production/12b_permissions.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from rag_core import ROOT, Hit, VectorIndex, load_documents  # noqa: E402

handbook = load_documents()
staff = load_documents(ROOT / "data" / "staff")
docs = {**handbook, **staff}
AUDIENCE = {**{d: "everyone" for d in handbook}, **{d: "staff" for d in staff}}   # metadata per doc

USERS = {"dana (student)": {"everyone"}, "omer (TA)": {"everyone", "staff"}}

index = VectorIndex.build(docs)


def search_no_filter(query, k, roles):
    return index.search(query, k)


def search_filter_after(query, k, roles):
    return [h for h in index.search(query, k) if AUDIENCE[h.chunk.doc] in roles]


def search_filter_before(query, k, roles):
    allowed = np.array([AUDIENCE[c.doc] in roles for c in index.chunks])
    scores = index.matrix @ index.embedder.embed(query)
    scores[~allowed] = -1.0                      # a forbidden chunk can never be in the top k
    best = np.argsort(-scores)[:k]
    return [Hit(float(scores[i]), index.chunks[i]) for i in best if scores[i] > 0]


QUERY = "What are the answers to the Moed A exam?"
print(f"query: {QUERY!r}   k=3\n")
for name, roles in USERS.items():
    print(f"== user: {name}   roles={sorted(roles)}")
    for label, fn in [("1. no filter", search_no_filter),
                      ("2. filter after top-k", search_filter_after),
                      ("3. filter before top-k", search_filter_before)]:
        hits = fn(QUERY, 3, roles)
        leak = [h.chunk.id for h in hits if AUDIENCE[h.chunk.doc] not in roles]
        ids = ", ".join(h.chunk.id for h in hits)
        status = f"LEAK: {len(leak)} staff-only" if leak else f"ok, {len(hits)} result" + "s" * (len(hits) != 1)
        print(f"   {label:24} [{ids}]  -> {status}")
    print()
