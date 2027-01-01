"""
topology.py - a room where agents think and send messages, and every event is written down.

Things in the same step happen at the same time. The lab page replays exactly these events, so the
animation cannot say anything that the program did not do.
"""


class Room:
    def __init__(self, name: str):
        self.name, self.events, self.step, self.answer, self.wrong = name, [], 0, "", False

    def think(self, agent: str, text: str, bad: bool = False) -> None:
        """One model call."""
        self.events.append({"s": self.step, "k": "think", "a": agent, "t": text, "bad": bad})

    def send(self, a: str, b: str, text: str, bad: bool = False) -> None:
        """One message. An agent knows only what it was sent."""
        self.events.append({"s": self.step, "k": "msg", "a": a, "b": b, "t": text, "bad": bad})

    def read(self, agent: str, docs: list, text: str, hits=(), missed=(), false=(), bad: bool = False, keep: int = 0) -> None:
        """One agent reads documents one after the other, one model call for each. hits: has what we look for; missed: has it, and
        the agent did not see it; false: the agent read it wrong; keep: only the last ones still fit into the window."""
        self.events.append({"s": self.step, "k": "read", "a": agent, "docs": list(docs), "t": text, "hits": list(hits),
                            "missed": list(missed), "false": list(false), "bad": bad, "keep": keep})

    def then(self) -> None:
        self.step += 1

    def finish(self, answer: str, wrong: bool = False) -> "Room":
        self.answer, self.wrong = answer, wrong
        return self

    def stats(self) -> dict:
        work = [(e["s"], len(e.get("docs", "1"))) for e in self.events if e["k"] != "msg"]      # a thought is one call, a read is one for each document
        waits = {s: max(n for step, n in work if step == s) for s, _ in work}                   # side by side: the longest one decides
        return {"calls": sum(n for _, n in work), "messages": sum(e["k"] == "msg" for e in self.events), "depth": sum(waits.values())}

    def data(self) -> dict:
        return {"name": self.name, "events": self.events, "steps": self.step + 1, "answer": self.answer, "wrong": self.wrong, **self.stats()}
