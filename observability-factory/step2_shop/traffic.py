"""
Step 2 - customers. Sends about 8 orders per second.

  normal        ordinary carts: everything is healthy
  free-sample   some carts hold only free stickers                 -> HighErrorRate
  party-pack    some carts hold 12 different products               -> SlowCheckout
  partner       a partner company writes to our topic by itself     -> ConsumerLagGrowing

Run:  .venv/bin/python step2_shop/traffic.py normal
      .venv/bin/python step2_shop/traffic.py free-sample 120     (seconds; default: until Ctrl+C)
"""
import json
import random
import sys
import threading
import time
import urllib.error
import urllib.request

PRODUCTS = ["mug", "shirt", "cap", "bottle", "notebook", "pen", "socks", "bag", "poster", "keyring", "umbrella", "lamp"]
NAMES = ["dana", "omer", "noa", "yael", "amir", "lior", "maya", "tom", "ruth", "eli", "gal", "adi"]
scenario = sys.argv[1] if len(sys.argv) > 1 else "normal"
if scenario not in ("normal", "free-sample", "party-pack", "partner"):
    sys.exit(__doc__)
end = time.time() + float(sys.argv[2]) if len(sys.argv) > 2 else float("inf")
codes = {}


def cart():
    if scenario == "free-sample" and random.random() < 0.25:
        return [{"product": "sticker", "qty": random.randint(1, 3)}]
    if scenario == "party-pack" and random.random() < 0.3:
        return [{"product": s, "qty": 1} for s in PRODUCTS]
    return [{"product": s, "qty": 1} for s in random.sample(PRODUCTS, random.randint(1, 3))]


def send():
    body = {"customer": random.choice(NAMES), "items": cart(), "coupon": random.choice([None, None, "WELCOME10", "STUDENT20"])}
    req = urllib.request.Request("http://localhost:8101/orders", json.dumps(body).encode(), {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            code = r.status
    except urllib.error.HTTPError as exc:
        code = exc.code
    except OSError:
        code = "no answer"
    codes[code] = codes.get(code, 0) + 1


def partner_message():
    """The partner calls the field "amount", our consumer expects "total"."""
    from confluent_kafka import Producer
    p = Producer({"bootstrap.servers": "localhost:9092"})
    p.produce("orders", key="partner-co", value=json.dumps({"order_id": "PX-77", "customer": "partner-co", "amount": 5900}))
    p.flush(5)
    print("the partner sent one message to the topic orders")


print(f"traffic: {scenario}")
if scenario == "partner":
    partner_message()
try:
    while time.time() < end:
        threading.Thread(target=send, daemon=True).start()
        time.sleep(random.expovariate(8))
        if random.random() < 0.02:
            print("answers so far:", codes, flush=True)
except KeyboardInterrupt:
    pass
print("answers:", codes)
