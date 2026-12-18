"""
build_single.py - pack the lab into ONE file, observability-factory-lab.html, that can be copied anywhere.

Run after build_lab.py:   python build_single.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
html = (ROOT / "index.html").read_text(encoding="utf-8")
for name in ("lab-data.js", "lab.js"):
    tag = f'<script src="{name}"></script>'
    assert tag in html, f"missing {tag}"
    html = html.replace(tag, "<script>\n" + (ROOT / name).read_text(encoding="utf-8").replace("</script", "<\\/script") + "\n</script>")
html = html.replace('<script src="../home.js"></script>', "")          # site navigation, not part of the lab
out = ROOT / "observability-factory-lab.html"
out.write_text(html, encoding="utf-8")
print(f"wrote {out.name}: {len(html.encode()):,} bytes")
