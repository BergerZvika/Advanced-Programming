"""
Step 6b - search the shop's logs. Prints the JSON query too: paste it into Kibana > Dev Tools.

Run:  python step6_logs/06b_search_logs.py                  the newest errors
      python step6_logs/06b_search_logs.py "ZeroDivisionError" orders ERROR
In Kibana (http://localhost:5601 > Discover) the same search is:  level : "ERROR" and message : ZeroDivisionError
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import ops  # noqa: E402

text, service, level = (sys.argv[1:] + ["", "", ""])[:3] if len(sys.argv) > 1 else ("", "", "ERROR")
print(ops.banner())
print("\nPOST shop-logs/_search\n" + json.dumps(ops.log_query(text, service, level, limit=5), indent=1))
answer = ops.logs(text, service, level, limit=5)
print(f"\n{answer['total']} lines match, the newest:")
for d in answer["lines"]:
    print(f"\n{d['@timestamp'][11:19]} {d['service']:9} {d['level']:7} {d['message']}\n   trace_id {d.get('trace_id')}")
    if d.get("error"):
        print("   " + "\n   ".join(d["error"].strip().splitlines()[-4:]))
