"""The orders service: POST /orders {"customer": "dana", "items": [{"product": "mug", "qty": 1}], "coupon": "WELCOME10"}"""
import json
import uuid

import bus
import telemetry
from pricing import price_cart
from stock import missing_items


def create_order(query, body):
    missing = missing_items(body["items"])
    if missing:
        telemetry.log("WARNING", f"out of stock: {', '.join(missing)}")
        return 409, {"missing": missing}
    order = {"order_id": uuid.uuid4().hex[:8], "customer": body["customer"], "items": body["items"],
             **price_cart(body["items"], body.get("coupon"))}
    with telemetry.tracer.start_as_current_span("send to kafka", kind=telemetry.trace.SpanKind.PRODUCER):
        bus.publish(bus.ORDERS, order["customer"], json.dumps(order), telemetry.trace_headers())
    telemetry.log("INFO", f"order {order['order_id']} accepted, total {order['total']}", order_id=order["order_id"])
    return 202, order


if __name__ == "__main__":
    telemetry.start("orders", lambda line: bus.publish(bus.LOGS, "orders", line))
    telemetry.serve(8101, {"POST /orders": create_order})
