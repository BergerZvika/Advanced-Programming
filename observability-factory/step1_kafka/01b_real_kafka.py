"""
Step 1b - the same four ideas on the real Kafka (needs the stack: see README).

Run:  python step1_kafka/01b_real_kafka.py
"""
import sys
import time

from confluent_kafka import Consumer, Producer
from confluent_kafka.admin import AdminClient, NewTopic

SERVER = {"bootstrap.servers": "localhost:9092", "log_level": 0}
TOPIC = f"lesson-{int(time.time())}"
try:
    admin = AdminClient(SERVER)
    admin.list_topics(timeout=3)
except Exception:
    sys.exit("Kafka is not running on localhost:9092, skipping (01a_mini_kafka.py needs no server).")
admin.create_topics([NewTopic(TOPIC, num_partitions=3, replication_factor=1)])[TOPIC].result()

producer = Producer(SERVER)
print("1. produce")
for n, customer in enumerate(["dana", "omer", "dana", "noa", "maya", "dana", "omer", "tom"], 1):
    producer.produce(TOPIC, key=customer, value=f"order {n}", on_delivery=lambda err, m: print(
        f"   {m.value().decode()} of {m.key().decode():5} -> partition {m.partition()}, offset {m.offset()}"))
producer.flush()


def read(group: str, count: int, commit=True):
    c = Consumer({**SERVER, "group.id": group, "auto.offset.reset": "earliest", "enable.auto.commit": False})
    c.subscribe([TOPIC])
    got, end = 0, time.time() + 20
    while got < count and time.time() < end:
        m = c.poll(1)
        if m is None or m.error():
            continue
        got += 1
        print(f"   [{group}] partition {m.partition()}, offset {m.offset()}: {m.value().decode()} of {m.key().decode()}")
        if commit:
            c.commit(m, asynchronous=False)
    c.close()


print("\n2. payments reads 4 messages and commits each one")
read("payments-lesson", 4)
print("\n3. payments starts again: it continues after its last commit")
read("payments-lesson", 4)
print("\n4. another group gets everything from the start")
read("analytics-lesson", 8)
admin.delete_topics([TOPIC])[TOPIC].result()
