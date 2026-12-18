#!/usr/bin/env bash
# Run every lesson in order, pausing between steps (--no-pause to run straight through).
# Works without Docker and without a model: recorded incidents, and the offline playbook as the agent.
cd "$(dirname "$0")"
PY=${PY:-.venv/bin/python}
PAUSE=1; [ "${1:-}" = "--no-pause" ] && PAUSE=0
export FACTORY_WORKSPACE=$(mktemp -d)        # do not touch the workspace of a running shop
trap 'rm -rf "$FACTORY_WORKSPACE"' EXIT
step() {
    echo; echo "════════════════════ $* ════════════════════"
    "$PY" "$@" || { echo "✗ failed: $*"; exit 1; }
    [ $PAUSE = 1 ] && { read -r -p "Press Enter for the next program… " _ </dev/tty || true; }
}
step step1_kafka/01a_mini_kafka.py
step step3_metrics/03a_counter_rate_quantile.py
step step3_metrics/03b_promql.py
step step5_traces/05_trace_tree.py
step step6_logs/06a_inverted_index.py
step step6_logs/06b_search_logs.py
for incident in free-sample party-pack partner; do
    FACTORY_INCIDENT=$incident step step7_correlate/07_alert_to_code.py
done
step step8_ops_mcp_server/test_client.py
step step9_agent/agent.py HighErrorRate
for agent in 09b_attack_guard 09c_stock_watcher 09d_fraud_checker 09e_capacity_scaler; do
    step step9b_more_agents/$agent.py
done
step step10_gates/10_bad_patches.py
step step10_gates/10b_reviewer.py
step step10_gates/10c_prompt_injection.py
step step11_factory/factory.py --once
step step11_factory/review.py
step step12_evaluate/12_evaluate_agent.py
echo; echo "✓ All steps ran. With the stack running, also try step 1b, step 2 and step 4 (see README.md)."
