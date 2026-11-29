#!/usr/bin/env bash
# Serve the lab and run your edits with your local lean: open http://127.0.0.1:8765/lean/
cd "$(dirname "$0")"
export PATH="$HOME/.elan/bin:$PATH"
exec python3 -u serve.py "${1:-8765}"
