"""
Step 9c - the stock watcher: customers want what the shop does not have (tab 8).

  watch    the 409 answers of orders ("out of stock") and their log lines in Elasticsearch
  notice   5 or more customers missed the same product
  decide   one report per product, not one per customer, and only once until the product is back
  act      a report for purchasing: since when, how many customers, the money lost, how much to order.
           It never orders stock and never changes a price: people decide.

The shop answers 409 {"missing": [...]} when inventory has too few (shop/orders.py). The orders below are made up
(seeded). With the live stack the same count is one Elasticsearch query:
    GET shop-logs/_search  {"query": {"match": {"message": "out of stock"}}, "aggs": {"by_product": {"terms": {"field": "product"}}}}

Run:  python step9b_more_agents/09c_stock_watcher.py
"""
import random
from collections import Counter

PRICES = {"lamp": 12900, "umbrella": 9900, "mug": 3900, "bag": 8900}      # agorot, as in shop/pricing.py
REPORT_AT = 5
stock = {"lamp": 6, "umbrella": 8, "mug": 40, "bag": 12}
rnd = random.Random(7)
people = ["noa", "omer", "dana", "gal", "lior", "ruth", "yael", "amir"]

missed, lost, first, reported = Counter(), Counter(), {}, set()
for minute in range(30):
    rush = minute >= 10                                  # a video about the lamp goes viral
    for _ in range(3 if rush else 1):
        product = "lamp" if rush and rnd.random() < 0.8 else rnd.choice(list(PRICES))
        who = rnd.choice(people)
        if stock[product] > 0:
            stock[product] -= 1
            continue
        missed[product] += 1                             # the shop answered 409 and logged "out of stock: <product>"
        lost[product] += PRICES[product]
        first.setdefault(product, minute)
        if missed[product] >= REPORT_AT and product not in reported:
            reported.add(product)
            print(f"minute {minute:2}: REPORT to purchasing - {product} is out of stock since minute {first[product]}, "
                  f"{missed[product]} customers missed it.")

print("\nAfter 30 minutes, the count of every product (what the Elasticsearch aggregation returns):")
for product in PRICES:
    flag = "reported" if product in reported else ("wait: fewer than 5" if missed[product] else "fine")
    print(f"  {product:9} {missed[product]:3} customers  {lost[product] / 100:9,.2f} ILS not sold   stock {stock[product]:2}   {flag}")
for product in sorted(reported):
    print(f"\nThe report for {product}: {missed[product]} customers in {30 - first[product]} minutes, "
          f"{lost[product] / 100:,.0f} ILS not sold. Suggest ordering {max(30, missed[product] * 10)}.")
print("What it does not do: order stock, change the price, or write to the customers.")
