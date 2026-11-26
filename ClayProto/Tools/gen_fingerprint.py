"""Usage: gen_fingerprint.py [size=1024] -> SourceArt/Textures/T_ClayFingerprint_H.png, _N.png"""
import math
import os
import random
import struct
import sys
import zlib

SIZE = int(sys.argv[1]) if len(sys.argv) > 1 else 1024
SEED = 7
NUM_PRINTS = 30
RIDGE_PERIOD_PX = SIZE / 150.0
DENT_AMP_PX = 10.0
RIDGE_AMP_PX = 0.9

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "SourceArt", "Textures")


def smoothstep(e0, e1, x):
    t = min(max((x - e0) / (e1 - e0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def _hash(ix, iy, seed):
    h = (ix * 374761393 + iy * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def value_noise(x, y, seed):
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    ux, uy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = _hash(ix, iy, seed), _hash(ix + 1, iy, seed)
    c, d = _hash(ix, iy + 1, seed), _hash(ix + 1, iy + 1, seed)
    return (a + (b - a) * ux + (c - a) * uy + (a - b - c + d) * ux * uy) * 2 - 1


def write_png(path, width, height, rows, channels):
    color_type = {1: 0, 3: 2}[channels]
    raw = b"".join(b"\x00" + bytes(r) for r in rows)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)))
        f.write(chunk(b"IDAT", zlib.compress(raw, 9)))
        f.write(chunk(b"IEND", b""))


def main():
    rng = random.Random(SEED)
    n = SIZE
    ridge_h = [0.0] * (n * n)
    dent_h = [0.0] * (n * n)

    for _ in range(NUM_PRINTS):
        cx, cy = rng.uniform(0, n), rng.uniform(0, n)
        radius = rng.uniform(0.07, 0.14) * n
        aspect = rng.uniform(0.55, 0.8)
        rot = rng.uniform(0, math.pi)
        cos_r, sin_r = math.cos(rot), math.sin(rot)
        core_x, core_y = rng.uniform(-0.35, 0.35) * radius, rng.uniform(-0.6, -0.2) * radius
        period = RIDGE_PERIOD_PX * rng.uniform(0.85, 1.15)
        phase = rng.uniform(0, 2 * math.pi)
        warp_f = rng.uniform(1.5, 3.0) / radius
        warp_a = rng.uniform(0.6, 1.4) * period
        depth = rng.uniform(0.25, 0.7)
        nseed = rng.randrange(1 << 20)
        cut_ang = rng.uniform(0, 2 * math.pi)
        cut_nx, cut_ny = math.cos(cut_ang), math.sin(cut_ang)
        cut_off = rng.uniform(-0.4, 0.3)
        loop_k = rng.uniform(0.0, 0.9)
        r_int = int(radius * 1.25) + 2
        for dy in range(-r_int, r_int + 1):
            y = (int(cy) + dy) % n
            for dx in range(-r_int, r_int + 1):
                px, py = dx + (cx - int(cx)), dy + (cy - int(cy))
                lx = (px * cos_r + py * sin_r)
                ly = (-px * sin_r + py * cos_r) / aspect
                d = math.sqrt(lx * lx + ly * ly) / radius
                if d >= 1.25:
                    continue
                side = (lx * cut_nx + ly * cut_ny) / radius - cut_off
                side_m = smoothstep(-0.15, 0.25, side)
                if side_m <= 0.0:
                    continue
                idx = y * n + (int(cx) + dx) % n
                dish = (1.0 - d * d) ** 2 if d < 1.0 else 0.0
                rim = 0.22 * math.exp(-((d - 1.0) / 0.12) ** 2)
                dent_h[idx] += (-dish + rim) * side_m * depth
                if d >= 1.0:
                    continue
                mask = (1.0 - smoothstep(0.45, 1.0, d)) * side_m
                qx, qy = lx - core_x, ly - core_y
                q = math.sqrt(qx * qx + qy * qy)
                theta = math.atan2(qy, qx)
                q += loop_k * radius * 0.35 * max(0.0, math.sin(theta))
                q += warp_a * value_noise(lx * warp_f, ly * warp_f, nseed)
                q += warp_a * 0.5 * value_noise(lx * warp_f * 2.3, ly * warp_f * 2.3, nseed + 1)
                ridge = 0.5 + 0.5 * math.cos(2 * math.pi * q / period + phase)
                ridge = ridge ** 1.5
                brk = value_noise(lx / (period * 2.5), ly / (period * 2.5), nseed + 2)
                mask *= smoothstep(-0.6, 0.2, brk)
                w = mask * depth
                ridge_h[idx] = ridge_h[idx] * (1 - w) + (ridge - 0.5) * w

    hp = [r * RIDGE_AMP_PX + dnt * DENT_AMP_PX for r, dnt in zip(ridge_h, dent_h)]
    amax = max(max(hp), -min(hp), 1e-6)
    hn = [min(max(0.5 + 0.5 * v / amax, 0.0), 1.0) for v in hp]

    os.makedirs(OUT, exist_ok=True)
    rows = []
    for y in range(n):
        rows.append([int(hn[y * n + x] * 255 + 0.5) for x in range(n)])
    write_png(os.path.join(OUT, "T_ClayFingerprint_H.png"), n, n, rows, 1)

    rows = []
    for y in range(n):
        row = []
        ym, yp = ((y - 1) % n) * n, ((y + 1) % n) * n
        yc = y * n
        for x in range(n):
            xm, xp = (x - 1) % n, (x + 1) % n
            ddx = (hp[yc + xp] - hp[yc + xm]) * 0.5
            ddy = (hp[yp + x] - hp[ym + x]) * 0.5
            nx, ny, nz = -ddx, -ddy, 1.0
            inv = 1.0 / math.sqrt(nx * nx + ny * ny + nz * nz)
            row += [int((nx * inv * 0.5 + 0.5) * 255 + 0.5),
                    int((ny * inv * 0.5 + 0.5) * 255 + 0.5),
                    int((nz * inv * 0.5 + 0.5) * 255 + 0.5)]
        rows.append(row)
    write_png(os.path.join(OUT, "T_ClayFingerprint_N.png"), n, n, rows, 3)
    print("wrote", os.path.abspath(OUT))
    print(f"height_png_full_range_px={2 * amax:.3f}  (0..1 in T_ClayFingerprint_H == this many texels of height)")


if __name__ == "__main__":
    main()
