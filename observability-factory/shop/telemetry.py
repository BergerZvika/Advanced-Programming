"""
Metrics, traces and logs for every service. Three signals, one shared id:

  metrics  counters and histograms on GET /metrics       -> the OpenTelemetry Collector pulls them -> Prometheus
  traces   spans, sent with OTLP over HTTP               -> the OpenTelemetry Collector -> Jaeger
  logs     one JSON object per line, each with trace_id  -> Kafka topic "logs" -> the collector -> Elasticsearch

The services know only these addresses; where the data ends up is decided in infra/otel-collector.yml.
"""
import json
import os
import sys
import time
import traceback
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from opentelemetry import propagate, trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from prometheus_client import Counter, Histogram, generate_latest

REQUESTS = Counter("http_requests_total", "HTTP requests", ["service", "path", "code"])
SECONDS = Histogram("http_request_seconds", "HTTP request duration", ["service", "path"],
                    buckets=(.025, .05, .1, .2, .3, .4, .6, .8, 1, 2, 5))
tracer = trace.get_tracer("shop")
_service = "test"
_ship = None                        # set by start(): sends one log line to Kafka


def start(service: str, ship=None) -> None:
    """Call once when a service starts."""
    global _service, _ship
    _service, _ship = service, ship
    provider = TracerProvider(resource=Resource.create({"service.name": service}))
    url = os.environ.get("OTLP_URL", "http://localhost:4318") + "/v1/traces"
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=url), schedule_delay_millis=1000))
    trace.set_tracer_provider(provider)


def log(level: str, message: str, **fields) -> None:
    """Write one structured log line. The trace_id comes from the current span."""
    ctx = trace.get_current_span().get_span_context()
    line = {"@timestamp": datetime.now(timezone.utc).isoformat(), "service": _service, "level": level,
            "message": message, **fields}
    if ctx.is_valid:
        line["trace_id"] = f"{ctx.trace_id:032x}"
    if sys.exc_info()[0]:
        line["error"] = traceback.format_exc()
    if _ship:
        _ship(json.dumps(line))
    if level != "INFO":
        print(f"[{_service}] {level} {message}", file=sys.stderr, flush=True)


def trace_headers() -> dict:
    """{"traceparent": "00-<trace id>-<span id>-01"}: send it with every HTTP call and Kafka message."""
    headers = {}
    propagate.inject(headers)
    return headers


def serve(port: int, routes: dict) -> None:
    """A tiny HTTP server. routes: {"GET /stock": function(query, body) -> (code, dict)}"""
    class Handler(BaseHTTPRequestHandler):
        def handle_any(self):
            url = urlparse(self.path)
            if url.path == "/metrics":
                return self.reply(200, generate_latest(), "text/plain")
            route = routes.get(f"{self.command} {url.path}")
            if not route:
                return self.reply(404, b"{}")
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            parent = propagate.extract({k.lower(): v for k, v in self.headers.items()})     # continue the caller's trace
            begin = time.perf_counter()
            with tracer.start_as_current_span(f"{self.command} {url.path}", context=parent,
                                              kind=trace.SpanKind.SERVER) as span:
                try:
                    code, answer = route({k: v[0] for k, v in parse_qs(url.query).items()},
                                         json.loads(body) if body else {})
                except Exception as exc:
                    code, answer = 500, {"error": "internal error"}
                    log("ERROR", f"{self.command} {url.path} failed: {type(exc).__name__}: {exc}")
                    span.record_exception(exc)
                    span.set_status(trace.StatusCode.ERROR, str(exc))
                span.set_attribute("http.response.status_code", code)
            SECONDS.labels(_service, url.path).observe(time.perf_counter() - begin)
            REQUESTS.labels(_service, url.path, str(code)).inc()
            self.reply(code, json.dumps(answer).encode())

        do_GET = do_POST = handle_any

        def reply(self, code, data, kind="application/json"):
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    print(f"[{_service}] listening on {port}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()    # 0.0.0.0: Prometheus may sit in a container
