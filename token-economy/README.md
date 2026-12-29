# Token Economy, step by step (with a local model)

How to use a language model **smartly**: spend fewer tokens without getting worse answers. Every technique is
**measured**: a local model (`llama3.2:3b` on [Ollama](https://ollama.com)) reports the real token counts and
seconds of every request, and `lib/meter.py` prices the same counts with the Claude API list prices. Nothing to
install but Ollama: the code uses only Python's standard library.

| What | Where |
|---|---|
| Interactive lab: recorded runs, calculators, live boxes that talk to your Ollama | `index.html`, or one file: `token-economy-lab.html` (start it with `python3 serve_lab.py`) |
| Runnable code, 14 steps | `step1_*` … `step14_*` |
| The meter, the prices, the Ollama client | `lib/meter.py`, `lib/llm.py` |
| What every step printed and measured on a real run | `data/outputs/`, `data/results/` |
| Every request and reply as real tokens (the "Example" boxes: click a bar in a chart) | `data/traces/` |
| Lecture notes in Hebrew | `lecture-notes-he.pdf` |
| Slides in Hebrew | `slides-he.pdf` |
| The lab as a short book in Hebrew, for readers with no background (text and screenshots, no code) | `lab-book-he.pdf` (source: `lab-book-he.md`, pictures: `lecture-script-lab-img/`) |
| Lecture script in Hebrew: what to click and what to say, tab by tab | `lecture-script-he.pdf` (source: `lecture-script-he.md`, pictures: `lecture-script-img/`) |
| Lecture script in Hebrew with screenshots of the lab, no code | `lecture-script-lab-he.pdf` (source: `lecture-script-lab-he.md`, pictures: `lecture-script-lab-img/`; all PDFs: `python3 build_script_pdf.py`) |
| LaTeX sources of both | `latex/` (build: `bash latex/build.sh`; needs LuaLaTeX and the fonts Arimo and DejaVu Sans Mono) |

## Quick start

```bash
# the model (once): install Ollama from https://ollama.com/download, then
ollama pull llama3.2:3b          # chat model, 2 GB
ollama pull nomic-embed-text     # embeddings, 0.3 GB (step 10 only)

bash setup.sh                    # checks Python 3.10+ and finds Ollama (nothing to pip install)
bash run_all.sh                  # every step in order (--no-pause to run straight through)
python3 serve_lab.py             # the interactive lab on http://localhost:8000
```

**No Ollama?** Everything still runs: token counts are estimated from the text (about 4 English characters per token,
1 per Hebrew letter) and answers are placeholders. Force it with `export TOKENS_OFFLINE=1`. Other settings:
`OLLAMA_HOST`, `OLLAMA_MODEL`, `OLLAMA_EMBED_MODEL`. On WSL, with Ollama on Windows, `lib/llm.py` finds it through
the WSL gateway, as in the mcp-rag lab.

**On a CPU this is slow on purpose.** About 30 input tokens and 6 output tokens per second: you *feel* every token.
`run_all.sh` takes about 45 minutes; in step 12 the wasteful assistant and the untouched `student.py` take about 8 minutes each.

## How we measure

| Number | From Ollama | In the cloud it is |
|---|---|---|
| input tokens | `prompt_eval_count` | billed at the input price |
| output tokens | `eval_count` | billed at 5x the input price |
| seconds to read / write | `prompt_eval_duration` / `eval_duration` | latency |
| tokens of a text | send it **raw** with `num_predict: 1`, read `prompt_eval_count` − 1 | the count-tokens endpoint |
| a cache hit | the read time drops, the count does not | `cache_read_input_tokens`, 0.05x the price |

Prices (`lib/meter.py`): USD per million tokens, from https://platform.claude.com/docs/en/about-claude/pricing in
December 2026: Haiku 5.5 $0.10 / $0.50, Sonnet 5.6 $2 / $10, Opus 5.6 $4 / $20 (input / output); a cache read is
0.05x input, a 5-minute cache write 1.25x; prompts under 512 tokens are not cached; the Batch API is half price.
Llama's tokenizer is not Claude's, so the dollar numbers are estimates: compare techniques, not invoices.

## The steps

| Step | Folder | You learn |
|---|---|---|
| 0 | `step0_tokenizer/` | **How tokenizing works**: Byte Pair Encoding from scratch (train 400 merges on the course handbook, watch " points" glue together), then llama3.2's real tokenizer, read out of Ollama with `/api/show` and run in 60 lines of Python; its counts match the model's own |
| 1 | `step1_tokens/` | What a token is; Hebrew costs about 3x English; JSON vs CSV for the same data |
| 2 | `step2_meter/` | Why an output token costs more than an input token: the same text written and then read, and tips to pay for less output |
| 3 | `step3_history/` | (tab 4 in the lab page) A chat resends everything: the total grows like a triangle; the prefix cache saves it |
| 4 | `step4_prefix_cache/` | (tab 5 in the lab page) A timestamp at the top breaks caching: 44 s vs 1.2 s for the same request |
| 5 | `step5_tool_output/` | (Python only, not in the lab page) Tools must filter and count: full log vs tail vs grep vs a summary made by code |
| 6 | `step6_tool_definitions/` | (tab 7 in the lab page) 24 tool definitions on every call vs 3 picked by a router |
| 7 | `step7_retrieval/` | (tab 11 in the lab page) `07b_agent.py`: 12 things an agent can do before it calls the model: answer from a cache or a table, search (RAG), filter, compute, diff, fewer tools, JSON to CSV, HTML to Markdown, repeated lines once, no emojis or polite words, a summary of the conversation. `07c_agent_pipeline.py`: one message goes through all the components, one after the other (the big picture of tab 11). `07d_model_choice.py`: the agent also chooses the model, small or strong, and gives a hard question room to think. `07_retrieval_budget.py`: k and chunk size vs hit@k, tokens and correct answers |
| 8 | `step8_output/` | (tab 3 in the lab page) Ask for short or structured answers, and a diff instead of a whole file |
| 9 | `step9_compaction/` | (tab 8 in the lab page) `09b_summary.py`: **write a summary of the history, then read only the summary** instead of the whole history. `09_compaction.py`: the other ways (full, window, summary, pinned facts), and who forgets a fact |
| 10 | `step10_answer_cache/` | (tab 6 in the lab page) Exact and semantic answer caches, and the wrong answers a semantic cache gives |
| 11 | `step11_cascade_batch/` | (Python only, not in the lab page) Rules before the model (a cascade); many items in one request; the Batch API |
| 12 | `step12_write_code/` | (tab 9 in the lab page) `12c_turns.py`: six small tasks, turn by turn, without code and with code, and what is in the context window in every turn. `12a_code_mode.py`: **Code Mode**: an agent that finds the failing CI runs of 12 repos, once with a tool call per model turn (every 25-line log stays in the conversation) and once with one model-written script that calls the tools and prints only the answer; then the same idea for data, a script from 3 example rows run on all rows (how Claude Code's Code Mode and the API's code execution work) |
| 13 | `step13_challenge/` | (tab 12 in the lab page) **The challenge**: nine tasks (`challenges.py`) that together use the techniques of all the tabs. Build each request from parts, avoid the traps, and get a right answer for a lower price. `13b_prompt_challenges.py` runs every possible choice (about 40 minutes on a CPU), and plain code checks the answers. Also `student.py` vs `wasteful()` on a whole session |
| 14 | `step14_model_effort/` | (tab 10 in the lab page) **Which model, and how much thinking**: 12 tasks, 2 models, 3 levels of effort, the price of one solved task, and "cheap first, only the failures to the strong way". Needs a second model: `ollama pull qwen3:30b-a3b-instruct-2507-q4_K_M` (18 GB; change `STRONG` for a smaller one) |

## Rebuilding the page

```bash
python3 data/record_outputs.py      # run every step with the model, save what it printed and measured
python3 data/record_traces.py       # run them again and save every request and reply, token by token
python3 data/record_simple.py       # the short examples that every box shows first ("Simple example")
python3 build_lab.py                # embed code, outputs and results into lab-data.js
python3 build_single.py             # pack the lab into token-economy-lab.html
```

## Versions this was tested with

Python 3.10, Ollama 0.40.24 on Windows (CPU only), `llama3.2:3b` and `nomic-embed-text`, temperature 0 and seed 42.
Every number on the page comes from that run.
