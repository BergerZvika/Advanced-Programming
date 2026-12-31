"""
Step 2b - What research measured about the four limits. All numbers are copied from the tables of the papers.

  too much to read       Chain of Agents, 2024, Table 5         https://arxiv.org/abs/2406.02818
  lost in the middle     see 02b_limits.py                      https://arxiv.org/abs/2307.03172
  one thing at a time    LLMCompiler, 2023, Table 1             https://arxiv.org/abs/2312.04511
  checking its own work  Large Language Models Cannot Self-Correct Reasoning Yet, 2023, Tables 2 and 3
                                                                https://arxiv.org/abs/2310.01798
The models are from 2023 and 2024. Newer models are better: read the direction, not the exact number.
No model needed. Run:  python3 step2b_limits/02b_measured.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

# questions about whole books (NarrativeQA), score 0 to 100. [the book fits into 200,000 tokens, it does not and is cut]
READ = {"Claude 3 Haiku": {"one": [8.00, 2.50], "chain": [18.31, 21.34]}, "Claude 3 Sonnet": {"one": [5.58, 2.44], "chain": [16.63, 16.47]},
        "Claude 3 Opus": {"one": [7.23, 2.35], "chain": [24.38, 21.26]}}
# seconds for one question, and right answers in %. one by one = ReAct with extra instructions (plain ReAct for ParallelQA)
RACE = {"Two searches (HotpotQA)": {"serial": [7.12, 62.47], "together": [3.95, 62.00]},
        "Eight searches (Movie Recommendation)": {"serial": [20.47, 72.47], "together": [5.47, 77.13]},
        "Mixed: some steps wait (ParallelQA)": {"serial": [35.90, 89.09], "together": [16.69, 89.38]}}
# right answers in %: first answer, after checking itself once, twice, and when somebody tells it which answers are wrong
CHECK = {"GPT-4": {"School maths": [95.5, 91.5, 89.0, 97.5], "Common sense": [82.0, 79.5, 80.0, 85.5], "Two-step questions": [49.0, 49.0, 43.0, 59.0]},
         "GPT-3.5": {"School maths": [75.9, 75.1, 74.7, 84.3], "Common sense": [75.8, 38.1, 41.8, 89.7], "Two-step questions": [26.0, 25.0, 25.0, 29.0]}}


if __name__ == "__main__":
    print("1. too much to read: questions about whole books, score 0 to 100\n")
    print(f"   {'model':16} {'one agent, 200K window':>24} {'chain of helpers, 8K each':>27}")
    for m, r in READ.items():
        for i, what in enumerate(("fits", "is cut")):
            print(f"   {m if not i else '':16} {'the book ' + what:16} {r['one'][i]:>7.2f} {r['chain'][i]:>27.2f}")
    print("\n3. one thing at a time: seconds for one question (right answers)\n")
    for b, r in RACE.items():
        (a, pa), (t, pt) = r["serial"], r["together"]
        print(f"   {b:40} one by one {a:>6.2f} s ({pa:.0f}%)   together {t:>6.2f} s ({pt:.0f}%)   {a / t:.1f}x faster")
    print("\n4. checking its own work: right answers in %\n")
    print(f"   {'':30} {'first answer':>13} {'checked once':>13} {'twice':>7} {'told what is wrong':>20}")
    for m, tasks in CHECK.items():
        for t, v in tasks.items():
            print(f"   {m:9} {t:20} {v[0]:>13} {v[1]:>13} {v[2]:>7} {v[3]:>20}")
    results.save("02b_measured", {"read": READ, "race": RACE, "check": CHECK})
