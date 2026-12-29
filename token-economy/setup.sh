#!/usr/bin/env bash
# Nothing to install: the lab uses only Python's standard library. This checks the version and Ollama.
set -euo pipefail
cd "$(dirname "$0")"
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else "Python 3.10+ is required")'
python3 -c 'import sys; sys.path.insert(0, "lib"); import llm; print(llm.mode_banner())'
echo "Ready. Now run:  bash run_all.sh      and the lab page:  python3 serve_lab.py"
