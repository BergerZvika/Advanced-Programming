#!/usr/bin/env bash
# Build both Hebrew PDFs with LuaLaTeX (Hebrew/RTL via babel) and copy them next to index.html.
# 1. copy the recorded outputs (capture_outputs.sh)   2. compile twice (table of contents, references)
# Needs LuaLaTeX and the fonts Arimo and DejaVu Sans Mono.
set -euo pipefail
cd "$(dirname "$0")"
bash capture_outputs.sh
for doc in lecture-notes-he slides-he; do
    for pass in 1 2; do
        lualatex -interaction=nonstopmode -halt-on-error "$doc.tex" > /dev/null \
            || { echo "✗ $doc failed, see latex/$doc.log"; grep -A3 '^!' "$doc.log" | head -20; exit 1; }
    done
    cp "$doc.pdf" ..
    echo "  ✓ $doc.pdf ($(pdfinfo "$doc.pdf" | awk '/Pages/{print $2}') pages)"
done
rm -f ./*.aux ./*.log ./*.out ./*.toc ./*.nav ./*.snm ./*.vrb
