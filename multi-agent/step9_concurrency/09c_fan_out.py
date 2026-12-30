"""
Step 9c - Concurrency is not parallelism. Do more agents at once finish sooner?

Part 1, MEASURED on a real local Ollama: 1, 2 and 4 calls at the same time.
Part 2, a simulated cloud API that works in parallel but has a rate limit: 24 calls with a different cap on
calls in flight. Too few: slow. Too many: refused calls (HTTP 429), waiting, retries.

Run:  python3 step9_concurrency/09c_fan_out.py          (part 1 is replayed when there is no Ollama)
"""
import asyncio
import random
import time
from concurrent.futures import ThreadPoolExecutor
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm, results  # noqa: E402,E401


def real_fan_out() -> list[dict]:
    if not llm.available(llm.SMALL):
        return (results.load("09c_fan_out") or {}).get("real", [])

    def call(i):
        return llm.chat([{"role": "user", "content": f"Count from {i} upwards, numbers only."}], max_tokens=40, record=False)
    call(0)                                                    # load the model first
    rows = []
    for n in (1, 2, 4):
        with ThreadPoolExecutor(n) as pool:
            t, replies = llm.wall(lambda: list(pool.map(call, range(1, n + 1))))
        rows.append({"n": n, "seconds": round(t, 1), "tokens": sum(r.output for r in replies)})
    return rows


class CloudAPI:
    """Each call takes 100 ms. At most 6 may run at once: the 7th is refused."""
    LIMIT = 6

    def __init__(self):
        self.busy, self.refused = 0, 0

    async def call(self):
        if self.busy >= self.LIMIT:
            self.refused += 1
            raise ConnectionError("429 Too Many Requests")
        self.busy += 1
        try:
            await asyncio.sleep(0.1)
        finally:
            self.busy -= 1


async def fan_out(cap: int, jobs: int = 24) -> dict:
    api, gate, rnd = CloudAPI(), asyncio.Semaphore(cap), random.Random(1)
    t = time.perf_counter()

    async def job():
        async with gate:                                       # at most 'cap' agents inside
            for attempt in range(20):
                try:
                    return await api.call()
                except ConnectionError:                        # wait longer each time, plus a random part (jitter)
                    await asyncio.sleep(min(0.8, 0.05 * 2 ** attempt) * (0.5 + rnd.random()))
            raise RuntimeError("gave up")
    await asyncio.gather(*(job() for _ in range(jobs)))
    return {"cap": cap, "ms": round(1000 * (time.perf_counter() - t)), "refused": api.refused}


real = real_fan_out()
print(f"PART 1: {llm.SMALL} on this computer, 40 output tokens per call (measured)")
for r in real:
    print(f"  {r['n']} at once: {r['seconds']:5.1f} s in total, {r['tokens'] / r['seconds']:4.1f} tokens per second")
print("\nPART 2: 24 calls to a simulated cloud API, 100 ms each, limit 6 at once")
caps = [asyncio.run(fan_out(c)) for c in (1, 3, 6, 12, 24)]
for r in caps:
    print(f"  cap {r['cap']:2}: {r['ms']:5} ms, {r['refused']:3} refused calls")
results.save("09c_fan_out", {"real": real, "cloud": caps})
