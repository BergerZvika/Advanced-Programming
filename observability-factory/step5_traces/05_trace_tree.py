"""
Step 5 - traces: where does the time of one slow request go?

Run:  python step5_traces/05_trace_tree.py                 slow orders (live or recorded)
      python step5_traces/05_trace_tree.py <trace id>
"""
import os
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import ops  # noqa: E402

if not ops.live():
    os.environ.setdefault("FACTORY_INCIDENT", "party-pack")
print(ops.banner(), "\n")
found = [ops.trace(sys.argv[1])] if len(sys.argv) > 1 else ops.traces("orders", min_ms=400, limit=1)
if not found:
    sys.exit("No order took more than 400 ms. Run: python step2_shop/traffic.py party-pack")
t = found[0]
print(ops.trace_tree(t))

print("\nThe same call again and again?")
for (parent, service, name), n in Counter((s["parent"], s["service"], s["name"]) for s in t["spans"]).items():
    if n >= 4:
        group = [s for s in t["spans"] if (s["parent"], s["service"], s["name"]) == (parent, service, name)]
        one_by_one = all(b["start_ms"] >= a["start_ms"] + a["ms"] - 1 for a, b in zip(group, group[1:]))
        print(f"  {n} x '{name}' of {service}, {sum(s['ms'] for s in group):.0f} ms together,"
              f" {'one after the other' if one_by_one else 'at the same time'}   <- the N+1 problem")
