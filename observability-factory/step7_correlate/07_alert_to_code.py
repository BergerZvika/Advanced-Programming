"""
Step 7 - from an alert to a line of code, by hand. The agent of step 9 takes the same road.

  alert (Prometheus) -> which service, how bad
  logs (Elasticsearch) -> what happened, plus a trace_id
  trace (Jaeger) -> where in the system
  stack trace -> file and line

Run:  python step7_correlate/07_alert_to_code.py      (live, or recorded: FACTORY_INCIDENT=partner)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import ops  # noqa: E402

print(ops.banner())
firing = ops.alerts()
if not firing:
    sys.exit("No alert. Everything is healthy, or start an incident: python step2_shop/traffic.py free-sample")
alert = firing[0]
print(f"\n1. ALERT   {alert['name']} on {alert['service']}: {alert['summary']} (now {alert['value']})")

errors = ops.logs(service=alert["service"], level="ERROR", limit=1, minutes=1)
if errors["total"]:
    line = errors["lines"][0]
    print(f"\n2. LOGS    {errors['total']} errors, the newest: {line['message']}")
    trace = ops.trace(line["trace_id"])
else:
    print("\n2. LOGS    no errors at all: nothing crashed, so look at the time instead")
    trace = ops.traces(alert["service"], min_ms=400, limit=1)[0]
print("\n3. TRACE   " + ops.trace_tree(trace).replace("\n", "\n           "))
if errors["total"]:
    file, number, function = re.findall(r'File "([^"]+)", line (\d+), in (\w+)', line["error"])[-1]
    print(f"\n4. CODE    {Path(file).name}, line {number}, in {function}()")
else:
    print("\n4. CODE    no stack trace. Search the code for the repeated call: grep -n 'ask inventory' shop/*.py")
