# Software Factory, step by step

A small shop (three Python services and Kafka) breaks in three ways. An **OpenTelemetry Collector** carries its metrics,
traces and logs to Prometheus, Jaeger and Elasticsearch; Grafana and Kibana show what happened. Then an **AI agent** reads the same tools over **MCP**, finds the cause, writes a test and a
fix, and opens a **pull request**. Plain code checks the fix, and a person merges.

| What | Where |
|---|---|
| Interactive lab, 12 tabs, real recorded data; every tab shows its code and runs it | `index.html`, or one file: `observability-factory-lab.html` |
| Lecture notes in Hebrew | `lecture-notes-he.pdf` |
| Slides in Hebrew | `slides-he.pdf` |
| LaTeX sources of both | `latex/` |
| Runnable code, 12 steps | `step1_*` … `step12_*` |
| The shop (what the agent repairs) | `shop/` |
| The stack | `docker-compose.yml`, `infra/` |

## Quick start: no Docker, no model

```bash
bash setup.sh          # .venv with the Python packages (Python 3.10+, git)
bash run_all.sh        # every step in order (--no-pause to run straight through)
```

Without the stack the tools answer from `data/recorded/`: real answers, recorded on a real run. Without a model the agent
follows a **playbook**: the thinking is written in advance, but the tool calls, the edit, the tests and the pull request are real.

## The live stack

```bash
docker compose up -d                             # 7 containers, about 4 GB of memory
.venv/bin/python infra/setup_stack.py            # waits, then creates topics, index and data view

.venv/bin/python step2_shop/run_shop.py          # terminal 1: the shop
.venv/bin/python step2_shop/traffic.py normal    # terminal 2: customers
.venv/bin/python step11_factory/factory.py       # terminal 3: the factory watches the alerts
```

Now stop the normal traffic and start an incident in terminal 2:

| Incident | Alert | Cause | Where you see it |
|---|---|---|---|
| `traffic.py free-sample` | HighErrorRate | a cart with only free items divides by zero | Elasticsearch: the stack trace |
| `traffic.py party-pack` | SlowCheckout | one request to inventory per product (N+1) | Jaeger: 12 spans in a row |
| `traffic.py partner` | ConsumerLagGrowing | a broken message is retried forever | Prometheus: lag in one partition; Kafka: the message |

In less than a minute the alert fires and the factory opens a pull request. You decide (terminal 4):

```bash
.venv/bin/python step11_factory/review.py show 1
.venv/bin/python step11_factory/review.py merge 1     # run_shop.py sees the new commit and restarts the services
```

Watch the alert stop. `run_shop.py --reset` brings the bugs back (it deletes `workspace/`, with its pull requests).

| Screen | Address |
|---|---|
| Grafana dashboard | http://localhost:3000/d/shop |
| Prometheus alerts | http://localhost:9090/alerts |
| Jaeger | http://localhost:16686 |
| Kibana, Discover | http://localhost:5601/app/discover |
| OpenTelemetry Collector, its own numbers | http://localhost:8889/metrics |

**Windows + WSL.** Docker Desktop > Settings > Resources > WSL integration must be on for your distribution.
**No Docker at all?** `bash infra/native.sh download`, then `start`: the same tools as plain Linux processes (Java 17, 5 GB of disk).
**Linux.** The collector container reaches the shop through `host.docker.internal`, so the services listen on all network interfaces, ports 8101-8104.
Everything here runs without passwords: for a laptop, not for a server.

## OpenTelemetry: one door for metrics, traces and logs

```
shop  --spans (OTLP :4318)-->  OpenTelemetry Collector  --OTLP-->  Jaeger
shop  <--pulls /metrics---     (infra/otel-collector.yml) --OTLP-->  Prometheus  (/api/v1/otlp)
Kafka "logs" <--reads------                               --bulk-->  Elasticsearch (index shop-logs)
```

The services know one address; the collector decides where each signal goes. Prometheus no longer scrapes the shop: it
receives the numbers over OTLP (`--web.enable-otlp-receiver`) and scrapes only the collector's own numbers (:8889). The names
stay the same, so `infra/alerts.yml` did not change. The collector also reads the `logs` topic, the job of
`step2_shop/log_shipper.py` before (kept as a 30-line explanation, no longer started). A line counts as read only after
Elasticsearch took it: while Elasticsearch is down, up to 5000 lines wait in the collector and the rest in Kafka. In `native.sh`, Jaeger moves its
OTLP ports to 4327/4328, because 4317/4318 belong to the collector. Try `.venv/bin/python step6_logs/06c_otel_collector.py`.

## Which model

