"""
Step 1a - Kafka by hand, in 40 lines. No server needed.

A topic is a few append-only lists, called partitions. A message is never removed when somebody reads it:
each consumer GROUP only remembers how far it got in every partition (the committed offset).

Run:  python step1_kafka/01a_mini_kafka.py
"""
import zlib


class MiniKafka:
    def __init__(self, partitions=3):
        self.log = [[] for _ in range(partitions)]          # partition -> list of messages
        self.committed = {}                                 # (group, partition) -> next offset to read

    def produce(self, key: str, value: str) -> tuple[int, int]:
        p = zlib.crc32(key.encode()) % len(self.log)        # same key -> same partition -> order is kept
        self.log[p].append((key, value))
        return p, len(self.log[p]) - 1                      # the address of the message

    def assign(self, members: list[str]) -> dict[str, list[int]]:
        """Inside a group every partition belongs to exactly one member."""
        share = {m: [] for m in members}
        for p in range(len(self.log)):
            share[members[p % len(members)]].append(p)
        return share

    def poll(self, group: str, partition: int):
        offset = self.committed.get((group, partition), 0)
        return (offset, *self.log[partition][offset]) if offset < len(self.log[partition]) else None

    def commit(self, group: str, partition: int, offset: int):
        self.committed[(group, partition)] = offset + 1

    def lag(self, group: str) -> list[int]:
        return [len(log) - self.committed.get((group, p), 0) for p, log in enumerate(self.log)]


k = MiniKafka()
print("1. produce: the key chooses the partition")
for n, customer in enumerate(["dana", "omer", "dana", "noa", "maya", "dana", "omer", "tom"], 1):
    p, offset = k.produce(customer, f"order {n}")
    print(f"   order {n} of {customer:5} -> partition {p}, offset {offset}")

print("\n2. a group shares the partitions")
for members in (["A"], ["A", "B"], ["A", "B", "C"], ["A", "B", "C", "D"]):
    print(f"   {k.assign(members)}")
print("   the fourth member gets nothing: 3 partitions = at most 3 working members")

print("\n3. the group 'payments' reads 4 messages and commits")
done = 0
while done < 4:
    for p in range(3):
        msg = k.poll("payments", p)
        if msg and done < 4:
            offset, key, value = msg
            print(f"   partition {p}, offset {offset}: {value} of {key}")
            k.commit("payments", p, offset)
            done += 1
print("   lag of payments  (per partition):", k.lag("payments"))
print("   lag of analytics (per partition):", k.lag("analytics"), " <- another group, it still has every message")

print("\n4. a message that always fails: without a commit the group gets the same message again")
stuck = next(p for p in range(3) if k.poll("payments", p))
for attempt in range(1, 4):
    print(f"   attempt {attempt}: partition {stuck} gives offset {k.poll('payments', stuck)[0]}")
print("   everything behind it waits, and the lag grows. This is incident 3 of the shop.")
