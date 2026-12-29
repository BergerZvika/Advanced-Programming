"""
Step 7 - The retrieval budget: how many passages, how big?

RAG saves tokens compared with pasting the whole handbook. But k (how many passages) and the
chunk size are a budget too: more context costs more and does not always help; too little
misses the answer. Measure BOTH: tokens and correct answers, on a fixed set of questions.

Part 1 (no model needed for retrieval): hit@k = is the right document among the k passages?
Part 2 (the model answers): whole handbook vs k=3 vs k=1, correct answers and tokens.

Run:  python step7_retrieval/07_retrieval_budget.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
import meter  # noqa: E402
from results import save  # noqa: E402
from search import CASES, Index, correct, load_documents, rag_prompt  # noqa: E402

docs = load_documents()
WHOLE = "\n\n".join(docs.values())

if __name__ == "__main__":
    print(llm.mode_banner(), "\n")
    llm.warm_up()
    answerable = [c for c in CASES if c[2]]
    print("   Part 1: retrieval only. hit@k and the prompt size (average over the questions)")
    print(f"   {'chunk words':>11} {'k':>3} {'hit@k':>6} {'prompt tokens':>14}")
    grid = []
    for size in (30, 80, 200):
        index = Index(docs, max_words=size)
        for k in (1, 2, 3, 5):
            hits = sum(any(c.id.startswith(doc) for _, c in index.search(q, k)) for q, _, doc in answerable)
            tokens = sum(llm.count_tokens(rag_prompt(q, index.search(q, k))) for q, _, _ in answerable) / len(answerable)
            grid.append({"chunk": size, "k": k, "hit": hits / len(answerable), "tokens": tokens})
            print(f"   {size:>11} {k:>3} {hits / len(answerable):>6.0%} {tokens:>14.0f}")
    print(f"   the whole handbook: {llm.count_tokens(WHOLE)} tokens\n")

    print("   Part 2: the model answers. Is the cheap version still right?")
    index = Index(docs, max_words=80)
    setups = {
        "whole handbook": lambda q: f"{WHOLE}\n\nAnswer in one sentence from the handbook above. "
                                    f"If it does not say, answer \"I don't know\".\nQuestion: {q}",
        "RAG k=3": lambda q: rag_prompt(q, index.search(q, 3)),
        "RAG k=1": lambda q: rag_prompt(q, index.search(q, 1)),
    }
    summary = []
    for name, build in setups.items():
        bill, right = meter.Meter(), 0
        for q, must, _ in CASES:
            r = llm.ask(build(q), max_tokens=50)
            bill.add(q, r.usage)
            right += correct(r.text, must)
        t = bill.total
        summary.append({"setup": name, "correct": right, "of": len(CASES), "input": t.input, "output": t.output,
                        "seconds": t.seconds, "dollars": bill.cost()})
        print(f"   {name:15} {right}/{len(CASES)} correct   input {t.input:>6} tokens   {t.seconds:6.1f}s   "
              f"{meter.money(bill.cost())} on {meter.DEFAULT}")
    print("\n   Pick the SMALLEST budget that keeps the score: here the eval decides, not a feeling.")
    print("   (The whole handbook fits here only because it is tiny. A real wiki would not fit at all.)")
    save("07_retrieval", {"grid": grid, "summary": summary})
