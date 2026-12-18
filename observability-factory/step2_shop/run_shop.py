"""
Step 2 - run the shop: three services and the lag exporter.
(The log lines go from Kafka to Elasticsearch through the OpenTelemetry Collector, infra/otel-collector.yml.)

The code that runs is workspace/shop, a git repository made from shop/ (the factory opens its
pull requests there). When its main branch gets a new commit, the services restart:
that is our whole "deployment".

Run:  .venv/bin/python step2_shop/run_shop.py           (Ctrl+C stops everything)
      .venv/bin/python step2_shop/run_shop.py --reset   start again from the original, buggy code
"""
import signal
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lib"))
import repo  # noqa: E402


def start(args, cwd):
    return subprocess.Popen([sys.executable, "-u", *args], cwd=cwd)


signal.signal(signal.SIGTERM, signal.default_int_handler)      # `kill` stops the services too, like Ctrl+C
shop = repo.ensure_repo(reset="--reset" in sys.argv)
helpers = [start([str(HERE / f)], HERE) for f in ("lag_exporter.py",)]
services = []
version = None
try:
    while True:
        head = repo.git("rev-parse", "--short", "main")
        if head != version:
            for p in services:
                p.terminate()
            for p in services:
                p.wait()
            print(f"\n=== deploying {head}: {repo.git('log', '-1', '--format=%s', 'main')} ===", flush=True)
            services = [start([f], shop) for f in ("inventory.py", "orders.py", "payments.py")]
            version = head
        for p in services + helpers:
            if p.poll() is not None:
                sys.exit(f"{p.args[-1]} stopped with exit code {p.returncode}. Is the stack running?")
        time.sleep(2)
except KeyboardInterrupt:
    print("\nstopping")
finally:
    for p in services + helpers:
        p.terminate()
