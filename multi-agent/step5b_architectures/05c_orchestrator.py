"""
Step 5c - What does an orchestrator do, and how? One job from start to end.

An orchestrator is an agent like the others: a model with a prompt. But it does not do the work. It plans,
gives the work to other agents, checks what comes back, and writes the answer. orchestrate() below is the whole loop.

The job is the one of step 5b: "How much did revenue grow in Q3?", three sources, all say 25%. It runs four times:
  good      nothing goes wrong
  plan      the first plan forgets a source: plain code finds it before anybody starts
  mistake   agent B misreads its source as 45%: the orchestrator sees that the numbers do not fit
  silent    agent C never answers: there is a limit, and the final answer says what is missing

The answers of the models are scripted, so every problem happens on every run. The loop itself is real code.
Token counts are about 4 characters per token; the sizes of the three sources are examples.

No model needed. Run:  python3 step5b_architectures/05c_orchestrator.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402
from topology import Room  # noqa: E402

JOB = "How much did revenue grow in Q3? Use the news, the filing and the report."
SOURCES = {"news": 9_000, "filing": 38_000, "report": 21_000}      # tokens, example sizes
WORKER = {"news": "A", "filing": "B", "report": "C"}
PLAN_TRIES, REPAIRS = 2, 1                                          # an orchestrator without limits can run for ever


def orchestrate(job, team):
    problems = []
    for _ in range(PLAN_TRIES):
        plan = team.make_plan(job, problems)       # 1 a model splits the job
        problems = check_plan(plan)                # 2 plain code checks the plan
        if not problems:
            break
    else:
        return "I could not make a good plan."
    answers = team.give_out(plan)                  # 3 all workers start together
    for _ in range(REPAIRS):
        doubts = team.review(answers)              # 4 a model compares the answers
        if not doubts:
            break
        answers.update(team.give_out(doubts))      # 5 only the doubtful part again
    return team.join(job, answers)                 # 6 a model writes one answer


def check_plan(plan: list[dict]) -> list[str]:
    planned = [t["source"] for t in plan]
    return [f"{s} has {planned.count(s)} tasks" for s in SOURCES if planned.count(s) != 1]


def task(source: str, goal: str) -> dict:
    return {"source": source, "goal": goal, "answer_as": "one number in %, and the sentence it comes from", "limits": f"read only the {source}"}


class Team:
    """The scripted models. Writes down every event, every text the orchestrator writes, and who read how much."""

    def __init__(self, problem: str):
        self.problem, self.room, self.parts, self.texts, self.reads = problem, Room(problem), [], [], []
        self.plans = self.rounds = 0
        self.room.send("user", "orch", "the job")
        self.read("orch", JOB)
        self.end("job")

    def end(self, part: str) -> None:
        """This step is over. part = which line of orchestrate() it belongs to."""
        self.parts.append(part)
        self.room.then()

    def read(self, who: str, text: str | int) -> None:
        self.reads.append({"s": self.room.step, "a": who, "n": text if isinstance(text, int) else max(1, len(text) // 4)})

    def write(self, title: str, text: str) -> None:
        self.texts.append({"s": self.room.step, "title": title, "text": text})
        self.read("orch", text)                                    # what it writes stays in its own context

    def make_plan(self, job: str, problems: list[str]) -> list[dict]:
        self.plans += 1
        forget = self.problem == "plan" and self.plans == 1
        plan = [task(s, "find the revenue growth in Q3") for s in SOURCES if not (forget and s == "report")]
        self.room.think("orch", "new plan: one task for each source" if problems else f"plan: {len(plan)} tasks", bad=forget)
        self.write("The plan, as JSON", json.dumps(plan, indent=1))
        self.end("plan")
        found = check_plan(plan)
        self.room.send("orch", "check", f"plan with {len(plan)} tasks", bad=bool(found))
        self.end("check")
        self.room.send("check", "orch", found[0] if found else "plan is OK", bad=bool(found))
        self.write("What the check says", "\n".join(found) or "no problems: every source has exactly one task")
        self.end("check")
        return plan

    def give_out(self, tasks: list[dict]) -> dict:
        self.rounds += 1
        part = "give" if self.rounds == 1 else "repair"
        for t in tasks:
            self.room.send("orch", WORKER[t["source"]], f"read the {t['source']}" + (" again" if self.rounds > 1 else ""))
            self.read(WORKER[t["source"]], json.dumps(t))
        self.write(f"The message to agent {WORKER[tasks[0]['source']]}" + (" (B and C get their own)" if len(tasks) > 1 else ""),
                   "\n".join(f"{k}: {v}" for k, v in tasks[0].items()))
        self.end(part)
        found = {}
        for t in tasks:
            s, who = t["source"], WORKER[t["source"]]
            if self.problem == "silent" and s == "report":
                found[s] = None
                self.room.think(who, "no answer, time is up", bad=True)
                continue
            found[s] = 45 if self.problem == "mistake" and s == "filing" and self.rounds == 1 else 25
            self.room.think(who, f"{s}: {found[s]}%", bad=found[s] != 25)
            self.read(who, SOURCES[s])
        self.end(part)
        for s, v in found.items():
            if v is not None:
                self.room.send(WORKER[s], "orch", f"{v}%", bad=v != 25)
        self.write("What comes back to the orchestrator", "\n".join(f"{s}: " + ("no answer after 60 seconds" if v is None else f'{v}%, "Revenue grew {v}% in Q3."') for s, v in found.items()))
        if any(v is not None for v in found.values()):
            self.end(part)
        return found

    def review(self, answers: dict) -> list[dict]:
        missing = [s for s, v in answers.items() if v is None]
        values = [v for v in answers.values() if v is not None]
        usual = max(set(values), key=values.count)
        odd = [s for s, v in answers.items() if v not in (None, usual)]
        say = f"{missing[0]} is missing, ask again" if missing else f"{WORKER[odd[0]]} does not fit the others" if odd else "all three agree"
        self.room.think("orch", say)
        doubts = [task(s, "find the revenue growth in Q3 (the first try gave no answer)") for s in missing] + [
            task(s, f"you said {answers[s]}%, two other sources say {usual}%. Read the sentence again. Is it Q3, and is it revenue?") for s in odd]
        self.write("Its decision", "done: all answers fit together" if not doubts else "ask again: " + ", ".join(missing + odd) + "\nreason: " + say + "\nkeep: " + ", ".join(s for s in answers if s not in missing + odd))
        self.end("review")
        return doubts

    def join(self, job: str, answers: dict) -> str:
        good = [s for s, v in answers.items() if v == 25]
        missing = [s for s, v in answers.items() if v is None]
        text = f"Revenue grew 25% in Q3 (sources: {', '.join(good)})." + (f" Not checked: the {missing[0]} gave no answer." if missing else "")
        self.room.think("orch", "writes the answer" + (", and says what is missing" if missing else ""))
        self.write("The final answer", text)
        self.end("join")
        self.room.send("orch", "user", "25%" + (", one source missing" if missing else ""))
        self.parts.append("join")
        return text


if __name__ == "__main__":
    out = {}
    for problem in ("good", "plan", "mistake", "silent"):
        team = Team(problem)
        answer = orchestrate(JOB, team)
        room = team.room.finish(answer).data()
        size = {a: sum(r["n"] for r in team.reads if r["a"] == a) for a in ("orch", "A", "B", "C")}
        out[problem] = {**room, "parts": team.parts, "texts": team.texts, "reads": team.reads}
        print(f"\n=== {problem}: {room['calls']} model calls, {room['messages']} messages")
        for e in room["events"]:
            print(f"  {e['s'] + 1:>2} {team.parts[e['s']]:7} " + (f"{e['a']} thinks: {e['t']}" if e["k"] == "think" else f"{e['a']} -> {e['b']}: {e['t']}"))
        print(f"  answer: {answer}")
        print(f"  tokens read: orchestrator about {size['orch']:,}; workers A {size['A']:,}, B {size['B']:,}, C {size['C']:,}")
    results.save("05c_orchestrator", out)
