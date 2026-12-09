"""Animated PNG (APNG) writing and reading, in pure Python (zlib only), for
the animated previews. A viewer without APNG support shows the first
frame as an ordinary PNG.

    write(path, w, h, [(pixels, ms), ...], plays=0)   # 0: loop for ever
    w, h, frames, plays = read(path)                  # [(pixels, ms), ...]

Pixels are packed 0xRRGGBBAA, as pixelscale.py's. Every frame is the full
image (no regions, no blending), so frames can be read back exactly.
"""

import struct
import zlib

SIGNATURE = b"\x89PNG\r\n\x1a\n"


def _chunk(kind, data):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def _raw(w, h, pixels):
    rows = []
    for y in range(h):
        row = bytearray(b"\x00")
        for p in pixels[y * w:(y + 1) * w]:
            row += bytes(((p >> 24) & 255, (p >> 16) & 255, (p >> 8) & 255, p & 255))
        rows.append(bytes(row))
    return zlib.compress(b"".join(rows), 9)


def write(path, w, h, frames, plays=0):
    """Write `frames` -- [(packed pixels, milliseconds), ...] -- as an APNG."""
    if not frames:
        raise ValueError("an animation needs a frame")
    out = [SIGNATURE, _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)),
           _chunk(b"acTL", struct.pack(">II", len(frames), plays))]
    seq = 0
    for n, (pixels, ms) in enumerate(frames):
        if len(pixels) != w * h:
            raise ValueError("frame %d has %d pixels, not %d" % (n, len(pixels), w * h))
        ms = max(1, min(65535, int(ms)))
        out.append(_chunk(b"fcTL", struct.pack(">IIIIIHHBB", seq, w, h, 0, 0, ms, 1000, 0, 0)))
        seq += 1
        data = _raw(w, h, pixels)
        if n == 0:
            out.append(_chunk(b"IDAT", data))
        else:
            out.append(_chunk(b"fdAT", struct.pack(">I", seq) + data))
            seq += 1
    out.append(_chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(b"".join(out))


def _unfilter(w, h, raw):
    stride, bpp = w * 4, 4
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
            r, g, b_, al = line[x * 4:x * 4 + 4]
            out.append((r << 24) | (g << 16) | (b_ << 8) | al)
        prev = line
    return out


def read(path):
    """(w, h, [(pixels, ms), ...], plays) of an APNG this module wrote
    (8-bit RGBA, full frames). Checks every chunk's CRC and the sequence
    numbers."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != SIGNATURE:
        raise ValueError("%s: not a PNG" % path)
    pos, frames, seq, plays, count = 8, [], 0, None, None
    w = h = None
    pending = None
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        kind, body = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + ln]
        crc = struct.unpack(">I", data[pos + 8 + ln:pos + 12 + ln])[0]
        if zlib.crc32(kind + body) & 0xFFFFFFFF != crc:
            raise ValueError("%s: bad CRC in %s" % (path, kind.decode()))
        pos += 12 + ln
        if kind == b"IHDR":
            w, h = struct.unpack(">II", body[:8])
        elif kind == b"acTL":
            count, plays = struct.unpack(">II", body)
        elif kind == b"fcTL":
            n, fw, fh, fx, fy, num, den, _d, _b = struct.unpack(">IIIIIHHBB", body)
            if n != seq:
                raise ValueError("%s: fcTL sequence %d, expected %d" % (path, n, seq))
            seq += 1
            pending = num * 1000 // (den or 100)
        elif kind == b"IDAT":
            frames.append((_unfilter(w, h, zlib.decompress(body)), pending))
        elif kind == b"fdAT":
            n = struct.unpack(">I", body[:4])[0]
            if n != seq:
                raise ValueError("%s: fdAT sequence %d, expected %d" % (path, n, seq))
            seq += 1
            frames.append((_unfilter(w, h, zlib.decompress(body[4:])), pending))
    if count is None:
        raise ValueError("%s: not animated (no acTL)" % path)
    if count != len(frames):
        raise ValueError("%s: acTL says %d frames, found %d" % (path, count, len(frames)))
    return w, h, frames, plays
