#!/usr/bin/env bash
# Run every lesson and save its real output to latex/outputs/, so the PDFs show what the code prints.
# The tools answer from data/recorded/ (FACTORY_INCIDENT), so the numbers in the text stay correct.
# 01b needs the real Kafka: without it the last saved output is kept.
set -uo pipefail
cd "$(dirname "$0")/.."
PY=${PY:-.venv/bin/python}
OUT=latex/outputs
export PYTHONWARNINGS=ignore PYTHONDONTWRITEBYTECODE=1
export FACTORY_WORKSPACE=$(mktemp -d)
trap 'rm -rf "$FACTORY_WORKSPACE"' EXIT
run() {  # run <name> <max lines> <script> [args...]   (lines folded at 110 chars)
    local name=$1 lines=$2; shift 2
    "$PY" "$@" 2>/dev/null | head -n "$lines" | fold -w 110 > "$OUT/$name.txt"
    echo "  $name.txt ($(wc -l < "$OUT/$name.txt") lines)"
}
run 01a 40 step1_kafka/01a_mini_kafka.py
if (exec 3<>/dev/tcp/localhost/9092) 2>/dev/null; then run 01b 40 step1_kafka/01b_real_kafka.py; fi
run 03a 12 step3_metrics/03a_counter_rate_quantile.py
run 06a 20 step6_logs/06a_inverted_index.py
export FACTORY_INCIDENT=free-sample
run 03b 40 step3_metrics/03b_promql.py
run 06b 60 step6_logs/06b_search_logs.py
run 07a 40 step7_correlate/07_alert_to_code.py
FACTORY_INCIDENT=party-pack run 05  60 step5_traces/05_trace_tree.py
FACTORY_INCIDENT=party-pack run 07b 60 step7_correlate/07_alert_to_code.py
FACTORY_INCIDENT=partner    run 07c 40 step7_correlate/07_alert_to_code.py
run 08 60 step8_ops_mcp_server/test_client.py
run 09 120 step9_agent/agent.py HighErrorRate
run 09b 20 step9b_more_agents/09b_attack_guard.py
run 09d 20 step9b_more_agents/09d_fraud_checker.py
run 10 70 step10_gates/10_bad_patches.py
run 10b 20 step10_gates/10b_reviewer.py
run 10c 20 step10_gates/10c_prompt_injection.py
run 12 14 step12_evaluate/12_evaluate_agent.py
sed -i "s|$(pwd)|~/observability-factory|g; s|$FACTORY_WORKSPACE|workspace|g" "$OUT"/*.txt     # hide local paths
