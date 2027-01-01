"""
Step 7c - What research measured about shared state. All numbers are copied from the tables of the papers.

  a shared board    Exploring Advanced LLM Multi-Agent Systems Based on Blackboard Architecture, 2025, Tables 3 and 5   https://arxiv.org/abs/2507.01701
  memory outside    MemGPT: Towards LLMs as Operating Systems, 2023, Table 2                                            https://arxiv.org/abs/2310.08560

The models are from 2023 to 2025. Read the direction, not the exact number.
No model needed. Run:  python3 step7_shared_state/07c_measured.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

# 500 maths questions (MATH): right answers in %, tokens for everything (with the search for a good team, where there is one)
TEAMS = [["Board (LbMAS)", 72.60, 4_721_489], ["MaAS", 70.77, 13_012_658], ["Chateval", 70.20, 5_451_820], ["AFlow", 69.25, 16_697_032],
         ["GPTSwarm", 67.25, 5_449_425], ["MultiPersona", 65.80, 2_171_890], ["Exchange-of-Thought", 60.40, 8_328_772]]
# the board with and without somebody who chooses who works next: [right %, tokens]
CHOOSER = {"General knowledge (MMLU)": {"with": [85.17, 5_074_931], "without": [85.52, 18_829_644]},
           "Science, very hard (GPQA)": {"with": [54.04, 2_984_204], "without": [53.53, 13_325_826]},
           "Maths (MATH)": {"with": [72.60, 4_721_489], "without": [72.80, 13_858_631]}}
# questions about an old conversation, right answers in %: [only the context, with a memory outside]
MEMORY = {"GPT-3.5 Turbo": [38.7, 66.9], "GPT-4": [32.1, 92.5], "GPT-4 Turbo": [35.3, 93.4]}

if __name__ == "__main__":
    print("500 maths questions\n")
    for name, right, tokens in TEAMS:
        print(f"   {name:22} {right:>6.2f}%   {tokens / 1e6:>5.1f} million tokens")
    print("\nThe board: does somebody choose who works next?\n")
    for task, r in CHOOSER.items():
        (a, t), (b, u) = r["with"], r["without"]
        print(f"   {task:26} yes {a:.1f}%, {t / 1e6:.1f} M tokens   no {b:.1f}%, {u / 1e6:.1f} M tokens   {u / t:.1f}x more")
    print("\nQuestions about an old conversation\n")
    for m, (a, b) in MEMORY.items():
        print(f"   {m:14} only the context {a:.1f}%   memory outside {b:.1f}%")
    results.save("07c_measured", {"teams": TEAMS, "chooser": CHOOSER, "memory": MEMORY})
