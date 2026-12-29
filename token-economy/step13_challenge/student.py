"""
YOUR assistant. It starts as a copy of wasteful(): make it cheaper without losing correct answers.

Goal of the challenge (13_scoreboard.py checks it):
  * at least as many correct answers as wasteful()
  * at least 5x cheaper than wasteful() on claude-sonnet-5-6 prices
Ideas, each one is a step of the lab: a stable prefix (4), trimmed context (5, 7), short or structured
answers (8), less history (9), an answer cache (10), rules before the model (11).
Measure after every change:  python3 step13_challenge/13_scoreboard.py lean student
"""
import time

import llm
from assistants import HANDBOOK, PERSONA


def student(question: str, session: dict) -> llm.Reply:
    history = session.setdefault("history", [])
    system = (f"Current time: {time.strftime('%H:%M:%S')}\n"
              f"{PERSONA}\n\nThe handbook:\n{HANDBOOK}")
    history.append({"role": "user", "content": question})
    r = llm.chat([{"role": "system", "content": system}] + history, max_tokens=200)
    history.append({"role": "assistant", "content": r.text})
    return r
