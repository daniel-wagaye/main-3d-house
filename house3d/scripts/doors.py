"""Detect doors (quarter-arc swings) and glass lines in a plan region.
Usage: python -I doors.py <pdf> <page> <x0ref> <y0ref> <x1> <y1> [x0region]
Coordinates printed in metres relative to (x0ref, y0ref) using S pt/m.
"""
import sys, math
import pymupdf

pdf_path, pno = sys.argv[1], int(sys.argv[2])
xref, yref, x1, y1 = map(float, sys.argv[3:7])
x0 = float(sys.argv[7]) if len(sys.argv) > 7 else xref - 5
S = 56.6906
doc = pymupdf.open(pdf_path)
page = doc[pno - 1]
R = pymupdf.Rect(x0, yref - 5, x1, y1)

def near(c, t, tol=0.03):
    return c is not None and all(abs(a - b) < tol for a, b in zip(c, t))

def M(p):
    return ((p.x - xref) / S, (p.y - yref) / S)

print("--- door arcs ---")
for d in page.get_drawings():
    if not d["rect"].intersects(R):
        continue
    col = d.get("color")
    if col is None or not (near(col, (0.749, 0.451, 0.251)) or near(col, (1.0, 0.4, 0.0), 0.05)):
        continue
    segs = []
    for it in d["items"]:
        if it[0] == "c":
            p0, p1, p2, p3 = it[1], it[2], it[3], it[4]
            mid = pymupdf.Point((p0.x + 3 * p1.x + 3 * p2.x + p3.x) / 8, (p0.y + 3 * p1.y + 3 * p2.y + p3.y) / 8)
            chord = p3 - p0
            L = math.hypot(chord.x, chord.y)
            if L < 1:
                continue
            r = L / math.sqrt(2)
            mc = pymupdf.Point((p0.x + p3.x) / 2, (p0.y + p3.y) / 2)
            # normal to chord
            n = pymupdf.Point(-chord.y / L, chord.x / L)
            # choose sign so center is opposite to arc midpoint
            toMid = mid - mc
            sgn = 1 if (n.x * toMid.x + n.y * toMid.y) < 0 else -1
            C = pymupdf.Point(mc.x + sgn * n.x * r / math.sqrt(2), mc.y + sgn * n.y * r / math.sqrt(2))
            # check quarter circle: distances of p0,p3 to C
            d0 = math.hypot(p0.x - C.x, p0.y - C.y); d3 = math.hypot(p3.x - C.x, p3.y - C.y)
            segs.append(("ARC", tuple(round(v, 3) for v in M(C)), round(r / S, 3), tuple(round(v, 3) for v in M(p0)), tuple(round(v, 3) for v in M(p3)), round(d0 / S, 3), round(d3 / S, 3)))
        elif it[0] == "l":
            p, q = it[1], it[2]
            segs.append(("LINE", tuple(round(v, 3) for v in M(p)), tuple(round(v, 3) for v in M(q)), round(math.hypot(p.x - q.x, p.y - q.y) / S, 3)))
        elif it[0] == "re":
            r = it[1]
            segs.append(("RECT", tuple(round(v, 3) for v in M(pymupdf.Point(r.x0, r.y0))), tuple(round(v, 3) for v in M(pymupdf.Point(r.x1, r.y1)))))
    if segs:
        print(segs)

print("--- glass lines (thin white strips ~0.05 m wide) ---")
for d in page.get_drawings():
    if not d["rect"].intersects(R):
        continue
    f = d.get("fill")
    if f is None or not near(f, (1.0, 1.0, 1.0)):
        continue
    r = d["rect"]
    w, h = r.width / S, r.height / S
    if (w < 0.07 and h > 0.4) or (h < 0.07 and w > 0.4):
        a = tuple(round(v, 3) for v in M(pymupdf.Point(r.x0, r.y0)))
        b = tuple(round(v, 3) for v in M(pymupdf.Point(r.x1, r.y1)))
        print("  ", "V" if h > w else "H", a, b, f"len={max(w, h):.3f}")
