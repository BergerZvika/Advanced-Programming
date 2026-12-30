"""
Step 5 - An orchestrator and workers. Now a MODEL splits the job, and the program checks its plan.

lead     reads the whole job, returns a plan as JSON: one task per function, with depends_on
check    plain code: is every function there once? do the dependencies exist? is there a cycle?
workers  each gets ONLY the text the lead wrote for it
tests    each function alone, then the whole program

Every plan runs twice. The lead often forgets to tell the worker what the function must be CALLED:
  trust the lead   the worker gets the lead's text and nothing else
  add the name     the PROGRAM adds the function name from the plan. Facts you already have as data do not belong to luck.

Run:  python3 step5_orchestrator/05_orchestrator.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import arms, expense, llm, results  # noqa: E402,E401
from team import Agent, Trace, extract_code, failures, passed, run_tests  # noqa: E402

NAMES = list(expense.SPECS)
PLAN = {"type": "object", "properties": {"tasks": {"type": "array", "maxItems": 6, "items": {
    "type": "object", "properties": {"function": {"type": "string", "enum": NAMES}, "instructions": {"type": "string"},
                                     "depends_on": {"type": "array", "maxItems": 4, "items": {"type": "string", "enum": NAMES}}},
    "required": ["function", "instructions", "depends_on"]}}}, "required": ["tasks"]}
LEAD = ("You lead a team of programmers. Split the job into one task per function. A worker sees ONLY your instructions for its "
        "function, so include every detail of the spec it needs. depends_on lists the functions this one calls.")


def check_plan(plan: dict | None) -> list[str]:
    """Never trust a plan written by a model: check it with code."""
    if not plan:
        return ["the plan is not valid JSON"]
    tasks, names = plan["tasks"], [t["function"] for t in plan["tasks"]]
    problems = [f"{n} appears {names.count(n)} times" for n in NAMES if names.count(n) != 1]
    deps, done = {t["function"]: set(t["depends_on"]) for t in tasks}, set()
    while ready := [n for n, d in deps.items() if n not in done and d <= done]:
        done.update(ready)
    if set(deps) - done:
        problems.append(f"cycle or missing dependency: {sorted(set(deps) - done)} can never start")
    return problems


def run(model: str, add_name: bool) -> dict:
    trace, code, unit = Trace(), {}, {}
    plan = Agent("lead", LEAD, model).ask_json(expense.JOB, trace, PLAN, "plan", max_tokens=900)
    problems = check_plan(plan)
    print(f"\n=== {model}, {'add the name' if add_name else 'trust the lead'}\nplan problems: {problems or 'none'}")
    for t in (plan or {"tasks": []})["tasks"]:
        if not add_name:                                   # the same plan both times: print it once
            print(f"  {t['function']:18} depends on {t['depends_on']}\n      {t['instructions'][:230]}")
    if not problems:
        for t in plan["tasks"]:
            text = (f"Write the Python function {t['function']}.\n" if add_name else "") + t["instructions"]
            code[t["function"]] = extract_code(Agent(f"worker:{t['function']}", arms.WRITE, model).ask(text, trace, "write"))
        for name, tests in expense.TESTS.items():
            rows = run_tests(code[name], tests)
            unit[name] = {"ok": passed(rows), "failed": failures(rows)}
            print(f"  {name:18} {'PASS' if passed(rows) else 'fail  ' + failures(rows)[:200]}")
    whole = run_tests("\n\n".join(code[n] for n in NAMES), expense.WHOLE) if code else []
    print(f"  whole program      {'PASS' if passed(whole) else 'fail  ' + (failures(whole)[:200] or 'never built')}")
    return {"model": model, "add_name": add_name, "plan": plan, "problems": problems, "unit": unit, "whole": passed(whole), "whole_failed": failures(whole),
            "code": code, **trace.cost()}


if __name__ == "__main__":
    print(llm.banner())
    results.save("05_orchestrator", [run(m, name) for m in (llm.SMALL, llm.STRONG) for name in (False, True)])
