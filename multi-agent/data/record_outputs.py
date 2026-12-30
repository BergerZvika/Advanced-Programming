"""
record_outputs.py - run the step scripts and save what they print, for the lab page.

Run:  python3 data/record_outputs.py            (every step)
      python3 data/record_outputs.py 03 09a     (only names that start with these)
"""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "outputs"
OUT.mkdir(parents=True, exist_ok=True)
for path in sorted(ROOT.glob("step*/[0-9]*.py"), key=lambda p: p.name):
    if sys.argv[1:] and not any(path.name.startswith(w) for w in sys.argv[1:]):
        continue
    t0 = time.time()
    run = subprocess.run([sys.executable, str(path)], cwd=ROOT, capture_output=True, text=True)
    (OUT / f"{path.stem}.txt").write_text(run.stdout + (f"\n[stderr]\n{run.stderr}" if run.returncode else ""), encoding="utf-8")
    print(f"{path.stem:22} {'ok' if run.returncode == 0 else 'FAILED'} in {time.time() - t0:.0f}s", flush=True)
