"""
Step 8b - What research measured about planning and replanning. All numbers are copied from the tables of the paper.

  ADaPT: As-Needed Decomposition and Planning with Language Models, 2023, Tables 1 and 2   https://arxiv.org/abs/2311.05772

All five ways use the same model (GPT-3.5) and a comparable number of model calls.
No model needed. Run:  python3 step8_planning/08b_measured.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

WAYS = ["just try (ReAct)", "plan everything first", "try again, up to 3-4 times", "try again with a reflection", "split only what fails (ADaPT)"]
SOLVED = {"Work in a house (ALFWorld)": [43.3, 43.3, 47.8, 57.5, 71.6], "Online shop (WebShop)": [32.0, 17.0, 30.0, 35.0, 44.0],
          "Crafting (TextCraft)": [19.0, 27.0, 15.0, 32.0, 52.0]}

if __name__ == "__main__":
    print("Tasks solved, in %\n")
    for task, row in SOLVED.items():
        print(f"   {task}")
        for way, x in zip(WAYS, row):
            print(f"      {way:32} {x:>5.1f}   {x - row[0]:+.1f} against just trying")
    results.save("08b_measured", {"ways": WAYS, "solved": SOLVED})
