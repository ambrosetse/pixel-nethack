#!/usr/bin/env python3
"""Upscale pixel-art tile sheets with Scale2x / Scale3x (the EPX family).

    pixelscale.py FACTOR CELL in.png out.png

FACTOR is 2 (Scale2x), 3 (Scale3x) or 4 (Scale2x twice). CELL is the size
of one tile in in.png: the scaler never looks across a tile's edge, so a
sprite picks up nothing from its neighbour in the sheet. Every pixel that
is fully transparent counts as the same colour.

Scale3x keeps every source pixel at the centre of its 3x3 block, which the
tileset test uses to tie an upscaled sheet to its source.

Pure Python (zlib only), like engine/tools/nhtiles.py, so the build needs
no image library. The output is deterministic: same input, same pixels.
"""

import struct
import sys
import zlib


# --- PNG ---------------------------------------------------------------------

def read_png(path):
    """(width, height, pixels): pixels is a flat list of RGBA packed as
    0xRRGGBBAA, fully transparent pixels as 0."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("%s: not a PNG" % path)
    pos, idat, palette, trns = 8, b"", None, None
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        kind, body = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + ln]
        if kind == b"IHDR":
            w, h, bd, ct, _comp, _filt, interlace = struct.unpack(">IIBBBBB", body)
            if interlace:
                raise ValueError("%s: interlaced PNGs are not supported" % path)
        elif kind == b"PLTE":
            palette = [tuple(body[i:i + 3]) for i in range(0, len(body), 3)]
        elif kind == b"tRNS":
            trns = body
        elif kind == b"IDAT":
            idat += body
        pos += 12 + ln
    chans = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ct]
    if bd != 8 and ct != 3 and not (ct == 0 and bd < 8):
        raise ValueError("%s: %d-bit colour type %d is not supported" % (path, bd, ct))
    raw = zlib.decompress(idat)
    bits = chans * bd
    stride, bpp = (w * bits + 7) // 8, max(1, bits // 8)
    out, prev, i = [], bytearray(stride), 0
    for _ in range(h):
        f, line = raw[i], bytearray(raw[i + 1:i + 1 + stride])
        i += 1 + stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0
            b, c = prev[x], (prev[x - bpp] if x >= bpp else 0)
            if f == 1:
                line[x] = (line[x] + a) & 255
            elif f == 2:
                line[x] = (line[x] + b) & 255
            elif f == 3:
                line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else (b if pb <= pc else c))) & 255
        for x in range(w):
            if ct in (0, 3) and bd < 8:
                per = 8 // bd
                v = (line[x // per] >> (8 - bd * (x % per + 1))) & ((1 << bd) - 1)
            else:
                v = line[x * chans] if ct in (0, 3) else None
            if ct == 3:
                r, g, b = palette[v]
                al = trns[v] if trns and v < len(trns) else 255
            elif ct == 0:
                g = v * 255 // ((1 << bd) - 1)
                r, b, al = g, g, 255
            elif ct == 4:
                r = g = b = line[x * 2]
                al = line[x * 2 + 1]
            else:
                r, g, b = line[x * chans], line[x * chans + 1], line[x * chans + 2]
                al = line[x * 4 + 3] if ct == 6 else 255
            out.append(0 if al == 0 else (r << 24) | (g << 16) | (b << 8) | al)
        prev = line
    return w, h, out


def write_png(path, w, h, pixels):
    """Write packed RGBA pixels as an 8-bit RGBA PNG."""
    rows = []
    for y in range(h):
        row = bytearray(b"\x00")
        for p in pixels[y * w:(y + 1) * w]:
            row += bytes(((p >> 24) & 255, (p >> 16) & 255, (p >> 8) & 255, p & 255))
        rows.append(bytes(row))

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    header = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
                + chunk(b"IDAT", zlib.compress(b"".join(rows), 9)) + chunk(b"IEND", b""))


# --- scalers -----------------------------------------------------------------

def _neighbours(w, h, cell):
    """For each x (and y), the index of the pixel before and after it,
    clamped to the pixel's own tile."""
    def side(n):
        before, after = [], []
        for v in range(n):
            start = v - v % cell
            before.append(max(start, v - 1))
            after.append(min(start + cell - 1, n - 1, v + 1))
        return before, after
    return side(w), side(h)


def scale2x(w, h, px, cell):
    (xl, xr), (yu, yd) = _neighbours(w, h, cell)
    ow = w * 2
    out = [0] * (ow * h * 2)
    for y in range(h):
        up, row, down = yu[y] * w, y * w, yd[y] * w
        o0, o1 = (y * 2) * ow, (y * 2 + 1) * ow
        for x in range(w):
            e = px[row + x]
            b, d, f, hh = px[up + x], px[row + xl[x]], px[row + xr[x]], px[down + x]
            e0 = e1 = e2 = e3 = e
            if b != hh and d != f:
                if d == b:
                    e0 = d
                if b == f:
                    e1 = f
                if d == hh:
                    e2 = d
                if hh == f:
                    e3 = f
            ox = x * 2
            out[o0 + ox], out[o0 + ox + 1] = e0, e1
            out[o1 + ox], out[o1 + ox + 1] = e2, e3
    return ow, h * 2, out


def scale3x(w, h, px, cell):
    (xl, xr), (yu, yd) = _neighbours(w, h, cell)
    ow = w * 3
    out = [0] * (ow * h * 3)
    for y in range(h):
        up, row, down = yu[y] * w, y * w, yd[y] * w
        o0, o1, o2 = (y * 3) * ow, (y * 3 + 1) * ow, (y * 3 + 2) * ow
        for x in range(w):
            l, r = xl[x], xr[x]
            a, b, c = px[up + l], px[up + x], px[up + r]
            d, e, f = px[row + l], px[row + x], px[row + r]
            g, hh, i = px[down + l], px[down + x], px[down + r]
            e0 = e1 = e2 = e3 = e5 = e6 = e7 = e8 = e
            if b != hh and d != f:
                db, bf, dh, hf = d == b, b == f, d == hh, hh == f
                if db:
                    e0 = d
                if (db and e != c) or (bf and e != a):
                    e1 = b
                if bf:
                    e2 = f
                if (db and e != g) or (dh and e != a):
                    e3 = d
                if (bf and e != i) or (hf and e != c):
                    e5 = f
                if dh:
                    e6 = d
                if (dh and e != i) or (hf and e != g):
                    e7 = hh
                if hf:
                    e8 = f
            ox = x * 3
            out[o0 + ox], out[o0 + ox + 1], out[o0 + ox + 2] = e0, e1, e2
            out[o1 + ox], out[o1 + ox + 1], out[o1 + ox + 2] = e3, e, e5
            out[o2 + ox], out[o2 + ox + 1], out[o2 + ox + 2] = e6, e7, e8
    return ow, h * 3, out


def scale(w, h, px, factor, cell):
    """Scale packed pixels by 2, 3 or 4 (Scale2x twice), tile by tile."""
    if factor == 2:
        return scale2x(w, h, px, cell)
    if factor == 3:
        return scale3x(w, h, px, cell)
    if factor == 4:
        w, h, px = scale2x(w, h, px, cell)
        return scale2x(w, h, px, cell * 2)
    raise ValueError("factor must be 2, 3 or 4, not %r" % factor)


def scale_png(src, dst, factor, cell):
    w, h, px = read_png(src)
    write_png(dst, *scale(w, h, px, factor, cell))


def main(argv):
    if len(argv) != 5:
        print(__doc__.strip())
        return 2
    scale_png(argv[3], argv[4], int(argv[1]), int(argv[2]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
