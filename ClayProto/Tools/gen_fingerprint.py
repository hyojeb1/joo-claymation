"""Usage: gen_fingerprint.py [size=2048] -> SourceArt/Textures/T_ClayFingerprint_H.png, _N.png"""
import math
import os
import random
import struct
import sys
import zlib

SIZE = int(sys.argv[1]) if len(sys.argv) > 1 else 2048
SEED = 7
RIDGE_PERIOD_PX = SIZE / 300.0
DENT_AMP_PX = 10.0
RIDGE_AMP_PX = 0.9

MARKS = {"print": 45, "press": 70, "drag": 55}
PRINT_RADIUS_TILE = (0.035, 0.075)
PRESS_RADIUS_TILE = (0.03, 0.09)
DRAG_LENGTH_TILE = (0.08, 0.22)
DRAG_WIDTH_TILE = (0.012, 0.03)
UNEVEN_CELLS = (6, 13, 27)
UNEVEN_AMP = (0.10, 0.05, 0.025)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "SourceArt", "Textures")


def smoothstep(e0, e1, x):
    t = min(max((x - e0) / (e1 - e0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def _hash(ix, iy, seed):
    h = (ix * 374761393 + iy * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def value_noise(x, y, seed, period=None):
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    ux, uy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    x0, y0, x1, y1 = ix, iy, ix + 1, iy + 1
    if period:
        x0, y0, x1, y1 = x0 % period, y0 % period, x1 % period, y1 % period
    a, b = _hash(x0, y0, seed), _hash(x1, y0, seed)
    c, d = _hash(x0, y1, seed), _hash(x1, y1, seed)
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


class Surface:
    def __init__(self, n):
        self.n = n
        self.dent = [0.0] * (n * n)
        self.ridge = [0.0] * (n * n)

    def stamp(self, cx, cy, reach, fn):
        n = self.n
        r = int(reach) + 2
        fx, fy = cx - int(cx), cy - int(cy)
        for dy in range(-r, r + 1):
            row = ((int(cy) + dy) % n) * n
            for dx in range(-r, r + 1):
                out = fn(dx + fx, dy + fy)
                if out is None:
                    continue
                dent, ridge_w, ridge_v = out
                idx = row + (int(cx) + dx) % n
                self.dent[idx] += dent
                if ridge_w > 0.0:
                    self.ridge[idx] = self.ridge[idx] * (1 - ridge_w) + ridge_v * ridge_w


def _local(px, py, rot, aspect=1.0):
    c, s = math.cos(rot), math.sin(rot)
    return px * c + py * s, (-px * s + py * c) / aspect


def add_print(surf, rng, cx, cy):
    n = surf.n
    radius = rng.uniform(*PRINT_RADIUS_TILE) * n
    aspect = rng.uniform(0.55, 0.85)
    rot = rng.uniform(0, math.pi)
    core_x, core_y = rng.uniform(-0.35, 0.35) * radius, rng.uniform(-0.6, -0.2) * radius
    period = RIDGE_PERIOD_PX * rng.uniform(0.85, 1.15)
    phase = rng.uniform(0, 2 * math.pi)
    warp_f = rng.uniform(1.5, 3.0) / radius
    warp_a = rng.uniform(0.6, 1.4) * period
    depth = rng.uniform(0.2, 0.6)
    rim_k = rng.uniform(0.0, 0.15)
    nseed = rng.randrange(1 << 20)
    partial = rng.random() < 0.6
    cut_ang = rng.uniform(0, 2 * math.pi)
    cut_nx, cut_ny = math.cos(cut_ang), math.sin(cut_ang)
    cut_off = rng.uniform(-0.4, 0.2)
    loop_k = rng.uniform(0.0, 0.9)

    def fn(px, py):
        lx, ly = _local(px, py, rot, aspect)
        d = math.sqrt(lx * lx + ly * ly) / radius
        if d >= 1.25:
            return None
        side_m = smoothstep(-0.3, 0.3, (lx * cut_nx + ly * cut_ny) / radius - cut_off) if partial else 1.0
        if side_m <= 0.0:
            return None
        dish = (1.0 - d * d) ** 2 if d < 1.0 else 0.0
        rim = rim_k * math.exp(-((d - 1.0) / 0.12) ** 2)
        dent = (-dish + rim) * side_m * depth
        if d >= 1.0:
            return dent, 0.0, 0.0
        mask = (1.0 - smoothstep(0.4, 1.0, d)) * side_m
        qx, qy = lx - core_x, ly - core_y
        q = math.sqrt(qx * qx + qy * qy)
        q += loop_k * radius * 0.35 * max(0.0, math.sin(math.atan2(qy, qx)))
        q += warp_a * value_noise(lx * warp_f, ly * warp_f, nseed)
        q += warp_a * 0.5 * value_noise(lx * warp_f * 2.3, ly * warp_f * 2.3, nseed + 1)
        ridge = (0.5 + 0.5 * math.cos(2 * math.pi * q / period + phase)) ** 1.5
        mask *= smoothstep(-0.6, 0.2, value_noise(lx / (period * 2.5), ly / (period * 2.5), nseed + 2))
        return dent, mask * depth, ridge - 0.5

    surf.stamp(cx, cy, radius * 1.25, fn)


def add_press(surf, rng, cx, cy):
    n = surf.n
    radius = rng.uniform(*PRESS_RADIUS_TILE) * n
    aspect = rng.uniform(0.5, 1.0)
    rot = rng.uniform(0, math.pi)
    depth = rng.uniform(0.08, 0.35)
    rim_k = rng.uniform(0.0, 0.08)
    wobble = rng.uniform(0.05, 0.2)
    nseed = rng.randrange(1 << 20)

    def fn(px, py):
        lx, ly = _local(px, py, rot, aspect)
        d = math.sqrt(lx * lx + ly * ly) / radius
        d *= 1.0 + wobble * value_noise(lx / radius * 2.0, ly / radius * 2.0, nseed)
        if d >= 1.3:
            return None
        dish = (1.0 - d * d) ** 2 if d < 1.0 else 0.0
        rim = rim_k * math.exp(-((d - 1.0) / 0.15) ** 2)
        return (-dish + rim) * depth, 0.0, 0.0

    surf.stamp(cx, cy, radius * 1.3 / aspect, fn)


def add_drag(surf, rng, cx, cy):
    n = surf.n
    length = rng.uniform(*DRAG_LENGTH_TILE) * n
    width = rng.uniform(*DRAG_WIDTH_TILE) * n
    rot = rng.uniform(0, 2 * math.pi)
    bend = rng.uniform(-1.0, 1.0) / length
    depth = rng.uniform(0.1, 0.35)
    pile = rng.uniform(0.1, 0.35)
    streak_period = RIDGE_PERIOD_PX * rng.uniform(0.9, 1.6)
    streak_w = rng.uniform(0.2, 0.6)

    def fn(px, py):
        u, v = _local(px, py, rot)
        v -= bend * u * u
        t = u / length + 0.5
        if t < -0.1 or t > 1.15:
            return None
        a = abs(v) / width
        if a >= 1.4:
            return None
        along = smoothstep(-0.1, 0.25, t) * (1.0 - smoothstep(0.85, 1.0, t))
        across = (1.0 - a * a) ** 2 if a < 1.0 else 0.0
        heap = pile * math.exp(-((t - 1.03) / 0.06) ** 2) * math.exp(-(a / 0.9) ** 2)
        side = 0.15 * math.exp(-((a - 1.05) / 0.18) ** 2) * along
        dent = (-across * along + heap + side) * depth
        streak = 0.5 + 0.5 * math.cos(2 * math.pi * v / streak_period)
        return dent, across * along * streak_w * depth, streak - 0.5

    surf.stamp(cx, cy, length * 0.75 + width * 2, fn)


def add_unevenness(surf, seed):
    n = surf.n
    for k, (cells, amp) in enumerate(zip(UNEVEN_CELLS, UNEVEN_AMP)):
        scale = cells / n
        for y in range(n):
            row = y * n
            for x in range(n):
                surf.dent[row + x] += amp * value_noise(x * scale, y * scale, seed + k, cells)


def main():
    rng = random.Random(SEED)
    n = SIZE
    surf = Surface(n)
    add_unevenness(surf, SEED * 31)

    kinds = [k for k, count in MARKS.items() for _ in range(count)]
    rng.shuffle(kinds)
    grid = math.ceil(math.sqrt(len(kinds)))
    cells = [(gx, gy) for gy in range(grid) for gx in range(grid)]
    rng.shuffle(cells)
    adders = {"print": add_print, "press": add_press, "drag": add_drag}
    for kind, (gx, gy) in zip(kinds, cells):
        adders[kind](surf, rng, (gx + rng.random()) * n / grid, (gy + rng.random()) * n / grid)

    hp = [r * RIDGE_AMP_PX + d * DENT_AMP_PX for r, d in zip(surf.ridge, surf.dent)]
    mean = sum(hp) / len(hp)
    hp = [v - mean for v in hp]
    amax = max(max(hp), -min(hp), 1e-6)
    hn = [min(max(0.5 + 0.5 * v / amax, 0.0), 1.0) for v in hp]

    os.makedirs(OUT, exist_ok=True)
    write_png(os.path.join(OUT, "T_ClayFingerprint_H.png"), n, n,
              [[int(hn[y * n + x] * 255 + 0.5) for x in range(n)] for y in range(n)], 1)

    rows = []
    for y in range(n):
        row = []
        ym, yp, yc = ((y - 1) % n) * n, ((y + 1) % n) * n, y * n
        for x in range(n):
            xm, xp = (x - 1) % n, (x + 1) % n
            nx = -(hp[yc + xp] - hp[yc + xm]) * 0.5
            ny = -(hp[yp + x] - hp[ym + x]) * 0.5
            inv = 1.0 / math.sqrt(nx * nx + ny * ny + 1.0)
            row += [int((nx * inv * 0.5 + 0.5) * 255 + 0.5),
                    int((ny * inv * 0.5 + 0.5) * 255 + 0.5),
                    int((inv * 0.5 + 0.5) * 255 + 0.5)]
        rows.append(row)
    write_png(os.path.join(OUT, "T_ClayFingerprint_N.png"), n, n, rows, 3)
    print("wrote", os.path.abspath(OUT))
    print(f"height_png_full_range_px={2 * amax:.3f}  (0..1 in T_ClayFingerprint_H == this many texels of height)")


if __name__ == "__main__":
    main()
