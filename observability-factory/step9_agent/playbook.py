"""
The offline "model": a fixed list of steps for each alert, so the whole factory runs without any LLM.
It really calls the tools, edits the code, runs the tests and opens the pull request. Only the thinking is written in advance.

A step is (thought, tool, arguments). Arguments may be a function of all earlier results (the last one is results[-1]).
"""
import json
import re


def last_trace_id(results):
    """The first trace id in the latest result."""
    return {"trace_id": re.search(r"\b[0-9a-f]{32}\b", results[-1]).group()}


def message_address(results):
    tags = dict(re.findall(r"kafka\.(partition|offset)=(\d+)", results[-1]))
    return {"topic": "orders", "partition": int(tags["partition"]), "offset": int(tags["offset"])}


PLAYBOOK = {
    "HighErrorRate": [
        ("How bad is it, and which answers fail?", "query_metrics", {"promql": 'sum by (code) (rate(http_requests_total{service="orders"}[1m]))'}),
        ("Code 500 means our code crashed. The logs have the stack trace.", "search_logs", {"service": "orders", "level": "ERROR", "limit": 1}),
        ("ZeroDivisionError in pricing.py. Read the function.", "read_file", {"path": "pricing.py"}),
        ("A cart with only free stickers has full = 0. Write a test that shows the bug first.", "add_test",
         {"name": "test_free_cart.py", "code": "from pricing import price_cart\n\n\ndef test_cart_with_only_free_items():\n"
          "    assert price_cart([{\"product\": \"sticker\", \"qty\": 2}]) == {\"full\": 0, \"total\": 0, \"saved_percent\": 0}\n"}),
        ("The test must fail now.", "run_tests", {}),
        ("It fails as expected. Now the fix: nothing to pay means nothing saved.", "edit_file",
         {"path": "pricing.py", "old": "    return {\"full\": full, \"total\": total, \"saved_percent\": round(100 * (full - total) / full)}",
          "new": "    saved_percent = round(100 * (full - total) / full) if full else 0      # a cart of free samples costs 0\n"
                 "    return {\"full\": full, \"total\": total, \"saved_percent\": saved_percent}"}),
        ("Run everything.", "run_tests", {}),
        ("All green. Open the pull request.", "open_pull_request",
         {"title": "Fix crash when a cart has only free items",
          "cause": "price_cart() divides by the full price. A cart with only free stickers has a full price of 0, so it raises ZeroDivisionError and the customer gets HTTP 500.",
          "evidence": "HighErrorRate is firing; every ERROR line of orders in Elasticsearch is ZeroDivisionError from pricing.py, price_cart().",
          "fix": "saved_percent is 0 when the full price is 0. Other carts are not affected."}),
    ],
    "SlowCheckout": [
        ("Is inventory slow too, or only orders?", "query_metrics",
         {"promql": "histogram_quantile(0.95, sum by (le, service) (rate(http_request_seconds_bucket[1m])))"}),
        ("inventory answers fast, so one request must do a lot of work. Find a slow one.", "find_traces", {"service": "orders", "min_ms": 400, "limit": 1}),
        ("Open it.", "get_trace", last_trace_id),
        ("Twelve calls to inventory, one after the other, for one cart: N+1. Who makes them?", "read_file", {"path": "stock.py"}),
        ("Does inventory accept several products in one request?", "read_file", {"path": "inventory.py"}),
        ("Yes: ?product=a,b,c. Write a test that counts the calls.", "add_test",
         {"name": "test_one_stock_call.py", "code": "from stock import missing_items\n\n\ndef test_a_big_cart_asks_inventory_once():\n    calls = []\n\n"
          "    def get(path):\n        calls.append(path)\n        return {s: 5 for s in path.split(\"product=\")[1].split(\",\")}\n\n"
          "    items = [{\"product\": s, \"qty\": 1} for s in (\"mug\", \"cap\", \"pen\", \"lamp\")]\n    assert missing_items(items, get) == []\n    assert len(calls) == 1\n"}),
        ("It must fail now.", "run_tests", {}),
        ("Now ask for the whole cart at once.", "edit_file",
         {"path": "stock.py", "old": "    missing = []\n    for item in items:\n        stock = get(f\"/stock?product={item['product']}\")\n"
          "        if stock.get(item[\"product\"], 0) < item[\"qty\"]:\n            missing.append(item[\"product\"])\n    return missing",
          "new": "    stock = get(\"/stock?product=\" + \",\".join(i[\"product\"] for i in items))        # one request for the whole cart\n"
                 "    return [i[\"product\"] for i in items if stock.get(i[\"product\"], 0) < i[\"qty\"]]"}),
        ("Run everything.", "run_tests", {}),
        ("All green. Open the pull request.", "open_pull_request",
         {"title": "Ask inventory once per cart instead of once per item",
          "cause": "missing_items() sends one HTTP request per product, one after the other. Each takes about 40 ms, so a cart with 12 products waits about half a second.",
          "evidence": "SlowCheckout is firing. p95 of inventory is low, but the trace of a slow order shows 12 'ask inventory' spans in a row.",
          "fix": "One request with all products: /stock?product=a,b,c, which inventory already supports. The result of missing_items() is the same."}),
    ],
    "ConsumerLagGrowing": [
        ("All partitions, or one?", "query_metrics", {"promql": "kafka_consumer_lag"}),
        ("One partition is stuck. What does payments say?", "search_logs", {"service": "payments", "level": "ERROR", "limit": 1}),
        ("The same message fails again and again. Which message is it?", "get_trace", last_trace_id),
        ("Read it from Kafka.", "read_message", message_address),
        ("It has no field 'total', so it can never succeed. How does payments handle errors?", "read_file", {"path": "payments.py"}),
        ("Every error is retried forever. Is there a place for bad messages?", "read_file", {"path": "bus.py"}),
        ("bus.DEAD_LETTER exists and nobody uses it. First a test.", "add_test",
         {"name": "test_poison_message.py", "code": "import bus\nimport payments\n\n\ndef test_message_that_never_works_goes_to_the_dead_letter_topic():\n    sent = []\n"
          "    raw = b'{\"order_id\": \"x\", \"customer\": \"partner-co\", \"amount\": 5900}'          # no \"total\"\n"
          "    publish = lambda *a: sent.append(a)\n    assert payments.handle(raw, attempt=1, bank=lambda *a: None, publish=publish) is False\n"
          "    assert payments.handle(raw, attempt=3, bank=lambda *a: None, publish=publish) is True\n    assert sent[0][0] == bus.DEAD_LETTER and sent[0][2] == raw\n"}),
        ("It must fail now.", "run_tests", {}),
        ("Give up after 3 attempts, but keep retrying when only the bank is slow.", "edit_file",
         {"path": "payments.py", "old": "        RESULTS.labels(\"retry\").inc()\n        return False",
          "new": "        if attempt >= MAX_ATTEMPTS and not isinstance(exc, BankTimeout):     # it will never work: let the others pass\n"
                 "            publish(bus.DEAD_LETTER, \"failed\", raw)\n            RESULTS.labels(\"dead_letter\").inc()\n            return True\n"
                 "        RESULTS.labels(\"retry\").inc()\n        return False"}),
        ("And the constant.", "edit_file",
         {"path": "payments.py", "old": "class BankTimeout(Exception):", "new": "MAX_ATTEMPTS = 3\n\n\nclass BankTimeout(Exception):"}),
        ("Run everything.", "run_tests", {}),
        ("All green. Open the pull request.", "open_pull_request",
         {"title": "Move messages that always fail to the dead letter topic",
          "cause": "handle() asks for a retry after every error. A message without the field 'total' can never succeed, so payments reads it forever and every order behind it in the partition waits.",
          "evidence": "Lag grows in one partition only. All errors are KeyError: 'total' for the same partition and offset, with a rising attempt number.",
          "fix": "After 3 attempts the message goes to orders.dlq and the consumer moves on. A BankTimeout is still retried without a limit, so no valid payment is lost. Somebody must still look at orders.dlq and talk to the partner."}),
    ],
}


class Playbook:
    """Same interface as the real models in agent.py: next(results) -> (text, [(id, tool, arguments)])."""
    name = "offline playbook (no LLM)"

    def __init__(self, alert: str):
        self.steps, self.results = iter(PLAYBOOK[alert]), []

    def next(self, results: list[tuple[str, str, bool]]):
        self.results += [text for _, text, _ in results]
        if results and results[-1][2]:                                   # a tool error: a fixed script cannot adapt
            return f"The playbook does not know how to go on: {results[-1][1][:300]}", []
        thought, tool, args = next(self.steps, ("Done. A human reviews the pull request.", None, None))
        if tool is None:
            return thought, []
        return thought, [("call", tool, args(self.results) if callable(args) else args)]


if __name__ == "__main__":
    for alert, steps in PLAYBOOK.items():
        print(alert, json.dumps([tool for _, tool, _ in steps]))
