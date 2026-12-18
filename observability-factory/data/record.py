"""
Record the running stack into data/recorded/<incident>.json, for the mode without a stack and for the web page.
data/record_all.sh runs the three incidents one after the other and calls this file at the right moments.

  python data/record.py free-sample            while the alert is firing
  python data/record.py free-sample after      after the fix was merged: adds the series "recovery"
"""
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import ops  # noqa: E402

ERRORS = 'sum(rate(http_requests_total{service="orders",code="500"}[1m])) / sum(rate(http_requests_total{service="orders"}[1m]))'
P95 = 'histogram_quantile(0.95, sum by (le) (rate(http_request_seconds_bucket{service="orders"}[1m])))'
QUERIES = [
    'sum by (code) (rate(http_requests_total{service="orders"}[1m]))',
    'sum by (service, code) (rate(http_requests_total[1m]))',
    'sum by (service, path, code) (rate(http_requests_total[1m]))',
    'sum by (partition) (kafka_consumer_lag)', 'sum by (topic, partition) (kafka_consumer_lag{group="payments"})',
    ERRORS, P95,
    'histogram_quantile(0.5, sum by (le) (rate(http_request_seconds_bucket{service="orders"}[1m])))',
    'histogram_quantile(0.95, sum by (le) (rate(http_request_seconds_bucket{service="inventory"}[1m])))',
    'histogram_quantile(0.95, sum by (le, service) (rate(http_request_seconds_bucket[1m])))',
    'sum by (service) (rate(http_requests_total[1m]))',
    'kafka_consumer_lag', 'sum(kafka_consumer_lag{group="payments"})', 'kafka_consumer_lag{group="payments"}',
    'sum by (status) (rate(payments_total[1m]))', 'up',
    'http_requests_total{service="orders"}', 'http_request_seconds_bucket{service="orders"}',
]
SERIES = {"requests": 'sum by (code) (rate(http_requests_total{service="orders"}[1m]))', "errors": ERRORS,
          "p95": P95, "p50": QUERIES[4], "lag": "kafka_consumer_lag", "payments": 'sum by (status) (rate(payments_total[1m]))',
          "raw": 'http_requests_total{service="orders"}'}



def series(minutes: float) -> dict:
    """Every chart of the dashboard for the last minutes: [{"labels", "points": [[seconds before now, value]]}]"""
    now, found = time.time(), {}
    for key, q in SERIES.items():
        result = ops.http(ops.PROM + "/api/v1/query_range", query=q, start=now - 60 * minutes, end=now, step=4)["data"]["result"]
        found[key] = [{"labels": r["metric"], "points": [[round(t - now), None if v == "NaN" else round(float(v), 4)]
                                                         for t, v in r["values"]]} for r in result]
    return found


name = sys.argv[1]
assert name in ops.INCIDENTS and ops.live(), __doc__
out = Path(__file__).parent / "recorded" / f"{name}.json"
if "after" in sys.argv:
    data = json.loads(out.read_text())
    data["recovery"] = {k: v for k, v in series(5).items() if k in ("errors", "p95", "lag")}
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    sys.exit(f"added the recovery to {out.name}" if not ops.alerts() else f"warning: still alerting {ops.alerts()}")
data = {"incident": name, "alerts": ops.alerts(), "metrics": {q: ops.metrics(q) for q in QUERIES}, "series": series(2.5)}
errors = ops.logs(level="ERROR", limit=25, minutes=1)["lines"]
latest = ops.logs(limit=60, minutes=1)["lines"]          # before the wait below: the newest error must have a trace
wanted = {d["trace_id"]: None for d in errors[:8] if "trace_id" in d}
found = {t["trace_id"]: t for svc, ms in (("orders", 400), ("orders", 0), ("payments", 0)) for t in ops.traces(svc, ms, 8, minutes=1)}
time.sleep(8)                                        # the services send spans in batches: wait until these traces are complete
found = {tid: ops.trace(tid) for tid in [*found, *wanted]}
data["traces"] = sorted(found.values(), key=lambda t: -t["duration_ms"])
lines = {json.dumps(d): d for d in errors + latest
         + [x for tid in found for x in ops.logs(trace_id=tid)["lines"]]}
data["logs"] = sorted(lines.values(), key=lambda d: d["@timestamp"], reverse=True)
data["messages"] = {}
for t in data["traces"]:
    for s in t["spans"]:
        if "kafka.offset" in s["tags"]:
            p, o = int(s["tags"]["kafka.partition"]), int(s["tags"]["kafka.offset"])
            data["messages"][f"orders/{p}/{o}"] = ops.message("orders", p, o)
text = json.dumps(data, ensure_ascii=False, indent=1)
text = re.sub(r'File \\"[^"]*/([\w.-]+\.py)\\"', r'File \\"\1\\"', text)      # no private folder names in the recording
out.parent.mkdir(exist_ok=True)
out.write_text(text + "\n")
print(f"wrote {out.name}: {len(data['logs'])} log lines, {len(data['traces'])} traces, alerts {[a['name'] for a in data['alerts']]}")
