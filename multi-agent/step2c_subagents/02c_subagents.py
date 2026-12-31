"""
Step 2c - Subagents: an agent that another agent calls like a tool.

The main agent writes a TASK MESSAGE. The subagent starts with an empty context of its own, does the noisy work there,
and only its LAST MESSAGE comes back. The searches, files and logs in between never reach the main context.

  1. the context    the same job, done in the main conversation and done by a subagent
  2. the briefing   the subagent did not hear your conversation. What you do not write, it does not know

After the Claude Code documentation (https://code.claude.com/docs/en/sub-agents). Token numbers are examples, and the
bill ignores prompt caching, which makes repeated input cheaper.

No model needed. Run:  python3 step2c_subagents/02c_subagents.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

CHAT, FRESH, BRIEF, ANSWER = 30_000, 6_000, 400, 600               # chat so far, a subagent's start, task message, result
JOBS = {
    "why does the login test fail?": [("search 'session'", 8_000), ("read auth.py", 6_000), ("read session.py", 7_000),
                                      ("read token.py", 5_000), ("test log", 18_000), ("test log, again", 9_000)],
    "which port does the server use?": [("read config.py", 2_000)]}


def calls(start: int, steps: list) -> list:
    """Input of every model call: one call before each step, and one that writes the answer."""
    sizes, now = [start], start
    for _, tokens in steps:
        now += tokens
        sizes.append(now)
    return sizes


def alone(steps: list, later: int) -> dict:
    sent = calls(CHAT, steps)
    end = sent[-1] + ANSWER
    return {"main": end, "calls": len(sent), "paid": sum(sent) + later * end}


def delegated(steps: list, later: int) -> dict:
    sent = calls(FRESH + BRIEF, steps)
    end = CHAT + BRIEF + ANSWER                                    # the main agent: one call to delegate, one to answer
    return {"main": end, "sub": sent[-1] + ANSWER, "calls": len(sent) + 2, "paid": CHAT + sum(sent) + end + later * end}


# what was said or seen in the main conversation, and what happens when the task message leaves it out
FACTS = [
    {"id": "when", "say": "The test fails only after a logout.", "missing": "It tests the normal login, sees no error, and reports: cannot reproduce."},
    {"id": "read", "say": "auth.py was checked already and is fine.", "missing": "It reads auth.py again and spends 6,000 tokens on it."},
    {"id": "api", "say": "Do not change any file, only find the cause.", "missing": "It 'repairs' the test by deleting the assertion."},
    {"id": "form", "say": "Answer with file, line and cause, in 3 sentences.", "missing": "It returns a report of 4,000 tokens into the main context."}]
AUTOMATIC = "Run tests with: pnpm test   (from CLAUDE.md)"


if __name__ == "__main__":
    table = []
    for job, steps in JOBS.items():
        print(f"{job}\n   {'who':14} {'main context after':>19} {'model calls':>12} {'input paid':>11} {'+20 messages later':>19}")
        for name, f in (("main agent", alone), ("subagent", delegated)):
            now, later = f(steps, 0), f(steps, 20)
            table.append({"job": job, "who": name, **now, "paid20": later["paid"]})
            print(f"   {name:14} {now['main']:>19,} {now['calls']:>12} {now['paid']:>11,} {later['paid']:>19,}")
    print("\nThe big job: the subagent keeps 53,000 tokens of noise out of the main context, and every later message is cheaper.")
    print("The small job: two extra calls to save 2,000 tokens. Do it yourself.\n")
    print("What the subagent does not know unless you write it:")
    for f in FACTS:
        print(f"   {f['say']:52} -> without it: {f['missing']}")
    print(f"It gets this one without asking: {AUTOMATIC}")
    results.save("02c_subagents", {"chat": CHAT, "fresh": FRESH, "brief": BRIEF, "answer": ANSWER, "table": table, "facts": FACTS, "automatic": AUTOMATIC,
                                   "jobs": [{"job": j, "steps": [{"name": n, "t": t} for n, t in s]} for j, s in JOBS.items()]})
