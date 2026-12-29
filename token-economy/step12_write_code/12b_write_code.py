"""
Step 12b - Ask the model for CODE, not for the work.

A task over data: 120 students, and three questions about them. Two ways to use the model:

  do the job     send all 120 rows and ask for the answers. Every row is input tokens, the model
                 must do arithmetic in its head (it is bad at that), and 10x more rows cost 10x more,
                 until they do not fit in the context window at all.
  write code     send the column names, 3 example rows and the task, and ask for a Python function.
                 OUR computer runs it on all the rows: exact, in milliseconds, and the prompt does
                 not grow with the data. Tomorrow's data costs 0 tokens: the script is already written.

If the script crashes, the error message goes back to the model once (a short, cheap feedback loop).
This is how coding agents such as Claude Code work: they write grep, find and small scripts and read
only the result, instead of reading every file into the context.

Run:  python step12_write_code/12b_write_code.py
"""
import json
import random
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
import meter  # noqa: E402
from results import save  # noqa: E402

FIRST = ["Noa", "Amit", "Yael", "Omer", "Shira", "Itai", "Maya", "Daniel", "Tamar", "Yonatan", "Lior", "Roni",
         "Eden", "Ariel", "Gal", "Hila", "Nadav", "Michal", "Ido", "Dana"]
LAST = ["Levi", "Cohen", "Mizrahi", "Peretz", "Biton", "Friedman", "Katz", "Azulay", "Golan", "Shapiro"]
KEYS = ["id", "name", "lab1", "lab2", "lab3", "lab4", "exam"]


def students(n: int, seed: int = 12) -> list[dict]:
    """n made-up students (the same every run)."""
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        base = rnd.randint(40, 98)
        labs = [max(0, min(100, base + rnd.randint(-15, 15))) for _ in range(4)]
        out.append(dict(zip(KEYS, [4001 + i, f"{FIRST[i % 20]} {LAST[(i * 7 + i // 20) % 10]}", *labs,
                                   max(0, min(100, base + rnd.randint(-25, 20)))])))
    return out


def csv(rows: list[dict]) -> str:
    return ",".join(KEYS) + "\n" + "\n".join(",".join(str(r[k]) for k in KEYS) for r in rows)


TASK = ("The final grade is round(0.7 * exam + 0.3 * the average of lab1..lab4). A student passes with an exam "
        "grade of at least 55 AND a lab average of at least 60. Answer three questions: passed = how many students "
        "passed; top_student = the name of the student with the highest final grade; average_final = the average "
        "final grade of all students, rounded to 1 decimal.")


def truth(rows: list[dict]) -> dict:
    """The right answers, computed by plain code (what we grade against)."""
    lab = lambda r: (r["lab1"] + r["lab2"] + r["lab3"] + r["lab4"]) / 4
    final = lambda r: round(0.7 * r["exam"] + 0.3 * lab(r))
    return {"passed": sum(r["exam"] >= 55 and lab(r) >= 60 for r in rows),
            "top_student": max(rows, key=final)["name"],
            "average_final": round(sum(final(r) for r in rows) / len(rows), 1)}


def grade(got: dict, want: dict) -> dict:
    """Which of the three answers are right."""
    ok = {}
    try:
        ok["passed"] = int(got.get("passed")) == want["passed"]
    except (TypeError, ValueError):
        ok["passed"] = False
    ok["top_student"] = str(got.get("top_student", "")).strip().lower() == want["top_student"].lower()
    try:
        ok["average_final"] = abs(float(got.get("average_final")) - want["average_final"]) <= 0.1
    except (TypeError, ValueError):
        ok["average_final"] = False
    return ok


def run_script(code: str, rows: list[dict]) -> tuple[dict | None, str, float]:
    """Run the model's code in a SEPARATE Python process with a time limit; rows go in on stdin.
    (A real system runs it in a sandbox: a container with no network and no access to your files.)"""
    harness = code + "\n\nimport json, sys\nprint(json.dumps(solve(json.load(sys.stdin))))\n"
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "solution.py"
        path.write_text(harness)
        t0 = time.perf_counter()
        try:
            p = subprocess.run([sys.executable, "-I", str(path)], input=json.dumps(rows), capture_output=True,
                               text=True, timeout=20, cwd=tmp)
        except subprocess.TimeoutExpired:
            return None, "timeout after 20 s", 20.0
        ms = (time.perf_counter() - t0) * 1000
    if p.returncode != 0:
        return None, p.stderr.strip().splitlines()[-1] if p.stderr.strip() else f"exit {p.returncode}", ms
    try:
        return json.loads(p.stdout.strip().splitlines()[-1]), "", ms
    except (ValueError, IndexError):
        return None, "the output was not JSON: " + p.stdout[:80], ms


