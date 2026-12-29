"""
Step 12a - Code Mode: let the model write the code that CALLS THE TOOLS.

The task: "Which team repositories have a failing CI run, and which test failed in each?"
Two tools: list_repos() and get_ci(repo). The answer needs 13 tool calls.

  tool calls       the classic agent loop. The model asks for ONE tool call, reads the whole result,
                   asks for the next one... Every result (a 25-line CI log) stays in the conversation,
                   and every turn sends the whole conversation again (step 3): 13+ model round trips.
  code mode        the model writes ONE script that calls the tools, filters the logs and prints only
                   the answer. Our computer runs it; one short result comes back. 2 model calls in total:
                   write the script, then answer the user from its output.

Claude Code has this as an experimental feature, Code Mode: Claude writes JavaScript that makes the
tool calls (Bash, Read, Edit, ...) and Claude Code runs it, so commands can run in parallel, one result
can feed the next call, and only the part Claude needs comes back.

Run:  python step12_write_code/12a_code_mode.py
"""
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lib"))
sys.path.insert(0, str(HERE))
import llm  # noqa: E402
import meter  # noqa: E402
from ci_tools import FAILED, get_ci, list_repos  # noqa: E402
from results import save  # noqa: E402

TASK = "Which team repositories have a failing CI run, and which test failed in each? Answer with one line per failing repo: 'repo: test'."
NUM_CTX = 16384     # the tool-call loop needs room: every CI log stays in the conversation
TOOLS = [
    {"type": "function", "function": {"name": "list_repos", "description": "The names of all team repositories.",
                                      "parameters": {"type": "object", "properties": {}, "required": []}}},
    {"type": "function", "function": {"name": "get_ci", "description": "The latest CI run of one repository: status (passed or failed), duration and the full log. A failing test appears in the log as a line like tests/test_parser.py::test_empty_file FAILED, where the test name is the part after ::.",
                                      "parameters": {"type": "object", "properties": {"repo": {"type": "string", "description": "Repository name, e.g. team-01"}},
                                                     "required": ["repo"]}}},
]


def grade(text: str) -> dict:
    """repos: failing repos named; tests: of those, with the right test name; wrong: passing repos named by mistake."""
    low = text.lower()
    repos = sum(repo in low for repo in FAILED)
    tests = sum(repo in low and test.split("::")[1].lower() in low for repo, test in FAILED.items())
    wrong = sum(repo in low for repo in list_repos() if repo not in FAILED)
    return {"repos": repos, "tests": tests, "of": len(FAILED), "wrong": wrong, "right": tests == len(FAILED) and wrong == 0}


def show(g: dict) -> str:
    return f"{g['repos']}/{g['of']} failing repos, {g['tests']}/{g['of']} with the right test, {g['wrong']} wrong repos"


def run_tool(name: str, args: dict):
    if name == "list_repos":
        return list_repos()
    if name == "get_ci":
        return get_ci(str(args.get("repo", "")))
    return {"error": f"unknown tool {name}"}


