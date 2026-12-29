"""
Step 7d - The agent also chooses the model.

After the components of step 7c made the request small, one more small function looks at the question:

  one fact to find or to copy            -> the small model
  a calculation, a comparison, a plan    -> the strong model, and room to think: one line of calculation before the answer

It is plain code and costs 0 tokens. We send every message to both models, to see if the choice was right.

Run:  python step7_retrieval/07d_model_choice.py
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.argv = sys.argv[:1]
sys.path.insert(0, str(HERE.parent / "lib"))
sys.path.insert(0, str(HERE))
import importlib.util  # noqa: E402
import json  # noqa: E402
import llm  # noqa: E402
import meter  # noqa: E402
from results import DIR, save  # noqa: E402

spec = importlib.util.spec_from_file_location("pipeline", HERE / "07c_agent_pipeline.py")
agent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(agent)

SMALL, STRONG = "llama3.2:3b", "qwen3:30b-a3b-instruct-2507-q4_K_M"
PRICED_AS = {SMALL: "claude-haiku-5-5", STRONG: "claude-opus-5-6"}
HARD = [("points", "A question to calculate", "Hi! 😊 A midterm project is worth 88 points, and it is 2 days late. How many points will the student get? Thanks! 🙏", ""),
        ("weights", "A question to compare", "Hello! Compare the final grade parts: is the final project worth more than the midterm project and the final exam together? 🙏", "")]
THINK = "First write the calculation in one line, with the numbers from the sources. Then write the answer."
SIGNS = [("a word like compare, average, calculate, plan or why", r"\b(compare|difference|better|average|calculate|plan|why)\b"),
         ("two numbers or more in the question", r"\b\d+\b.*\b\d+\b")]


def choose(question: str) -> tuple[str, list[str]]:
    """Any sign of a calculation or a comparison: the strong model. If not: the small one."""
    found = [name for name, pattern in SIGNS if re.search(pattern, question, re.I | re.S)]
    return ("strong" if found else "small"), found


if __name__ == "__main__":
    old = json.loads((DIR / "07c_agent_pipeline.json").read_text(encoding="utf-8"))["data"]
    rows, texts = [], [THINK]
    requests = []
    llm.MODEL = SMALL
    for key, name, question, data in agent.MESSAGES[1:] + HARD:       # the first message never reaches a model: it is in the answer cache
        chat = {"turns": list(old["turns"]), "summary": "", "upto": 0, "saved": list(old["saved"]), "cost": None}
        r = agent.new_request(question, data, chat)
        for part, work in agent.COMPONENTS.items():
            if part != "answer_cache":
                work(r, chat)
        if choose(r["question"])[0] == "strong":
            r["question"] += " " + THINK
        requests.append((key, name, question, data, r))
    answers = {}
    for who, model in (("small", SMALL), ("strong", STRONG)):
        llm.MODEL = model
        if not llm.online():
            sys.exit(f"This step needs the model {model}:  ollama pull {model}")
        llm.warm_up()
        for key, _, _, _, r in requests:
            a = agent.send(r)
            a["dollars"] = meter.dollars(llm.Usage(a["input"], a["output"]), PRICED_AS[model])
            answers[key, who] = a
    for key, name, question, data, r in requests:
        pick, why = choose(r["question"].replace(" " + THINK, ""))
        print(f"{name}: {r['question']}\n   the agent chooses: {pick}" + (f"  ({'; '.join(why)})" if why else "  (no sign of a calculation)"))
        for who in ("small", "strong"):
            a = answers[key, who]
            print(f"      {who:7} {a['input']:>5} in {a['output']:>4} out {a['seconds']:>6.1f} s  {meter.money(a['dollars']):>10}   {a['answer'][:110]}")
        rows.append({"id": key, "name": name, "question": question, "data": data, "pick": pick, "small": answers[key, "small"], "strong": answers[key, "strong"]})
        texts += [question, r["question"], r["question"].replace(" " + THINK, "")] + [answers[key, w]["answer"] for w in ("small", "strong")]
    save("07d_model_choice", {"small": SMALL, "strong": STRONG, "priced_as": {"small": PRICED_AS[SMALL], "strong": PRICED_AS[STRONG]},
                              "think": THINK, "messages": rows, "counts": agent.count_table(texts)})
