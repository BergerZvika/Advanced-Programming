"""
Step 9i - A team that proves a theorem: a graph of statements, many provers, and one strict checker.

After "Formalizing Fermat's Last Theorem" (Anthropic, 2026, https://www.anthropic.com/research/formalizing-fermats-last-theorem):
dozens of agents, 11 days. The first attempts failed, because the agents lost track of the project. It worked when a shared
graph of theorem STATEMENTS told everybody what is proved, what is open, and what needs what.

The trick: to use a theorem you need only its statement, not its proof. So all parts can be proved at the same time, in any
order. A part is really finished when its own proof is accepted AND everything below it is finished.

This is a SIMULATION. The names of the parts are from the proof (PROOF-PATH.md in github.com/anthropics/fermats-last-theorem).
The number of lemmas, the times and the error rate are invented.
No model needed. Run:  python3 step9b_real_teams/09i_proof_team.py
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

AGENTS, TICKS, REFUSED = 12, 24, 0.3
NEEDS = {"fermat": ["frey", "noFrey"], "noFrey": ["mazur", "modular", "ribet", "level2"], "modular": ["langlands", "lifting", "switch"],
         "mazur": ["small"], "ribet": [], "frey": [], "level2": [], "langlands": [], "lifting": [], "switch": [], "small": []}
LEMMAS = {"fermat": 2, "noFrey": 3, "modular": 6, "mazur": 14, "ribet": 14, "frey": 4, "level2": 3, "langlands": 16, "lifting": 18, "switch": 8, "small": 8}


def simulate(graph: bool, seed: int = 5) -> dict:
    rnd, done, wasted, refused, frames = random.Random(seed), {n: set() for n in NEEDS}, 0, 0, []
    everything = [(n, i) for n in NEEDS for i in range(LEMMAS[n])]
    for _ in range(TICKS):
        todo = [x for x in everything if x[1] not in done[x[0]]]
        if graph:                                                  # everybody sees what is open, and takes something else
            work = rnd.sample(todo, min(AGENTS, len(todo)))
        else:                                                      # nobody sees the whole: an agent takes what looks important
            work = [rnd.choice(everything) for _ in range(AGENTS)]
        for name, i in work:
            if i in done[name]:
                wasted += 1                                        # somebody has already proved it
            elif rnd.random() < REFUSED:
                refused += 1                                       # Lean says no: a wrong proof never gets in
            else:
                done[name].add(i)
        own = {n for n in NEEDS if len(done[n]) == LEMMAS[n]}

        def solid(n: str) -> bool:
            return n in own and all(solid(m) for m in NEEDS[n])
        frames.append({"at": [w[0] for w in work], "done": {n: len(done[n]) for n in NEEDS}, "own": sorted(own),
                       "solid": sorted(n for n in NEEDS if solid(n)), "wasted": wasted, "refused": refused})
    return {"frames": frames}


runs = {"graph": simulate(True), "alone": simulate(False)}
total = sum(LEMMAS.values())
for name, label in (("alone", "nobody sees the whole"), ("graph", "a shared graph of statements")):
    f = runs[name]["frames"][-1]
    when = next((t + 1 for t, x in enumerate(runs[name]["frames"]) if "fermat" in x["solid"]), None)
    print(f"{label:30} proved {sum(f['done'].values()):>2}/{total}   done twice {f['wasted']:>3}   refused by Lean {f['refused']:>3}   "
          + (f"the theorem is proved at time {when}" if when else "the theorem is NOT proved"))
results.save("09i_proof_team", {"agents": AGENTS, "needs": NEEDS, "lemmas": LEMMAS, "total": total, "runs": runs})