def tool_loop(bill: meter.Meter) -> tuple[str, list]:
    """The classic agent loop, done the way a CAREFUL agent does it: list_repos(), then get_ci() for each repo,
    one call per model turn, every result appended to the conversation. (A 3B model cannot plan these calls
    reliably: in our runs it guessed repository names. So the harness makes the calls a good agent makes.)
    Every turn is a real request to the model, so the input tokens and seconds are measured, not estimated;
    the last turn is the model's own answer, from everything it has read."""
    messages = [{"role": "system", "content": "Use the tools to answer. Never guess a repository name."},
                {"role": "user", "content": TASK}]
    plan = [("list_repos", {})] + [("get_ci", {"repo": r}) for r in list_repos()]
    turns = []
    for turn, (name, args) in enumerate(plan, 1):
        r = llm.chat(messages, tools=TOOLS, max_tokens=1, num_ctx=NUM_CTX)    # the model reads the conversation
        call = {"function": {"name": name, "arguments": args}}
        out_tokens = llm.count_tokens(json.dumps(call))                       # what writing this tool call costs
        u = llm.Usage(r.usage.input, out_tokens, r.usage.read_s, out_tokens / 6 if llm.online() else 0.0)
        bill.add(f"tool calls: turn {turn}", u)
        label = f"{name}({', '.join(str(v) for v in args.values())})"
        turns.append({"turn": turn, "input": u.input, "output": u.output, "seconds": u.seconds, "calls": [label]})
        print(f"      turn {turn:>2}: input {u.input:>5}  output {u.output:>4}  {u.seconds:5.1f}s  {label}")
        messages.append({"role": "assistant", "content": "", "tool_calls": [call]})
        messages.append({"role": "tool", "content": json.dumps(run_tool(name, args)), "tool_name": name})
    r = llm.chat(messages, tools=TOOLS, max_tokens=200, num_ctx=NUM_CTX)
    bill.add(f"tool calls: turn {len(plan) + 1} (answer)", r.usage)
    turns.append({"turn": len(plan) + 1, "input": r.usage.input, "output": r.usage.output, "seconds": r.usage.seconds, "calls": []})
    print(f"      turn {len(plan) + 1:>2}: input {r.usage.input:>5}  output {r.usage.output:>4}  {r.usage.seconds:5.1f}s  answer")
    return r.text, turns


API = '''def list_repos() -> list[str]:
    """The names of all team repositories."""

def get_ci(repo: str) -> dict:
    """The latest CI run of one repository. Returns {"repo": str, "status": "passed" or "failed",
    "duration_s": float, "log": list[str]}. A failing test appears in the log as a line like
    "tests/test_parser.py::test_empty_file FAILED", where the test name is the part after "::"."""'''


def extract_code(text: str) -> str:
    m = re.search(r"\x60\x60\x60(?:python)?\n(.*?)\x60\x60\x60", text, re.S)
    return (m.group(1) if m else text).strip()


def run_script(code: str) -> tuple[str, str, float]:
    """Run the model's script in a separate Python process with a time limit; the real tools are importable."""
    harness = f"import sys\nsys.path.insert(0, {str(HERE)!r})\nfrom ci_tools import list_repos, get_ci\n\n{code}\n"
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "script.py"
        path.write_text(harness)
        t0 = time.perf_counter()
        try:
            p = subprocess.run([sys.executable, "-I", str(path)], capture_output=True, text=True, timeout=20, cwd=tmp)
        except subprocess.TimeoutExpired:
            return "", "timeout after 20 s", 20000.0
        ms = (time.perf_counter() - t0) * 1000
    if p.returncode != 0:
        return p.stdout, (p.stderr.strip().splitlines() or [f"exit {p.returncode}"])[-1], ms
    return p.stdout.strip(), "", ms


def code_mode(bill: meter.Meter) -> tuple[str, dict]:
    """The model writes a script; the computer runs it; the model reads ONLY what the script printed and
    either answers or sends a better script (up to 3 rounds) - the way Claude Code's Code Mode works."""
    prompt = (f"You can use these Python functions (they are already imported):\n{API}\n\nTask: {TASK}\n"
              "Write a short Python script that calls the functions and prints ONLY what the task asks for: for each failing "
              "repo, find the log line that ends with FAILED and print the repo and the test name from that line. "
              "Reply with the code only, in one python code block.")
    messages = [{"role": "user", "content": prompt}]
    info = {"tries": [], "result_tokens": 0}
    answer = ""
    for attempt in (1, 2, 3):
        r = llm.chat(messages, max_tokens=300, num_ctx=NUM_CTX)
        bill.add(f"code mode: round {attempt}", r.usage)
        if attempt > 1 and "\x60\x60\x60" not in r.text:          # no new script: this is the final answer
            answer = r.text
            info["tries"][-1]["verdict"] = "answered"
            print(f"      round {attempt}: input {r.usage.input:>5}  output {r.usage.output:>4}  {r.usage.seconds:5.1f}s   answered")
            break
        code = extract_code(r.text)
        out, error, ms = run_script(code) if llm.online() else ("", "offline: no code", 0.0)
        result = f"ERROR: {error}" if error else (out or "(nothing)")
        info["tries"].append({"input": r.usage.input, "output": r.usage.output, "seconds": r.usage.seconds,
                              "code": code, "stdout": out, "error": error, "run_ms": ms, "result_tokens": llm.count_tokens(result)})
        info["result_tokens"] += info["tries"][-1]["result_tokens"]
        print(f"      round {attempt}: input {r.usage.input:>5}  output {r.usage.output:>4}  {r.usage.seconds:5.1f}s   "
              f"script ran in {ms:4.0f} ms, printed {info['tries'][-1]['result_tokens']} tokens" + (f"  ERROR {error}" if error else ""))
        if not llm.online():
            break
        messages += [{"role": "assistant", "content": r.text},
                     {"role": "user", "content": f"Your script printed:\n{result}\n\nCheck it: does every line show a repo AND the name "
                                                 "of the test that failed in it? If yes, reply with the final answer as plain text "
                                                 "lines, no code. If not, reply with a corrected script."}]
    else:
        r = llm.chat(messages + [{"role": "user", "content": "Give the final answer now, as plain text lines."}], max_tokens=150, num_ctx=NUM_CTX)
        bill.add("code mode: final answer", r.usage)
        answer = r.text
    return answer, info


