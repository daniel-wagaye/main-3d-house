"""Probe the plan PDF: page sizes, drawing counts, colors, and text positions.
Usage: python -I probe.py <pdf> <outdir>
"""
import sys, json, collections
import pymupdf

pdf_path, out_dir = sys.argv[1], sys.argv[2]
doc = pymupdf.open(pdf_path)
print("pages:", len(doc))
for pno, page in enumerate(doc):
    print(f"\n=== page {pno+1} rect={page.rect} rotation={page.rotation}")
    dr = page.get_drawings()
    print("drawings:", len(dr))
    fills = collections.Counter()
    strokes = collections.Counter()
    widths = collections.Counter()
    for d in dr:
        if d.get("fill") is not None:
            fills[tuple(round(c, 3) for c in d["fill"])] += 1
        if d.get("color") is not None:
            strokes[tuple(round(c, 3) for c in d["color"])] += 1
            widths[round(d.get("width") or 0, 3)] += 1
    print("fill colors:")
    for c, n in fills.most_common(30):
        print("   ", c, n)
    print("stroke colors:")
    for c, n in strokes.most_common(30):
        print("   ", c, n)
    print("stroke widths:", widths.most_common(15))
    words = page.get_text("words")
    print("words:", len(words))
    # save words
    with open(f"{out_dir}/p{pno+1}_words.json", "w", encoding="utf-8") as f:
        json.dump([{"t": w[4], "x0": w[0], "y0": w[1], "x1": w[2], "y1": w[3], "blk": w[5], "line": w[6], "word": w[7]} for w in words], f)
    pix = page.get_pixmap(dpi=60)
    pix.save(f"{out_dir}/p{pno+1}_small.png")
    print("small render:", pix.width, pix.height)
