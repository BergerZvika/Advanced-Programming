"""
Step 2 - logs travel through Kafka: topic "logs" -> this program -> Elasticsearch.

Why not write from the service straight to Elasticsearch? If Elasticsearch is slow or down, the
services must not wait. Kafka keeps the lines until the shipper can deliver them.
(Ready-made programs for this job: Filebeat, Fluent Bit, Logstash, Kafka Connect, the OpenTelemetry Collector.)

The lab now lets the OpenTelemetry Collector do this job (the "logs" pipeline in infra/otel-collector.yml),
so run_shop.py does not start this program. It stays here to show what the collector does, in 30 lines.
Running it next to the collector would write every line twice.
"""
import json
import time
import urllib.request

from confluent_kafka import Consumer

ES = "http://localhost:9200/shop-logs/_bulk"
consumer = Consumer({"bootstrap.servers": "localhost:9092", "group.id": "log-shipper",
                     "enable.auto.commit": False, "auto.offset.reset": "earliest"})
consumer.subscribe(["logs"])
print("[shipper] logs -> elasticsearch", flush=True)
while True:
    batch = [m for m in consumer.consume(500, timeout=1) if not m.error()]
    if not batch:
        continue
    # _bulk format: an action line, then the document, for every log line. The id makes a retry harmless.
    lines = "".join(json.dumps({"index": {"_id": f"{m.partition()}-{m.offset()}"}}) + "\n" + m.value().decode() + "\n"
                    for m in batch)
    while True:
        try:
            req = urllib.request.Request(ES, lines.encode(), {"Content-Type": "application/x-ndjson"})
            urllib.request.urlopen(req, timeout=20).read()
            break
        except OSError as exc:
            print("[shipper] elasticsearch is not answering, the logs wait in Kafka:", exc, flush=True)
            time.sleep(3)
    consumer.commit(asynchronous=False)      # only after Elasticsearch has the lines
