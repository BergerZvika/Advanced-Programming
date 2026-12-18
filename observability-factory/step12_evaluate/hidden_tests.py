"""
The examiner's tests. The agent never sees them: they are not in the shop's repository.
A fix can pass the agent's own test and still be wrong, so we also ask questions it did not think about.
"""
import json

import bus
import payments
from pricing import price_cart
from stock import missing_items

quiet = {"bank": lambda *a: None}


def test_HighErrorRate_free_cart():
    assert price_cart([{"product": "sticker", "qty": 3}], "WELCOME10")["saved_percent"] == 0


def test_HighErrorRate_mixed_cart_is_unchanged():
    assert price_cart([{"product": "sticker", "qty": 1}, {"product": "mug", "qty": 1}], "STUDENT20") == {"full": 3900, "total": 3120, "saved_percent": 20}


def test_SlowCheckout_one_call_and_same_answer():
    calls = []

    def get(path):
        calls.append(path)
        return {s: {"mug": 1, "cap": 9}.get(s, 0) for s in path.split("product=")[1].split(",")}
    items = [{"product": "mug", "qty": 2}, {"product": "cap", "qty": 2}, {"product": "lamp", "qty": 1}]
    assert missing_items(items, get) == ["mug", "lamp"]
    assert len(calls) == 1


def test_ConsumerLagGrowing_poison_message_is_kept():
    sent = []
    for attempt in range(1, 50):
        if payments.handle(b"not even json", attempt=attempt, publish=lambda *a, **k: sent.append(a), **quiet):
            break
    assert attempt < 49, "still retried after 49 attempts"
    assert [a[0] for a in sent] == [bus.DEAD_LETTER], "the message must go to the dead letter topic, once"


def test_ConsumerLagGrowing_bank_timeout_is_not_lost():
    def bank(*args):
        raise payments.BankTimeout("no answer")
    order = json.dumps({"order_id": "a", "customer": "dana", "total": 100}).encode()
    assert payments.handle(order, attempt=2, bank=bank, publish=lambda *a, **k: None) is False
