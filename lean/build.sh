#!/usr/bin/env bash
# Check every lesson file with Lean and save what it reports in build/.
# Files marked "fails on purpose" in their first comment are expected to fail.
cd "$(dirname "$0")"
LEAN=${LEAN:-lean}
mkdir -p build
ok=0; failed=0
for src in step*/*.lean; do
    name=$(basename "$src" .lean)
    if "$LEAN" "$src" > "build/$name.out" 2>&1; then
        echo "  ✓ $src"; ok=$((ok + 1))
    else
        if grep -q "fails on purpose" "$src"; then echo "  ✓ $src (fails on purpose)"; ok=$((ok + 1))
        else echo "  ✗ $src  — see build/$name.out"; failed=$((failed + 1)); fi
    fi
done
echo ""
echo "Done: $ok as expected, $failed unexpected. Outputs in build/."
[ "$failed" -eq 0 ]
