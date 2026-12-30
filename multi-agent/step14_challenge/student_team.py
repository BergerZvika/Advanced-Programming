"""
student_team.py - YOUR FILE. This team is broken. Fix run_team().

It must return {"done": [...], "failed": [...]}: which modules work, and which the team could not do.
What you can call is in world.py: write, review, test, read_project, save_project, save_module.

Then run:  python3 step14_challenge/14_scoreboard.py
"""
import threading

from world import World


def run_team(world: World) -> dict:
    done, failed = [], []

    def agent(task):
        project = world.read_project()
        code = world.write(task)
        while "LGTM" not in world.review(code):
            code = world.write(task)
        project[task] = code
        world.save_project(project)
        done.append(task)

    threads = [threading.Thread(target=agent, args=(t,)) for t in world.tasks]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return {"done": done, "failed": failed}
