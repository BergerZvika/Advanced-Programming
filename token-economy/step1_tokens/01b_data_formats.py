"""
Step 1b - The same data in different formats. Which one is cheapest to send?

Tools and RAG send DATA to the model all day long: rows from a database, API responses, web pages,
logs. The format is your choice, and it changes the bill. Two examples:

  grades      the same table as pretty JSON, compact JSON, YAML, Markdown and CSV
  web         a web page as raw HTML, cleaned HTML, Markdown and plain text

Run:  python step1_tokens/01b_data_formats.py
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import llm  # noqa: E402
from results import save  # noqa: E402


def pretty(x):
    return json.dumps(x, indent=4, ensure_ascii=False)


def compact(x):
    return json.dumps(x, separators=(",", ":"), ensure_ascii=False)


def csv(rows, keys=None):
    keys = keys or list(rows[0])
    return ",".join(keys) + "\n" + "\n".join(",".join(str(r.get(k, "")) for k in keys) for r in rows)


# ---------------------------------------------------------------- 1. grades
STUDENTS = [
    {"id": 3001 + i, "name": name, "lab_avg": lab, "exam": exam, "passed": exam >= 55}
    for i, (name, lab, exam) in enumerate([
        ("Noa Levi", 91, 84), ("Amit Cohen", 78, 52), ("Yael Mizrahi", 88, 90), ("Omer Peretz", 65, 58),
        ("Shira Biton", 95, 97), ("Itai Friedman", 72, 49), ("Maya Katz", 83, 71), ("Daniel Azulay", 59, 61),
        ("Tamar Golan", 90, 88), ("Yonatan Shapiro", 68, 55), ("Lior Ben-David", 77, 80), ("Roni Ohana", 85, 66),
    ])
]
KEYS = list(STUDENTS[0])
GRADES = {
    "JSON, pretty (indent=4)": pretty(STUDENTS),
    "JSON, compact": compact(STUDENTS),
    "YAML-like": "\n".join("- " + "\n  ".join(f"{k}: {s[k]}" for k in KEYS) for s in STUDENTS),
    "Markdown table": "| " + " | ".join(KEYS) + " |\n|" + "---|" * len(KEYS) + "\n" +
                      "\n".join("| " + " | ".join(str(s[k]) for k in KEYS) + " |" for s in STUDENTS),
    "CSV": csv(STUDENTS),
}

# ---------------------------------------------------------------- 2. web page
HTML = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Advanced Programming - Submission rules</title>
<link rel="stylesheet" href="/static/css/main.3f9a2c.css"><link rel="icon" href="/favicon.ico">
<style>.hero{background:linear-gradient(135deg,#0f172a,#1e293b);padding:48px 24px}.hero h1{font-size:2.4rem;color:#f8fafc}
.rules li{margin:6px 0;line-height:1.6}.btn-primary{background:#2563eb;border-radius:8px;padding:10px 18px;color:#fff}</style>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-XXXX12345"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag('js',new Date());gtag('config','G-XXXX12345');</script>
</head><body class="page page-rules theme-dark">
<nav class="navbar navbar-expand-lg"><div class="container"><a class="navbar-brand" href="/">AP Course</a>
<ul class="navbar-nav"><li class="nav-item"><a class="nav-link" href="/labs">Labs</a></li><li class="nav-item"><a class="nav-link" href="/grades">Grades</a></li>
<li class="nav-item"><a class="nav-link active" href="/rules">Rules</a></li><li class="nav-item"><a class="nav-link" href="/contact">Contact</a></li></ul></div></nav>
<header class="hero"><div class="container"><h1 class="display-4 fw-bold">Submission rules</h1></div></header>
<main class="container py-5"><section class="rules card shadow-sm"><div class="card-body">
<h2 class="h4 mb-3">Late work</h2><ul class="rules">
<li>Late work loses <strong>5 points</strong> for every day it is late.</li>
<li>Work more than <strong>3 days</strong> late is not accepted.</li>
<li>Ask for an extension <em>before</em> the deadline, by email to the course staff.</li></ul>
<h2 class="h4 mb-3 mt-4">Teams</h2><ul class="rules">
<li>Teams have 2 or 3 students.</li><li>Every student must commit code to the team repository.</li></ul>
<a class="btn btn-primary mt-3" href="/submit" data-track="cta-submit">Go to submission</a>
</div></section></main>
<footer class="footer mt-auto py-3 bg-dark"><div class="container"><span class="text-muted">&copy; 2026 Advanced Programming. All rights reserved.</span>
<a href="/privacy" class="ms-3">Privacy</a><a href="/terms" class="ms-3">Terms</a></div></footer>
<script src="/static/js/vendor.8b1e4d.js"></script><script src="/static/js/main.c72a91.js"></script>
</body></html>"""
CLEAN = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", HTML, flags=re.S)
CLEAN = re.sub(r"<(nav|footer|head)[^>]*>.*?</\1>", "", CLEAN, flags=re.S)
CLEAN = re.sub(r'\s(class|href|data-[a-z-]+|lang|charset|name|content|rel)="[^"]*"', "", CLEAN)
CLEAN = re.sub(r"\n\s*\n", "\n", CLEAN).strip()
MARKDOWN = """# Submission rules

## Late work
- Late work loses **5 points** for every day it is late.
- Work more than **3 days** late is not accepted.
- Ask for an extension *before* the deadline, by email to the course staff.

## Teams
- Teams have 2 or 3 students.
- Every student must commit code to the team repository."""
PLAIN = re.sub(r"[#*]", "", MARKDOWN).replace("\n- ", "\n").strip()
WEB = {"Raw HTML (as downloaded)": HTML, "HTML without script, style, nav": CLEAN, "Markdown": MARKDOWN, "Plain text": PLAIN}

EXAMPLES = [
    ("grades", "Grades table", GRADES, "JSON repeats every key in every row; CSV names the columns once. Indentation is paid for too."),
    ("web", "Web page", WEB, "An agent that reads web pages pays for scripts, CSS classes and menus. Convert to Markdown or text first."),
]

if __name__ == "__main__":
    print(llm.mode_banner(), "\n")
    out = []
    for key, title, formats, lesson in EXAMPLES:
        print(f" {title}")
        rows, base = [], None
        for name, text in formats.items():
            n = llm.count_tokens(text)
            base = base or n
            row = {"name": name, "chars": len(text), "tokens": n, "text": text}
            rows.append(row)
            print(f"   {name:36} {len(text):>6} chars {n:>6} tokens   {100 * n / base:5.0f}% of the first")
        print(f"   -> {lesson}\n")
        out.append({"id": key, "title": title, "lesson": lesson, "rows": rows})
    save("01b_data_formats", out)
    print("   A tool that returns this data is paid on every call, and again on every later turn (step 3).")
    print("   Shape the data in code before the model sees it: it is free there.")
