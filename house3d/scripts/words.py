"""Dump words per page grouped into lines (sorted), to map plan regions.
Usage: python -I words.py <pdf> <page_no 1-based>
"""
import sys
import pymupdf

pdf_path, pno = sys.argv[1], int(sys.argv[2])
doc = pymupdf.open(pdf_path)
page = doc[pno - 1]
words = page.get_text("words")
# group by (block, line)
lines = {}
for w in words:
    lines.setdefault((w[5], w[6]), []).append(w)
rows = []
for k, ws in lines.items():
    ws.sort(key=lambda w: w[0])
    x0 = min(w[0] for w in ws); y0 = min(w[1] for w in ws)
    x1 = max(w[2] for w in ws); y1 = max(w[3] for w in ws)
    rows.append((round(y0, 1), round(x0, 1), round(x1, 1), round(y1, 1), " ".join(w[4] for w in ws)))
rows.sort()
for r in rows:
    print(r)
