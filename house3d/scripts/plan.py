"""Extract plan geometry for one plan region.
Usage: python -I plan.py <pdf> <page> <name> <x0> <y0> <x1> <y1> [scale_pt_per_m]
Outputs JSON with grid lines, wall rects, openings (white strips in walls), room fills.
"""
import sys, json
import pymupdf

pdf_path, pno, name = sys.argv[1], int(sys.argv[2]), sys.argv[3]
x0, y0, x1, y1 = map(float, sys.argv[4:8])
S = float(sys.argv[8]) if len(sys.argv) > 8 else 56.69   # pt per metre
doc = pymupdf.open(pdf_path)
page = doc[pno - 1]
R = pymupdf.Rect(x0, y0, x1, y1)

def near(c, t, tol=0.02):
    return c is not None and all(abs(a - b) < tol for a, b in zip(c, t))

GRAY = (0.498, 0.498, 0.498)
WHITE = (1.0, 1.0, 1.0)
GREEN = (0.008, 0.62, 0.129)

walls, whites, rooms, grids = [], [], [], []
for d in page.get_drawings():
    r = d["rect"]
    if not r.intersects(R) or r.is_empty:
        continue
    f = d.get("fill")
    col = d.get("color")
    if f is not None and near(f, GRAY) and len(d["items"]) <= 8:
        walls.append((r, len(d["items"]), [it[0] for it in d["items"]]))
    elif f is not None and near(f, WHITE) and r.width * r.height > 20:
        whites.append((r, len(d["items"])))
    elif f is not None and not near(f, WHITE):
        rooms.append((tuple(round(c, 3) for c in f), r, len(d["items"])))
    if col is not None and near(col, GREEN) and d.get("width") is not None and 0.5 < d["width"] < 0.65:
        # candidate grid line: single straight long line
        if len(d["items"]) == 1 and d["items"][0][0] == "l":
            p, q = d["items"][0][1], d["items"][0][2]
            if abs(p.x - q.x) < 0.1:
                grids.append(("v", round(p.x, 2), round(min(p.y, q.y), 1), round(max(p.y, q.y), 1)))
            elif abs(p.y - q.y) < 0.1:
                grids.append(("h", round(p.y, 2), round(min(p.x, q.x), 1), round(max(p.x, q.x), 1)))

def m(v):
    return round(v / S, 3)

print(f"=== {name}: grid lines (pt) ===")
for g in sorted(set(grids)):
    print("  ", g, "->", m(g[1]))
print("=== walls (pt bbox -> metres w x h) ===")
for r, n, kinds in sorted(walls, key=lambda t: (round(t[0].y0), t[0].x0)):
    print(f"  x:{r.x0:7.1f}-{r.x1:7.1f} y:{r.y0:7.1f}-{r.y1:7.1f}  = {m(r.width):6.3f} x {m(r.height):6.3f} m  items={n} {kinds if n != 4 else ''}")
print("=== white strips in walls (openings) ===")
for r, n in sorted(whites, key=lambda t: (round(t[0].y0 / 3), t[0].x0)):
    print(f"  x:{r.x0:7.1f}-{r.x1:7.1f} y:{r.y0:7.1f}-{r.y1:7.1f}  = {m(r.width):6.3f} x {m(r.height):6.3f} m items={n}")
print("=== room fills ===")
for c, r, n in sorted(rooms, key=lambda t: (t[0], t[1].y0, t[1].x0)):
    a = r.width * r.height / S / S
    print(f"  {c} x:{r.x0:7.1f}-{r.x1:7.1f} y:{r.y0:7.1f}-{r.y1:7.1f} = {m(r.width):6.3f} x {m(r.height):6.3f} m bboxarea={a:8.3f} m2 items={n}")
