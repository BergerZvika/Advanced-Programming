"""
Step 9e - Starting agents is easy. Stopping them is the hard part.

  race and cancel   ask three agents, take the first GOOD answer, cancel the others: they cost money while they run
  one fails         by default gather() raises at once and the others keep running, unseen
  timeout           every wait needs a limit
  backpressure      a queue with a maximum size makes a fast producer wait for slow workers

Run:  python3 step9_concurrency/09e_cancel.py
"""
import asyncio
import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

billed: list[str] = []


async def agent(name: str, seconds: float, answer: str = "ok", fail: bool = False) -> str:
    try:
        await asyncio.sleep(seconds)
        if fail:
            raise RuntimeError(f"{name} crashed")
        billed.append(f"{name} ran to the end")
        return f"{name}: {answer}"
    except asyncio.CancelledError:
        billed.append(f"{name} cancelled")                     # clean up here (locks, files, leases), then...
        raise                                                  # ...ALWAYS re-raise, or the cancel is lost


async def race() -> str | None:
    tasks = {asyncio.create_task(agent("fast", 0.05, "BAD")), asyncio.create_task(agent("medium", 0.10)), asyncio.create_task(agent("slow", 0.50))}
    winner = None
    while tasks and not winner:
        done, tasks = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        winner = next((t.result() for t in done if not t.exception() and "BAD" not in t.result()), None)       # the first GOOD one
    [t.cancel() for t in tasks]
    await asyncio.gather(*tasks, return_exceptions=True)       # wait until they have really stopped
    return winner


async def backpressure(size: int) -> int:
    """How many finished drafts are waiting for the slow reviewer at the worst moment? size 0 = no limit"""
    q, worst = asyncio.Queue(maxsize=size), 0

    async def writer():
        nonlocal worst
        for i in range(20):
            await asyncio.sleep(0.001)
            await q.put(i)                                     # waits here when the queue is full
            worst = max(worst, q.qsize())
        await q.put(None)

    async def reviewer():
        while await q.get() is not None:
            await asyncio.sleep(0.01)
    await asyncio.gather(writer(), reviewer())
    return worst


async def main() -> dict:
    out = {}
    t = time.perf_counter()
    out["winner"] = await race()
    out["race_ms"], out["race"] = round(1000 * (time.perf_counter() - t)), sorted(billed)
    print(f"race: '{out['winner']}' after {out['race_ms']} ms   {out['race']}")

    billed.clear()
    try:
        await asyncio.gather(agent("A", 0.01, fail=True), agent("B", 0.05))
    except RuntimeError as e:
        print(f"\ngather: we got '{e}' and lost sight of B...", end=" ")
    await asyncio.sleep(0.06)
    out["orphan"] = list(billed)
    print(f"but later: {billed}")
    got = await asyncio.gather(agent("A", 0.01, fail=True), agent("B", 0.05), return_exceptions=True)
    out["kept"] = [str(x) for x in got]
    print(f"with return_exceptions=True we see everything: {out['kept']}")

    try:
        await asyncio.wait_for(agent("stuck", 60), timeout=0.05)
    except asyncio.TimeoutError:
        out["timeout"] = "stopped after 50 ms"
        print(f"\ntimeout: the stuck agent was {out['timeout']}")

    out["queue"] = {"no limit": await backpressure(0), "limit 3": await backpressure(3)}
    print(f"\ndrafts waiting for the reviewer at the worst moment: {out['queue']}")
    return out

results.save("09e_cancel", asyncio.run(main()))
