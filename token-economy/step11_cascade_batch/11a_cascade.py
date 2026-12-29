"""
Step 11a - A cascade: let plain code answer the easy cases, and the model only the rest.

Most traffic is boring. A few keyword rules classify the obvious emails for free and in
microseconds; only what the rules are not sure about goes to the model. The same idea scales up
to "a small model first, a big model only when the small one is unsure".

Run:  python step11_cascade_batch/11a_cascade.py
"""
import json
import re
import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
import meter  # noqa: E402
from emails import EMAILS, INSTRUCTIONS, LABELS  # noqa: E402
from results import save  # noqa: E402

RULES = [   # (pattern, label): sure enough to skip the model
    (r"\b(extension|more days|extra time)\b", "extension"),
    (r"\b(docker|git|segmentation fault|error|crash)", "technical"),
    (r"\b(appeal|graded wrong|grade)\b", "grade"),
]
SCHEMA = {"type": "object", "properties": {"label": {"type": "string", "enum": LABELS}}, "required": ["label"]}


def by_rules(text: str) -> str | None:
    found = {label for pattern, label in RULES if re.search(pattern, text, re.I)}
    return found.pop() if len(found) == 1 else None           # two rules disagree: not sure


def by_model(text: str) -> tuple[str, llm.Usage]:
    r = llm.ask(f"{INSTRUCTIONS}\nEmail: {text}", fmt=SCHEMA, max_tokens=20)
    try:
        return json.loads(r.text)["label"], r.usage
    except (ValueError, KeyError, TypeError):
        return "other", r.usage


if __name__ == "__main__":
    print(llm.mode_banner(), "\n")
    llm.warm_up()
    rows = []
    totals = {"model only": [0, llm.Usage(), 0], "cascade": [0, llm.Usage(), 0]}   # right, usage, model calls
    for text, truth in EMAILS:
        model_label, use = by_model(text)
        totals["model only"][0] += model_label == truth
        totals["model only"][1] = totals["model only"][1] + use
        totals["model only"][2] += 1
        t0 = time.perf_counter()
        rule = by_rules(text)
        rule_us = (time.perf_counter() - t0) * 1e6
        label = rule or model_label            # the cascade sends only the unsure ones to the model
        if not rule:
            totals["cascade"][1] = totals["cascade"][1] + use
            totals["cascade"][2] += 1
        totals["cascade"][0] += label == truth
        rows.append({"email": text, "truth": truth, "rule": rule, "model": model_label, "cascade": label})
        print(f"   {'rule ' + rule if rule else 'model ' + model_label:17} {'ok' if label == truth else 'WRONG':5}  "
              f"{text[:62]}" + (f"   ({rule_us:.0f} microseconds)" if rule else ""))
    print()
    for name, (right, use, calls) in totals.items():
        print(f"   {name:11} {right:>2}/{len(EMAILS)} right   model calls {calls:>2}   input {use.input:>5}  "
              f"output {use.output:>4}  {use.seconds:6.1f}s  {meter.money(meter.dollars(use))}")
    print("\n   Rules are free and fast but brittle: keep them for the cases they are SURE about, measure them")
    print("   on labelled data, and send everything else up the cascade.")
    save("11a_cascade", {"rows": rows, "totals": {k: {"right": v[0], "input": v[1].input, "output": v[1].output,
                                                      "seconds": v[1].seconds, "calls": v[2]} for k, v in totals.items()}})
