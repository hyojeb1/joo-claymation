"""Usage: pngdiff.py a.png b.png -> mean |dLuma| over clay-coloured pixels"""
import struct, sys, zlib


def read_png(path):
    data = open(path, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    pos, idat, w = 8, b"", 0
    while pos < len(data):
        ln, tag = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + ln]
        if tag == b"IHDR":
            w, h, bd, ct = struct.unpack(">IIBB", body[:10])
            assert bd == 8 and ct in (2, 6), (bd, ct)
            bpp = 3 if ct == 2 else 4
        elif tag == b"IDAT":
            idat += body
        elif tag == b"IEND":
            break
        pos += 12 + ln
    raw = zlib.decompress(idat)
    stride = w * bpp
    rows, prev, i = [], bytearray(stride), 0
    for _ in range(h):
        f = raw[i]; line = bytearray(raw[i + 1:i + 1 + stride]); i += 1 + stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0
            b = prev[x]
            c = prev[x - bpp] if x >= bpp else 0
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + b) & 255
            elif f == 3: line[x] = (line[x] + ((a + b) >> 1)) & 255
            elif f == 4:
                p = a + b - c; pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line); prev = line
    return w, h, bpp, rows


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
