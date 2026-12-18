"""
Step 3a - what Prometheus computes, by hand.

  counter    only goes up (total requests since the start)
  rate()     how fast a counter grows: (last - first) / seconds
  histogram  a set of counters: how many requests took at most 0.1 s, at most 0.2 s, ...
  quantile   "95% of the requests are faster than X", estimated from these counters

Run:  python step3_metrics/03a_counter_rate_quantile.py
"""
samples = [(0, 1200), (15, 1320), (30, 1440), (45, 15), (60, 135)]       # (second, counter)
print("counter samples:", samples)


def rate(samples):
    """Increase per second. A counter that drops was restarted: count on from zero (Prometheus does the same)."""
    total = 0
    for (_, a), (_, b) in zip(samples, samples[1:]):
        total += b - a if b >= a else b
    return total / (samples[-1][0] - samples[0][0])


print(f"rate = {rate(samples):.2f} requests per second (the service restarted at second 45)\n")

# upper bound of the bucket in seconds -> requests that took AT MOST that long
buckets = {0.05: 10, 0.1: 60, 0.2: 80, 0.4: 88, 0.8: 100}


def quantile(q, buckets):
    """Find the bucket where request number q*count sits, then assume an even spread inside it."""
    rank, low, below = q * max(buckets.values()), 0, 0
    for high, count in buckets.items():
        if count >= rank:
            return low + (high - low) * (rank - below) / (count - below)
        low, below = high, count


print("buckets (at most -> requests):", buckets)
for q in (0.5, 0.95):
    print(f"p{q * 100:.0f} = {quantile(q, buckets):.3f} s")
mean = 0.4 * 0 + sum((hi + lo) / 2 * (buckets[hi] - buckets.get(lo, 0))
                     for lo, hi in zip([0, *buckets], buckets)) / 100
print(f"average = about {mean:.3f} s   <- looks fine and hides the slow 12%")
