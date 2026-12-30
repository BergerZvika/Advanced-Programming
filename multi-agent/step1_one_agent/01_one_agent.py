"""
Step 1 - One agent: a model + a tool + a loop + a way to stop.

The model writes a function. The PROGRAM runs the tests and sends the failures back. The loop ends
when the tests pass, or after 3 tries. That is already an agent; everything later is built from it.

Three tasks, chosen because each ends differently: the loop repairs the code; the loop is stuck; the tests
pass although the code is wrong.

Run:  python3 step1_one_agent/01_one_agent.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import arms, llm, results  # noqa: E402,E401
from tasks import TASKS, task as make_task  # noqa: E402
from team import passed, run_tests  # noqa: E402

INITIALS = make_task("initials", "initials(name) returns the first letter of every word, upper case, each followed by a dot.",
                     [["initials('ada lovelace')", "'A.L.'"], ["initials('')", "''"]], [["initials('  grace  hopper ')", "'G.H.'"]])

print(llm.banner())
out = []
for task in [INITIALS] + [t for name in ("format_money", "top_words") for t in TASKS if t["name"] == name]:
    name = task["name"]
    print(f"\n=== {name}\n{task['spec']}")
    code, trace = arms.agent_loop(task)
    for i, e in enumerate(trace.events, 1):
        print(f"{i}. {e['agent']:7} {e['what']:6} " + (f"{e['input']} in + {e['output']} out tokens" if "input" in e else e["text"] or "all visible tests pass"))
    hidden = run_tests(code, task["hidden"])
    print(f"   hidden tests: {sum(r['ok'] for r in hidden)}/{len(hidden)}" + ("" if passed(hidden) else "   <- the agent does not know this"))
    out.append({"task": name, "spec": task["spec"], "events": trace.events, "hidden": hidden, "code": code, **trace.cost()})
results.save("01_one_agent", out)
