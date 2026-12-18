"""
Step 3b - ask Prometheus. Live, or recorded answers without the stack.

Run:  python step3_metrics/03b_promql.py
      python step3_metrics/03b_promql.py 'sum by (code) (rate(http_requests_total{service="orders"}[1m]))'
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import ops  # noqa: E402

QUESTIONS = {
    "Is every service up? (1 = yes)": "up",
    "Requests per second, by answer code": 'sum by (code) (rate(http_requests_total{service="orders"}[1m]))',
    "Share of failed requests": 'sum(rate(http_requests_total{service="orders",code="500"}[1m]))'
                                ' / sum(rate(http_requests_total{service="orders"}[1m]))',
    "95% of the orders are faster than (s)": 'histogram_quantile(0.95, sum by (le) (rate(http_request_seconds_bucket{service="orders"}[1m])))',
    "Orders waiting in Kafka": "kafka_consumer_lag",
}
print(ops.banner())
for question, promql in ({"Your query": sys.argv[1]} if len(sys.argv) > 1 else QUESTIONS).items():
    print(f"\n{question}\n  {promql}")
    answer = ops.metrics(promql)
    if not answer:
        print("    (empty: no such time series yet, for example not a single 500)")
    for r in answer:
        labels = {k: v for k, v in r["labels"].items() if k in ("instance", "code", "partition", "service", "status", "le")}
        print(f"    {r['value']:<10} {labels or ''}")
print("\nAlerts now:")
for a in ops.alerts():
    print(f"    {a['state']:8} {a['name']}: {a['summary']} (value {a['value']})")
