"""
Ask the monitoring tools. Every function is one HTTP request to one tool:

  alerts, metrics      Prometheus      :9090
  logs                 Elasticsearch   :9200
  traces, trace_tree   Jaeger          :16686
  message              Kafka           :9092

Without the stack the functions answer from data/recorded/<incident>.json: real answers, recorded on a real
run (data/record.py). Choose the incident with FACTORY_INCIDENT=free-sample | party-pack | partner.
"""
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from functools import lru_cache
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
PROM, ES, JAEGER = "http://localhost:9090", "http://localhost:9200", "http://localhost:16686"
INCIDENTS = {"free-sample": "HighErrorRate", "party-pack": "SlowCheckout", "partner": "ConsumerLagGrowing"}


def http(url: str, body: dict | None = None, **params) -> dict:
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, json.dumps(body).encode() if body else None, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read())


@lru_cache
def live() -> bool:
    if os.environ.get("FACTORY_INCIDENT"):           # asked for a recording
        return False
    try:                                             # live only if Prometheus answers AND the shop (orders, :8101) is up
        up = http(PROM + "/api/v1/query", query="up")["data"]["result"]
    except (OSError, KeyError, ValueError):
        return False
    return any(r["metric"].get("instance", "").endswith(":8101") and r["value"][1] == "1" for r in up)


@lru_cache
def recorded() -> dict:
    name = os.environ.get("FACTORY_INCIDENT") or "free-sample"
    return json.loads((LAB / "data" / "recorded" / f"{name}.json").read_text())


def banner() -> str:
    return "[mode: LIVE - asking the running stack]" if live() else \
        f"[mode: RECORDED - real answers from data/recorded/{recorded()['incident']}.json]"


# ------------------------------------------------------------------ Prometheus
def alerts() -> list[dict]:
    """Alerts that are pending or firing now."""
    if not live():
        return recorded()["alerts"]
    return [{"name": a["labels"]["alertname"], "state": a["state"], "service": a["labels"]["service"],
             "summary": a["annotations"]["summary"], "value": round(float(a["value"]), 3), "since": a["activeAt"][:19]}
            for a in http(PROM + "/api/v1/alerts")["data"]["alerts"]]


def metrics(promql: str) -> list[dict]:
    """Run a PromQL query, return [{"labels": {...}, "value": number}]."""
    if not live():
        known = recorded()["metrics"]
        squeeze = lambda q: "".join(q.split())
        for q, answer in known.items():
            if squeeze(q) == squeeze(promql):
                return answer
        raise ValueError("this query was not recorded. Recorded queries:\n" + "\n".join(known))
    return [{"labels": r["metric"], "value": round(float(r["value"][1]), 4)}
            for r in http(PROM + "/api/v1/query", query=promql)["data"]["result"]]


# --------------------------------------------------------------- Elasticsearch
def log_query(text="", service="", level="", trace_id="", limit=10, minutes=5) -> dict:
    """The JSON that Elasticsearch gets: "must" = full-text, gives a score; "filter" = exact yes or no.
    Only the last minutes: yesterday's errors have nothing to do with the alert of today."""
    must = [{"multi_match": {"query": text, "fields": ["message", "error"], "operator": "and"}}] if text else []
    exact = {"service": service, "level": level, "trace_id": trace_id}
    return {"size": limit, "sort": [{"@timestamp": "desc"}],
            "query": {"bool": {"must": must, "filter": [
                {"range": {"@timestamp": {"gte": f"now-{minutes}m"}}}, *({"term": {k: v}} for k, v in exact.items() if v)]}}}


def logs(text="", service="", level="", trace_id="", limit=10, minutes=5) -> dict:
    """{"total": how many lines match, "lines": the newest ones}"""
    if live():
        hits = http(ES + "/shop-logs/_search", log_query(text, service, level, trace_id, limit, minutes))["hits"]
        return {"total": hits["total"]["value"], "lines": [h["_source"] for h in hits["hits"]]}
    words = text.lower().split()
    found = [d for d in recorded()["logs"]
             if all(w in (d["message"] + " " + d.get("error", "")).lower() for w in words)
             and service in ("", d["service"]) and level in ("", d["level"]) and trace_id in ("", d.get("trace_id"))]
    return {"total": len(found), "lines": found[:limit]}


