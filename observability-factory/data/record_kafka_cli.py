"""
record_kafka_cli.py - run Kafka's own command-line tools against the running shop and save what they print,
so tab 2 of the page shows the real events. Not a lesson file: a helper, like record_outputs.py.

Needs Kafka, the shop and traffic running (README.md). Then:
    .venv/bin/python data/record_kafka_cli.py normal       while traffic.py normal runs
    .venv/bin/python data/record_kafka_cli.py partner      while traffic.py partner runs (the stuck message)
    python3 build_lab.py && python3 build_single.py

KAFKA_BIN: the folder with kafka-*.sh (default: .stack/kafka/bin, made by infra/native.sh).
With Docker the same tools are inside the container:  docker compose exec kafka /opt/kafka/bin/kafka-topics.sh ...
"""
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BIN = Path(os.environ.get("KAFKA_BIN", ROOT / ".stack/kafka/bin"))
OUT = ROOT / "data/recorded/kafka_cli.json"
SERVER = ["--bootstrap-server", "localhost:9092"]
SHOW = ["--formatter-property", "print.timestamp=true", "--formatter-property", "print.partition=true", "--formatter-property", "print.offset=true",
        "--formatter-property", "print.key=true", "--formatter-property", "print.headers=true"]


def run(tool, *args, timeout=40):
    p = subprocess.run([str(BIN / tool), *SERVER, *args], capture_output=True, text=True, timeout=timeout)
    text = p.stdout + "".join(l + "\n" for l in p.stderr.splitlines() if "Processed a total" in l)
    return {"cmd": " ".join([tool, *SERVER, *args]), "out": text.rstrip() + "\n"}


def consume(topic, n, *extra):
    return run("kafka-console-consumer.sh", "--topic", topic, "--max-messages", str(n), "--timeout-ms", "20000", *SHOW, *extra)


label = sys.argv[1] if len(sys.argv) > 1 else "normal"
shots = {}
if label == "normal":
    shots["topics"] = run("kafka-topics.sh", "--describe", "--topic", "orders")
    shots["orders"] = consume("orders", 8)
    shots["payments"] = consume("payments", 4)
    shots["logs"] = consume("logs", 3)
    shots["group"] = run("kafka-consumer-groups.sh", "--describe", "--group", "payments")
elif label == "partner":
    shots["group"] = run("kafka-consumer-groups.sh", "--describe", "--group", "payments")
    rows = [l.split() for l in shots["group"]["out"].splitlines() if l.startswith("payments ")]
    stuck = max(rows, key=lambda r: int(r[5]) if r[5].isdigit() else -1)      # the partition with the largest lag
    part, offset = stuck[2], stuck[3]
    shots["stuck"] = consume("orders", 1, "--partition", part, "--offset", offset)
    shots["stuck"]["note"] = f"partition {part}, offset {offset}: where the group payments stands"
    time.sleep(10)
    shots["group_later"] = run("kafka-consumer-groups.sh", "--describe", "--group", "payments")
    shots["group_later"]["note"] = "the same command, 10 seconds later"
else:
    sys.exit(__doc__)

data = json.loads(OUT.read_text()) if OUT.exists() else {}
data[label] = {"recorded": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "shots": shots}
OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
for k, v in shots.items():
    print(f"--- {k}: $ {v['cmd']}\n{v['out']}")
