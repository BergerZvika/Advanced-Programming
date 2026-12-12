#!/usr/bin/env bash
# Run every lesson and save its real output to latex/outputs/, so the PDFs show what the
# code actually prints. Steps that use the model run against the local Ollama
# (temperature 0, fixed seed); set RAG_OFFLINE=1 to capture the offline versions instead.
set -uo pipefail
cd "$(dirname "$0")/.."
PY=${PY:-.venv/bin/python}
OUT=latex/outputs
export PYTHONWARNINGS=ignore
run() {  # run <name> <max lines> <script> [args...]   (lines folded at 100 chars)
    local name=$1 lines=$2; shift 2
    "$PY" "$@" 2>/dev/null | head -n "$lines" | fold -w 100 > "$OUT/$name.txt"
    echo "  $name.txt ($(wc -l < "$OUT/$name.txt") lines)"
}
run 01a 20  step1_why_rag/01a_llm_without_context.py
run 01b 16  step1_why_rag/01b_stuff_everything_in_prompt.py
run 02  20  step2_chunking/02_chunking.py
run 02small 12 step2_chunking/02_chunking.py 15 5
run 03a 20  step3_embeddings/03a_bag_of_words.py
run 03b 30  step3_embeddings/03b_tfidf_and_cosine.py
run 03c 12  step3_embeddings/03c_limits_of_keywords.py
run 03d 14  step3_embeddings/03d_neural_embeddings.py
run 04  20  step4_vector_store/04_vector_store.py
run 05a 40  step5_rag_pipeline/05a_rag.py
run 05b 20  step5_rag_pipeline/05b_evaluate_retrieval.py
run 06  200 step6_mcp_protocol_raw/raw_client.py
run 06c 10  step6_mcp_protocol_raw/sdk_client_talks_to_raw_server.py
run 07  40  step7_mcp_sdk/hello_client.py
run 08  60  step8_rag_mcp_server/test_client.py
run 09  20  step9_agent/agent.py "What may I bring to the exam?"
run 10  14  step10_connect_to_claude/make_configs.py
run 11  40  step11_hooks/mini_harness.py
run 12a 30  step12_production/12a_evaluate_answers.py
run 12b 20  step12_production/12b_permissions.py
run 12c 30  step12_production/12c_hybrid_search.py
run 12d 40  step12_production/12d_cost_and_context.py
sed -i "s|$(pwd)|~/mcp-rag|g; s|http://[0-9.]*:11434|http://localhost:11434|g" "$OUT"/*.txt   # hide local paths/IPs
rm -f step4_vector_store/index.json
