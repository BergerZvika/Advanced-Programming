#!/usr/bin/env bash
# Make all recordings again, about 15 minutes (or only some: record_all.sh partner). Needs the running stack (docker compose up -d, infra/setup_stack.py).
# For each incident: buggy shop, healthy traffic, the incident, record, let the agent fix it, merge, record the recovery.
# The agent is Claude Code (counts against your plan). AGENT=agent.py uses the playbook, or the model in FACTORY_LLM.
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin/python
AGENT=${AGENT:-claude_code.py}
export FACTORY_WORKSPACE=$(mktemp -d)
SHOP=; TRAFFIC=
cleanup() { [ -n "$TRAFFIC" ] && kill "$TRAFFIC" 2>/dev/null; [ -n "$SHOP" ] && kill "$SHOP" 2>/dev/null && wait "$SHOP" || true; SHOP=; }
trap 'cleanup; rm -rf "$FACTORY_WORKSPACE"' EXIT
for pair in free-sample:HighErrorRate party-pack:SlowCheckout partner:ConsumerLagGrowing; do
    incident=${pair%:*}; alert=${pair#*:}
    [ $# = 0 ] || [[ " $* " == *" $incident "* ]] || continue
    echo "=== $incident"
    $PY -u step2_shop/run_shop.py --reset > "$FACTORY_WORKSPACE.log" 2>&1 &
    SHOP=$!
    sleep 8
    $PY step2_shop/traffic.py normal 100 | tail -1
    $PY step2_shop/traffic.py "$incident" 260 > /dev/null &
    TRAFFIC=$!
    sleep 80
    $PY data/record.py "$incident"
    $PY step9_agent/$AGENT "$alert" --save | tail -2
    $PY step11_factory/review.py merge 1
    sleep 120
    $PY data/record.py "$incident" after || true
    wait "$TRAFFIC" || true; TRAFFIC=
    cleanup
done
