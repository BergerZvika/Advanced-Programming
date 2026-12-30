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

    def then(self) -> None:
        self.step += 1

    def finish(self, answer: str, wrong: bool = False) -> "Room":
        self.answer, self.wrong = answer, wrong
        return self

    def stats(self) -> dict:
        thinks = [e for e in self.events if e["k"] == "think"]
        return {"calls": len(thinks), "messages": len(self.events) - len(thinks),
                "depth": len({e["s"] for e in thinks})}          # steps in which somebody has to think: the waiting time

    def data(self) -> dict:
        return {"name": self.name, "events": self.events, "steps": self.step + 1, "answer": self.answer, "wrong": self.wrong, **self.stats()}
