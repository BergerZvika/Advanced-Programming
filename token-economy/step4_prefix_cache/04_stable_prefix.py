"""
Step 4 - Prompt caching: keep the START of the prompt identical.

A cache can only reuse the longest common START of two requests. One changed character at the
top (a timestamp, a request id, the user's name) and everything after it must be read again.

Same handbook in the system prompt, same three questions, two layouts:
  BAD   "Current time: 21:44:03.517" as the first line, then the handbook, then the question
  GOOD  the handbook first (never changes), the time and the question at the END

Run:  python step4_prefix_cache/04_stable_prefix.py
"""
import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
import meter  # noqa: E402
from results import save  # noqa: E402
from search import load_documents  # noqa: E402

HANDBOOK = "\n\n".join(load_documents().values())
RULES = "You answer questions about the APS-404 course from its handbook, in one short sentence.\n\n"
QUESTIONS = ["How many points do I lose per late day?", "Where is the Moed A exam?", "How big is a project team?"]


def now() -> str:
    return time.strftime("%H:%M:%S") + f".{int(time.time() * 1000) % 1000:03d}"


def bad(q):
    return [{"role": "system", "content": f"Current time: {now()}\n" + RULES + HANDBOOK},
            {"role": "user", "content": q}]


def good(q):
    return [{"role": "system", "content": RULES + HANDBOOK},
            {"role": "user", "content": f"(current time: {now()}) {q}"}]


if __name__ == "__main__":
    print(llm.mode_banner(), "\n")
    llm.warm_up()
    prefix = llm.count_tokens(RULES + HANDBOOK)
    print(f"   The system prompt (rules + handbook) is {prefix} tokens; it is the same in every request.\n")
    rows = []
    for name, build in [("BAD: time at the top", bad), ("GOOD: time at the end", good)]:
        print(f"   {name}")
        for i, q in enumerate(QUESTIONS):
            r = llm.chat(build(q), max_tokens=40)
            rows.append({"layout": name, "question": q, "input": r.usage.input, "read_s": r.usage.read_s,
                         "output": r.usage.output, "answer": r.text})
            print(f"      {q:42} input {r.usage.input:>5}  read in {r.usage.read_s:6.2f}s   -> {r.text[:60]}")
        print()

    good_rows = [r for r in rows if r["layout"].startswith("GOOD")]
    bad_rows = [r for r in rows if r["layout"].startswith("BAD")]
    print("   Same token COUNT in both layouts: the counter reports every token you sent.")
    print("   But the GOOD layout read its 2nd and 3rd request in a fraction of the time: the prefix was cached.")
    print(f"   BAD  read time, requests 2-3: {sum(r['read_s'] for r in bad_rows[1:]):6.2f}s")
    print(f"   GOOD read time, requests 2-3: {sum(r['read_s'] for r in good_rows[1:]):6.2f}s\n")

    n = 1000
    u = llm.Usage(good_rows[0]["input"], good_rows[0]["output"])
    no_cache = n * meter.dollars(u)
    cached = meter.dollars(u, written=prefix) + (n - 1) * meter.dollars(u, cached=prefix)
    print(f"   {n} questions a day on {meter.DEFAULT} (a 5-minute cache that stays warm; the prefix is over the")
    print(f"   {meter.CACHE_MIN}-token minimum, so it can be cached):")
    print(f"      BAD layout  (nothing reusable):     {meter.money(no_cache)}")
    print(f"      GOOD layout (prefix read from cache): {meter.money(cached)}   ({no_cache / cached:.1f}x cheaper)")
    print("   Order every prompt from the most stable to the most changing:")
    print("   tools -> system prompt -> documents -> old history -> the new question.")
    save("04_prefix_cache", {"prefix": prefix, "rows": rows})
