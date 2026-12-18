"""The inventory service: GET /stock?product=mug or GET /stock?product=mug,cap,pen"""
import time

import bus
import telemetry

STOCK = {"mug": 900, "shirt": 500, "cap": 800, "bottle": 300, "notebook": 700, "pen": 9000, "socks": 650,
         "bag": 120, "poster": 400, "keyring": 5000, "umbrella": 80, "lamp": 60, "sticker": 99999}


def query_database(products: list[str]) -> dict:
    """Stands in for: SELECT product, amount FROM stock WHERE product IN (...)   One query is about 40 ms, for 1 product or for 50."""
    with telemetry.tracer.start_as_current_span("SELECT stock") as span:
        span.set_attribute("db.rows", len(products))
        time.sleep(0.04)
        return {product: STOCK.get(product, 0) for product in products}


def get_stock(query, body):
    return 200, query_database(query["product"].split(","))


if __name__ == "__main__":
    telemetry.start("inventory", lambda line: bus.publish(bus.LOGS, "inventory", line))
    telemetry.serve(8102, {"GET /stock": get_stock})
