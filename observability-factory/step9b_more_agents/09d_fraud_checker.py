"""
Step 9d - the fraud checker: looks at every order before payment (tab 8).

  watch    the topic "orders" in Kafka, as its own consumer group, BEFORE payments
  notice   a risk score above 70
  decide   plain rules, the same for everybody. The model may only write the explanation for the person
  act      a good order goes on to the topic "orders.checked" (payments reads that one);
           a strange one goes to "orders.review" with its reasons. It never cancels: a person decides.

The orders are made up. Run:  python step9b_more_agents/09d_fraud_checker.py
"""
from collections import deque

HOLD_ABOVE = 70
recent = deque(maxlen=12)                                # the last orders, to see one coupon used by many new accounts


def score(order: dict) -> tuple[int, list[str]]:
    points, why = 0, []
    if order["account_age_days"] < 1:
        points += 30; why.append("new account +30")
    items = sum(i["qty"] for i in order["items"])
    if items >= 100:
        points += 40; why.append(f"{items} items +40")
    if items >= 10 * order.get("usual_items", 2):
        points += 20; why.append("far above the usual basket +20")
    coupon = order.get("coupon")
    same = sum(1 for o in recent if o.get("coupon") == coupon and o["account_age_days"] < 1) if coupon else 0
    if coupon and order["account_age_days"] < 1 and same >= 3:
        points += 50; why.append(f"{coupon} used by {same + 1} new accounts +50")
    return points, why


ORDERS = [
    {"order_id": "o-8801", "customer": "dana", "account_age_days": 1400, "usual_items": 2, "items": [{"product": "mug", "qty": 2}]},
    {"order_id": "o-8812", "customer": "new-482", "account_age_days": 0, "usual_items": 2, "items": [{"product": "umbrella", "qty": 100}]},
    *[{"order_id": f"o-89{n:02}", "customer": f"new-10{n}", "account_age_days": 0, "coupon": "STUDENT20",
       "items": [{"product": "poster", "qty": 1}]} for n in range(1, 7)],
    {"order_id": "o-8930", "customer": "omer", "account_age_days": 800, "coupon": "WELCOME10", "items": [{"product": "cap", "qty": 1}]},
]

for order in ORDERS:
    points, why = score(order)
    recent.append(order)
    goods = ", ".join(f"{i['product']} x {i['qty']}" for i in order["items"])
    topic = "orders.review" if points > HOLD_ABOVE else "orders.checked"
    print(f"{order['order_id']}  {order['customer']:8} {goods:16} score {points:3}  -> {topic}"
          + (f"   ({', '.join(why)})" if why else ""))
print("\nEvery order in orders.review waits for a person: approve -> orders.checked, or cancel.")
