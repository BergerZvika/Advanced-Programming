"""
The gates: plain code that decides whether a fix may become a pull request. No model is asked.

  1 scope      small change, only Python files of the shop, not telemetry.py (that would blind the monitoring)
  2 old tests  the existing tests were not edited or deleted
  3 new test   there is a new test file
  4 red        the new test FAILS on the old code   (so it really catches this bug)
  5 green      ALL tests pass on the new code       (so the bug is gone and nothing else broke)
"""
import shutil
import tempfile
from pathlib import Path

import repo

MAX_LINES = 40                      # changed lines outside tests/
PROTECTED = {"telemetry.py"}


def changes(root: Path) -> tuple[dict[str, str], int]:
    """({path: "A"dded / "M"odified / "D"eleted}, changed lines outside tests/) compared to main."""
    repo.git("add", "-A", "-N", cwd=root)                        # make new files visible to git diff
    status = {line.split("\t")[-1]: line[0] for line in
              repo.git("diff", "--no-renames", "--name-status", "main", cwd=root).splitlines()}
    lines = 0
    for row in repo.git("diff", "--no-renames", "--numstat", "main", cwd=root).splitlines():
        added, removed, path = row.split("\t")
        if not path.startswith("tests/"):
            lines += 10_000 if added == "-" else int(added) + int(removed)      # "-" = a binary file
    return status, lines


def check(root: Path) -> list[dict]:
    """Run the gates in order and stop at the first one that fails."""
    status, lines = changes(root)
    code = {p for p in status if not p.startswith("tests/")}
    new_tests = {p for p, s in status.items() if s == "A" and p.startswith("tests/test_") and p.endswith(".py")}
    results = []

    def gate(name, ok, message):
        results.append({"gate": name, "ok": ok, "message": message})
        return ok

    bad = sorted(p for p in code if not p.endswith(".py") or p in PROTECTED)
    why = ("no code was changed" if not code else f"not allowed to change {', '.join(bad)}" if bad
           else f"{lines} changed lines, the limit is {MAX_LINES}" if lines > MAX_LINES else "")
    if not gate("scope", not why, why or f"{lines} changed lines in {', '.join(sorted(code))}"):
        return results

    touched = sorted(p for p in status if p.startswith("tests/") and p not in new_tests)
    if not gate("old tests", not touched, f"do not touch {', '.join(touched)}" if touched else "unchanged"):
        return results

    if not gate("new test", bool(new_tests), ", ".join(sorted(new_tests)) or "add a test file tests/test_<incident>.py"):
        return results

    with tempfile.TemporaryDirectory() as tmp:                   # main + only the new tests
        old = Path(tmp) / "shop"
        shutil.copytree(repo.SHOP, old, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        for p in new_tests:
            shutil.copy(root / p, old / p)
        exit_code, output = repo.run_tests(old)
    message = {0: "the new test passes on the OLD code too, so it does not catch the bug",
               1: "the new test fails on the old code, as it should"}.get(
        exit_code, "the new test cannot run on the old code (use only functions that already exist):\n" + output)
    if not gate("red", exit_code == 1, message):
        return results

    exit_code, output = repo.run_tests(root)
    gate("green", exit_code == 0, output.splitlines()[-1] if exit_code == 0 else output)
    return results


def passed(results: list[dict]) -> bool:
    return len(results) == 5 and all(r["ok"] for r in results)


def report(results: list[dict]) -> str:
    return "\n".join(f"{'PASS' if r['ok'] else 'STOP'}  {r['gate']:10} {r['message']}" for r in results)
