"""
Step 9b - the attack guard: one loop, a different job (tab 8).

  watch    requests per second of every client address   (in the shop: topk(5, sum by (client_ip) (rate(...[10s]))))
  notice   one address is above 20 requests/s AND 10x the median client, 3 seconds in a row
  decide   plain rules. An address on the allow-list is never limited; more than 3 attackers at once -> ask a person
  act      rate-limit that one address for 10 minutes (it gets HTTP 429) and write a note for the on-call person

The traffic is made up (seeded, so every run is the same). Run:  python step9b_more_agents/09b_attack_guard.py
"""
import random
from statistics import median

LIMIT, TIMES, SECONDS_IN_A_ROW, BLOCK_S, MAX_AT_ONCE = 20, 10, 3, 600, 3
ALLOW = {"10.0.0.99"}                                   # the monitoring robot: fast, and allowed
CUSTOMERS = {f"10.0.0.{11 + i}": name for i, name in enumerate(["dana", "omer", "noa", "yael", "amir", "lior"])}
BOT = "203.0.113.7"


def traffic(second: int, sale: bool) -> dict[str, float]:
    """Requests per second of every address in this second."""
    rnd = random.Random(second)
    rates = {ip: (6 if sale else 1.5) + rnd.random() * 2 for ip in CUSTOMERS}
    rates["10.0.0.99"] = 25                              # on the allow-list
    if 3 <= second < 12 and not sale:
        rates[BOT] = 180 + rnd.random() * 60             # the attack starts at second 3
    return rates


def guard(seconds: int, sale: bool = False) -> None:
    hot, blocked = {}, {}
    for t in range(seconds):
        rates = traffic(t, sale)
        mid = median(rates.values())
        suspects = [ip for ip, r in rates.items() if r > LIMIT and r > TIMES * mid and ip not in ALLOW and ip not in blocked]
        for ip in list(hot):
            if ip not in suspects:
                del hot[ip]                              # not in a row any more
        for ip in suspects:
            hot[ip] = hot.get(ip, 0) + 1
            print(f"  {t:2} s  {ip}: {rates[ip]:5.0f} req/s, the median client sends {mid:.1f}  ({hot[ip]}/{SECONDS_IN_A_ROW} s)")
        ready = [ip for ip, n in hot.items() if n >= SECONDS_IN_A_ROW]
        if len(ready) > MAX_AT_ONCE:
            print(f"  {t:2} s  {len(ready)} addresses at once: that is not one bot. ASK A PERSON, do nothing alone.")
            return
        for ip in ready:
            blocked[ip] = t + BLOCK_S
            del hot[ip]
            print(f"  {t:2} s  ACTION rate-limit {ip} to 2 req/s for {BLOCK_S // 60} minutes -> it gets HTTP 429")
            print(f"         note to on-call: {ip} sent ~{rates[ip]:.0f} req/s ({rates[ip] / mid:.0f}x the median). Make permanent or undo?")
    if not blocked:
        print("  no action: nobody stands out")
    print("  allow-listed and never limited:", ", ".join(sorted(ALLOW)))


print("1. A normal day with one bot")
guard(10)
print("\n2. Sale day: every customer sends 3x more, so the median rises too")
guard(10, sale=True)
