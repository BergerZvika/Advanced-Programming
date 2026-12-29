#!/usr/bin/env bash
# Copy the REAL recorded output of every step (data/outputs/, made by data/record_outputs.py with Ollama)
# into latex/outputs/, folded to 122 characters, so the PDFs quote exactly what the code printed.
# This does NOT run the model again (a full run takes about 45 minutes on a CPU): run
#   python3 data/record_outputs.py      first, if you want fresh numbers.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p latex/outputs
for f in data/outputs/*.txt; do
    name=$(basename "$f")
    sed 's|http://[0-9.]*:11434|http://localhost:11434|' "$f" | fold -w 122 > "latex/outputs/$name"
done
echo "  copied $(ls latex/outputs | wc -l) outputs"
