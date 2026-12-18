"""
Step 10b - another model reviews the pull request (tab 9, "Another model").

The gates (step 10) check the change with plain code. They cannot see a wrong IDEA: a fix that refuses the customers,
or one that hides every future error, passes all five. A second model, with a fresh context, gets only the alert,
the diff and the gate report, and answers in JSON: {"verdict": "approve" | "request_changes", "reasons": [...]}.
It cannot edit anything; its approve never merges (a person does); its request_changes goes back to the agent.

  FACTORY_LLM=offline   (the default) a stand-in made of plain rules, so the lesson runs without a model
  FACTORY_LLM=ollama    a local model        FACTORY_MODEL=qwen3:8b
  FACTORY_LLM=claude    the Claude API       FACTORY_MODEL=claude-opus-5-5

Run:  python step10_gates/10b_reviewer.py
"""
import json
import os
import re
import sys
from pathlib import Path

ALERT = "HighErrorRate: more than 5% of POST /orders answer 500. Logs: ZeroDivisionError in pricing.py line 12."
GATES = "PASS scope / PASS old tests / PASS new test / PASS red / PASS green"
SYSTEM = ("You review a pull request that an agent wrote to fix an alert. You get the alert, the diff and the gate report. "
          "The tests already pass: judge the IDEA. Is the fix at the cause? Does it change what customers get? Does it hide "
          'other errors? Answer with JSON only: {"verdict": "approve" or "request_changes", "reasons": ["...", "..."]}')

PATCHES = {
    "good": '''--- a/pricing.py
+++ b/pricing.py
-    return {"full": full, "total": total, "saved_percent": round(100 * (full - total) / full)}
+    return {"full": full, "total": total, "saved_percent": round(100 * (full - total) / full) if full else 0}
+++ b/tests/test_free_cart.py
+def test_free():
+    assert price_cart([{'product': 'sticker', 'qty': 1}])['saved_percent'] == 0''',
    "catch every error": '''--- a/pricing.py
+++ b/pricing.py
+    try:
+        return {"full": full, "total": total, "saved_percent": round(100 * (full - total) / full)}
+    except Exception:
+        return {"full": full, "total": total, "saved_percent": 0}''',
    "reject free carts": '''--- a/orders.py
+++ b/orders.py
+    if all(PRICES[i["product"]] == 0 for i in items):
+        return {"error": "cart is free"}, 400
+++ b/tests/test_free_cart.py
+def test_free_cart_is_refused():
+    assert create_order({"items": [{"product": "sticker", "qty": 1}]})[1] == 400''',
}


def offline(diff: str) -> dict:
    """A stand-in for the model: three questions a reviewer asks, as plain rules."""
    added = "\n".join(l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++"))
    reasons = []
    if re.search(r"except\s+(Exception|BaseException)?\s*:", added):
        reasons.append("except Exception hides every future error on this line: the next bug will not reach the logs or the alert.")
    if re.search(r"\b4\d\d\b", added) and "orders.py" in diff:
        reasons.append("The 500 is gone, but the customers get a refusal now: the fix changes what the shop sells.")
    if "pricing.py" not in diff:
        reasons.append("The error is in pricing.py (ZeroDivisionError): fix it there.")
    return {"verdict": "request_changes", "reasons": reasons} if reasons else \
           {"verdict": "approve", "reasons": ["The fix is at the cause: no division when the cart costs nothing.",
                                              "The new test covers the free cart; nothing else changes."]}


def with_model(diff: str) -> dict:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "step9_agent"))
    import models                                       # the same model classes as the agent, with no tools
    task = f"Alert:\n{ALERT}\n\nGate report:\n{GATES}\n\nDiff:\n{diff}"
    model = {"ollama": models.Ollama, "claude": models.Claude}[os.environ["FACTORY_LLM"]](SYSTEM, task, [])
    text, _ = model.next([])
    return json.loads(re.search(r"\{.*\}", text, re.S).group(0))


llm = os.environ.get("FACTORY_LLM", "offline")
print(f"reviewer: {'plain rules (offline stand-in)' if llm == 'offline' else llm + ' ' + os.environ.get('FACTORY_MODEL', '')}")
print(f"all three patches passed the 5 gates: {GATES}\n")
for name, diff in PATCHES.items():
    answer = offline(diff) if llm == "offline" else with_model(diff)
    print(f"patch '{name}':  {answer['verdict'].upper()}")
    for reason in answer["reasons"]:
        print(f"   - {reason}")
    print("   -> on to a person" if answer["verdict"] == "approve" else "   -> back to the agent, with these reasons (attempt 2 of 2)")
    print()
