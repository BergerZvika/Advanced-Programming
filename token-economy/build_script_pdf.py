"""
build_script_pdf.py - build the Hebrew PDFs from their .md files:
  lab-book-he.md            the lab as a short book for beginners, no code (pictures: lecture-script-lab-img/)
  lecture-script-he.md      the full script, with short code snippets (pictures: lecture-script-img/)
  lecture-script-lab-he.md  text and lab screenshots only, no code (pictures: lecture-script-lab-img/)

Needs:  pip install markdown weasyprint   (and the Arimo and DejaVu fonts)
Run after editing a .md file:   python3 build_script_pdf.py                         (all)
                                python3 build_script_pdf.py lecture-script-lab-he   (one)
"""
import re
import sys
from pathlib import Path

import markdown
import weasyprint

root = Path(__file__).resolve().parent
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
# extra style of the book: every chapter on a new page, contents with page numbers, colored boxes
book_css='''
body{font-size:11.4pt;line-height:1.58} p{margin:7px 0}
h1{font-size:27pt;line-height:1.25} h2{font-size:20pt;line-height:1.3;break-before:page;margin-top:0} h3{font-size:14pt;margin-top:18px}
.toc{margin:14px 0} .toc ul{list-style:none;padding:0;margin:0} .toc li{margin:0;padding:6px 2px;border-bottom:1px dotted #c9d3e6}
.toc li{position:relative} .toc a{color:#1b1f27;text-decoration:none} .toc a::after{content:target-counter(attr(href url),page);position:absolute;left:4px;color:#777}
img.full{width:86%;margin:8px auto} .two{margin:8px 4%} img.half{width:50%}
.admonition{font-size:11pt;padding:8px 14px} .admonition p{margin:4px 0}
.admonition.sum{background:#e6f6ee;border-color:#1a9c68} .admonition.word{background:#eaf2fd;border-color:#2f74d0} .admonition.try{background:#f3edfb;border-color:#8456c4}
'''

for name in sys.argv[1:] or ['lab-book-he', 'lecture-script-he', 'lecture-script-lab-he']:
    book=name.startswith('lab-book')
    t=(root/f'{name}.md').read_text(encoding='utf-8')
    h=markdown.markdown(t,extensions=['tables','fenced_code','sane_lists','admonition','toc'],lazy_ol=False,
        extension_configs={'toc':{'marker':'[[toc]]','toc_depth':'2-2','slugify':lambda text,sep:'ch'}})
    h=h.replace('<table>','<table dir="rtl">')
    style=css+(lab_css if 'lab' in name else '')+(book_css if book else '')
    h=re.sub(r'<ol start="(\d+)">',lambda m:f'<ol start="{m[1]}" style="counter-reset:list-item {int(m[1])-1}">',h)
    h=h.replace('t2.png"','t2.png" style="max-height:50mm"')
    h=re.sub(r'<h2>(לשונית|Cheat|נספח: שאלות)',r'<h2 class="tab">\1',h)
    weasyprint.HTML(string=f'<html lang="he" dir="rtl"><head><meta charset="utf-8"><title>{"כלכלת טוקנים" if book else "תסריט הרצאה: Token Economy"}</title><style>{style}</style></head><body>{h}</body></html>',base_url=str(root)).write_pdf(str(root/f'{name}.pdf'))
    print('wrote', root/f'{name}.pdf')