if __name__ == "__main__":
    print(llm.mode_banner(), "\n")
    llm.warm_up()
    one_log = llm.count_tokens(json.dumps(get_ci("team-01")))
    print(f"   {TASK}\n   One CI result is {one_log} tokens; the answer needs list_repos() and 12 x get_ci().\n")

    loop_bill, code_bill = meter.Meter(), meter.Meter()
    print("   1) tool calls, one per model turn")
    loop_answer, turns = tool_loop(loop_bill)
    lg = grade(loop_answer)
    print(f"      -> {show(lg)}")
    print("      " + loop_answer.replace("\n", "\n      ")[:600] + "\n")

    print("   2) code mode: one script makes the calls")
    code_answer, info = code_mode(code_bill)
    cg = grade(code_answer)
    print(f"      -> {show(cg)}")
    print("      " + code_answer.replace("\n", "\n      ")[:600] + "\n")
    for i, t in enumerate(info["tries"], 1):
        print(f"   Script {i} (the model wrote it):\n      " + t["code"].replace("\n", "\n      "))
        print(f"   ...it printed ({t['result_tokens']} tokens; the 12 CI logs it read never entered the context):")
        print("      " + (t["stdout"] or t["error"] or "(nothing)").replace("\n", "\n      ") + "\n")

    lt, ct = loop_bill.total, code_bill.total
    print(f"   {'':26} {'model calls':>11} {'input':>7} {'output':>7} {'local s':>8} {meter.DEFAULT:>18}  right")
    for name, b, t, g in [("tool calls", loop_bill, lt, lg), ("code mode", code_bill, ct, cg)]:
        print(f"   {name:26} {len(b.lines):>11} {t.input:>7} {t.output:>7} {t.seconds:>8.1f} {meter.money(b.cost()):>18}  "
              f"repos {g['repos']}/{g['of']}, tests {g['tests']}/{g['of']}" + (f", {g['wrong']} wrong" if g["wrong"] else ""))
    if ct.input:
        print(f"\n   code mode: {lt.input / ct.input:.1f}x fewer input tokens ({len(loop_bill.lines)} model calls with tools, {len(code_bill.lines)} in code mode).")
    print("   In the loop, every CI log is read by the model and then sent AGAIN on every later turn.")
    print("   In code mode the logs stay in the script; only the lines the model needs come back.")
    save("12a_code_mode", {"task": TASK, "one_log_tokens": one_log, "num_ctx": NUM_CTX,
                           "loop": {"turns": turns, "answer": loop_answer, "grade": lg, "input": lt.input, "output": lt.output,
                                    "seconds": lt.seconds, "calls": len(loop_bill.lines), "dollars": loop_bill.cost()},
                           "code": {**info, "answer": code_answer, "grade": cg, "input": ct.input, "output": ct.output,
                                    "seconds": ct.seconds, "calls": len(code_bill.lines), "dollars": code_bill.cost()},
                           "truth": FAILED, "sample_log": get_ci("team-03")})
