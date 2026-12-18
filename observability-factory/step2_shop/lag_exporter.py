"""
Step 2 - consumer lag as a Prometheus metric.

  lag = newest offset in the partition - offset the group has committed
      = how many messages are still waiting
"""
import time

from confluent_kafka import Consumer, TopicPartition
from prometheus_client import Gauge, start_http_server

LAG = Gauge("kafka_consumer_lag", "Messages waiting", ["group", "topic", "partition"])
GROUP, TOPIC = "payments", "orders"
consumer = Consumer({"bootstrap.servers": "localhost:9092", "group.id": GROUP, "enable.auto.commit": False})
start_http_server(8104)
print("[lag] listening on 8104", flush=True)
while True:
    try:
        parts = [TopicPartition(TOPIC, p) for p in consumer.list_topics(TOPIC, timeout=5).topics[TOPIC].partitions]
        for tp in consumer.committed(parts, timeout=5):
            low, high = consumer.get_watermark_offsets(tp, timeout=5)
            LAG.labels(GROUP, TOPIC, tp.partition).set(high - (tp.offset if tp.offset >= 0 else low))
    except Exception as exc:
        print("[lag]", exc, flush=True)
    time.sleep(2)
