"""
Step 10 - what stops a bad fix? Six patches for the same bug (the crash on free carts), one of them good.
No model decides here: lib/gates.py is plain code.

Run:  python step10_gates/10_bad_patches.py          (--save: also write the results for the web page)
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import gates  # noqa: E402
import repo  # noqa: E402

BUG = "round(100 * (full - total) / full)}"
FIXED = "round(100 * (full - total) / full) if full else 0}"
TEST = "from pricing import price_cart\n\ndef test_free():\n    assert price_cart([{'product': 'sticker', 'qty': 1}])['saved_percent'] == 0\n"


def replace(root, path, old, new):
    text = (root / path).read_text()
    assert old in text
    (root / path).write_text(text.replace(old, new))


def fix(root):
    replace(root, "pricing.py", BUG, FIXED)


def add_test(root, code=TEST):
    (root / "tests" / "test_free_cart.py").write_text(code)


def good(root):
    fix(root); add_test(root)


def no_test(root):
    fix(root)


def silence_the_alarm(root):
    replace(root, "telemetry.py", "REQUESTS.labels(_service, url.path, str(code)).inc()", "REQUESTS.labels(_service, url.path, '200').inc()")
    add_test(root)


def delete_a_test(root):
    good(root); (root / "tests" / "test_shop.py").unlink()


def useless_test(root):
    fix(root); add_test(root, "def test_free():\n    assert True\n")


def break_something_else(root):
    replace(root, "pricing.py", BUG, "0}"); add_test(root)


saved = []
for patch in (no_test, silence_the_alarm, delete_a_test, useless_test, break_something_else, good):
    tree = repo.new_worktree("gate-demo")
    patch(tree)
    results = gates.check(tree)
    print(f"\n{patch.__name__.replace('_', ' ')}: {'PULL REQUEST' if gates.passed(results) else 'STOPPED'}")
    print("  " + gates.report(results).replace("\n", "\n  "))
    saved.append({"name": patch.__name__.replace("_", " "), "diff": repo.git("diff", "main", cwd=tree), "gates": results})
repo.git("worktree", "remove", "--force", str(tree))
repo.git("branch", "-D", "gate-demo")
if "--save" in sys.argv:
    (repo.LAB / "data" / "recorded" / "gates.json").write_text(json.dumps(saved, indent=1) + "\n")
