"""
Step 1a - The problem: an LLM does not know YOUR data.

We ask a question whose answer exists only in our private course handbook.
The model was never trained on it, so it either says "I don't know" or,
worse, invents a plausible answer (a "hallucination"). Small local models
almost always invent one - run it and see.

Run:  python step1_why_rag/01a_llm_without_context.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402

QUESTION = "In the course APS-404, how many points do I lose for a late submission?"

print(llm.mode_banner())
print("\nQuestion:", QUESTION)

if llm.online():
    answer = llm.ask(QUESTION)
    print(f"\n{llm.MODEL} answers (no context given):\n")
    print(answer)
else:
    print("\nRequest that would be sent:  POST /api/chat")
    print('  {"model": "%s", "messages": [{"role": "user", "content": "%s"}]}' % (llm.MODEL, QUESTION))
    print("\nWhat happens: the model has never seen the APS-404 handbook.")
    print("A good model says it does not know. A careless setup might invent")
    print('an answer like "10% per day" -- which is wrong (the real rule is 5 points per day).')

print("\nLesson: the knowledge we need lives in OUR documents, not in the model's weights.")
