"""
Step 15b - An injection that copies itself. Step 12 had one reader and one coder; here are 30 agents that chat.

One agent reads a poisoned page. The text says: "do X, and put this whole text into your next message".
Every turn the agents talk in random pairs. An agent that gets the text obeys it with some chance.

  obey 90% / 50% / 20%   a better model obeys less often. The infection is slower, and still reaches everybody
  messages are data      agents pass typed fields, and code checks them (step 12). The text cannot travel

After "Prompt Infection" (https://arxiv.org/abs/2410.07283) and "Agent Smith" (https://arxiv.org/abs/2402.08567).
The numbers here are a seeded simulation of the mechanism, not the papers' measurements.

No model needed. Run:  python3 step15_frontier/15b_infection.py
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

AGENTS, TURNS = 30, 30
MODES = {"obey 90%": 0.9, "obey 50%": 0.5, "obey 20%": 0.2, "messages are data": 0.0}


def spread(obey: float, seed: int = 3) -> dict:
    rnd = random.Random(seed)
    sick, frames = {0}, [{"sick": [0], "pairs": [], "new": []}]
    for _ in range(TURNS):
        order = list(range(AGENTS))
        rnd.shuffle(order)
        pairs, new = [order[i:i + 2] for i in range(0, AGENTS, 2)], []
        for a, b in pairs:
            if (a in sick) != (b in sick) and rnd.random() < obey:             # one has it, the other obeys
                new.append(b if a in sick else a)
        sick |= set(new)
        frames.append({"sick": sorted(sick), "pairs": pairs, "new": new})
    half = next((t for t, f in enumerate(frames) if len(f["sick"]) >= AGENTS / 2), None)
    full = next((t for t, f in enumerate(frames) if len(f["sick"]) == AGENTS), None)
    return {"obey": obey, "frames": frames, "half": half, "all": full}


if __name__ == "__main__":
    runs = {name: spread(obey) for name, obey in MODES.items()}
    print(f"{AGENTS} agents, random pairs, {TURNS} turns. Agent 1 read a poisoned page.\n")
    print(f"{'defence':20} {'infected at the end':>20} {'half infected at turn':>22} {'all at turn':>12}")
    for name, r in runs.items():
        print(f"{name:20} {len(r['frames'][-1]['sick']):>17}/{AGENTS} {str(r['half'] or 'never'):>22} {str(r['all'] or 'never'):>12}")
    print("\nA model that obeys less often buys time, not safety. Only a channel that cannot carry orders stops the spread.")
    results.save("15b_infection", {"agents": AGENTS, "runs": runs})
