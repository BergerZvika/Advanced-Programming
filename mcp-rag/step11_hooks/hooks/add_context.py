#!/usr/bin/env python3
"""
Step 11 - UserPromptSubmit hook: runs when the user presses Enter, BEFORE the model sees the prompt.

If the question is about the course, we add a reminder to the model's context:
"answer from the handbook tool and cite". Text printed to stdout (exit 0) by a
UserPromptSubmit hook is added to the context the model sees with the prompt.

A RAG idea: deterministic context injection, without asking the model to remember.
"""
import json
import re
import sys

event = json.load(sys.stdin)
prompt = event.get("prompt", "")

COURSE = re.compile(r"aps-?404|exam|moed|grade|deadline|late|lab|project|course", re.IGNORECASE)
if COURSE.search(prompt):
    print("Reminder from the course hook: answer APS-404 questions ONLY from the "
          "aps404-handbook MCP tool search_handbook, and cite passage ids like [exams.md#1]. "
          "If the handbook does not say, answer that you don't know.")
sys.exit(0)
