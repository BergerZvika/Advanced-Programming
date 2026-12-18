"""
Dashboards as code: write infra/grafana/dashboards/shop.json. Grafana loads the file by itself (provisioning).
Clicking a dashboard together is fine for a try; a file can be reviewed, versioned and rebuilt.

Run:  .venv/bin/python infra/make_dashboard.py
"""
import json
from pathlib import Path

PROM = {"type": "prometheus", "uid": "prom"}


def panel(n, title, unit, queries, limit=None, source=PROM, kind="timeseries"):
    """One panel. queries = [(PromQL, legend)]. limit draws the alert threshold as a red line."""
    field = {"unit": unit, "min": 0, "custom": {"lineWidth": 2, "fillOpacity": 8}}
    if limit is not None:
        field["thresholds"] = {"mode": "absolute", "steps": [{"color": "green", "value": None}, {"color": "red", "value": limit}]}
        field["custom"]["thresholdsStyle"] = {"mode": "line"}
    return {"id": n, "type": kind, "title": title, "datasource": source,
            "gridPos": {"w": 12, "h": 8, "x": 12 * ((n - 1) % 2), "y": 8 * ((n - 1) // 2)},
            "fieldConfig": {"defaults": field, "overrides": []},
            "targets": [{"refId": chr(65 + i), "datasource": source, "expr": q, "legendFormat": legend}
                        for i, (q, legend) in enumerate(queries)]}


ORDERS = 'http_requests_total{service="orders"'
BUCKETS = 'sum by (le) (rate(http_request_seconds_bucket{service="orders"}[1m]))'
logs = panel(6, "Errors in the logs (Elasticsearch)", "short", [], source={"type": "elasticsearch", "uid": "es"}, kind="logs")
logs["targets"] = [{"refId": "A", "datasource": logs["datasource"], "query": "level:ERROR", "timeField": "@timestamp",
                    "metrics": [{"id": "1", "type": "logs", "settings": {"limit": "100"}}], "bucketAggs": []}]
dashboard = {
    "uid": "shop", "title": "APS Shop", "refresh": "5s", "time": {"from": "now-10m", "to": "now"}, "schemaVersion": 39,
    "panels": [
        panel(1, "Requests per second, by answer", "reqps", [(f"sum by (code) (rate({ORDERS}}}[1m]))", "{{code}}")]),
        panel(2, "Error rate", "percentunit", [(f'sum(rate({ORDERS},code="500"}}[1m])) / sum(rate({ORDERS}}}[1m]))', "errors")], 0.05),
        panel(3, "Checkout time", "s", [(f"histogram_quantile(0.95, {BUCKETS})", "p95"),
                                        (f"histogram_quantile(0.5, {BUCKETS})", "p50")], 0.4),
        panel(4, "Orders waiting in Kafka, by partition", "short", [("kafka_consumer_lag", "partition {{partition}}")], 20),
        panel(5, "Payments per second", "ops", [("sum by (status) (rate(payments_total[1m]))", "{{status}}")]),
        logs,
    ]}
out = Path(__file__).parent / "grafana" / "dashboards" / "shop.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(dashboard, indent=1) + "\n")
print(f"wrote {out.name}: {len(dashboard['panels'])} panels. Open http://localhost:3000/d/shop")
