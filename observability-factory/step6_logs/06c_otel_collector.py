"""
Step 6c - the OpenTelemetry Collector: one door for metrics, traces and logs.

Before, every tool got its data its own way: Prometheus pulled /metrics, the services sent spans
straight to Jaeger, and log_shipper.py moved the log lines from Kafka to Elasticsearch.
Now ONE program, the OpenTelemetry Collector, receives all three and passes each one on.
Its configuration, infra/otel-collector.yml, is three pipelines: receivers -> processors -> exporters.

    shop --spans (OTLP)----> [ otlp       ] -> memory_limiter -> [ otlp_http/jaeger     ] -> Jaeger
    shop /metrics <--pull--- [ prometheus ] -> memory_limiter -> [ otlp_http/prometheus ] -> Prometheus
    Kafka "logs" <--read---- [ kafka      ] -> memory_limiter -> [ elasticsearch        ] -> Elasticsearch

The exporters send in batches; the Kafka receiver marks a line as read only after Elasticsearch took it.

This program prints the pipelines from the configuration. With the stack running, it also asks the
collector how much went in and out (the collector reports about itself on :8889/metrics), and asks
Prometheus whether the shop's numbers arrived through the collector.

Run:  .venv/bin/python step6_logs/06c_otel_collector.py
"""
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

CONFIG = Path(__file__).resolve().parents[1] / "infra" / "otel-collector.yml"
SELF = "http://localhost:8889/metrics"
PROM = "http://localhost:9090/api/v1/query?query="
WHAT = {"spans": "spans", "metric_points": "numbers", "log_records": "log lines"}


def pipelines(text: str) -> dict:
    """The service: pipelines: block, one line per pipeline: {"traces": {"receivers": [...], ...}}."""
    found = {}
    for name, body in re.findall(r"^\s+(traces|metrics|logs): \{(.*)\}\s*$", text, re.M):
        found[name] = {part: [x.strip() for x in items.split(",")] for part, items in re.findall(r"(\w+): \[([^\]]*)\]", body)}
    return found


def self_report() -> dict:
    """The collector's own counters: {(component, signal): {"in": n, "out": n, "failed": n}}."""
    with urllib.request.urlopen(SELF, timeout=3) as r:
        text = r.read().decode()
    rows = {}
    pattern = r"^otelcol_(receiver_accepted|exporter_sent|receiver_refused|exporter_send_failed)_(spans|metric_points|log_records)(?:_total)?\{([^}]*)\} (\S+)"
    for kind, signal, labels, value in re.findall(pattern, text, re.M):
        component = re.search(r'(?:receiver|exporter)="([^"]+)"', labels).group(1)
        column = {"receiver_accepted": "in", "exporter_sent": "out"}.get(kind, "failed")
        row = rows.setdefault((component, signal), {"in": 0, "out": 0, "failed": 0})
        row[column] += float(value)
    return rows


def prometheus(promql: str) -> list:
    with urllib.request.urlopen(PROM + urllib.parse.quote(promql), timeout=3) as r:
        return json.loads(r.read())["data"]["result"]


print("The pipelines in", CONFIG.relative_to(CONFIG.parents[1]))
for name, parts in pipelines(CONFIG.read_text()).items():
    print(f"  {name:8} {' + '.join(parts['receivers']):20} -> {' -> '.join(parts.get('processors', [])):14} -> {' + '.join(parts['exporters'])}")

try:
    rows = self_report()
except OSError as exc:
    print(f"\nThe collector is not running ({exc.__class__.__name__}), so there are no live numbers.")
    print("Start the stack (README.md), the shop and some traffic, then run this again.")
    raise SystemExit(0)

print("\nWhat went through the collector since it started:")
print(f"  {'component':22} {'what':10} {'in':>9} {'out':>9} {'failed':>7}")
for (component, signal), row in sorted(rows.items()):
    n = {k: int(v) or "" for k, v in row.items()}
    print(f"  {component:22} {WHAT[signal]:10} {n['in']:>9} {n['out']:>9} {n['failed']:>7}")

try:
    by_job = prometheus("count by (job) (http_requests_total)")
    print("\nPrometheus has http_requests_total from:", ", ".join(f"job={r['metric'].get('job')} ({r['value'][1]} series)" for r in by_job) or "nobody yet")
    print("job=shop is the scrape job inside the collector: Prometheus itself no longer scrapes the shop.")
except OSError as exc:
    print("\nPrometheus is not answering:", exc)
