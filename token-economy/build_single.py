"""
build_single.py - pack the interactive lab into ONE self-contained HTML file (token-economy-lab.html).

index.html loads lab-data.js and ollama.js from this folder (and the site's ../home.js button).
This inlines both scripts and drops the site button. Opened from disk it shows the recorded runs;
to talk to your local Ollama, serve it:  python serve_lab.py

Run after build_lab.py:   python build_single.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
html = (ROOT / "index.html").read_text(encoding="utf-8")
for name in ("lab-data.js", "ollama.js"):
    tag = f'<script src="{name}"></script>'
    assert tag in html, f"missing {tag}"
    code = (ROOT / name).read_text(encoding="utf-8").replace("</script", "<\\/script")
    html = html.replace(tag, f"<script>/* {name} (inlined) */\n{code}\n</script>")
html = html.replace('<script src="../home.js"></script>', "")
out = ROOT / "token-economy-lab.html"
out.write_text(html, encoding="utf-8")
print(f"wrote {out.name}: {len(html.encode()):,} bytes, no local file dependencies")
