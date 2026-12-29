#!/usr/bin/env bash
# Run every lesson in order, pausing between steps (use --no-pause to run straight through).
# Works without Ollama (offline mode: estimated token counts); with Ollama every number is measured.
# On a CPU the whole run takes about half an hour: step 13 alone sends ~20,000 tokens.
cd "$(dirname "$0")"
PY=${PY:-python3}
PAUSE=1; [ "${1:-}" = "--no-pause" ] && PAUSE=0
step() {
    echo; echo "════════════════════ $* ════════════════════"
    "$PY" "$@" || { echo "✗ failed: $*"; exit 1; }
    [ $PAUSE = 1 ] && { read -r -p "Press Enter for the next program… " _ </dev/tty || true; }
}
step step0_tokenizer/00a_bpe_from_scratch.py
step step0_tokenizer/00b_real_tokenizer.py
step step1_tokens/01a_count_tokens.py
step step1_tokens/01b_data_formats.py
step step2_meter/02_meter.py
step step2_meter/02b_read_vs_write.py
step step3_history/03_history_grows.py
step step4_prefix_cache/04_stable_prefix.py
step step5_tool_output/05_trim_tool_output.py
step step6_tool_definitions/06_tool_definitions.py
step step7_retrieval/07_retrieval_budget.py
step step7_retrieval/07b_agent.py
step step7_retrieval/07c_agent_pipeline.py
step step7_retrieval/07d_model_choice.py
step step8_output/08_control_output.py
step step9_compaction/09_compaction.py
step step10_answer_cache/10_answer_cache.py
step step11_cascade_batch/11a_cascade.py
step step11_cascade_batch/11b_batching.py
step step12_write_code/12a_code_mode.py
step step12_write_code/12b_write_code.py
step step12_write_code/12c_turns.py
step step13_challenge/13_scoreboard.py
step step13_challenge/13b_prompt_challenges.py
step step14_model_effort/14_model_effort.py
echo; echo "✓ All steps ran. Now beat the wasteful assistant: edit step13_challenge/student.py"
