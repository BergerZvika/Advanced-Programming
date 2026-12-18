"""Kafka: topic names and one function that sends a message."""
import os

BROKER = os.environ.get("KAFKA", "localhost:9092")
ORDERS = "orders"
PAYMENTS = "payments"
DEAD_LETTER = "orders.dlq"          # messages nobody could process: kept here for a human to look at
LOGS = "logs"

_producer = None


def publish(topic: str, key: str, value: bytes | str, headers: dict | None = None) -> None:
    """Same key -> same partition -> the order of the messages is kept."""
    global _producer
    if _producer is None:
        from confluent_kafka import Producer
        _producer = Producer({"bootstrap.servers": BROKER, "linger.ms": 5})
    _producer.produce(topic, key=key, value=value, headers=list((headers or {}).items()))
    _producer.poll(0)
