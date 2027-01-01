"""
Step 9j - What does the Riemann hypothesis say? Look for the first zeros of the zeta function, with plain Python.

  zeta(s) = 1 + 1/2^s + 1/3^s + 1/4^s + ...        (for other s it is continued; here with Borwein's method)

The hypothesis: every zero, except the simple ones at -2, -4, -6, ..., has real part exactly 1/2.
We walk up the line s = 1/2 + t*i and look where the value is 0. This finds EXAMPLES. However many we find, it is never a
proof: a proof must cover infinitely many zeros. That is what the Lean proof does.

No model needed. Run:  python3 step9b_real_teams/09j_zeta_zeros.py
"""
import cmath
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

N = 64
D, part = [], 0
for j in range(N + 1):
    part += math.factorial(N + j - 1) * 4**j // (math.factorial(N - j) * math.factorial(2 * j)) * N
    D.append(part)
WEIGHT = [(-1) ** k * (D[k] / D[N] - 1) for k in range(N)]


def zeta(s: complex) -> complex:
    return -sum(w * (k + 1) ** (-s) for k, w in enumerate(WEIGHT)) / (1 - 2 ** (1 - s))


def size(t: float, re: float = 0.5) -> float:
    return abs(zeta(complex(re, t)))


print(f"check: zeta(2) = {zeta(2).real:.10f}, pi^2/6 = {math.pi ** 2 / 6:.10f}\n")
zeros, step = [], 0.02
grid = [size(step * i) for i in range(int(50 / step) + 2)]
for i in range(1, len(grid) - 1):
    if grid[i] < grid[i - 1] and grid[i] < grid[i + 1]:            # a low point: look closer
        lo, hi = step * (i - 1), step * (i + 1)
        for _ in range(80):
            a, b = lo + (hi - lo) / 3, hi - (hi - lo) / 3
            lo, hi = (lo, b) if size(a) < size(b) else (a, hi)
        if size(lo) < 1e-6:
            zeros.append(round(lo, 4))
print("zeros on the line, up to t = 50")
for t in zeros:
    print(f"   1/2 + {t:8.4f} i     |zeta| here: {size(t):.4f}     a little to the right, at 0.6: {size(t, 0.6):.4f}")
results.save("09j_zeta_zeros", {"zeros": zeros})
