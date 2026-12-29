"""
record_traces.py - run the steps again and save every REQUEST the model really got and every reply it really gave.

data/results/ keeps the numbers; this keeps the text behind them, as tokens, so the lab page can show
"click a bar -> see the tokens". For every request:
  prompt   the exact text after the chat template (Ollama renders it for us), cut into the model's real token ids
  reply    what the model wrote, as token ids
  counts   Ollama's own prompt_eval_count / eval_count, to check our token list against (field "check")
The measured results in data/results/ are NOT touched: the numbers of this run go to data/traces/results/.

Run:  python data/record_traces.py            (every step; about 45 minutes on a CPU)
      python data/record_traces.py texts      (only the token lists of texts in data/results, seconds)
      python data/record_traces.py 03 05      (only the scripts whose name starts with 03 or 05)
"""
import importlib.util
import json
import re
import runpy
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "traces"
sys.path.insert(0, str(ROOT / "lib"))
import llm  # noqa: E402
import results  # noqa: E402

ARGS = {"13_scoreboard": ["wasteful", "lean"]}
SKIP = {"00a_bpe_from_scratch", "00b_real_tokenizer", "13b_prompt_challenges"}   # 13b: its prompts and answers are in data/results


def tokenizer():
    """encode() of step 0b, plus the special tokens the chat template uses."""
    spec = importlib.util.spec_from_file_location("bpe", ROOT / "step0_tokenizer" / "00b_real_tokenizer.py")
    bpe = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bpe)
    vocab, rank = bpe.load()
    ids = {t: i for i, t in enumerate(vocab)}
    special = re.compile("(" + "|".join(re.escape(t) for t in vocab[128000:]) + ")")

    def encode(text: str) -> list[int]:
        out = []
        for part in special.split(text):
            if part in ids and ids[part] >= 128000:
                out.append(ids[part])
            elif part:
                out += bpe.encode(part, ids, rank)
        return out
    return encode


def render(body: dict) -> str:
    return real_json("POST", "/api/chat", {**body, "_debug_render_only": True})["_debug_info"]["rendered_template"]


real_json = llm._json


def entry(encode, body: dict, prompt: str, data: dict, text: str) -> dict:
    p, o = encode(prompt), encode(text)
    cut = data.get("done_reason") == "length"
    return {"input": data.get("prompt_eval_count", 0), "output": data.get("eval_count", 0),
            "read_s": round(data.get("prompt_eval_duration", 0) / 1e9, 3), "write_s": round(data.get("eval_duration", 0) / 1e9, 3),
            "cut": cut, "tools": len(body.get("tools") or []), "messages": body["messages"], "text": text,
            "prompt_ids": p, "reply_ids": o,
            "check": {"prompt": len(p) + 1 - data.get("prompt_eval_count", 0),                  # +1: start-of-text
                      "reply": len(o) + (0 if cut else 1) - data.get("eval_count", 0)}}         # +1: end-of-turn


def trace(path: Path) -> None:
    encode, log = tokenizer(), []

    def spy(method, url, body=None, timeout=900):
        data = real_json(method, url, body, timeout)
        if url == "/api/chat" and body["messages"][-1].get("content") != "Say OK.":
            prompt, text = render(body), data["message"].get("content", "")
            if data["message"].get("tool_calls"):       # Ollama parsed the reply into a call: ask for the raw text once more
                raw = real_json("POST", "/api/generate", {"model": llm.MODEL, "prompt": prompt, "raw": True, "stream": False,
                                                          "options": body["options"], "keep_alive": "10m"})
                text = raw["response"]
            log.append(entry(encode, body, prompt, data, text))
        return data

    llm._json = spy
    (OUT / "results").mkdir(parents=True, exist_ok=True)
    results.save = lambda name, data: (OUT / "results" / f"{name}.json").write_text(
        json.dumps({"model": llm.MODEL, "data": data}, ensure_ascii=False, indent=1), encoding="utf-8")
    sys.argv = [str(path)] + ARGS.get(path.stem, [])
    sys.path.insert(0, str(path.parent))
    try:
        runpy.run_path(str(path), run_name="__main__")
    finally:
        (OUT / f"{path.stem}.json").write_text(json.dumps(log, ensure_ascii=False), encoding="utf-8")


def texts() -> None:
    """Tokens of the texts that are already in data/results: the samples of step 1 and the prompt challenges of 13b,
    and the tool calls that the program (not the model) writes in the loop of step 12a."""
    encode, load = tokenizer(), lambda n: json.loads((ROOT / "data" / "results" / f"{n}.json").read_text(encoding="utf-8"))["data"]
    out, bad = {"samples": [], "formats": {}, "challenges": {}, "loop_calls": []}, 0
    for r in load("01a_count_tokens"):
        out["samples"].append(encode(r["text"]))
        bad += len(out["samples"][-1]) != r["tokens"]
    for ex in load("01b_data_formats"):
        out["formats"][ex["id"]] = [encode(r["text"]) for r in ex["rows"]]
        bad += sum(len(t) != r["tokens"] for t, r in zip(out["formats"][ex["id"]], ex["rows"]))
    sys.path.insert(0, str(ROOT / "step13_challenge"))
    from challenges import CHALLENGES, request
    asked = {c["id"]: c for c in CHALLENGES}
    for c in load("13b_challenges")["challenges"]:
        if c["kind"] != "chat":
            continue
        for way in ("wasteful", "best"):
            r = c["runs"][c[way]]
            messages, tools = request(asked[c["id"]], [int(i) for i in c[way].split("-")])
            body = {"model": llm.MODEL, "stream": False, "messages": messages} | ({"tools": tools} if tools else {})
            data = {"prompt_eval_count": r["input"], "eval_count": r["output"], "done_reason": "length" if r["cut"] else "stop"}
            e = entry(encode, body, render(body), data, r["answer"])
            bad += e["check"]["prompt"] != 0
            out["challenges"][f"{c['id']}/{way}"] = {k: e[k] for k in ("input", "output", "cut", "tools", "prompt_ids", "reply_ids")} | {"seconds": r["seconds"]}
    loop = OUT / "12a_code_mode.json"
    if loop.exists():
        log = [e for e in json.loads(loop.read_text(encoding="utf-8")) if e["tools"]]
        for m in log[-1]["messages"]:
            for call in m.get("tool_calls") or []:
                out["loop_calls"].append(encode(json.dumps(call)))
    (OUT / "texts.json").write_text(json.dumps(out), encoding="utf-8")
    print(f"texts: ok, {bad} with a different token count", flush=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--one"]:
        trace(Path(sys.argv[2]))
        sys.exit()
    if not llm.online():
        sys.exit("This needs the real model: " + llm.mode_banner())
    want = sys.argv[1:]
    for p in sorted(ROOT.glob("step*/[0-9]*.py"), key=lambda p: p.name):
        if p.stem in SKIP or (want and not any(p.name.startswith(w) for w in want)):
            continue
        t0 = time.time()
        run = subprocess.run([sys.executable, __file__, "--one", str(p)], cwd=ROOT, capture_output=True, text=True)
        f = OUT / f"{p.stem}.json"
        log = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
        bad = [e["check"] for e in log if any(e["check"].values())]
        print(f"{p.stem}: {'ok' if run.returncode == 0 else 'FAILED ' + run.stderr[-600:]} in {time.time() - t0:.0f}s, "
              f"{len(log)} requests, {len(bad)} with a different token count {bad[:6]}", flush=True)
    if not want or "texts" in want:
        texts()
