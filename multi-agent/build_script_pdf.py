"""
build_script_pdf.py - build a Hebrew lecture PDF from its .md file.

    python3 build_script_pdf.py                       lecture-script-lab-he.pdf  (the first lecture, pictures: lecture-script-lab-img/)
    python3 build_script_pdf.py lecture-tabs-5-13-he  lecture-tabs-5-13-he.pdf   (tabs 5 to 13, pictures: lecture-tabs-5-13-img/)

The PDF is updated only on purpose: changing the lab does not rebuild it, and run_all.sh and build_lab.py do not call this.
Needs:  pip install markdown weasyprint   (and the Arimo and DejaVu fonts)
"""
import re
import sys
from pathlib import Path

import markdown
import weasyprint

root = Path(__file__).resolve().parent
name = sys.argv[1] if len(sys.argv) > 1 else "lecture-script-lab-he"
css='''
@page{size:A4;margin:13mm 16mm 15mm;@bottom-center{content:counter(page);font:9pt Arimo;color:#777}}
body{font:10.4pt/1.5 Arimo,"DejaVu Sans","Noto Color Emoji",sans-serif;color:#1b1f27;direction:rtl;text-align:right}
h1{font-size:23pt;color:#0b3d91;border-bottom:3px solid #0b3d91;padding-bottom:6px;margin:0 0 12px}
h2{font-size:17pt;color:#0b3d91;border-bottom:1px solid #c9d3e6;padding-bottom:4px;margin:20px 0 8px;break-after:avoid}
h3{font-size:12.8pt;color:#1f5fbf;margin:15px 0 5px;break-after:avoid}
p{margin:6px 0;orphans:2;widows:2} ul,ol{margin:5px 0;padding:0 20px 0 0} li{margin:3px 0}
code{font:9pt "DejaVu Sans Mono",monospace;background:#eef1f6;border-radius:3px;padding:0 3px;direction:ltr;unicode-bidi:isolate}
pre{direction:ltr;text-align:left;background:#f1f3f8;border:1px solid #d5dbe7;border-radius:5px;padding:8px 10px;white-space:pre-wrap;break-inside:avoid;margin:7px 0;line-height:1.45}
pre code{background:none;padding:0;font-size:8.3pt}
blockquote{margin:8px 0;padding:5px 12px;background:#eaf2fd;border-right:4px solid #2f74d0;border-radius:3px;font-size:10.9pt;break-inside:avoid}
.admonition{margin:9px 0;padding:6px 12px;background:#fff5dc;border-right:4px solid #e8a70c;border-radius:3px;font-size:10.2pt;break-inside:avoid}
.admonition-title{font-weight:bold;margin:0 0 3px}
table{border-collapse:collapse;width:100%;margin:8px 0;font-size:9.8pt;break-inside:avoid} th,td{border:1px solid #cfd6e4;padding:4px 7px;text-align:right;vertical-align:top} th{background:#e8edf7}
img{display:block;max-width:100%;max-height:74mm;margin:8px auto;border:1px solid #d5dbe7;border-radius:4px}
hr{display:none} h2.tab{break-before:page;margin-top:0}
'''
# extra style of the screenshot script: big pictures, pairs side by side, button names look like buttons
lab_css='''
@page{margin:11mm 12mm 14mm}
code{font:bold 9.2pt Arimo,sans-serif;background:#fff;border:1px solid #b9c3d6;border-radius:8px;padding:0 5px}
img.full{max-height:none;width:100%;margin:8px 0} img.half{max-height:none;width:56%;margin:8px auto}
.two{display:flex;direction:ltr;gap:3mm;align-items:flex-start;margin:8px 0;break-inside:avoid} .two img{max-height:none;width:50%;flex:1 1 0;min-width:0;margin:0}
img.full,img.half{break-inside:avoid;break-after:avoid} .two{break-after:avoid}
.prompt{direction:ltr;text-align:left;background:#f1f3f8;border:1px solid #d5dbe7;border-radius:5px;padding:7px 11px;margin:8px 0;break-inside:avoid}
'''

# extra style of the second lecture: questions, and what to remember
if name != "lecture-script-lab-he":
    lab_css += '''
.admonition.question{background:#f3ecfc;border-right-color:#8250c4} .admonition.tip{background:#e8f6ec;border-right-color:#2c9a4b}
a{color:#1f5fbf} img{break-inside:avoid} h4{margin:10px 0 4px}
'''
text = (root / f"{name}.md").read_text(encoding="utf-8")
html = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists", "admonition"], lazy_ol=False)
html = html.replace("<table>", '<table dir="rtl">')
html = re.sub(r'<ol start="(\d+)">', lambda m: f'<ol start="{m[1]}" style="counter-reset:list-item {int(m[1]) - 1}">', html)
html = re.sub(r"<h2>(לשונית|Cheat|סיכום)", r'<h2 class="tab">\1', html)
page = (f'<html lang="he" dir="rtl"><head><meta charset="utf-8"><title>תסריט הרצאה: Multi-Agent Systems</title>'
        f"<style>{css}{lab_css}</style></head><body>{html}</body></html>")
weasyprint.HTML(string=page, base_url=str(root)).write_pdf(str(root / f"{name}.pdf"))
print(f"wrote {name}.pdf")
