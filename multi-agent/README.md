# Multi-Agent Systems, step by step (with local models)

From one agent to a team that plans, shares work, runs at the same time and can be controlled. No framework: plain Python,
standard library only. Open `index.html` for the interactive lab.

```bash
bash run_all.sh                                  # every step (--no-pause to run straight through)
python3 step14_challenge/14_scoreboard.py        # the challenge: fix step14_challenge/student_team.py
```

**No Ollama needed.** Every model answer was recorded on a real run (`data/recorded/answers.json`) and is replayed. If you change a
prompt, that request is new and needs a model: `ollama pull llama3.2:3b`. Some steps also use a strong model, qwen3 30B (18 GB);
set another one with `OLLAMA_STRONG`. Python 3.10+.

| Step (folder) | Tab | You learn |
|---|---|---|
| 1 `one_agent` | - | a model, a tool, a loop, a way to stop |
| 2 `baseline` | - | measure one agent with hidden tests before building a team |
| 2b `limits` | 1 | where one agent stops: the window overflows, the middle is lost, one thing at a time, checking itself; window sizes of real models |
| 2c `subagents` | - | an agent called like a tool: its own context, the task message, how to build one; subagents or a team that talks |
| 3 `two_agents` | - | writer and reviewer; an opinion against a real test |
| 4 `patterns` | - | chain, router, parallel + merge |
| 5 `orchestrator` | 2 | a model splits the job, code checks the plan |
| 5b `architectures` | 2, 3, 4 | one agent, independent, decentralized, centralized, hybrid, each on the tasks of step 2b: who talks to whom, and where a mistake stops; what an orchestrator does, and how (`05c`) |
| 6 `handoffs` | - | a worker knows only what you pass it |
| 7 `shared_state` | 5 | transcript, board with owners (step by step in `07b`, for a decentralized and a centralized team), long-term notes, numbers from papers in `07c`, the same team without a board in `07d` |
| 8 `planning` | 6 | dependencies, critical path, replanning, numbers from a paper in `08b` |
| 9 `concurrency` | 7 | nine problems of agents that work at the same time; six mechanisms compared on one story (`09k`: lock, lease, version check, conditional write, serializable transaction, queue); advanced topics, tips. Only in the terminal: lost update, deadlock, fan-out and rate limits, atomic claims and leases, cancelling (`09a` to `09e`) |
| 9b `real_teams` | 8 | 16 agents that wrote a C compiler without a boss; a research system with a lead; a browser by planners and workers; an idea tournament (`09h`); a proof team for Fermat in Lean (`09i`); the Riemann hypothesis in Lean (`09j`) |
| 10 `failures` | 9 | loops, ping-pong, false "done", error spread |
| 11 `control` | - | budget, permission, approval, idempotency |
| 12 `trace_security` | 10 | one trace for all agents; an injection that travels between agents, numbers from papers in `12c` |
| 13 `worth_it` | 11 | the bill: every setup, two models |
| 14 `challenge` | 12 | repair a broken team, 6 points |
| 15 `frontier` | 13 | vote or debate, an injection that copies itself, the A2A protocol, one context or many, teams that design themselves |

Steps 2b, 2c, 5b, 7 to 11 (with 9b), 12a, 14 and 15 use scripted agents, so every failure happens on every run. The numbers of steps 1 to 6 and 12b come from
eight small tasks and two models: they show what can happen, they do not prove what always happens.

Sources of 5b and 9b: [Towards a Science of Scaling Agent Systems](https://arxiv.org/abs/2512.08296) (the numbers marked "measured in the paper"),
[Building a C compiler with a team of parallel Claudes](https://www.anthropic.com/research/building-c-compiler) and
[How we built our multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system). The animations are ours, not measurements.
The story, the table and the questions of "Six mechanisms" (tab 7): [Multi-Agent Concurrency Control: Six Mechanisms Compared](https://tacnode.io/post/multi-agent-concurrency-control).
The Papers tab lists every source (60 papers, articles and documentation pages) with links.

**Safety.** Step 1 to 6 run code written by a model, in a separate process with a time limit and an empty folder. That is not a
sandbox against an attacker. For untrusted code use a container without network.

The tabs of the lab are numbered 1 to 13; the step folders keep their own numbers (see the table). Steps 1, 2, 2c, 3, 4, 6 and 11 have no tab:
run them in the terminal (step 13 uses the numbers of steps 2 and 3). Step 5b has three tabs:
2 (the architectures and the orchestrator, with step 5), 3 (the comparison) and 4 (the teams at work).

After changing or recording a step: `python3 data/record_outputs.py 09a && python3 build_lab.py`.

`lecture-script-lab-he.pdf` is the Hebrew lecture script with screenshots (source: the `.md`, built with `build_script_pdf.py`). It is updated
only on purpose, so it can be older than the lab.

`lecture-tabs-5-13-he.pdf` is a longer Hebrew lecture for tabs 5 to 13, also good for reading alone. Build it with
`python3 build_script_pdf.py lecture-tabs-5-13-he`. Without the name, the script rebuilds the first PDF.
