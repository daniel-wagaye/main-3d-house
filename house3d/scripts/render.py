"""Render a clipped region of a page to PNG.
Usage: python -I render.py <pdf> <page> <x0> <y0> <x1> <y1> <zoom> <out.png>
"""
import sys
import pymupdf

pdf_path = sys.argv[1]
pno = int(sys.argv[2])
x0, y0, x1, y1 = map(float, sys.argv[3:7])
zoom = float(sys.argv[7])
out = sys.argv[8]
doc = pymupdf.open(pdf_path)
page = doc[pno - 1]
clip = pymupdf.Rect(x0, y0, x1, y1)
pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=clip, alpha=False)
pix.save(out)
print(out, pix.width, pix.height)
