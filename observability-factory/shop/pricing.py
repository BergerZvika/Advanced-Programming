"""Prices. All amounts are whole agorot (1 ILS = 100), so there are no rounding surprises."""
PRICES = {"mug": 3900, "shirt": 7900, "cap": 4900, "bottle": 5900, "notebook": 2500, "pen": 700,
          "socks": 2900, "bag": 8900, "poster": 3500, "keyring": 1200, "umbrella": 9900, "lamp": 12900,
          "sticker": 0}            # stickers are free samples
COUPONS = {"WELCOME10": 10, "STUDENT20": 20}


def price_cart(items: list[dict], coupon: str | None = None) -> dict:
    """{"full": before the coupon, "total": to pay, "saved_percent": shown to the customer}"""
    full = sum(PRICES[i["product"]] * i["qty"] for i in items)
    total = full * (100 - COUPONS.get(coupon, 0)) // 100
    return {"full": full, "total": total, "saved_percent": round(100 * (full - total) / full)}
