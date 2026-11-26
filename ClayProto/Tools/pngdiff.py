"""Usage: pngdiff.py a.png b.png -> mean |dLuma| over clay-coloured pixels"""
import sys

from texmaps import read_png


def luma(r, g, b):
    return 0.299 * r + 0.587 * g + 0.114 * b


w, h, bpp, A = read_png(sys.argv[1])
_, _, _, B = read_png(sys.argv[2])
tot = n = 0
for y in range(0, h, 2):
    ra, rb = A[y], B[y]
    for x in range(0, w, 2):
        o = x * bpp
        la = luma(ra[o], ra[o + 1], ra[o + 2]); lb = luma(rb[o], rb[o + 1], rb[o + 2])
        if (ra[o] - ra[o + 2] > 25) or (rb[o] - rb[o + 2] > 25):
            tot += abs(la - lb); n += 1
print(f"{sys.argv[1].split(chr(92))[-1]} vs {sys.argv[2].split(chr(92))[-1]}: mean|dL|={tot / max(n, 1):.2f} over {n} char px")
