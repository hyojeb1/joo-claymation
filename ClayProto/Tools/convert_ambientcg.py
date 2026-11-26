"""Usage: convert_ambientcg.py -> SourceArt/Textures_ambientCG/T_ClayFingerprint_H.png, _N.png from Fingerprints001 Opacity"""
import os

import texmaps

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "..", "SourceArt", "ambientCG", "Fingerprints001", "Fingerprints001_2K-PNG_Opacity.png")
OUT = os.path.join(HERE, "..", "SourceArt", "Textures_ambientCG")
DENT_AMP_PX = 6.0
BLUR_RADIUS_PX = 1


def box_blur(values, n, r):
    if r <= 0:
        return values
    out = [0.0] * (n * n)
    k = 2 * r + 1
    tmp = [0.0] * (n * n)
    for y in range(n):
        row = y * n
        for x in range(n):
            tmp[row + x] = sum(values[row + (x + d) % n] for d in range(-r, r + 1)) / k
    for y in range(n):
        for x in range(n):
            out[y * n + x] = sum(tmp[((y + d) % n) * n + x] for d in range(-r, r + 1)) / k
    return out


def main():
    w, h, bpp, rows = texmaps.read_png(SOURCE)
    if w != h or bpp != 1:
        raise ValueError(f"expected square grayscale, got {w}x{h} bpp={bpp}")
    coverage = [rows[y][x] / 255.0 for y in range(h) for x in range(w)]
    coverage = box_blur(coverage, w, BLUR_RADIUS_PX)
    full_range = texmaps.write_height_and_normal([-c * DENT_AMP_PX for c in coverage], w, OUT)
    print("wrote", os.path.abspath(OUT))
    print(f"height_png_full_range_px={full_range:.3f}")


if __name__ == "__main__":
    main()
