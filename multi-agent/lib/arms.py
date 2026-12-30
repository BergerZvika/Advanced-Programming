"""
arms.py - four ways to solve the same task, so they can be compared fairly on the same hidden tests.

one_call         one request, take the answer
agent_loop       ONE agent: write, run the visible tests, read the failures, fix (at most 3 tries)
writer_reviewer  TWO agents: a second model call reads the code and gives notes. No tests are run.
tested_review    TWO agents and the test runner: the reviewer must explain real failures
"""
import llm
from team import Agent, Trace, extract_code, failures, passed, run_tests

WRITE = "You are a careful Python programmer. Answer with one ```python block and nothing else. No examples, no prints."
REVIEW = ("You review Python code against its spec. Think about edge cases. Approve only if every sentence of the spec is "
          "satisfied. List concrete problems, at most 3.")
VERDICT = {"type": "object", "properties": {"problems": {"type": "array", "items": {"type": "string"}, "maxItems": 3},
                                            "approve": {"type": "boolean"}}, "required": ["problems", "approve"]}
MAX_TRIES = 3


def _spec(task) -> str:
    return f"Write this function.\n{task['spec']}\nExamples:\n" + "\n".join(f"{c} == {w}" for c, w in task["visible"])


def _fix(task, code, notes) -> str:
    return f"{_spec(task)}\n\nYour last version:\n```python\n{code}\n```\nProblems to fix:\n{notes}\nWrite the whole function again."


def one_call(task, model=llm.SMALL):
    trace = Trace()
    return extract_code(Agent("writer", WRITE, model).ask(_spec(task), trace, "write")), trace


def agent_loop(task, model=llm.SMALL):
    trace, writer = Trace(), Agent("writer", WRITE, model)
    code = extract_code(writer.ask(_spec(task), trace, "write"))
    for _ in range(MAX_TRIES - 1):                         # an agent loop must always be able to stop
        rows = run_tests(code, task["visible"])
        trace.add("tests", "pass" if passed(rows) else "fail", text=failures(rows))
        if passed(rows):
            break
        code = extract_code(writer.ask(_fix(task, code, failures(rows)), trace, "fix"))
    return code, trace


def writer_reviewer(task, model=llm.SMALL, tested=False):
    trace, writer, reviewer = Trace(), Agent("writer", WRITE, model), Agent("reviewer", REVIEW, model)
    code = extract_code(writer.ask(_spec(task), trace, "write"))
    for _ in range(MAX_TRIES - 1):
        evidence = ""
        if tested:
            rows = run_tests(code, task["visible"])
            trace.add("tests", "pass" if passed(rows) else "fail", text=failures(rows))
            if passed(rows):
                break                                      # facts beat opinions: tests pass, stop here
            evidence = f"\nThese tests FAIL:\n{failures(rows)}\nExplain what to change."
        verdict = reviewer.ask_json(f"Spec: {task['spec']}\n\nCode:\n```python\n{code}\n```{evidence}", trace, VERDICT, "review")
        if verdict is None or (verdict["approve"] and not tested):
            break
        code = extract_code(writer.ask(_fix(task, code, evidence + "\n- " + "\n- ".join(verdict["problems"])), trace, "fix"))
    return code, trace


def tested_review(task, model=llm.SMALL):
    return writer_reviewer(task, model, tested=True)


def grade(arm, tasks, model=llm.SMALL) -> dict:
    """Run one arm on every task and grade it with the hidden tests (and the visible ones)."""
    rows = []
    for t in tasks:
        code, trace = arm(t, model)
        result = run_tests(code, t["visible"] + t["hidden"])
        rows.append({"task": t["name"], "ok": passed(result), "passed": sum(r["ok"] for r in result), "of": len(result),
                     "failed": failures(result), "code": code, "events": trace.events, **trace.cost()})
        print(f"  {t['name']:16} {'PASS' if rows[-1]['ok'] else 'fail'}  {rows[-1]['passed']}/{len(result)} tests"
              f"  {rows[-1]['calls']} calls {rows[-1]['tokens']:5} tokens {rows[-1]['seconds']:5.0f} s", flush=True)
    return {"arm": arm.__name__, "model": model, "solved": sum(r["ok"] for r in rows), "of": len(rows),
            "tokens": sum(r["tokens"] for r in rows), "calls": sum(r["calls"] for r in rows),
            "seconds": round(sum(r["seconds"] for r in rows), 1), "rows": rows}


def summary(g: dict) -> str:
    return f"{g['arm']:16} solved {g['solved']}/{g['of']}   {g['calls']:3} calls  {g['tokens']:6} tokens  {g['seconds']:5.0f} s"
