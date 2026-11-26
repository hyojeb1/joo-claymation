import math
import os
import struct
import zlib

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
CHANNELS = {0: 1, 2: 3, 6: 4}


def read_png(path):
    data = open(path, "rb").read()
    if data[:8] != PNG_SIGNATURE:
        raise ValueError(f"not a PNG: {path}")
    pos, idat, w = 8, b"", 0
    while pos < len(data):
        ln, tag = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + ln]
        if tag == b"IHDR":
            w, h, bit_depth, color_type = struct.unpack(">IIBB", body[:10])
            if bit_depth != 8 or color_type not in CHANNELS:
                raise ValueError(f"{path}: only 8-bit gray/RGB/RGBA supported (bit {bit_depth}, type {color_type})")
            bpp = CHANNELS[color_type]
        elif tag == b"IDAT":
            idat += body
        elif tag == b"IEND":
            break
        pos += 12 + ln
    raw = zlib.decompress(idat)
    stride = w * bpp
    rows, prev, i = [], bytearray(stride), 0
    for _ in range(h):
        f = raw[i]
        line = bytearray(raw[i + 1:i + 1 + stride])
        i += 1 + stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0
            b = prev[x]
            c = prev[x - bpp] if x >= bpp else 0
            if f == 1:
                line[x] = (line[x] + a) & 255
            elif f == 2:
                line[x] = (line[x] + b) & 255
            elif f == 3:
                line[x] = (line[x] + ((a + b) >> 1)) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line)
        prev = line
    return w, h, bpp, rows


def write_png(path, width, height, rows, channels):
    color_type = {1: 0, 3: 2}[channels]
    raw = b"".join(b"\x00" + bytes(r) for r in rows)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    with open(path, "wb") as f:
        f.write(PNG_SIGNATURE)
        f.write(chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)))
        f.write(chunk(b"IDAT", zlib.compress(raw, 9)))
        f.write(chunk(b"IEND", b""))


def write_height_and_normal(heights_texels, n, out_dir):
    hp = heights_texels
    mean = sum(hp) / len(hp)
    hp = [v - mean for v in hp]
    amax = max(max(hp), -min(hp), 1e-6)
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "T_ClayFingerprint_H.png"), n, n,
              [[int(min(max(0.5 + 0.5 * hp[y * n + x] / amax, 0.0), 1.0) * 255 + 0.5) for x in range(n)]
               for y in range(n)], 1)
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
    write_png(os.path.join(out_dir, "T_ClayFingerprint_N.png"), n, n, rows, 3)
    return 2 * amax
