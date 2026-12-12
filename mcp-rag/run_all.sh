#!/usr/bin/env bash
# Run every lesson in order, pausing between steps (use --no-pause to run straight through).
# Works without Ollama (offline mode); with Ollama running, steps 1, 2d, 5, 9 and 12 use the local model.
cd "$(dirname "$0")"
PY=${PY:-.venv/bin/python}
PAUSE=1; [ "${1:-}" = "--no-pause" ] && PAUSE=0
step() {
    echo; echo "════════════════════ $* ════════════════════"
    "$PY" "$@" || { echo "✗ failed: $*"; exit 1; }
    [ $PAUSE = 1 ] && { read -r -p "Press Enter for the next program… " _ </dev/tty || true; }
}
step step1_why_rag/01a_llm_without_context.py
step step1_why_rag/01b_stuff_everything_in_prompt.py
step step2_chunking/02_chunking.py
step step2_chunking/02_chunking.py 15 5
step step3_embeddings/03a_bag_of_words.py
step step3_embeddings/03b_tfidf_and_cosine.py
step step3_embeddings/03c_limits_of_keywords.py
step step3_embeddings/03d_neural_embeddings.py
step step4_vector_store/04_vector_store.py
step step5_rag_pipeline/05a_rag.py
step step5_rag_pipeline/05b_evaluate_retrieval.py
step step6_mcp_protocol_raw/raw_client.py
step step6_mcp_protocol_raw/sdk_client_talks_to_raw_server.py
step step7_mcp_sdk/hello_client.py
step step8_rag_mcp_server/test_client.py
step step9_agent/agent.py "What may I bring to the exam?"
step step10_connect_to_claude/make_configs.py
step step11_hooks/mini_harness.py
step step12_production/12a_evaluate_answers.py
step step12_production/12b_permissions.py
step step12_production/12c_hybrid_search.py
step step12_production/12d_cost_and_context.py
step step12_production/12e_prompt_injection.py
rm -f step4_vector_store/index.json
echo; echo "✓ All steps ran. Next: bash step10_connect_to_claude/register_claude_code.sh, then step10_connect_to_claude/start_claude_code_local.sh"
