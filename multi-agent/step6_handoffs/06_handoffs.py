"""
Step 6 - Handoffs. A worker knows only what you pass it.

The same four functions, the same workers. Only the handoff changes:
  vague       "Write parse_line for our expense report program"
  structured  goal, exact spec, constraints, one example, and what 'done' means

Run:  python3 step6_handoffs/06_handoffs.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import arms, expense, llm, results  # noqa: E402,E401
from team import Agent, Trace, extract_code, failures, passed, run_tests  # noqa: E402

VAGUE = {"parse_line": "Write the Python function parse_line(line) for our expense report program. It parses one expense line.",
         "total_by_category": "Write the Python function total_by_category(rows) for our expense report program. It sums expenses per category.",
         "format_report": "Write the Python function format_report(totals) for our expense report program. It formats the totals as text.",
         "build_report": "Write the Python function build_report(text) for our expense report program. It uses parse_line, total_by_category and format_report."}


def structured(name: str) -> str:
    example = "\n".join(f"{c} == {w}" for c, w in expense.TESTS.get(name, [])[:1]) or "(tested together with the others)"
    return (f"GOAL: write one function, {name}, for an expense report program.\nSPEC: {expense.SPECS[name]}\n"
            f"CONSTRAINTS: standard library only. Do not write the other functions. Do not print.\n"
            f"EXAMPLE: {example}\nDONE WHEN: every sentence of the spec holds.")


if __name__ == "__main__":
    print(llm.banner())
    out = []
    for model in (llm.SMALL, llm.STRONG):
        for style, handoff in (("vague", VAGUE.get), ("structured", structured)):
            trace, code, unit = Trace(), {}, {}
            for name in expense.SPECS:
                code[name] = extract_code(Agent(f"worker:{name}", arms.WRITE, model).ask(handoff(name), trace, "write"))
            for name, tests in expense.TESTS.items():
                rows = run_tests(code[name], tests)
                unit[name] = {"ok": passed(rows), "failed": failures(rows)}
            whole = run_tests("\n\n".join(code.values()), expense.WHOLE)
            print(f"\n{model}  {style.upper()} handoff:  {sum(u['ok'] for u in unit.values())}/3 functions,  whole program {'PASS' if passed(whole) else 'fail'}")
            for name, u in unit.items():
                print(f"  {name:18} {'PASS' if u['ok'] else 'fail  ' + u['failed'][:170]}")
            out.append({"model": model, "style": style, "unit": unit, "whole": passed(whole), "whole_failed": failures(whole),
                        "code": code, "handoffs": {n: handoff(n) for n in expense.SPECS}, **trace.cost()})
    results.save("06_handoffs", out)
