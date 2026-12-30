#!/usr/bin/env bash
# Run every step in order, pausing between steps (use --no-pause to run straight through).
# Model answers are recorded in data/recorded/answers.json, so this takes seconds, with or without Ollama.
cd "$(dirname "$0")"
PAUSE=1; [ "${1:-}" = "--no-pause" ] && PAUSE=0
for f in $(ls step*/[0-9]*.py | sort -t/ -k2); do
    echo; echo "════════════════════ $f ════════════════════"
    python3 "$f" || { echo "✗ failed: $f"; exit 1; }
    [ $PAUSE = 1 ] && { read -r -p "Press Enter for the next program… " _ </dev/tty || true; }
done
echo; echo "✓ All steps ran. Now the challenge: edit step14_challenge/student_team.py"
