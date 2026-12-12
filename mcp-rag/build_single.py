"""
build_single.py - pack the interactive lab into ONE self-contained HTML file.

index.html loads lab-data.js, rag.js, prod.js and ollama.js from the same folder (and the
site's ../home.js button). This script inlines the four lab scripts and drops the site button,
so mcp-rag-lab.html can be copied anywhere. Opened straight from disk it works in simulation
mode; to talk to your local Ollama, serve it:  python serve_lab.py
Only the Google Fonts stylesheet still comes from the internet (the page falls back to
system fonts offline).

Run after build_lab.py:   python build_single.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
html = (ROOT / "index.html").read_text(encoding="utf-8")

for name in ("lab-data.js", "rag.js", "prod.js", "ollama.js"):
    tag = f'<script src="{name}"></script>'
    assert tag in html, f"missing {tag}"
    code = (ROOT / name).read_text(encoding="utf-8").replace("</script", "<\\/script")
    html = html.replace(tag, f"<script>/* {name} (inlined) */\n{code}\n</script>")

html = html.replace('<script src="../home.js"></script>', "")   # site navigation, not part of the lab

out = ROOT / "mcp-rag-lab.html"
out.write_text(html, encoding="utf-8")
print(f"wrote {out.name}: {len(html.encode()):,} bytes, no local file dependencies")
