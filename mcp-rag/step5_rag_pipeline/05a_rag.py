"""
Step 5a - The full RAG pipeline: Retrieve -> Augment -> Generate.

    question
       |  Retrieve : vector search, top-k chunks
       v
    [chunk, chunk, chunk]
       |  Augment  : put the chunks + rules + question into one prompt
       v
    prompt
       |  Generate : the LLM writes the answer, citing the chunk ids
       v
    answer [grading.md#2]

Run:  python step5_rag_pipeline/05a_rag.py ["your question"]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
from rag_core import VectorIndex, build_rag_prompt, load_documents  # noqa: E402

SYSTEM = ("You are the teaching assistant of course APS-404. "
          "Be short and precise. Never invent rules that are not in the sources.")

index = VectorIndex.build(load_documents())


def rag_answer(question: str, k: int = 3) -> str:
    hits = index.search(question, k)                     # 1. Retrieve
    prompt = build_rag_prompt(question, hits)            # 2. Augment
    print("-" * 70)
    print("RETRIEVED:", ", ".join(f"{h.chunk.id} ({h.score:.2f})" for h in hits))
    print("\nPROMPT SENT TO THE MODEL:\n" if llm.online() else "\nPROMPT THAT WOULD BE SENT:\n")
    print(prompt)
    if llm.online():
        return llm.ask(prompt, system=SYSTEM)            # 3. Generate
    # Offline stand-in for the LLM: quote the best chunk with its citation.
    if not hits:
        return "I don't know."
    best = hits[0].chunk
    return f"(offline extractive answer) {best.text[:300]} [{best.id}]"


if __name__ == "__main__":
    print(llm.mode_banner())
    question = " ".join(sys.argv[1:]) or "How many points do I lose for a late submission?"
    print("QUESTION:", question)
    print("\nANSWER:\n" + rag_answer(question))