def extract_code(text: str) -> str:
    m = re.search(r"\x60\x60\x60(?:python)?\n(.*?)\x60\x60\x60", text, re.S)
    return (m.group(1) if m else text).strip()


SCHEMA = {"type": "object", "properties": {"passed": {"type": "integer"}, "top_student": {"type": "string"},
                                           "average_final": {"type": "number"}},
          "required": ["passed", "top_student", "average_final"]}

if __name__ == "__main__":
    print(llm.mode_banner(), "\n")
    llm.warm_up()
    N = 120
    data = students(N)
    want = truth(data)
    table_tokens = llm.count_tokens(csv(data))
    print(f"   {N} students as CSV: {table_tokens} tokens.   The right answers (plain code): {want}\n")
    bill = meter.Meter()

    # ---- A: the model does the job
    r = llm.ask(f"{csv(data)}\n\n{TASK}\nAnswer as JSON.", fmt=SCHEMA, max_tokens=80)
    bill.add("do the job", r.usage)
    try:
        do_answer = json.loads(r.text)
    except ValueError:
        do_answer = {}
    do_ok = grade(do_answer, want)
    print(f"   do the job:  input {r.usage.input:>5}  output {r.usage.output:>4}  {r.usage.seconds:6.1f}s   "
          f"{sum(do_ok.values())}/3 right   {do_answer}")
    do_row = {"input": r.usage.input, "output": r.usage.output, "seconds": r.usage.seconds, "answer": do_answer,
              "ok": do_ok}

    # ---- B: the model writes code, our computer runs it
    sample = csv(data[:3])
    prompt = (f"A CSV file has these columns, here are its first 3 rows:\n{sample}\n\n{TASK}\n"
              "Write a Python function solve(rows) that answers. rows is a list of dicts with these keys; every value "
              "is an int except name, a str. Return a dict with the keys passed, top_student, average_final. "
              "Use only the standard library. Reply with the code only, in one python code block.")
    messages = [{"role": "user", "content": prompt}]
    attempts, code_answer, code = [], None, ""
    for attempt in (1, 2):
        r = llm.chat(messages, max_tokens=400)
        bill.add(f"write code, try {attempt}", r.usage)
        code = extract_code(r.text)
        code_answer, error, ms = run_script(code, data) if llm.online() else (None, "offline: no code", 0.0)
        attempts.append({"input": r.usage.input, "output": r.usage.output, "seconds": r.usage.seconds,
                         "code": code, "error": error, "run_ms": ms})
        print(f"   write code, try {attempt}:  input {r.usage.input:>5}  output {r.usage.output:>4}  "
              f"{r.usage.seconds:6.1f}s   ran in {ms:5.0f} ms   " + (f"ERROR {error}" if error else f"-> {code_answer}"))
        if not error or not llm.online():
            break
        messages += [{"role": "assistant", "content": r.text},
                     {"role": "user", "content": f"Running it failed with: {error}\nFix the function. Code only."}]
    code_ok = grade(code_answer or {}, want)
    print(f"   write code:  {sum(code_ok.values())}/3 right\n")
    print("   The script the model wrote:\n      " + code.replace("\n", "\n      ") + "\n")

    # ---- the same script on 100x the data, and again tomorrow
    big = students(12000, seed=99)
    big_answer, big_error, big_ms = run_script(code, big) if code_answer else (None, "no working script", 0.0)
    big_ok = grade(big_answer or {}, truth(big))
    print(f"   The same script on {len(big):,} other students: {big_ms:.0f} ms, {sum(big_ok.values())}/3 right, 0 tokens.")
    per_row = table_tokens / N
    do_fixed = do_row["input"] - table_tokens
    code_tokens = sum(a["input"] + a["output"] for a in attempts)
    print(f"   'do the job' pays about {per_row:.1f} tokens per student: {len(big):,} students would be about "
          f"{do_fixed + per_row * len(big):,.0f} input tokens,")
    print(f"   more than the model's context window ({llm.OPTIONS['num_ctx']:,} here). 'write code' paid {code_tokens:,} tokens once.\n")
    print(bill.table(title="   the bill:"))
    print("\n   Models are good at writing code and bad at arithmetic over many rows. Let them write the program,")
    print("   let the computer run it, and read only the result. That is what Claude Code does with grep, find,")
    print("   scripts and tests, and what the code execution tool does in the Claude API (in a sandbox).")
    save("12b_write_code", {"n": N, "table_tokens": table_tokens, "truth": want, "do": do_row,
                           "code": {"attempts": attempts, "answer": code_answer, "ok": code_ok},
                           "big": {"n": len(big), "ms": big_ms, "ok": big_ok, "answer": big_answer, "error": big_error},
                           "per_row": per_row, "do_fixed": do_fixed, "code_tokens": code_tokens,
                           "num_ctx": llm.OPTIONS["num_ctx"], "prompt": prompt})
