"""
Step 15c - Agents of different companies: the A2A protocol, as a scripted conversation.

MCP (the AI Agent lab) connects an agent to TOOLS. A2A (Agent2Agent, https://a2a-protocol.org) connects an agent to
another AGENT that somebody else built. The other agent is a black box: you see its card, its task states and its
results, never its prompt, its tools or its memory.

  1. discover   read the Agent Card at /.well-known/agent-card.json: name, skills, how to log in
  2. send       a message starts a TASK. The task has a state
  3. follow     submitted -> working -> input-required -> working -> completed (or failed, canceled, rejected)
  4. result     the finished task carries artifacts

The agents are scripted. No model and no network needed. Run:  python3 step15_frontier/15c_a2a.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402
from topology import Room  # noqa: E402

CARD = {"name": "FlyAgent", "description": "Finds and books flights", "version": "1.0",
        "skills": [{"id": "book_flight", "description": "Book a flight for one person"}],
        "defaultInputModes": ["text"], "defaultOutputModes": ["text"],
        "securitySchemes": {"oauth": {"type": "oauth2"}}}


def conversation() -> dict:
    room, states = Room("a2a"), []

    def step(state: str) -> None:
        states.append(state)
        room.then()

    room.send("user", "client", "book me a flight to Rome on Friday")
    step("")
    room.think("client", "I cannot book flights. Who can?")
    step("")
    room.send("client", "remote", "GET agent-card.json")
    step("")
    room.send("remote", "client", "card: FlyAgent, skill book_flight")
    step("")
    room.send("client", "remote", "message: Rome, Friday, 1 person")
    step("submitted")
    room.think("remote", "plans the booking")
    step("working")
    room.send("remote", "tool", "MCP: search_flights(Rome, Fri)")        # its own tool: the client never sees this
    step("working")
    room.send("tool", "remote", "07:10 and 18:40")
    step("working")
    room.send("remote", "client", "question: 07:10 or 18:40?")
    step("input-required")
    room.think("client", "the user likes evenings: 18:40")
    step("input-required")
    room.send("client", "remote", "message: 18:40")
    step("working")
    room.send("remote", "client", "artifact: ticket RM-1840")
    step("completed")
    room.send("client", "user", "booked: Friday 18:40, RM-1840")
    states.append("completed")
    return {**room.finish("ticket RM-1840").data(), "states": states}


if __name__ == "__main__":
    talk = conversation()
    step = -1
    for e in talk["events"]:
        if e["s"] != step:
            step = e["s"]
            print(f"\nstep {step + 1:>2}  task: {talk['states'][step] or '-'}")
        print(f"   {e['a']:7} {'-> ' + e['b'] if e['k'] == 'msg' else 'thinks':10} {e['t']}")
    print("\nThe client saw 1 card, 4 task states and 1 artifact. It never saw the remote agent's tool, prompt or memory.")
    results.save("15c_a2a", {"card": CARD, "talk": talk, "all_states": ["submitted", "working", "input-required", "auth-required", "completed", "failed", "canceled", "rejected"]})
