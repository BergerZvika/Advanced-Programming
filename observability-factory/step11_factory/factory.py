"""
Step 11 - the software factory: a loop that turns firing alerts into pull requests.

  every 10 s:  firing alerts -> skip what already has an open pull request -> run the agent -> a human reviews

The rules around the agent are ordinary code:
  one open pull request per alert        (an alert that keeps firing does not produce ten of them)
  2 minutes of patience after a merge    (metrics look one minute back, so the alert still fires for a while)
  at most 2 attempts per alert           (then a human takes over)
  one incident at a time, and a limit of turns inside the agent
  everything is written to logs/factory.jsonl
  the factory never merges

Run:  python step11_factory/factory.py            the loop (needs the stack, the shop and some traffic)
      python step11_factory/factory.py --once     all three recorded incidents, one after the other, no stack
      add --claude-code to use Claude Code as the agent (step 9b)
"""
import asyncio
import json
import os
import sys
import time
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(LAB / "lib"), str(LAB / "step9_agent")]
import ops  # noqa: E402
import repo  # noqa: E402
from agent import run_agent  # noqa: E402
from claude_code import run_claude_code  # noqa: E402

MAX_ATTEMPTS = 2
PATIENCE = 120       # seconds after a merge
LOG = LAB / "logs" / "factory.jsonl"


def write_log(kind: str, **fields) -> None:
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a") as f:
        f.write(json.dumps({"time": time.strftime("%H:%M:%S"), "kind": kind, **fields}, ensure_ascii=False) + "\n")


def work_on(alert: dict) -> dict:
    result = run_claude_code(alert) if "--claude-code" in sys.argv else asyncio.run(run_agent(alert))
    write_log("agent", **result)
    print(f"\n=== {alert['name']}: " + (f"pull request #{result['pr']} waits for review" if result["pr"] else "no pull request, a human takes over")
          + f" ({result['turns']} turns, {result['seconds']} s) ===\n")
    return result


def loop() -> None:
    attempts = {}
    print("The factory is watching Prometheus. Ctrl+C stops it.")
    while True:
        handled = {pr["alert"] for pr in repo.pull_requests()
                   if pr["status"] == "open" or time.time() - pr.get("merged_at", 0) < PATIENCE}
        for alert in ops.alerts():
            name = alert["name"]
            if alert["state"] != "firing" or name in handled or attempts.get(name, 0) >= MAX_ATTEMPTS:
                continue
            attempts[name] = attempts.get(name, 0) + 1
            write_log("alert", **alert)
            print(f"{time.strftime('%H:%M:%S')} {name} is firing, attempt {attempts[name]}")
            work_on(alert)
        time.sleep(10)


if "--once" in sys.argv:
    for incident in ops.INCIDENTS:
        os.environ["FACTORY_INCIDENT"] = incident
        ops.live.cache_clear(); ops.recorded.cache_clear()
        work_on(ops.alerts()[0])
elif not ops.live():
    sys.exit("Prometheus is not running. Start the stack (README), or use --once for the recorded incidents.")
else:
    try:
        loop()
    except KeyboardInterrupt:
        print("stopped")
