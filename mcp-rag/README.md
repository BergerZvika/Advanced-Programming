# MCP + RAG, step by step (with a local model)

A complete lecture: build an AI teaching assistant that answers questions from **private documents**
(RAG), and expose it to any AI app through a **Model Context Protocol** server (MCP). The model runs
**locally with Ollama**: `llama3.2:3b` writes the answers and `nomic-embed-text` makes the embeddings.
No API key, no cost per token, and the documents never leave the computer.

| What | Where |
|---|---|
| Hebrew lecture notes (every concept from zero, real outputs of the local model) | `lecture-notes-he.pdf` |
| Hebrew slides (Beamer) | `slides-he.pdf` |
| Interactive lab, one file, talks to your Ollama | `mcp-rag-lab.html` (start it with `python serve_lab.py`) |
| Runnable code, 12 steps | `step1_*` … `step12_*` |
| LaTeX sources | `latex/` (`bash latex/build.sh` rebuilds both PDFs) |

## Quick start

```bash
# 1. the model (once): install Ollama from https://ollama.com/download, then
ollama pull llama3.2:3b          # chat model, 2 GB, supports tool calling
ollama pull nomic-embed-text     # embedding model, 0.3 GB

# 2. the code
bash setup.sh                    # .venv + mcp, numpy  (Python 3.10+)
source .venv/bin/activate
bash run_all.sh                  # every step in order (--no-pause to run straight through)

# 3. the lab
python serve_lab.py              # opens http://localhost:8000/mcp-rag-lab.html
```

**No Ollama? Still works.** Every script falls back to *offline mode*: it prints the request it would
send and answers locally. Force it with `export RAG_OFFLINE=1`. Other settings: `OLLAMA_HOST`,
`OLLAMA_MODEL`, `OLLAMA_EMBED_MODEL`.

**Windows + WSL.** If Ollama runs on Windows and the code in WSL, set the Windows user variable
`OLLAMA_HOST=0.0.0.0` and restart Ollama; `lib/llm.py` then finds it through the WSL gateway.
That also exposes Ollama to your local network: keep port 11434 closed in the firewall.

**The lab and Ollama.** Ollama only answers web pages it trusts. A page served from
`http://localhost` is trusted, a file opened by double-click (`file://`) is not, so use
`python serve_lab.py`. Opened from disk, or without Ollama, the lab runs in simulation mode.

## The steps

| Step | Files | You learn |
|---|---|---|
| 1 | `step1_why_rag/` | The model does not know your data; "paste everything" is slow and does not scale |
| 2 | `step2_chunking/` | Heading-aware chunks with overlap (`02_chunking.py 15 5`) |
| 3 | `step3_embeddings/` | Bag of words, TF-IDF, cosine similarity; real neural embeddings with `nomic-embed-text` (`03d`) |
| 4 | `step4_vector_store/` | Index once, search with one matrix-vector product |
| 5 | `step5_rag_pipeline/` | Retrieve → augment → generate with citations; measure hit@k |
| 6 | `step6_mcp_protocol_raw/` | MCP **by hand**: JSON-RPC over stdio, the handshake, two kinds of errors |
| 7 | `step7_mcp_sdk/` | The official SDK (`MCPServer`, `Client`): tools, resources, prompts |
| 8 | `step8_rag_mcp_server/` | **The project**: RAG behind an MCP server (5 tools, a resource, a prompt) |
| 9 | `step9_agent/` | Our own agent loop: Ollama `tool_calls` ⇄ MCP `tools/call` |
| 10 | `step10_connect_to_claude/` | Plug the server into Claude Code running on Ollama (`start_claude_code_local.sh`), or serve it over HTTP |
| 11 | `step11_hooks/` | **Hooks**: block dangerous tool calls (`guard.py`), ask a human, log every call; `mini_harness.py` runs the same hooks in our own host |
| 12 | `step12_production/` | From demo to a real system: answer evals (`12a`), permission filtering (`12b`), hybrid BM25 + neural search with RRF (`12c`), speed, prefix cache, `num_ctx` and streaming (`12d`), prompt injection and its defences (`12e`) |

`lib/rag_core.py` holds the finished RAG engine (chunking, TF-IDF, vector index, prompt) and
`lib/llm.py` the Ollama client (`chat`, `ask`, `stream`, `embed`). The dataset `data/handbook/` is the
handbook of the fictional course APS-404: invented on purpose, so a correct answer can only come
from retrieval.

## Use the server from Claude Code (on the local model)

```bash
bash step10_connect_to_claude/register_claude_code.sh     # = claude mcp add aps404-handbook -- <python> <rag_server.py>
bash step11_hooks/install_hooks.sh                        # optional: the step 11 hooks (.claude/settings.json)
bash step10_connect_to_claude/start_claude_code_local.sh  # = ollama launch claude --model llama3.2:3b
```

Claude Code sends a long system prompt and many tool definitions; with a 3B model on a CPU this is a
slow demo. The step 9 agent sends only our 5 tools and is much faster.

## Versions this was tested with

Python 3.10, `mcp` 2.3.0 (protocol 2026-07-28; the hand-written server in step 6 speaks 2025-11-25),
Ollama 0.40.21 on Windows (CPU only) with `llama3.2:3b` and `nomic-embed-text`. All outputs in the
PDFs are real runs (temperature 0, seed 42). Claude Code on Ollama was not run end to end.

## Rebuilding

```bash
bash latex/build.sh              # re-runs every lesson, then compiles both PDFs with LuaLaTeX
.venv/bin/python build_lab.py    # re-embeds the code and handbook into lab-data.js
python build_single.py           # packs the lab into mcp-rag-lab.html
```
