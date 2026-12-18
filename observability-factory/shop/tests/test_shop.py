"""The tests the shop had before the incidents. They all pass, and all three bugs are still there."""
import json

import payments
from pricing import price_cart
from stock import missing_items

ORDER = {"order_id": "a1", "customer": "dana", "total": 3510}


def test_price_with_coupon():
    assert price_cart([{"product": "mug", "qty": 1}], "WELCOME10") == {"full": 3900, "total": 3510, "saved_percent": 10}


def test_price_without_coupon():
    assert price_cart([{"product": "pen", "qty": 3}]) == {"full": 2100, "total": 2100, "saved_percent": 0}


def test_missing_items():
    stock = {"mug": 5, "cap": 1}
    get = lambda path: {s: stock.get(s, 0) for s in path.split("product=")[1].split(",")}
    assert missing_items([{"product": "mug", "qty": 2}, {"product": "cap", "qty": 2}, {"product": "lamp", "qty": 1}], get) == ["cap", "lamp"]


def test_payment_is_published():
    sent = []
    assert payments.handle(json.dumps(ORDER).encode(), bank=lambda *a: None, publish=lambda *a: sent.append(a)) is True
    assert sent[0][0] == "payments"


def test_bank_timeout_is_retried():
    def bank(*args):
        raise payments.BankTimeout("no answer")
    sent = []
    assert payments.handle(json.dumps(ORDER).encode(), attempt=1, bank=bank, publish=lambda *a: sent.append(a)) is False
    assert sent == []                  # nothing lost, nothing marked as paid
