"""List filled paths on a page: color, bbox, area. Usage: python -I fills.py <pdf> <page> [min_area]
"""
import sys
import pymupdf

pdf_path, pno = sys.argv[1], int(sys.argv[2])
min_area = float(sys.argv[3]) if len(sys.argv) > 3 else 50.0
doc = pymupdf.open(pdf_path)
page = doc[pno - 1]
rows = []
for d in page.get_drawings():
    f = d.get("fill")
    if f is None:
        continue
    r = d["rect"]
    if r.width * r.height < min_area:
        continue
    rows.append((tuple(round(c, 3) for c in f), round(r.x0, 1), round(r.y0, 1), round(r.x1, 1), round(r.y1, 1), len(d["items"]), d.get("type")))
rows.sort(key=lambda r: (r[0], r[2], r[1]))
for r in rows:
    w = r[3] - r[1]; h = r[4] - r[2]
    print(f"{r[0]} x:{r[1]:7.1f}-{r[3]:7.1f} (w={w:6.1f}) y:{r[2]:7.1f}-{r[4]:7.1f} (h={h:6.1f}) bboxarea={w*h:9.1f} items={r[5]:3d} type={r[6]}")