# ---------------------------------------------------------------------- Jaeger
def simplify(answer: dict) -> list[dict]:
    """Jaeger answers in the OpenTelemetry format: spans grouped by service, times in nanoseconds. Make it
    [{"trace_id", "duration_ms", "spans": [{id, parent, service, name, start_ms, ms, error, tags}]}], newest first."""
    plain = lambda attributes: {a["key"]: next(iter(a["value"].values())) for a in attributes or []}
    found = {}
    for group in answer.get("result", {}).get("resourceSpans", []):
        service = plain(group["resource"]["attributes"])["service.name"]
        for scope in group["scopeSpans"]:
            for s in scope["spans"]:
                found.setdefault(s["traceId"], []).append((int(s["startTimeUnixNano"]), service, s))
    result = []
    for trace_id, rows in sorted(found.items(), key=lambda x: -min(r[0] for r in x[1])):
        rows.sort(key=lambda r: r[0])
        t0 = rows[0][0]
        spans = [{"id": s["spanId"], "parent": s.get("parentSpanId"), "service": service, "name": s["name"],
                  "start_ms": round((start - t0) / 1e6, 1), "ms": round((int(s["endTimeUnixNano"]) - start) / 1e6, 1),
                  "error": s.get("status", {}).get("code") == 2, "tags": plain(s.get("attributes"))} for start, service, s in rows]
        result.append({"trace_id": trace_id, "duration_ms": round(max(s["start_ms"] + s["ms"] for s in spans), 1), "spans": spans})
    return result


def traces(service="orders", min_ms=0, limit=5, minutes=5) -> list[dict]:
    """The newest traces where a span of this service took at least min_ms."""
    if live():
        day = lambda t: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))
        params = {"query.serviceName": service, "query.searchDepth": limit,
                  "query.startTimeMin": day(time.time() - 60 * minutes), "query.startTimeMax": day(time.time() + 60)}
        if min_ms:
            params["query.durationMin"] = f"{min_ms}ms"
        try:
            return simplify(http(JAEGER + "/api/v3/traces", **params))
        except urllib.error.HTTPError as exc:
            if exc.code == 404:                      # Jaeger's way to say: nothing matches
                return []
            raise
    return [t for t in recorded()["traces"]
            if any(s["service"] == service and s["ms"] >= min_ms for s in t["spans"])][:limit]


def trace(trace_id: str) -> dict:
    if live():
        try:
            return simplify(http(f"{JAEGER}/api/v3/traces/{trace_id}"))[0]
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                raise ValueError("Jaeger has no such trace. Spans arrive a few seconds after the log line: try again, or take an older one") from None
            raise
    for t in recorded()["traces"]:
        if t["trace_id"] == trace_id:
            return t
    raise ValueError("no such trace in the recording")


def trace_tree(t: dict) -> str:
    """Draw a trace as text: who called whom, when it started, how long it took."""
    rows = [f"trace {t['trace_id']}  {t['duration_ms']} ms, {len(t['spans'])} spans"]
    ids = {s["id"] for s in t["spans"]}

    def walk(parent, depth):
        for s in t["spans"]:
            if s["parent"] == parent or (parent is None and s["parent"] not in ids):
                tags = " ".join(f"{k}={str(v)[:60]}" for k, v in s["tags"].items())
                rows.append(f"{'  ' * depth}{s['service']}: {s['name']}  @{s['start_ms']} ms  took {s['ms']} ms"
                            f"{'  ERROR' if s['error'] else ''}  {tags}")
                walk(s["id"], depth + 1)
    walk(None, 1)
    return "\n".join(rows)


# ----------------------------------------------------------------------- Kafka
def message(topic: str, partition: int, offset: int) -> str:
    """Read one message by its address. Reading never removes it."""
    if not live():
        key = f"{topic}/{partition}/{offset}"
        if key not in recorded()["messages"]:
            raise ValueError("not recorded. Recorded messages: " + ", ".join(recorded()["messages"]))
        return recorded()["messages"][key]
    from confluent_kafka import Consumer, TopicPartition
    c = Consumer({"bootstrap.servers": "localhost:9092", "group.id": "peek", "enable.auto.commit": False})
    try:
        c.assign([TopicPartition(topic, partition, offset)])
        msg = c.poll(8)
        if msg is None or msg.error() or msg.offset() != offset:
            raise ValueError("no message at this address")
        return msg.value().decode(errors="replace")
    finally:
        c.close()
