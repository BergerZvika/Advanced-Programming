"""Asks the inventory service whether a cart is in stock."""
import json
import os
import urllib.request

import telemetry

INVENTORY = os.environ.get("INVENTORY_URL", "http://localhost:8102")


def http_get(path: str) -> dict:
    with telemetry.tracer.start_as_current_span("ask inventory", kind=telemetry.trace.SpanKind.CLIENT) as span:
        span.set_attribute("url.path", path)
        req = urllib.request.Request(INVENTORY + path, headers=telemetry.trace_headers())
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read())


def missing_items(items: list[dict], get=http_get) -> list[str]:
    """The products we do not have enough of. get(path) calls inventory and returns {product: amount}."""
    missing = []
    for item in items:
        stock = get(f"/stock?product={item['product']}")
        if stock.get(item["product"], 0) < item["qty"]:
            missing.append(item["product"])
    return missing
