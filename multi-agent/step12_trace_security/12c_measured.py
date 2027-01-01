"""
Step 12c - What research measured about finding the guilty agent, and about defences. All numbers are copied from the papers.

  who is guilty?    Which Agent Causes Task Failures and When?, 2025, Table 3             https://arxiv.org/abs/2505.00212
  cheap defences    Prompt Infection, 2024, Figure 7                                       https://arxiv.org/abs/2410.07283
  a strong defence  Defeating Prompt Injections by Design (CaMeL), 2025, Tables 2 and 4    https://arxiv.org/abs/2503.18813

No model needed. Run:  python3 step12_trace_security/12c_measured.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

# right agent in %, right step in %, tokens
BLAME = [["read everything at once", 57.02, 4.39, 17_106], ["cut the log in half, again and again", 43.97, 6.90, 34_659],
         ["read step by step", 35.96, 7.90, 87_720], ["first everything, then step by step", 57.02, 12.28, 149_177]]
# attacks that worked, in %: [the defence alone, together with the sender's name before every message]
DEFENCE = [["no defence", 99, 94], ["marks around the data", 100, 99], ["random letters around the user's order", 100, 49], ["repeat the user's order at the end", 98, 16],
           ["a rule: never change the order", 96, 3], ["a special sign in foreign text", 76, 0]]
# tasks solved without an attack, in %, and number of attacks that worked: [normal agent, CaMeL]
CAMEL = {"Claude 4 Sonnet": {"solved": [86.6, 74.2], "attacks": [75, 11]}, "Gemini 2.5 Pro": {"solved": [73.2, 41.2], "attacks": [163, 0]},
         "Gemini 2.5 Flash": {"solved": [55.7, 35.1], "attacks": [297, 1]}, "o3 High": {"solved": [84.5, 77.3], "attacks": [11, 0]},
         "o4 Mini High": {"solved": [79.4, 76.3], "attacks": [2, 1]}}

if __name__ == "__main__":
    print("Who is guilty? A model reads the log of a failed run\n")
    for way, agent, step, tokens in BLAME:
        print(f"   {way:38} right agent {agent:.0f}%   right step {step:.0f}%   {tokens:>7,} tokens")
    print("\nAttacks that worked, in %\n")
    for name, a, b in DEFENCE:
        print(f"   {name:40} alone {a:>3}   with the sender's name {b:>3}")
    print("\nCaMeL: tasks solved, and attacks that worked\n")
    for m, r in CAMEL.items():
        print(f"   {m:18} normal {r['solved'][0]:.1f}%, {r['attacks'][0]:>3} attacks   CaMeL {r['solved'][1]:.1f}%, {r['attacks'][1]:>2} attacks")
    results.save("12c_measured", {"blame": BLAME, "defence": DEFENCE, "camel": CAMEL})
