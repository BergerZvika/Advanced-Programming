"""
Step 5 - Trim what TOOLS return. The model pays for every line it reads.

An agent calls a tool "read_log" and the tool returns 150 lines. All of them become input tokens
now, and again on every later turn of the loop (step 3). Most agents waste most of their tokens
here, not in the prompt you wrote.

Four ways to give the model the same log, one question:
  full      the whole log
  tail      the last 40 lines (what many tools do by default: cheap, and here WRONG)
  grep      only the ERROR lines
  summary   plain code counts the errors first; the model gets a 5-line table

Run:  python step5_tool_output/05_trim_tool_output.py
"""
import random
from collections import Counter
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
import meter  # noqa: E402
from results import save  # noqa: E402

QUESTION = "Which error appears most often in this log, and in which service? Answer in one sentence."


def make_log(lines: int = 150) -> list[str]:
    """A made-up server log (the same every run). Most of the errors are in the first half."""
    rnd = random.Random(7)
    errors = ["payments ERROR TimeoutError: bank-gateway did not answer in 5s"] * 9 + \
             ["cart ERROR KeyError: 'sku' in add_item"] * 5 + ["auth ERROR InvalidSignature: token rejected"] * 3
    info = ["auth INFO login ok user={u}", "cart INFO add_item sku=A{u} qty=1", "search INFO query took {u}ms",
            "payments INFO charge ok order={u}", "cart INFO checkout started order={u}", "search INFO cache hit key=q{u}"]
    slots = sorted(rnd.sample(range(5, 100), len(errors)))   # every error before line 100
    rnd.shuffle(errors)
    out, e = [], 0
    for i in range(lines):
        t = f"2026-12-23T10:{i // 60:02d}:{i % 60:02d}"
        if e < len(errors) and i == slots[e]:
            out.append(f"{t} {errors[e]}")
            e += 1
        else:
            out.append(f"{t} {rnd.choice(info).format(u=rnd.randint(100, 999))}")
    return out


def summary(log: list[str]) -> str:
    counts = Counter(" ".join(line.split()[1:3]) + " " + line.split(" ERROR ")[1].split(":")[0]
                     for line in log if " ERROR " in line)
    return "count  service  level  error\n" + "\n".join(f"{n:>5}  {k}" for k, n in counts.most_common())


def is_right(answer: str) -> bool:
    low = answer.lower()
    return "payment" in low and "timeout" in low


if __name__ == "__main__":
    print(llm.mode_banner(), "\n")
    llm.warm_up()
    log = make_log()
    views = {
        "full": "\n".join(log),
        "tail": "\n".join(log[-40:]),
        "grep": "\n".join(line for line in log if " ERROR " in line),
        "summary": summary(log),
    }
    print("   The code's own count (the truth):\n      " + summary(log).replace("\n", "\n      ") + "\n")
    rows, bill = [], meter.Meter()
    for name, text in views.items():
        r = llm.ask(f"Tool result of read_log:\n{text}\n\n{QUESTION}", max_tokens=50)
        bill.add(name, r.usage)
        ok = is_right(r.text)
        rows.append({"view": name, "lines": text.count("\n") + 1, "input": r.usage.input, "output": r.usage.output,
                     "read_s": r.usage.read_s, "correct": ok, "answer": r.text})
        print(f"   {name:8} {text.count(chr(10)) + 1:>4} lines {r.usage.input:>6} tokens  {r.usage.read_s:6.1f}s  "
              f"{'RIGHT' if ok else 'wrong'}  {r.text[:70]}")
    print()
    print(bill.table(title="   the bill:"))
    print("\n   'tail' is cheap and wrong: the errors were earlier. 'summary' is cheapest AND reliable:")
    print("   counting is a job for code, not for a language model. Let tools filter, count and cut,")
    print("   return a few lines plus how many were left out, and let the model ask for more.")
    save("05_tool_output", {"rows": rows, "views": views, "truth": summary(log), "question": QUESTION})
