"""
Step 11b - Batching: one request for many items, not one request per item.

Classifying 12 emails one by one repeats the instructions and the chat template 12 times.
One request with all 12 numbered emails says the instructions once. (Careful: a very long batch
can lower the quality; measure it.)

The cloud also has a Batch API: the same requests, answered within 24 hours, at HALF price.
That fits work nobody waits for: grading, nightly reports, tagging a dataset.

Run:  python step11_cascade_batch/11b_batching.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
import meter  # noqa: E402
from emails import EMAILS, INSTRUCTIONS, LABELS  # noqa: E402
from results import save  # noqa: E402


if __name__ == "__main__":
    print(llm.mode_banner(), "\n")
    llm.warm_up()
    one = {"type": "object", "properties": {"label": {"type": "string", "enum": LABELS}}, "required": ["label"]}
    singles, right1 = llm.Usage(), 0
    for text, truth in EMAILS:
        r = llm.ask(f"{INSTRUCTIONS}\nEmail: {text}", fmt=one, max_tokens=20)
        singles = singles + r.usage
        try:
            right1 += json.loads(r.text)["label"] == truth
        except (ValueError, KeyError, TypeError):
            pass
    many = {"type": "object", "properties": {"labels": {"type": "array", "items": {"type": "string", "enum": LABELS}}},
            "required": ["labels"]}
    numbered = "\n".join(f"{i}. {text}" for i, (text, _) in enumerate(EMAILS, 1))
    r = llm.ask(f"{INSTRUCTIONS}\nGive one label per email, in order.\n{numbered}", fmt=many, max_tokens=200)
    try:
        got = json.loads(r.text)["labels"]
    except (ValueError, KeyError, TypeError):
        got = []
    right2 = sum(g == t for g, (_, t) in zip(got, EMAILS))
    batch = r.usage
    print(f"   {'':22} {'requests':>8} {'input':>6} {'output':>6} {'local s':>8} {'right':>6} {meter.DEFAULT:>18}")
    print(f"   {'one email per request':22} {len(EMAILS):>8} {singles.input:>6} {singles.output:>6} {singles.seconds:>8.1f} "
          f"{right1:>3}/{len(EMAILS)} {meter.money(meter.dollars(singles)):>18}")
    print(f"   {'all in one request':22} {1:>8} {batch.input:>6} {batch.output:>6} {batch.seconds:>8.1f} "
          f"{right2:>3}/{len(EMAILS)} {meter.money(meter.dollars(batch)):>18}")
    print(f"   {'  ...through Batch API':22} {1:>8} {batch.input:>6} {batch.output:>6} {'':>8} {'':>6} "
          f"{meter.money(meter.dollars(batch, batch=True)):>18}")
    print("\n   Same work, the instructions paid once. Check the 'right' column: batching is only a saving")
    print("   while the quality holds.")
    save("11b_batching", {"singles": {"input": singles.input, "output": singles.output, "seconds": singles.seconds,
                                      "right": right1}, "batch": {"input": batch.input, "output": batch.output,
                                      "seconds": batch.seconds, "right": right2}, "n": len(EMAILS), "labels": got})
