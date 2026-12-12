"""
Step 12d - Cost, caching and long conversations with a LOCAL model.

A local model costs no money per token. It costs TIME (your CPU/GPU re-reads every
input token on every request) and MEMORY (the context window must fit in RAM).
Every request sends the whole conversation again, so both grow with every turn.

What we measure here, live, from the numbers Ollama returns with every answer:
  prompt_eval_count / prompt_eval_duration   input tokens the model had to read, and how long it took
  eval_count / eval_duration                 tokens it wrote, and how long it took

  1. RAG vs "paste the whole handbook": input tokens and seconds per question
  2. the prefix cache: Ollama keeps the last prompt in memory; a request that starts
     with the SAME text skips re-reading it (the local version of "prompt caching")
  3. the context window (num_ctx): a conversation longer than num_ctx is CUT from the
     start, silently - the model forgets the beginning
  4. streaming: the first words arrive before the full answer

Run:  python step12_production/12d_cost_and_context.py
"""
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
from rag_core import VectorIndex, build_rag_prompt, load_documents  # noqa: E402

docs = load_documents()
index = VectorIndex.build(docs)
QUESTION = "How many points do I lose per late day?"


def run(messages, num_ctx=8192):
    """One /api/chat call with a given context window. Returns (answer, stats)."""
    saved = dict(llm.OPTIONS)
    llm.OPTIONS["num_ctx"] = num_ctx
    try:
        answer = llm.chat(messages).get("content", "").strip()
    finally:
        llm.OPTIONS.clear()
        llm.OPTIONS.update(saved)
    return answer, dict(llm.last_stats)


def fresh(text):
    """Start the prompt with a unique line, so no earlier request can be reused from the cache
    (Ollama keeps recent prompts in memory - that would hide the real reading time)."""
    return f"Request {uuid.uuid4().hex[:8]}.\n{text}"


def sec(ns):
    return f"{ns / 1e9:5.1f}s"


if not llm.online():
    print(llm.mode_banner())
    print("These measurements need a running model. With Ollama: ollama pull llama3.2:3b")
    print("What you would see: RAG reads ~10x fewer tokens than pasting the handbook; a repeated")
    print("prefix is read from cache in a fraction of the time; a conversation longer than num_ctx")
    print("loses its first messages; streaming shows the first words after well under a second.")
    sys.exit()

print(llm.mode_banner(), "\n")
run([{"role": "user", "content": "Say OK."}])                 # load the model into memory first

print("1) One question: paste everything vs RAG (k=3)")
everything = "\n\n".join(docs.values()) + f"\n\nUsing the documents above, answer: {QUESTION}"
rag = build_rag_prompt(QUESTION, index.search(QUESTION, 3))
for name, prompt in [("paste the handbook", everything), ("RAG, 3 passages", rag)]:
    _, s = run([{"role": "user", "content": fresh(prompt)}])
    print(f"   {name:20} input {s['prompt_eval_count']:>5} tokens read in {sec(s['prompt_eval_duration'])}"
          f"   answer {s['eval_count']:>3} tokens in {sec(s['eval_duration'])}")
print("   A 500x bigger wiki would not even fit in the context window; RAG stays the same size.\n")

print("2) The prefix cache: the same long start, two different questions")
system = {"role": "system", "content": fresh("You are the APS-404 assistant. Handbook:\n" + "\n\n".join(docs.values()))}
for q in ["How many points do I lose per late day?", "Where is the Moed A exam?"]:
    _, s = run([system, {"role": "user", "content": q}])
    print(f"   {q:42} prompt {s['prompt_eval_count']:>5} tokens, read in {sec(s['prompt_eval_duration'])}")
print("   Same size, but the second one took a fraction of the time: the shared start was already in\n"
      "   memory. Keep the start of the prompt identical (system prompt, tools, documents) and put\n"
      "   what changes at the END.\n")

print("3) The context window: a fact said at the start of a long conversation")
history = [{"role": "user", "content": "Remember this: my student number is 4711."},
           {"role": "assistant", "content": "OK, I will remember that your student number is 4711."}]
filler = "Tell me about the APS-404 course. " + " ".join(docs.values())
for _ in range(3):
    history += [{"role": "user", "content": filler}, {"role": "assistant", "content": "Noted."}]
history.append({"role": "user", "content": "What is my student number? Answer with the number only."})
for ctx in (2048, 16384):
    answer, s = run(history, num_ctx=ctx)
    print(f"   num_ctx={ctx:>5}: model read {s['prompt_eval_count']:>5} tokens -> answer: {answer[:40]!r}")
print("   With the small window Ollama silently dropped the start of the conversation.\n"
      "   Fixes: a bigger num_ctx (more memory), summarise old turns, or store facts outside\n"
      "   the chat and retrieve them like RAG (\"memory\").\n")

print("4) Streaming: time to the first words vs the full answer")
run([{"role": "user", "content": "Say OK."}])                 # reload with the normal num_ctx
t0 = time.time()
first = None
pieces = []
for piece in llm.stream(rag):
    if first is None and piece.strip():
        first = time.time() - t0
    pieces.append(piece)
print(f"   first words after {first:.1f}s, full answer after {time.time() - t0:.1f}s ({len(''.join(pieces))} characters)")
print("   On a CPU most of the wait is READING the prompt; a GPU, a smaller prompt or the prefix\n"
      "   cache shorten it. Streaming makes the rest of the wait visible instead of a blank screen.")
