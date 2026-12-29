"""
Step 13 (b) - The nine challenges: every way to build each request, measured.

For every challenge in challenges.py this runs ALL the choices (one option for every part of the request):
  1. send the request to the model (temperature 0, the answer cut after 500 tokens)
  2. check the answer with plain code: quality = checks passed / checks
  3. price it as claude-sonnet-5-6, because output tokens cost 5x and cached tokens cost 0.05x
The best way is the cheapest one that is fully right. The last challenge uses the recordings of step 14.

Your turn: play in the lab page (tab 12), or change an option in challenges.py and run
    python step13_challenge/13b_prompt_challenges.py late          (only one challenge; the others keep their recording)
All of them take about 40 minutes on a CPU.
"""
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "lib"))
import llm  # noqa: E402
import meter  # noqa: E402
from challenges import CHALLENGES, MAX_TOKENS, combos, grade, quality, request  # noqa: E402
from results import save  # noqa: E402


def unload() -> None:
    """Take the model out of memory, so it also forgets the prompts it has cached (step 4).
    Every recorded time is then a clean, uncached one; loading time is not counted."""
    if llm.online():
        llm._json("POST", "/api/generate", {"model": llm.MODEL, "keep_alive": 0})


def run_chat(c: dict, choice) -> dict:
    messages, tools = request(c, choice)
    unload()
    r = llm.chat(messages, tools=tools, max_tokens=MAX_TOKENS)
    text = r.text or " ".join(f"{t['function']['name']}({json.dumps(t['function']['arguments'])})" for t in r.tool_calls)
    checks = grade(c, text)
    return {"answer": text, "input": r.usage.input, "output": r.usage.output, "seconds": round(r.usage.seconds, 2),
            "cut": r.usage.output >= MAX_TOKENS, "dollars": meter.dollars(r.usage), "checks": checks, "quality": quality(checks)}


def close(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b)) / math.sqrt(sum(x * x for x in a) * sum(y * y for y in b))


def run_session(c: dict, choice, vectors, memo: dict) -> dict:
    """The questions one after the other. A question close enough to a saved one gets the saved answer.
    The time is different in every request, so with the time first nothing can come from the prefix cache."""
    order, saved, how = (p["options"][i] for p, i in zip(c["parts"], choice))
    turns, shared = [], llm.count_tokens(c["rules"])
    for i, (question, must) in enumerate(c["questions"]):
        near = max(((close(vectors[i], vectors[t["i"]]), t) for t in turns if not t["hit"]), key=lambda x: x[0], default=None)
        if saved["limit"] and near and near[0] >= saved["limit"]:
            text = near[1]["answer"]
            turns.append({"i": i, "hit": True, "score": round(near[0], 2), "like": near[1]["i"], "answer": text, "input": 0, "output": 0,
                          "cached": 0, "seconds": 0, "dollars": 0, "ok": bool(re.search(must, text, re.I))})
            continue
        first = not any(not t["hit"] for t in turns)
        key = (order["text"], how["text"], i)
        if key not in memo:
            time, ask = f"Time: {c['times'][i]}", f"{question} {how['text']}"
            system, user = (f"{time}\n{c['rules']}", ask) if order["text"] == "first" else (c["rules"], f"{time}\n{ask}")
            if first:
                unload()
            memo[key] = llm.chat([{"role": "system", "content": system}, {"role": "user", "content": user}], max_tokens=MAX_TOKENS)
        r = memo[key]
        same = shared if order["text"] == "last" and not first else 0
        turns.append({"i": i, "hit": False, "answer": r.text, "input": r.usage.input, "output": r.usage.output, "cached": same,
                      "seconds": round(r.usage.seconds, 2), "dollars": meter.cached_dollars(r.usage, same),
                      "ok": bool(re.search(must, r.text, re.I))})
    total = {k: sum(t[k] for t in turns) for k in ("input", "output", "cached", "seconds", "dollars")}
    return total | {"seconds": round(total["seconds"], 2), "turns": turns, "quality": sum(t["ok"] for t in turns) / len(turns)}


def recorded_models(c: dict) -> tuple[list[dict], dict]:
    """The tasks and their six recorded ways (step 14) become the parts and the options of this challenge."""
    d = json.loads((ROOT / "data" / "results" / "14_model_effort.json").read_text(encoding="utf-8"))["data"]
    ways = ["strong/high", "strong/medium", "strong/low", "small/high", "small/medium", "small/low"]
    where = [next(i for i, t in enumerate(d["tasks"]) if t["name"] == name) for name in c["tasks"]]
    parts = [{"name": d["tasks"][i]["level"].capitalize() + ": " + d["tasks"][i]["name"], "task": i, "options":
              [{"label": w.replace("/", ", "), "way": w, "text": "", "tabs": [10], "why": ""} for w in ways]} for i in where]
    runs = {}
    for choice in combos({"parts": parts}):
        turns = [d["runs"][ways[k]][i] for k, i in zip(choice, where)]
        runs["-".join(map(str, choice))] = {"turns": [{k: t[k] for k in ("input", "output", "seconds", "dollars", "ok")} | {"answer": t["text"]}
                                                     for t in turns],
                                            "quality": sum(t["ok"] for t in turns) / len(turns)} | \
            {k: sum(t[k] for t in turns) for k in ("input", "output", "seconds", "dollars")}
    return parts, runs


if __name__ == "__main__":
    want = sys.argv[1:]
    print(llm.mode_banner(), "\n")
    llm.warm_up()
    out = []
    for c in CHALLENGES:
        if want and c["id"] not in want:
            continue
        c, runs = dict(c), {}
        if c["kind"] == "models":
            c["parts"], runs = recorded_models(c)
        elif c["kind"] == "session":
            vectors, memo = llm.embed([q for q, _ in c["questions"]]), {}
            runs = {"-".join(map(str, k)): run_session(c, k, vectors, memo) for k in combos(c)}
        else:
            runs = {"-".join(map(str, k)): run_chat(c, k) for k in combos(c)}
        for p in c["parts"]:
            for o in p["options"]:
                o["tokens"] = llm.count_tokens(o["text"]) if o["text"] else 0
        waste = "-".join("0" for _ in c["parts"])
        right = [k for k in runs if runs[k]["quality"] == 1]
        best = min(right, key=lambda k: runs[k]["dollars"]) if right else waste
        print(f"== {c['title']}: {c['goal']}")
        for name, k in [("wasteful", waste), ("best", best)] + ([] if c["kind"] == "models" else [("", k) for k in runs if k not in (waste, best)]):
            r = runs[k]
            print(f"   {name:9} {k:8} in {r['input']:>5}  out {r['output']:>4} {r['seconds']:6.1f}s  "
                  f"{meter.money(r['dollars']):>10}  quality {r['quality']:4.0%}", flush=True)
        print(f"   -> {runs[waste]['dollars'] / runs[best]['dollars']:.1f}x cheaper, {len(right)} of {len(runs)} ways are right\n", flush=True)
        out.append(c | {"runs": runs, "wasteful": waste, "best": best})
    if want:                      # keep the other challenges as they were recorded
        old = json.loads((ROOT / "data" / "results" / "13b_challenges.json").read_text(encoding="utf-8"))["data"]["challenges"]
        new = {c["id"]: c for c in out}
        out = [new.get(c["id"], c) for c in old]
    save("13b_challenges", {"max_tokens": MAX_TOKENS, "challenges": out})
