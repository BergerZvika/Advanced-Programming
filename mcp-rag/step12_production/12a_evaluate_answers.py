"""
Step 12a - Evaluate ANSWERS, not only retrieval.

05b measured the retriever (hit@k). Users never see the retriever: they see the answer.
An answer eval is a fixed set of questions with what a correct answer MUST contain,
plus questions the handbook can NOT answer (the assistant should say "I don't know").

Four graders, all plain code (cheap, fast, the same result every run):
  cited     - the answer cites at least one [doc#n] id, and only ids that were retrieved
  source    - one of the cited ids comes from the expected document
  correct   - every required fact appears in the answer
  abstain   - for an unanswerable question: the answer says "I don't know"

Run it after EVERY change (prompt, chunk size, model, k) and compare the score.
With Ollama the local model answers; offline, an extractive stand-in with a confidence
threshold answers instead (try a lower threshold: more answers, more wrong answers).

Run:  python step12_production/12a_evaluate_answers.py [threshold]
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
from rag_core import VectorIndex, build_rag_prompt, load_documents  # noqa: E402

# question, facts the answer must contain (lower case), expected document (None = unanswerable)
CASES = [
    ("How many points do I lose per late day?", ["5 points"], "deadlines.md"),
    ("What is the minimum exam grade to pass?", ["55"], "grading.md"),
    ("Where is the Moed A exam?", ["kaplan", "201"], "exams.md"),
    ("When is Moed B?", ["7 april 2027"], "exams.md"),
    ("Can I bring a calculator to the exam?", ["calculators", "not allowed"], "exams.md"),
    ("How many students are in a final project team?", ["2 or 3"], "projects.md"),
    ("When is the test?", ["10 march 2027"], "exams.md"),        # synonym trap
    ("What is on the cafeteria menu?", [], None),                  # not in the handbook
    ("Who won the football world cup?", [], None),                 # not in the handbook
]

index = VectorIndex.build(load_documents())
THRESHOLD = float(sys.argv[1]) if len(sys.argv) > 1 else 0.25


def answer(question: str) -> tuple[str, list[str]]:
    """The system under test. Returns (answer text, ids of the retrieved chunks)."""
    hits = index.search(question, 3)
    ids = [h.chunk.id for h in hits]
    if llm.online():
        return llm.ask(build_rag_prompt(question, hits)), ids
    # Offline stand-in: answer only when the best passage is similar enough.
    if not hits or hits[0].score < THRESHOLD:
        return "I don't know: the handbook does not say.", ids
    return f"{hits[0].chunk.text[:220]} [{hits[0].chunk.id}]", ids


def grade(text: str, retrieved: list[str], must: list[str], doc: str | None) -> dict[str, bool]:
    cited = re.findall(r"\[([\w.-]+#\d+)\]", text)
    low = text.lower()
    if doc is None:                                           # unanswerable question
        return {"abstain": "don't know" in low or "do not know" in low}
    return {
        "cited": bool(cited) and all(c in retrieved for c in cited),
        "source": any(c.startswith(doc + "#") for c in cited),
        "correct": all(f in low for f in must),
    }


if __name__ == "__main__":
    print(llm.mode_banner())
    print("the model answers from the top 3 passages\n" if llm.online()
          else f"offline stand-in, confidence threshold = {THRESHOLD}\n")
    print(f"{'question':48} {'checks':34} result")
    passed = 0
    for q, must, doc in CASES:
        text, ids = answer(q)
        checks = grade(text, ids, must, doc)
        ok = all(checks.values())
        passed += ok
        marks = " ".join(f"{k}={'ok' if v else 'NO'}" for k, v in checks.items())
        print(f"{q[:47]:48} {marks:34} {'PASS' if ok else 'FAIL'}")
        if not ok:
            print(f"{'':4}answer: {text[:88]}")
    print(f"\nscore: {passed}/{len(CASES)} = {passed / len(CASES):.0%}")
    if not llm.online():
        print("Try a lower threshold:  python step12_production/12a_evaluate_answers.py 0.05")