| | How | Cost |
|---|---|---|
| playbook (default) | nothing to do | free |
| Claude Code | `python step9_agent/claude_code.py HighErrorRate`, `factory.py --claude-code` | counts against your plan |
| Claude API | `FACTORY_LLM=claude`; sign in with `ant auth login`, or set `ANTHROPIC_API_KEY` | per token |
| Ollama | `FACTORY_LLM=ollama`, `FACTORY_MODEL=qwen3:8b` | free, local; small models often fail here |

## Real pull requests on GitHub

```bash
bash step11_factory/connect_github.sh aps-shop           # creates a PRIVATE repository from workspace/shop
export FACTORY_GITHUB_REPO=<your user>/aps-shop          # before you start factory.py
```

Review and merge on GitHub, then `review.py pull` brings the merge to the running shop.

## The steps

| Step | Folder | You learn |
|---|---|---|
| 1 | `step1_kafka/` | Partitions, offsets, groups and lag: by hand in 40 lines (`01a`), then the real Kafka (`01b`) |
| 2 | `step2_shop/` | Run the shop, make traffic, logs through Kafka, export the lag |
| 3 | `step3_metrics/` | Counter, `rate()`, histogram and p95 by hand; PromQL |
| 4 | `step4_grafana/` | The dashboard as a file |
| 5 | `step5_traces/` | A trace as a tree; find the N+1 problem |
| 6 | `step6_logs/` | The inverted index by hand; search in Elasticsearch; the OpenTelemetry Collector carries all three signals (`06c`) |
| 7 | `step7_correlate/` | Alert → log → trace → line of code |
| 8 | `step8_ops_mcp_server/` | All of it as 12 MCP tools: 6 to look, 6 to repair |
| 9 | `step9_agent/` | The agent loop; the same server in Claude Code |
| 9b | `step9b_more_agents/` | The same loop, other jobs: attack guard, stock watcher, fraud checker, capacity scaler (tab 8) |
| 10 | `step10_gates/` | Five gates and the bad patches they stop; `10b_reviewer.py`: another model reviews the idea (tab 9); `10c_prompt_injection.py`: a coupon that gives the agent orders (tab 10) |
| 11 | `step11_factory/` | The loop from alert to pull request, and the human review |
| 12 | `step12_evaluate/` | Grade the agent with tests it never saw |

## Running the code in the page

Every tab has a **Python code for this tab** button. Steps 1a, 3a, 3b, 5, 6a, 6b and 7 need only Python and the recordings,
so the page runs the same files in the browser with [Pyodide](https://pyodide.org) (downloaded once from a CDN, about 10 MB).
Steps 1b, 8, 9, 10 and 12 start subprocesses, use git or need the real Kafka, which a browser cannot do: the page shows what they
printed when `data/record_outputs.py` ran them, with the playbook instead of a model. The services, the factory loop,
Claude Code and Ollama run only on your computer.

## The agent on your own model

Install [Ollama](https://ollama.com) and run the factory with it on your computer:

```bash
ollama pull qwen3:8b          # once; any model that supports tools works (llama3.2:3b on a small computer)
FACTORY_LLM=ollama FACTORY_MODEL=qwen3:8b .venv/bin/python step11_factory/factory.py --once
```

## Is it safe?

The agent has no shell and cannot merge, restart or delete anything. File tools refuse paths outside its git worktree.
But `run_tests` runs code that a model wrote, on your computer, as your user. Here it gets a time limit and no API keys;
a real factory runs it in a container without network. Log lines are written by strangers and may contain instructions
for the agent (prompt injection), which is why its tools are so few.

## Versions this was tested with

Python 3.10, Kafka 4.4.0, Prometheus 3.17.0, Grafana 13.4.0, Jaeger 2.20.0, Elasticsearch and Kibana 9.6.0, started with
`infra/native.sh start` on WSL. `docker compose config` accepts `docker-compose.yml`, but the containers themselves were not started yet.
The OpenTelemetry Collector (contrib 0.167.0) ran with the native stack: metrics reached Prometheus over OTLP and HighErrorRate
fired, traces reached Jaeger, and with Elasticsearch stopped for 40 s all 696 log lines of that time arrived afterwards.
Not tried yet: the Collector and the two Kafka listeners in Docker, real pull requests on GitHub. Jaeger 2.21 and newer dropped the HTTP API that Grafana 13.4 uses.

## Rebuilding the page

```bash
bash data/record_all.sh                                  # record the incidents and the agent again (needs the stack and Claude Code)
.venv/bin/python data/record_outputs.py                  # run the examples on the recordings and save what they print (no model)
.venv/bin/python data/record_kafka_cli.py normal     # with the shop running: Kafka's CLI tools for tab 2 (and: partner)
.venv/bin/python step10_gates/10_bad_patches.py --save
python3 build_lab.py && python3 build_single.py
bash latex/build.sh                                      # both PDFs; needs LuaLaTeX and the fonts Arimo and DejaVu Sans Mono
```

`latex/img/` holds screenshots of the live tools. `build.sh` does not take them again.
