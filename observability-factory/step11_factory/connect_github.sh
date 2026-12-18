#!/usr/bin/env bash
# Step 11 - real pull requests: create a PRIVATE GitHub repository from workspace/shop.
# Needs the GitHub CLI, signed in (gh auth login).
#   bash step11_factory/connect_github.sh aps-shop
#   export FACTORY_GITHUB_REPO=<your user>/aps-shop        from now on the factory opens its pull requests there
set -euo pipefail
cd "$(dirname "$0")/.."
NAME=${1:?Usage: bash step11_factory/connect_github.sh <new repository name>}
.venv/bin/python -c 'import sys; sys.path.insert(0, "lib"); import repo; print(repo.ensure_repo())'
gh repo create "$NAME" --private --source workspace/shop --remote origin --push
echo "Now run:  export FACTORY_GITHUB_REPO=$(gh api user --jq .login)/$NAME"
