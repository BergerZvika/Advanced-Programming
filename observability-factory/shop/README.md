# APS Shop

Three small services. `orders` (HTTP, 8101) asks `inventory` (HTTP, 8102) for stock, prices the cart and
writes the order to the Kafka topic `orders`. `payments` (8103) reads that topic, charges, and writes to `payments`.

| File | What |
|---|---|
| `orders.py` | POST /orders |
| `pricing.py` | prices and the "you saved" text |
| `stock.py` | asks inventory whether the cart is in stock |
| `inventory.py` | GET /stock?product=a or /stock?product=a,b,c (one database query per request, about 40 ms) |
| `payments.py` | the Kafka consumer |
| `bus.py` | topic names and the Kafka producer |
| `telemetry.py` | metrics, traces and logs for all services |

Tests: `python -m pytest -q`
