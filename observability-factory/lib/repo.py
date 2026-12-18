"""
The shop's git repository, and the pull requests of the factory.

  workspace/shop            the repository (branch main = what runs in "production")
  workspace/fixes/<branch>  one git worktree per incident: the only folder an agent may touch
  workspace/prs/<n>.json    pull requests, when FACTORY_GITHUB_REPO is not set

With FACTORY_GITHUB_REPO=owner/name the factory pushes the branch and opens a real GitHub pull request with `gh`.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
WORK = Path(os.environ.get("FACTORY_WORKSPACE", LAB / "workspace"))
SHOP = WORK / "shop"
GITHUB = os.environ.get("FACTORY_GITHUB_REPO", "")
BOT = ["-c", "user.name=Shop Factory", "-c", "user.email=factory@example.com"]


def git(*args, cwd=None) -> str:
    p = subprocess.run(["git", *BOT, *args], cwd=cwd or SHOP, capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {p.stderr.strip()}")
    return p.stdout.strip()


def ensure_repo(reset=False) -> Path:
    """Create workspace/shop from shop/ (the original code with its three bugs)."""
    if reset and WORK.exists():
        shutil.rmtree(WORK)
    if not (SHOP / ".git").exists():
        shutil.copytree(LAB / "shop", SHOP, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
        (SHOP / ".gitignore").write_text("__pycache__/\n.pytest_cache/\n")
        git("init", "-q", "-b", "main")
        git("add", ".")
        git("commit", "-q", "-m", "APS Shop: first version")
    return SHOP


def new_worktree(branch: str) -> Path:
    """A fresh copy of main on its own branch, in its own folder."""
    ensure_repo()
    path = WORK / "fixes" / branch
    if path.exists():
        git("worktree", "remove", "--force", str(path))
    git("worktree", "prune")
    git("worktree", "add", "-q", "-B", branch, str(path), "main")
    return path


def safe_path(root: Path, name: str) -> Path:
    """Refuse any path outside the worktree (../../.ssh/id_rsa, /etc/passwd, links)."""
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()) or ".git" in path.relative_to(root.resolve()).parts:
        raise ValueError(f"{name} is outside the repository")
    return path


def run_tests(root: Path) -> tuple[int, str]:
    """pytest exit codes: 0 = all passed, 1 = some failed, 2+ = the tests could not even run.
    The tests are code a model wrote, so they get a time limit and none of our secrets (no API keys in env).
    A real factory runs them in a container without network access."""
    env = {"PATH": os.environ["PATH"], "HOME": str(root), "PYTHONDONTWRITEBYTECODE": "1"}
    try:
        p = subprocess.run([sys.executable, "-m", "pytest", "-q", "--no-header", "--tb=short", "-p", "no:cacheprovider"],
                           cwd=root, env=env, capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        return 124, "the tests did not finish within 60 seconds"
    return p.returncode, (p.stdout + p.stderr).strip()[-3000:]


def pull_requests() -> list[dict]:
    files = sorted((WORK / "prs").glob("*.json"), key=lambda p: int(p.stem))
    return [json.loads(p.read_text()) for p in files]


def save_pr(pr: dict) -> None:
    (WORK / "prs").mkdir(parents=True, exist_ok=True)
    (WORK / "prs" / f"{pr['number']}.json").write_text(json.dumps(pr, indent=2, ensure_ascii=False))


def open_pr(root: Path, branch: str, alert: str, title: str, body: str) -> dict:
    """Commit the worktree and open a pull request. Call it only after the gates passed (lib/gates.py)."""
    git("add", "-A", cwd=root)
    git("commit", "-q", "-m", title, cwd=root)
    pr = {"number": len(pull_requests()) + 1, "status": "open", "alert": alert, "branch": branch, "title": title,
          "body": body, "diff": git("diff", "main", branch), "url": ""}
    if GITHUB:
        git("push", "-u", "origin", branch, cwd=root)
        p = subprocess.run(["gh", "pr", "create", "--repo", GITHUB, "--base", "main", "--head", branch, "--title", title,
                            "--body", body], cwd=root, capture_output=True, text=True)
        if p.returncode:
            raise RuntimeError(f"gh pr create: {p.stderr.strip()}")
        pr["url"] = p.stdout.strip()
    save_pr(pr)
    return pr
