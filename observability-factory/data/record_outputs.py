"""
record_outputs.py - run the example files the way a student would, on the recorded data, and save what they print.

The lab page shows these outputs for the files that a browser cannot run (they start subprocesses, use git, or
talk to the real Kafka). The files that need only Python also run live in the page, with Pyodide.
No model is used: the agent follows the playbook.

Run:  .venv/bin/python data/record_outputs.py      (then python3 build_lab.py && python3 build_single.py)
"""
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "recorded" / "outputs.json"
INCIDENTS = {"free-sample": "HighErrorRate", "party-pack": "SlowCheckout", "partner": "ConsumerLagGrowing"}

# (file, arguments, incident or None)
RUNS = [("step1_kafka/01a_mini_kafka.py", [], None),
        ("step3_metrics/03a_counter_rate_quantile.py", [], None),
        ("step6_logs/06a_inverted_index.py", [], None),
        ("step6_logs/06c_otel_collector.py", [], None),
        ("step10_gates/10_bad_patches.py", [], None),
        ("step12_evaluate/12_evaluate_agent.py", [], None)]
for inc, alert in INCIDENTS.items():
    RUNS += [("step3_metrics/03b_promql.py", [], inc), ("step5_traces/05_trace_tree.py", [], inc),
             ("step6_logs/06b_search_logs.py", [], inc), ("step7_correlate/07_alert_to_code.py", [], inc),
             ("step9_agent/agent.py", [alert], inc)]
RUNS.append(("step8_ops_mcp_server/test_client.py", [], "free-sample"))


def kafka_up() -> bool:
    try:
        socket.create_connection(("localhost", 9092), timeout=1).close()
        return True
    except OSError:
        return False


old = json.loads(OUT.read_text()) if OUT.exists() else {}
result = {}
for path, args, inc in RUNS:
    work = tempfile.mkdtemp()
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONWARNINGS": "ignore", "FACTORY_WORKSPACE": work}
    env.pop("FACTORY_LLM", None)                        # always the playbook, never a model
    if inc:
        env["FACTORY_INCIDENT"] = inc
    try:
        p = subprocess.run([sys.executable, path, *args], cwd=ROOT, env=env, capture_output=True, text=True, timeout=300)
        text = (p.stdout + p.stderr).replace(str(ROOT), "~/observability-factory").replace(work, "workspace")
    finally:
        shutil.rmtree(work, ignore_errors=True)
    key = path + ("|" + inc if inc else "")
    result[key] = {"cmd": " ".join(([f"FACTORY_INCIDENT={inc}"] if inc else []) + [".venv/bin/python", path, *args]), "out": text, "exit": p.returncode}
    print(f"  {key}: exit {p.returncode}, {len(text.splitlines())} lines")

# 01b needs the real Kafka. Without it, keep the output of the last run that had it.
if kafka_up():
    p = subprocess.run([sys.executable, "step1_kafka/01b_real_kafka.py"], cwd=ROOT, capture_output=True, text=True, timeout=120)
    result["step1_kafka/01b_real_kafka.py"] = {"cmd": ".venv/bin/python step1_kafka/01b_real_kafka.py", "out": p.stdout + p.stderr, "exit": p.returncode, "kafka": True}
elif "step1_kafka/01b_real_kafka.py" in old:
    result["step1_kafka/01b_real_kafka.py"] = old["step1_kafka/01b_real_kafka.py"]
    print("  01b: Kafka is not running, kept the earlier output")

OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1))
print(f"wrote {OUT.relative_to(ROOT)}: {len(result)} outputs")
