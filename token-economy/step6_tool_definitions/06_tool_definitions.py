"""
Step 6 - Tool definitions are input too, on EVERY request.

To use tools, the model must read their names, descriptions and JSON schemas. They are sent with
every call, even when the question needs none of them. An MCP server with 24 tools costs you
those tokens on every turn of every conversation.

We measure the same question with 24 tools, with the 3 tools a tiny keyword router picks,
and with none. Then we check that the model still picks the right tool.

Run:  python step6_tool_definitions/06_tool_definitions.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
import meter  # noqa: E402
from results import save  # noqa: E402
from search import words  # noqa: E402


def tool(name, description, /, **params):
    props = {p: {"type": "integer" if p.endswith(("_id", "number", "days")) else "string", "description": d}
             for p, d in params.items()}
    return {"type": "function", "function": {"name": name, "description": description,
            "parameters": {"type": "object", "properties": props, "required": list(params)}}}


TOOLS = [
    tool("search_handbook", "Search the APS-404 course handbook for rules, dates and policies.", query="What to search for"),
    tool("get_exam_grade", "Get the exam grade of one student.", student_id="The student's id number"),
    tool("get_lab_grades", "Get all lab grades of one student.", student_id="The student's id number"),
    tool("list_deadlines", "List the upcoming deadlines of the course.", course="Course code, e.g. APS-404"),
    tool("submit_assignment", "Submit an assignment for a student.", student_id="The student's id", lab="Lab name"),
    tool("get_submission_status", "Check if a lab was submitted and if its CI pipeline is green.",
         student_id="The student's id", lab="Lab name"),
    tool("request_extension", "Ask the staff for a deadline extension.", student_id="The student's id",
         reason="Why the extension is needed", days="How many days"),
    tool("book_office_hours", "Book a slot in a TA's office hours.", ta_name="Name of the TA", time="Wanted time"),
    tool("list_office_hours", "List the office hours of all TAs this week.", week="Week, e.g. 2026-W52"),
    tool("get_room", "Find the building and room of a lecture or exam.", event="Lecture or exam name"),
    tool("send_email", "Send an email to a staff member.", to="Email address", subject="Subject", body="Text"),
    tool("create_team", "Create a final-project team.", name="Team name", members="Comma-separated student ids"),
    tool("get_team", "Get the members of a final-project team.", team_number="The team number"),
    tool("report_integrity_issue", "Report a suspected academic integrity problem.", details="What happened"),
    tool("get_attendance", "Get the attendance record of a student.", student_id="The student's id"),
    tool("grade_distribution", "Statistics of the grades of an assignment.", assignment="Assignment name"),
    tool("get_syllabus", "Get the weekly topics of the course.", course="Course code"),
    tool("search_forum", "Search the course forum for questions and answers.", query="What to search for"),
    tool("post_forum", "Post a new question to the course forum.", title="Title", body="Text"),
    tool("get_lab_setup", "Instructions to install the lab environment.", os="Operating system"),
    tool("run_autograder", "Run the autograder on a student's latest commit.", student_id="The student's id",
         lab="Lab name"),
    tool("get_appeal_status", "Status of a grade appeal.", student_id="The student's id"),
    tool("file_appeal", "File an appeal against a grade.", student_id="The student's id", reason="Why"),
    tool("get_calendar", "Course calendar: lectures, holidays and exams.", month="Month, e.g. 2027-03"),
]


def route(question: str, k: int = 3) -> list[dict]:
    """A tiny router: keep the k tools whose name and description share the most words with the question."""
    q = set(words(question))
    def score(t):
        f = t["function"]
        return len(q & set(words(f["name"].replace("_", " ") + " " + f["description"])))
    return sorted(TOOLS, key=score, reverse=True)[:k]


QUESTIONS = ["What grade did student 3007 get on the exam?", "When is office hours with the TA this week?"]

if __name__ == "__main__":
    print(llm.mode_banner(), "\n")
    llm.warm_up()
    rows, bill = [], meter.Meter()
    for q in QUESTIONS:
        print(f"   {q}")
        for name, tools in [("24 tools", TOOLS), ("3 routed tools", route(q)), ("no tools", None)]:
            r = llm.chat([{"role": "user", "content": q}], tools=tools, max_tokens=60)
            picked = ", ".join(c["function"]["name"] for c in r.tool_calls) or "(no tool call)"
            bill.add(f"{name}: {q[:20]}", r.usage)
            rows.append({"question": q, "setup": name, "tools": len(tools or []), "input": r.usage.input,
                         "read_s": r.usage.read_s, "picked": picked})
            print(f"      {name:15} input {r.usage.input:>5} tokens  read {r.usage.read_s:5.1f}s  -> {picked}")
        print(f"      the router kept: {', '.join(t['function']['name'] for t in route(q))}\n")
    per_tool = (rows[0]["input"] - rows[2]["input"]) / len(TOOLS)
    print(f"   About {per_tool:.0f} tokens per tool definition, on every request.")
    print(f"   An agent loop of 20 turns with 24 tools pays {20 * per_tool * len(TOOLS):,.0f} tokens just to describe tools.")
    print("   Fixes: fewer tools, shorter descriptions, a router (or 'tool search') that loads only what the")
    print("   question needs, and keep the tool list identical between calls so it stays in the prefix cache.")
    sizes = [{"name": t["function"]["name"], "description": t["function"]["description"],
              "params": list(t["function"]["parameters"]["properties"]), "tokens": llm.count_tokens(json.dumps(t))}
             for t in TOOLS]
    save("06_tool_definitions", {"per_tool": per_tool, "rows": rows, "tools": sizes})
