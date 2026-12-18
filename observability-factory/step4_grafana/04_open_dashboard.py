"""
Step 4 - Grafana: is the dashboard there, and are its three data sources healthy?

The dashboard is the file infra/grafana/dashboards/shop.json, written by infra/make_dashboard.py.

Run:  python step4_grafana/04_open_dashboard.py
"""
import json
import sys
import urllib.error
import urllib.request

GRAFANA = "http://localhost:3000"


def get(path):
    with urllib.request.urlopen(GRAFANA + path, timeout=15) as r:
        return json.loads(r.read())


try:
    board = get("/api/dashboards/uid/shop")["dashboard"]
except OSError as exc:
    sys.exit(f"Grafana is not running ({exc}), skipping. The lab page shows the same panels with recorded data (tab 4).")
print(f"dashboard: {board['title']}  {GRAFANA}/d/shop")
for p in board["panels"]:
    print(f"  panel: {p['title']}")
for uid in ("prom", "jaeger", "es"):
    try:
        answer = get(f"/api/datasources/uid/{uid}/health")
        print(f"  data source {uid}: {answer['status']}")
    except urllib.error.HTTPError as exc:
        print(f"  data source {uid}: {exc.read().decode()[:120]}")
