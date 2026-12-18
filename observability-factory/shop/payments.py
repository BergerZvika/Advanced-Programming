"""The payments service: reads the topic "orders", charges the customer, writes to the topic "payments"."""
import json
import random
import signal
import sys
import threading
import time

import bus
import telemetry
from prometheus_client import Counter

RESULTS = Counter("payments_total", "Processed orders", ["status"])


class BankTimeout(Exception):
    """The bank did not answer. It usually works on the next attempt."""


def call_bank(customer: str, amount: int) -> None:
    time.sleep(0.01)
    if random.random() < 0.01:
        raise BankTimeout("no answer from the bank")


def handle(raw: bytes, attempt: int = 1, bank=call_bank, publish=bus.publish) -> bool:
    """Process one message. True = done, move on. False = read the same message again (attempt + 1)."""
    try:
        order = json.loads(raw)
        if order["total"] > 0:
            bank(order["customer"], order["total"])
        publish(bus.PAYMENTS, order["customer"], json.dumps({"order_id": order["order_id"], "paid": order["total"]}))
        telemetry.log("INFO", f"order {order['order_id']} paid", order_id=order["order_id"])
        RESULTS.labels("paid").inc()
        return True
    except Exception as exc:
        telemetry.log("ERROR", f"payment failed on attempt {attempt}, will retry: {type(exc).__name__}: {exc}")
        RESULTS.labels("retry").inc()
        return False


def main():
    from confluent_kafka import Consumer, TopicPartition
    consumer = Consumer({"bootstrap.servers": bus.BROKER, "group.id": "payments",
                         "enable.auto.commit": False, "auto.offset.reset": "earliest"})
    consumer.subscribe([bus.ORDERS])
    attempts = {}                                             # (partition, offset) -> how many times we tried
    signal.signal(signal.SIGTERM, lambda *args: sys.exit())   # a new version is being deployed
    try:
        while True:
            msg = consumer.poll(1)
            if msg is None or msg.error():
                continue
            place = (msg.partition(), msg.offset())
            attempts[place] = attempts.get(place, 0) + 1
            headers = {k: v.decode() for k, v in msg.headers() or []}
            with telemetry.tracer.start_as_current_span("process order", context=telemetry.propagate.extract(headers),
                                                        kind=telemetry.trace.SpanKind.CONSUMER) as span:
                span.set_attribute("kafka.partition", msg.partition())
                span.set_attribute("kafka.offset", msg.offset())
                done = handle(msg.value(), attempts[place])
            if done:
                consumer.commit(msg, asynchronous=False)          # "we are finished up to here"
                del attempts[place]
            else:
                consumer.seek(TopicPartition(msg.topic(), *place))   # read the same message again
                time.sleep(0.2)
    finally:
        consumer.close()      # leave the group now. Otherwise Kafka waits 45 s before the next consumer gets our partitions


if __name__ == "__main__":
    telemetry.start("payments", lambda line: bus.publish(bus.LOGS, "payments", line))
    threading.Thread(target=telemetry.serve, args=(8103, {}), daemon=True).start()     # only /metrics
    main()
