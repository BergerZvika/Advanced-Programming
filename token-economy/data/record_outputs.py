"""
record_outputs.py - run step scripts with the real model and save what they print.

The lab page shows these outputs (data/outputs/*.txt) and draws charts from data/results/*.json,
so a student without Ollama still sees real numbers.

Run:  python data/record_outputs.py               (every step; takes a while on a CPU)
      python data/record_outputs.py 03 05         (only the scripts whose name starts with 03 or 05)
"""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "outputs"
OUT.mkdir(parents=True, exist_ok=True)
scripts = sorted(ROOT.glob("step*/[0-9]*.py"), key=lambda p: p.name)
want = sys.argv[1:]
for path in scripts:
    if want and not any(path.name.startswith(w) for w in want):
        continue
    t0 = time.time()
    print(f"running {path.relative_to(ROOT)} ...", flush=True)
    run = subprocess.run([sys.executable, str(path)], cwd=ROOT, capture_output=True, text=True)
    text = run.stdout + (f"\n[stderr]\n{run.stderr}" if run.returncode else "")
    (OUT / f"{path.stem}.txt").write_text(text, encoding="utf-8")
    print(f"   {'ok' if run.returncode == 0 else 'FAILED'} in {time.time() - t0:.0f}s", flush=True)
