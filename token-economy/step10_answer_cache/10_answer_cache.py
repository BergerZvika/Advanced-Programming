"""
Step 10 - The cheapest request is the one you never send: cache ANSWERS.

Students ask the same things again and again. Two caches in front of the model:
  exact     the same question (after lower-case and removing punctuation) -> the saved answer
  semantic  a question whose EMBEDDING is close enough to a saved one -> its answer
            (catches paraphrases, and is dangerous: "Moed A" and "Moed B" look almost the same)

Every question has a label (what it really asks), so we can count WRONG cache hits.

Run:  python step10_answer_cache/10_answer_cache.py
"""
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
import meter  # noqa: E402
from results import save  # noqa: E402
from search import Index, rag_prompt  # noqa: E402

STREAM = [   # (question, what it really asks)
    ("How many points do I lose per late day?", "late"),
    ("Where is the Moed A exam?", "roomA"),
    ("how many points do i lose per late day", "late"),
    ("What is the penalty for each day I am late?", "late"),
    ("Where is the Moed B exam?", "roomB"),
    ("Where is Moed A?", "roomA"),
    ("Can I bring a calculator to the exam?", "calc"),
    ("Are calculators allowed in the exam?", "calc"),
    ("How many points do I lose per late day?", "late"),
    ("When is Moed B?", "dateB"),
    ("When is Moed A?", "dateA"),
    ("can I bring a calculator to the exam", "calc"),
]


def normal(q: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", q.lower()))


def cos(a, b):
    return sum(x * y for x, y in zip(a, b)) / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


if __name__ == "__main__":
    print(llm.mode_banner(), "\n")
    llm.warm_up()
    index = Index()
    answered = {}                       # each different question is sent to the model at most once
    for q, _ in STREAM:
        if q not in answered:
            answered[q] = llm.ask(rag_prompt(q, index.search(q, 2)), max_tokens=40)
    vec = dict(zip([q for q, _ in STREAM], llm.embed([q for q, _ in STREAM]))) if llm.embeddings_online() else {}
    if not vec:
        print("   (no embedding model: the semantic cache is skipped. ollama pull nomic-embed-text)\n")

    def run(name, lookup):
        cache, calls, wrong, use, log = [], 0, 0, llm.Usage(), []
        for q, label in STREAM:
            hit = lookup(q, cache)
            if hit:
                if hit[1] != label:
                    wrong += 1
                log.append((q, "HIT " + ("WRONG" if hit[1] != label else "ok"), hit[0]))
            else:
                calls += 1
                use = use + answered[q].usage
                cache.append((q, label))
                log.append((q, "model", ""))
        return {"cache": name, "calls": calls, "wrong": wrong, "input": use.input, "output": use.output,
                "seconds": use.seconds, "dollars": meter.dollars(use), "log": log}

    def exact(q, cache):
        return next((c for c in cache if normal(c[0]) == normal(q)), None)

    def semantic(threshold):
        def look(q, cache):
            best = max(cache, key=lambda c: cos(vec[q], vec[c[0]]), default=None)
            return best if best and cos(vec[q], vec[best[0]]) >= threshold else None
        return look

    rows = [run("no cache", lambda q, c: None), run("exact", exact)]
    if vec:
        rows += [run("semantic >= 0.95", semantic(0.95)), run("semantic >= 0.85", semantic(0.85))]
        print("   How close are the dangerous pairs? (cosine similarity of the embeddings)")
        for a, b in [("Where is the Moed A exam?", "Where is the Moed B exam?"), ("When is Moed A?", "When is Moed B?"),
                     ("How many points do I lose per late day?", "What is the penalty for each day I am late?")]:
            print(f"      {cos(vec[a], vec[b]):.3f}  {a!r} ~ {b!r}")
        print()
    print(f"   {len(STREAM)} questions in a row:")
    for r in rows:
        print(f"   {r['cache']:18} model calls {r['calls']:>2}   wrong answers from the cache {r['wrong']}   "
              f"input {r['input']:>5}  {r['seconds']:6.1f}s  {meter.money(r['dollars'])}")
    if vec:
        print("\n   the 0.85 cache, question by question:")
        for q, what, src in rows[-1]["log"]:
            print(f"      {what:10} {q}" + (f"   <- answered with: {src}" if src else ""))
    print("\n   An exact cache is always safe. A semantic cache saves more and sometimes answers the WRONG")
    print("   question: pick its threshold with labelled data like this, and never cache personal answers.")
    qs = [q for q, _ in STREAM]
    save("10_answer_cache", {"rows": rows, "stream": [{"q": q, "label": label, "input": answered[q].usage.input,
                                                         "output": answered[q].usage.output,
                                                         "seconds": answered[q].usage.seconds,
                                                         "answer": answered[q].text} for q, label in STREAM],
                             "sims": [[round(cos(vec[a], vec[b]), 4) for b in qs] for a in qs] if vec else []})
