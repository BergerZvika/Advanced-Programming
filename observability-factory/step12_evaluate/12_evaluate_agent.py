"""
Step 12 - how good is the agent? Run it on every incident and grade the result with tests it never saw.

"It opened a pull request" is not a grade. For every incident we check:
  PR       did it open one (the gates passed)?
  hidden   does the fixed code pass step12_evaluate/hidden_tests.py for this incident?
  cost     turns and seconds

Run:  python step12_evaluate/12_evaluate_agent.py                       the offline playbook
      FACTORY_LLM=ollama python step12_evaluate/12_evaluate_agent.py    a real model
      python step12_evaluate/12_evaluate_agent.py --claude-code
Uses the recorded incidents, so every model gets exactly the same data. Models vary: run it several times.
"""
import asyncio
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
os.environ["FACTORY_WORKSPACE"] = tempfile.mkdtemp(prefix="factory-eval-")      # not the workspace of the running shop
os.environ.pop("FACTORY_GITHUB_REPO", None)
sys.path[:0] = [str(LAB / "lib"), str(LAB / "step9_agent")]
import ops  # noqa: E402
import repo  # noqa: E402
from agent import run_agent  # noqa: E402
from claude_code import run_claude_code  # noqa: E402


def hidden_tests(branch: str, alert: str) -> bool:
    with tempfile.TemporaryDirectory() as tmp:
        repo.git("--work-tree", tmp, "checkout", branch, "--", ".")
        repo.git("reset", "-q", "--hard", "main")
        shutil.copy(LAB / "step12_evaluate" / "hidden_tests.py", Path(tmp) / "test_hidden.py")
        p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_hidden.py", "-k", alert],
                           cwd=tmp, capture_output=True, text=True, timeout=120)
        return p.returncode == 0


rows = []
for incident, alert in ops.INCIDENTS.items():
    os.environ["FACTORY_INCIDENT"] = incident
    ops.live.cache_clear(); ops.recorded.cache_clear()
    info = ops.alerts()[0]
    r = run_claude_code(info, quiet=True) if "--claude-code" in sys.argv else asyncio.run(run_agent(info, quiet=True))
    pr = next((p for p in repo.pull_requests() if p["number"] == r["pr"]), None)
    rows.append((alert, pr is not None, bool(pr) and hidden_tests(pr["branch"], alert), r["turns"], r["seconds"], r["model"]))
    print(f"finished {alert}", flush=True)

print(f"\n{'alert':22}{'PR':6}{'hidden':8}{'turns':7}{'seconds':9}model")
for alert, opened, good, turns, seconds, model in rows:
    print(f"{alert:22}{'yes' if opened else 'no':6}{'pass' if good else 'FAIL':8}{turns:<7}{seconds:<9}{model}")
print(f"\nscore: {sum(r[2] for r in rows)}/{len(rows)}")
shutil.rmtree(os.environ["FACTORY_WORKSPACE"])
