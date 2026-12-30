"""
Step 12a - Tracing: one id for the request, one span for every agent, model call and tool.

With one agent you can read the log. With six agents working at the same time the lines are mixed, and the question
"why is this wrong?" needs a tree: who asked whom, with what text, and what came back.
contextvars carries the parent span into every asyncio task, so nobody has to pass it by hand.

No model needed. Run:  python3 step12_trace_security/12a_trace.py
"""
import asyncio
import contextvars
import itertools
import time
from contextlib import contextmanager
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

current = contextvars.ContextVar("span", default=None)
spans, ids, t0 = [], itertools.count(1), time.perf_counter()


@contextmanager
def span(name: str, **info):
    s = {"id": next(ids), "parent": current.get(), "name": name, "start": round(1000 * (time.perf_counter() - t0)), **info}
    spans.append(s)
    token = current.set(s["id"])
    try:
        yield s
    except Exception as e:
        s["error"] = str(e)
        raise
    finally:
        s["end"] = round(1000 * (time.perf_counter() - t0))
        current.reset(token)


async def worker(name, ms, tokens, bad=False):
    with span(f"worker {name}"):
        with span("model call", tokens=tokens):
            await asyncio.sleep(ms / 1000)
        with span("run tests") as s:
            await asyncio.sleep(0.02)
            if bad:
                s["error"] = "1 of 4 tests failed"


async def main():
    with span("request 7f3a: build the expense report"):
        with span("lead: plan", tokens=900):
            await asyncio.sleep(0.08)
        await asyncio.gather(worker("parse_line", 120, 600, bad=True), worker("total_by_category", 60, 350), worker("format_report", 90, 500))
        with span("worker parse_line (retry)"):
            with span("model call", tokens=700):
                await asyncio.sleep(0.10)
            with span("run tests"):
                await asyncio.sleep(0.02)
        with span("integration test"):
            await asyncio.sleep(0.03)


def show(parent=None, depth=0):
    for s in spans:
        if s["parent"] == parent:
            print(f"{'  ' * depth + s['name']:44} {s['start']:4} -> {s['end']:4} ms  {str(s.get('tokens', '')):>5}  {s.get('error', '')}")
            show(s["id"], depth + 1)


asyncio.run(main())
show()
end = max(s["end"] for s in spans)
print(f"\n{sum(s.get('tokens', 0) for s in spans)} tokens, {end} ms. The slow part is the retry: it exists because of ONE failed test.")
results.save("12a_trace", spans)
