"""
Step 11 - the human in the factory: read a pull request, then merge or close it.

  python step11_factory/review.py                list
  python step11_factory/review.py show 1         the explanation, the gates and the diff
  python step11_factory/review.py merge 1        into main: run_shop.py sees the new commit and restarts the services
  python step11_factory/review.py close 1        not good enough

With FACTORY_GITHUB_REPO the review happens on GitHub. After a merge there:
  python step11_factory/review.py pull           bring main from GitHub to the running shop
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import repo  # noqa: E402

prs = {str(p["number"]): p for p in repo.pull_requests()}
command, number = (sys.argv[1:] + ["list", ""])[:2] if len(sys.argv) > 1 else ("list", "")
if command == "list":
    for p in prs.values():
        print(f"#{p['number']} {p['status']:7} {p['alert']:20} {p['title']}  {p['url']}")
    if not prs:
        print("no pull requests yet")
elif command == "pull":
    repo.git("pull", "-q", "--ff-only", "origin", "main")
    merged = repo.git("branch", "--format=%(refname:short)", "--merged", "main").split()
    for p in prs.values():
        if p["status"] == "open" and p["branch"] in merged:
            repo.save_pr({**p, "status": "merged", "merged_at": time.time()})
    print("main is now", repo.git("log", "-1", "--format=%h %s"))
elif number not in prs:
    sys.exit(f"there is no pull request {number!r}\n{__doc__}")
elif command == "show":
    p = prs[number]
    print(f"#{number} {p['title']}   [{p['status']}]\nbranch {p['branch']}\n\n{p['body']}\n{p['diff']}")
elif command == "merge" and prs[number]["status"] == "open":
    if prs[number]["url"]:
        sys.exit(f"merge it on GitHub: {prs[number]['url']}\nthen: python step11_factory/review.py pull")
    repo.git("merge", "-q", "--no-ff", "-m", f"Merge #{number}: {prs[number]['title']}", prs[number]["branch"])
    repo.save_pr({**prs[number], "status": "merged", "merged_at": time.time()})
    print("merged:", repo.git("log", "-1", "--format=%h %s"))
elif command == "close":
    repo.save_pr({**prs[number], "status": "closed"})
    print(f"closed #{number}")
else:
    sys.exit(__doc__)
