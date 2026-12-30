"""
world.py - the simulated world of the challenge. Read it, but do not change it: the scoreboard uses its own copy of the rules.

The agents are scripted, so a run takes a second and costs nothing. They behave like the ones you met in this lab:
the writer often needs a second try AND the error message, the reviewer is polite and wrong, and one task cannot be done.
"""
import random
import threading
import time


class RateLimit(Exception):
    """More than 3 model calls at the same time."""


class OutOfBudget(BaseException):
    """The team spent everything. The run is over (BaseException: 'except Exception' does not catch it)."""


class World:
    MAX_IN_FLIGHT = 3
    THINK = 0.03

    def __init__(self, seed: int, tasks: int = 9, budget: int = 16_000):
        rnd = random.Random(seed)
        self.tasks = [f"module_{i}" for i in range(tasks)]
        order = rnd.sample(self.tasks, tasks)
        self._impossible, self._needs_fix = order[0], set(order[1:5])
        self.budget, self.tokens, self.refused = budget, 0, 0
        self._project, self._in_flight, self._lock = {}, 0, threading.Lock()

    def _model_call(self, tokens: int):
        with self._lock:
            if self.tokens + tokens > self.budget:
                raise OutOfBudget()
            if self._in_flight >= self.MAX_IN_FLIGHT:
                self.refused += 1
                raise RateLimit("429 Too Many Requests")
            self.tokens += tokens
            self._in_flight += 1
        try:
            time.sleep(self.THINK)
        finally:
            with self._lock:
                self._in_flight -= 1

    # ------------------------------------------------ what your team can use
    def write(self, task: str, feedback: str = "") -> str:
        """The writer agent (500 tokens). Give it the error message from test(), or it repeats its mistake."""
        self._model_call(500)
        if task == self._impossible or (task in self._needs_fix and "AssertionError" not in feedback):
            return f"{task}: code with a bug"
        return f"{task}: good code"

    def review(self, code: str) -> str:
        """The reviewer agent (200 tokens). It only reads."""
        self._model_call(200)
        return "Please improve the style." if code.startswith(self._impossible) else "LGTM, great work!"

    def test(self, code: str) -> str:
        """Really runs the code. Free. Returns '' when it works, else the error message."""
        return "" if code.endswith("good code") else "AssertionError: got 0, expected 4"

    def read_project(self) -> dict:
        return dict(self._project)

    def save_project(self, files: dict) -> None:
        """Replaces the WHOLE project."""
        self._project = dict(files)

    def save_module(self, task: str, code: str) -> None:
        """Saves one module and leaves the others alone."""
        with self._lock:
            self._project[task] = code
