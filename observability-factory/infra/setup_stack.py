"""
Wait for the stack, then prepare it: Kafka topics, the Elasticsearch index, the Kibana data view.
Safe to run again.

Run:  .venv/bin/python infra/setup_stack.py
"""
import json
import sys
import time
import urllib.error
import urllib.request

from confluent_kafka.admin import AdminClient, NewTopic

UIS = {"Prometheus": "http://localhost:9090/-/ready", "Jaeger": "http://localhost:16686/api/v3/services",
       "Elasticsearch": "http://localhost:9200/_cluster/health", "Kibana": "http://localhost:5601/api/status",
       "Grafana": "http://localhost:3000/api/health", "OpenTelemetry Collector": "http://localhost:8889/metrics"}


def http(method, url, body=None, headers=None):
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type": "application/json", **(headers or {})})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()


def wait(name, check, seconds=180):
    end = time.time() + seconds
    while time.time() < end:
        try:
            check()
            print(f"  ok  {name}")
            return
        except Exception:           # not up yet
            time.sleep(2)
    sys.exit(f"{name} did not start within {seconds}s. Is the stack running? (docker compose ps)")


print("waiting for the stack:")
admin = AdminClient({"bootstrap.servers": "localhost:9092", "log_level": 0})
wait("Kafka", lambda: admin.list_topics(timeout=3))
for name, url in UIS.items():
    wait(name, lambda: http("GET", url))

# 3 partitions: up to 3 consumers of one group can share the work
for topic, future in admin.create_topics([NewTopic(t, num_partitions=n, replication_factor=1)
                                          for t, n in (("orders", 3), ("payments", 3), ("orders.dlq", 1), ("logs", 1))]).items():
    try:
        future.result()
        print("  created topic", topic)
    except Exception as exc:
        if "already exists" not in str(exc):
            raise

# keyword = exact value (filter, count); text = split into words (full-text search)
MAPPING = {"mappings": {"properties": {
    "@timestamp": {"type": "date"}, "service": {"type": "keyword"}, "level": {"type": "keyword"},
    "trace_id": {"type": "keyword"}, "order_id": {"type": "keyword"},
    "message": {"type": "text"}, "error": {"type": "text"}}}}
try:
    http("PUT", "http://localhost:9200/shop-logs", MAPPING)
    print("  created index shop-logs")
except urllib.error.HTTPError as exc:
    if exc.code != 400:             # 400 = it already exists
        raise
try:
    http("POST", "http://localhost:5601/api/data_views/data_view",
         {"data_view": {"id": "shop-logs", "title": "shop-logs", "name": "Shop logs", "timeFieldName": "@timestamp"}},
         {"kbn-xsrf": "lab"})
    print("  created the Kibana data view")
except urllib.error.HTTPError as exc:
    if exc.code not in (400, 409):
        raise
print("Ready. Next: .venv/bin/python step2_shop/run_shop.py")
