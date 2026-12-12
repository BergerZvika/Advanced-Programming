"""
Step 1b - Naive fix: paste ALL documents into the prompt.

It works for a 7-file handbook. But count the cost:
  * every question makes the model re-read every document (on a laptop: seconds or minutes;
    with a cloud model: money for every input token),
  * a real company has millions of pages -- far more than any context window,
  * the more irrelevant text in the prompt, the easier it is to miss the right line.

RAG = send only the few paragraphs that are relevant to THIS question.

Run:  python step1_why_rag/01b_stuff_everything_in_prompt.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
from rag_core import load_documents  # noqa: E402

QUESTION = "In the course APS-404, how many points do I lose for a late submission?"

docs = load_documents()
everything = "\n\n".join(f"=== {name} ===\n{text}" for name, text in docs.items())
prompt = f"{everything}\n\nUsing the documents above, answer: {QUESTION}"

words = len(prompt.split())
tokens = int(words * 1.3)            # rough rule of thumb: ~1.3 tokens per English word
print(llm.mode_banner())
print(f"\nDocuments: {len(docs)}   prompt size: {words} words  (~{tokens} tokens)")

# Scale it up: what if the handbook were a real company wiki?
for pages in (100, 10_000, 1_000_000):
    print(f"  {pages:>9,} pages x ~500 tokens = {pages * 500:>13,} tokens per question")

if llm.online():
    print(f"\n{llm.MODEL} answers (with ALL documents in the prompt):\n")
    print(llm.ask(prompt))
    s = llm.last_stats
    print(f"\n[the model read {s['prompt_eval_count']} prompt tokens in {s['prompt_eval_duration'] / 1e9:.1f} s"
          f" and wrote {s['eval_count']} tokens in {s['eval_duration'] / 1e9:.1f} s]")
else:
    print("\nThe first 400 characters of the prompt we would send:\n")
    print(prompt[:400] + " ...")

print("\nLesson: it works, but it does not scale. We need to RETRIEVE only what matters.")
