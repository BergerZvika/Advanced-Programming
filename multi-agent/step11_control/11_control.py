"""
Step 11 - Control: one gate between the agents and the world.

budget        steps, tokens and seconds, for the WHOLE team (limits per agent do not add up to a safe total)
permission    each agent has its own list of tools
approval      some actions wait for a person
idempotency   a retry must not do the action twice

No model needed. Run:  python3 step11_control/11_control.py
"""
import threading
import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402


class Stop(Exception):
    """The run is over. Agents may not catch this."""


class Budget:
    def __init__(self, steps: int, tokens: int, seconds: float):
        self.steps, self.tokens, self.deadline, self.lock = steps, tokens, time.monotonic() + seconds, threading.Lock()

    def spend(self, tokens: int) -> None:
        """Reserve BEFORE the call, and check and subtract under one lock: agents run at the same time."""
        with self.lock:
            if self.steps < 1:
                raise Stop("no steps left")
            if self.tokens < tokens:
                raise Stop(f"needs {tokens} tokens, {self.tokens} left")
            if time.monotonic() > self.deadline:
                raise Stop("deadline passed")
            self.steps -= 1
            self.tokens -= tokens


class Gate:
    """Every action of every agent goes through here."""

    def __init__(self, allowed: dict[str, set], needs_person: set, ask_person):
        self.allowed, self.needs_person, self.ask_person = allowed, needs_person, ask_person
        self.results, self.log, self.lock = {}, [], threading.Lock()

    def act(self, agent: str, tool: str, arg: str, do, key: str | None = None):
        if tool not in self.allowed.get(agent, set()):
            return self._note(agent, tool, "REFUSED: not on this agent's list")
        if tool in self.needs_person and not self.ask_person(agent, tool, arg):
            return self._note(agent, tool, "REFUSED by a person")
        with self.lock:                                       # simple and safe: actions with a key run one at a time
            if key and key in self.results:
                return self._note(agent, tool, "already done, same answer returned")
            out = do(arg)
            if key:
                self.results[key] = out
        return self._note(agent, tool, f"ok: {out}")

    def _note(self, agent, tool, what):
        self.log.append(f"{agent:7} {tool:11} {what}")
        return what


if __name__ == "__main__":
    print("BUDGET: three agents share 10 steps and 5,000 tokens")
    budget, used, why = Budget(steps=10, tokens=5000, seconds=5), [], []

    def agent(name, tokens):
        try:
            while True:
                budget.spend(tokens)
                used.append((name, tokens))
        except Stop as e:
            why.append(f"{name}: {e}")
    ts = [threading.Thread(target=agent, args=a) for a in (("lead", 400), ("coder", 900), ("tester", 600))]
    [t.start() for t in ts]
    [t.join() for t in ts]
    print(f"  used {len(used)} steps and {sum(t for _, t in used)} tokens, never more. Every agent was stopped: {len(why) == 3}")

    print("\nPERMISSION, APPROVAL, IDEMPOTENCY")
    sent = []

    def send(text):
        sent.append(text)
        return f"email {len(sent)} sent"
    gate = Gate({"coder": {"write_file"}, "tester": {"run_tests"}, "lead": {"write_file", "send_email", "delete"}},
                {"send_email", "delete"}, lambda agent, tool, arg: tool == "send_email")          # the 'person' says yes to email only
    gate.act("coder", "write_file", "parser.py", lambda a: f"wrote {a}")
    gate.act("coder", "send_email", "hi", send)
    gate.act("lead", "delete", "old/", lambda a: "deleted")
    gate.act("lead", "send_email", "report ready", send, key="run7:report-mail")
    gate.act("lead", "send_email", "report ready", send, key="run7:report-mail")                  # a retry after a lost answer
    print("  " + "\n  ".join(gate.log))
    print(f"  the lead asked twice, emails really sent: {len(sent)}")
    results.save("11_control", {"steps": len(used), "tokens": sum(t for _, t in used), "log": gate.log, "sent": len(sent)})
