#!/usr/bin/env python3
"""Draw the Painted UI style's art: frames, panels, buttons, bars, the dock,
the portrait frame and the title backdrop.

    python3 tools/ui/painted_art.py build   # write the PNGs and painted.json
    python3 tools/ui/painted_art.py check   # exit 1 if a committed file differs

Every picture is drawn here from shapes and seeded noise, in pure Python, so
the art is this project's own and the same on every machine: no file, sprite
or palette comes from another game. Only arithmetic and square roots are used
(no sin, exp or pow), whose results IEEE 754 fixes exactly, and colours are
rounded to 8 bits once, so `check` compares pixels exactly.

godot/assets/ui/painted/painted.json gives each nine-patch's margins (the
part that does not stretch) and content margins (where text and children
start); DialogStyle reads it, so the two never disagree.
"""

import json
import math
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "godot", "assets", "ui", "painted"))
META = "painted.json"

# The light comes from the top left, as on the painted map tiles.
LIGHT = (-0.6, -0.8)

GOLD = (214, 170, 82)
GOLD_HI = (250, 222, 140)
GOLD_LO = (120, 84, 30)
WOOD = (104, 70, 42)
WOOD_DARK = (46, 28, 16)
LEATHER = (54, 36, 28)
OUTLINE = (24, 14, 8)


# --- noise -----------------------------------------------------------------

def _hash(x, y, seed):
    h = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h ^= h >> 16
    return h / 4294967296.0


def _smooth(t):
    return t * t * (3.0 - 2.0 * t)


def vnoise(x, y, seed, period=0):
    """Value noise in [0, 1); with `period`, it repeats every `period` units."""
    xi = math.floor(x)
    yi = math.floor(y)
    u = _smooth(x - xi)
    v = _smooth(y - yi)
    x0, y0, x1, y1 = xi, yi, xi + 1, yi + 1
    if period:
        x0, y0, x1, y1 = x0 % period, y0 % period, x1 % period, y1 % period
    a = _hash(x0, y0, seed)
    b = _hash(x1, y0, seed)
    c = _hash(x0, y1, seed)
    d = _hash(x1, y1, seed)
    return (a + (b - a) * u) + ((c + (d - c) * u) - (a + (b - a) * u)) * v


def fbm(x, y, seed, octaves=4, period=0):
    total = 0.0
    amp = 1.0
    norm = 0.0
    for i in range(octaves):
        total += vnoise(x, y, seed + i * 101, period) * amp
        norm += amp
        x *= 2.0
        y *= 2.0
        period *= 2
        amp *= 0.5
    return total / norm


# --- shapes ----------------------------------------------------------------

def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def shade(c, k):
    return tuple(c[i] * k for i in range(3))


def round_rect(px, py, x0, y0, x1, y1, r):
    """Signed distance to a rounded rectangle: negative inside."""
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    qx = abs(px - cx) - ((x1 - x0) * 0.5 - r)
    qy = abs(py - cy) - ((y1 - y0) * 0.5 - r)
    ox = qx if qx > 0 else 0.0
    oy = qy if qy > 0 else 0.0
    return math.sqrt(ox * ox + oy * oy) + min(max(qx, qy), 0.0) - r


def edge_normal(px, py, w, h):
    """The outward direction of the nearest side of a w x h rectangle."""
    left, right, top, bottom = px, w - px, py, h - py
    m = min(left, right, top, bottom)
    if m == top:
        return (0.0, -1.0)
    if m == bottom:
        return (0.0, 1.0)
    if m == left:
        return (-1.0, 0.0)
    return (1.0, 0.0)


def lit(n):
    return n[0] * LIGHT[0] + n[1] * LIGHT[1]


class Image:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = [(0.0, 0.0, 0.0, 0.0)] * (w * h)

    def over(self, x, y, rgb, a):
        if a <= 0.0:
            return
        a = clamp(a)
        i = y * self.w + x
        r, g, b, da = self.px[i]
        oa = a + da * (1.0 - a)
        if oa <= 0.0:
            return
        k = da * (1.0 - a)
        self.px[i] = ((rgb[0] * a + r * k) / oa, (rgb[1] * a + g * k) / oa,
                      (rgb[2] * a + b * k) / oa, oa)

    def paint(self, fn):
        """fn(x + 0.5, y + 0.5) -> (rgb, alpha) or None, laid over the image."""
        for y in range(self.h):
            for x in range(self.w):
                out = fn(x + 0.5, y + 0.5)
                if out:
                    self.over(x, y, out[0], out[1])

    def rgba8(self):
        out = bytearray()
        for r, g, b, a in self.px:
            out += bytes((int(clamp(r / 255.0) * 255.0 + 0.5), int(clamp(g / 255.0) * 255.0 + 0.5),
                          int(clamp(b / 255.0) * 255.0 + 0.5), int(clamp(a) * 255.0 + 0.5)))
        return bytes(out)


# --- PNG -------------------------------------------------------------------

def _chunk(kind, data):
    c = kind + data
    return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)


def encode_png(w, h, rgba):
    raw = b"".join(b"\x00" + rgba[y * w * 4:(y + 1) * w * 4] for y in range(h))
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + _chunk(b"IDAT", zlib.compress(raw, 9)) + _chunk(b"IEND", b""))


def decode_png(data):
    """Width, height and RGBA bytes of an 8-bit RGBA PNG (any filter)."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    pos = 8
    idat = b""
    w = h = 0
    while pos < len(data):
        n = struct.unpack(">I", data[pos:pos + 4])[0]
        kind = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + n]
        pos += 12 + n
        if kind == b"IHDR":
            w, h, depth, colour = struct.unpack(">IIBB", body[:10])
            if depth != 8 or colour != 6:
                raise ValueError("not 8-bit RGBA")
        elif kind == b"IDAT":
            idat += body
    raw = zlib.decompress(idat)
    stride = w * 4
    out = bytearray()
    prev = bytearray(stride)
    for y in range(h):
        f = raw[y * (stride + 1)]
        line = bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride):
            a = line[i - 4] if i >= 4 else 0
            b = prev[i]
            c = prev[i - 4] if i >= 4 else 0
            if f == 1:
                line[i] = (line[i] + a) & 255
            elif f == 2:
                line[i] = (line[i] + b) & 255
            elif f == 3:
                line[i] = (line[i] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pred = a if pa <= pb and pa <= pc else b if pb <= pc else c
                line[i] = (line[i] + pred) & 255
        out += line
        prev = line
    return w, h, bytes(out)


# --- materials -------------------------------------------------------------

def wood(px, py, horizontal, seed, base=WOOD):
    """Wood with grain running along the plank."""
    gx, gy = (px * 0.07, py * 0.55) if horizontal else (px * 0.55, py * 0.07)
    g = fbm(gx, gy, seed, 3)
    streak = fbm(gx * 4.0, gy * 0.25, seed + 7, 2)
    return shade(base, 0.72 + 0.5 * g + 0.12 * (streak - 0.5))


def leather(px, py, seed, base=LEATHER, period=0):
    m = fbm(px * 0.09, py * 0.09, seed, 4, period)
    grain = _hash(int(px), int(py), seed + 3) - 0.5
    return shade(base, 0.8 + 0.4 * m + 0.06 * grain)


def gold(t):
    """Gold across a bevel: t = 0 lit, 1 in shadow."""
    if t < 0.5:
        return mix(GOLD_HI, GOLD, t * 2.0)
    return mix(GOLD, GOLD_LO, (t - 0.5) * 2.0)


def stud(px, py, cx, cy, r):
    """A domed brass rivet."""
    dx, dy = px - cx, py - cy
    d = math.sqrt(dx * dx + dy * dy)
    if d > r + 0.5:
        return None
    a = clamp(r + 0.5 - d)
    n = (dx / r, dy / r)
    return gold(clamp(0.5 - 0.6 * lit(n))), a


# --- pictures --------------------------------------------------------------

def framed_panel(size=96, frame=12, radius=10, seed=11):
    """Carved wood frame, a gold trim line, dark leather inside."""
    img = Image(size, size)

    def fn(px, py):
        d = round_rect(px, py, 0, 0, size, size, radius)
        if d > 0.5:
            return None
        a = clamp(0.5 - d)
        depth = -d
        if depth < frame:
            t = depth / frame
            n = edge_normal(px, py, size, size)
            horizontal = n[1] != 0.0
            c = wood(px, py, horizontal, seed)
            facing = 1.0 if t < 0.45 else -1.0
            c = shade(c, 1.0 + 0.32 * facing * lit(n))
            if 0.62 < t < 0.8:
                c = gold(clamp((t - 0.62) / 0.18 * 0.4 + 0.5 - 0.5 * lit(n)))
            if t < 0.08:
                c = mix(OUTLINE, c, t / 0.08)
            for cx, cy in ((frame * 0.5 + 1, frame * 0.5 + 1), (size - frame * 0.5 - 1, frame * 0.5 + 1),
                           (frame * 0.5 + 1, size - frame * 0.5 - 1),
                           (size - frame * 0.5 - 1, size - frame * 0.5 - 1)):
                s = stud(px, py, cx, cy, 3.2)
                if s:
                    c = mix(c, s[0], s[1])
            return c, a
        c = leather(px, py, seed + 20)
        inner = depth - frame
        if inner < 6.0:
            c = shade(c, 0.55 + 0.45 * (inner / 6.0))
        return c, a

    img.paint(fn)
    return img


def hud_panel(size=64, radius=8, seed=31):
    """See-through leather with a thin gold line, for the HUD over the map."""
    img = Image(size, size)

    def fn(px, py):
        d = round_rect(px, py, 0, 0, size, size, radius)
        if d > 0.5:
            return None
        a = clamp(0.5 - d)
        depth = -d
        if depth < 1.5:
            return OUTLINE, a * 0.95
        if 3.0 < depth < 5.0:
            n = edge_normal(px, py, size, size)
            return gold(clamp(0.5 - 0.5 * lit(n))), a
        return leather(px, py, seed), a * 0.84

    img.paint(fn)
    return img


def button(state, size=48, radius=7, seed=41):
    """A carved plank. state: normal, hover, pressed, disabled, accent, accent_hover."""
    img = Image(size, size)
    base = {"normal": WOOD, "hover": (128, 88, 52), "pressed": (78, 52, 32),
            "disabled": (70, 64, 58), "accent": (122, 30, 28), "accent_hover": (150, 42, 36)}[state]
    sunk = state == "pressed"

    def fn(px, py):
        d = round_rect(px, py, 0.5, 0.5, size - 0.5, size - 0.5, radius)
        if d > 0.5:
            return None
        a = clamp(0.5 - d)
        depth = -d
        if depth < 1.2:
            return OUTLINE, a
        c = shade(wood(px, py, True, seed, base), 1.12 - 0.26 * (py / size))
        n = edge_normal(px, py, size, size)
        if depth < 4.0:
            k = 0.3 * lit(n) * (-1.0 if sunk else 1.0)
            c = shade(c, 1.0 + k)
        if state != "disabled" and 1.2 <= depth < 2.4:
            c = mix(c, gold(clamp(0.5 - 0.5 * lit(n))), 0.85 if state.startswith("accent") else 0.55)
        if state == "disabled":
            grey = (c[0] + c[1] + c[2]) / 3.0
            c = mix(c, (grey, grey, grey), 0.7)
        return c, a

    img.paint(fn)
    return img


def focus_ring(size=48, radius=8):
    """A gold glow around the control; the inside stays clear."""
    img = Image(size, size)

    def fn(px, py):
        d = round_rect(px, py, 2.5, 2.5, size - 2.5, size - 2.5, radius)
        g = 1.0 - abs(d) / 2.5
        if g <= 0.0:
            return None
        return GOLD_HI, g * 0.95

    img.paint(fn)
    return img


def field(size=48, radius=5, seed=51):
    """Parchment sunk into the panel, for text entry."""
    img = Image(size, size)

    def fn(px, py):
        d = round_rect(px, py, 0.5, 0.5, size - 0.5, size - 0.5, radius)
        if d > 0.5:
            return None
        a = clamp(0.5 - d)
        depth = -d
        if depth < 1.2:
            return OUTLINE, a
        m = fbm(px * 0.11, py * 0.11, seed, 4)
        c = shade((232, 212, 166), 0.86 + 0.22 * m)
        if depth < 6.0:
            c = mix((150, 104, 58), c, depth / 6.0)
        if py < 5.0:
            c = shade(c, 0.7 + 0.06 * py)
        return c, a

    img.paint(fn)
    return img


def bar_frame(w=48, h=24, seed=61):
    """A bronze frame around a dark trough: an HP or Pw bar's background."""
    img = Image(w, h)

    def fn(px, py):
        d = round_rect(px, py, 0.5, 0.5, w - 0.5, h - 0.5, 6)
        if d > 0.5:
            return None
        a = clamp(0.5 - d)
        depth = -d
        if depth < 1.0:
            return OUTLINE, a
        if depth < 3.5:
            n = edge_normal(px, py, w, h)
            return shade(gold(clamp(0.5 - 0.55 * lit(n))), 0.85), a
        m = fbm(px * 0.2, py * 0.2, seed, 2)
        return shade((26, 16, 14), 0.8 + 0.4 * m), a

    img.paint(fn)
    return img


def bar_fill(top, bottom, w=32, h=24):
    """A glossy fill that leaves the bar frame's 3 px border showing."""
    img = Image(w, h)

    def fn(px, py):
        d = round_rect(px, py, 3.5, 3.5, w - 3.5, h - 3.5, 4)
        if d > 0.5:
            return None
        a = clamp(0.5 - d)
        t = (py - 3.5) / (h - 7.0)
        c = mix(top, bottom, clamp(t))
        if 0.12 < t < 0.38:
            c = mix(c, (255, 244, 220), 0.28)
        return c, a

    img.paint(fn)
    return img


def dock(w=64, h=64, radius=10, seed=71):
    """The bottom bar: a stone slab under a wooden rail with a gold line."""
    img = Image(w, h)

    def fn(px, py):
        d = round_rect(px, py, 0, 0, w, h, radius)
        if d > 0.5:
            return None
        a = clamp(0.5 - d)
        if -d < 1.2:
            return OUTLINE, a
        if py < 8.0:
            c = wood(px, py, True, seed)
            return shade(c, 1.2 - 0.06 * py), a
        if py < 10.0:
            return gold(clamp((py - 8.0) / 2.0)), a
        m = fbm(px * 0.12, py * 0.12, seed + 5, 4)
        c = shade((58, 50, 44), 0.7 + 0.45 * m)
        if py < 14.0:
            c = shade(c, 0.6 + 0.1 * (py - 10.0))
        return c, a * 0.92

    img.paint(fn)
    return img


def portrait_frame(size=80, frame=12, seed=81):
    """A gilded frame with chamfered corners and a garnet at the top, round a
    dark plate the hero stands on."""
    img = Image(size, size)
    cham = 10.0

    def chamfered_square(px, py):
        qx = abs(px - size * 0.5)
        qy = abs(py - size * 0.5)
        half = size * 0.5
        box = max(qx, qy) - half
        cut = (qx + qy - (2.0 * half - cham)) * 0.7071
        return max(box, cut)

    def fn(px, py):
        d = chamfered_square(px, py)
        if d > 0.5:
            return None
        a = clamp(0.5 - d)
        depth = -d
        if depth < 1.2:
            return OUTLINE, a
        if depth < frame:
            t = depth / frame
            n = edge_normal(px, py, size, size)
            facing = 1.0 if t < 0.5 else -1.0
            c = gold(clamp(0.5 - 0.55 * facing * lit(n)))
            if 0.42 < t < 0.58:
                c = shade(c, 0.65)
            gx, gy = px - size * 0.5, py - frame * 0.5
            g = math.sqrt(gx * gx + gy * gy)
            if g < 4.5:
                gem = mix((210, 60, 70), (90, 10, 20), clamp(g / 4.5 + 0.3 * (gx + gy) / 4.5))
                if g < 1.6 and gx < 0 and gy < 0:
                    gem = (255, 210, 210)
                c = mix(c, gem, clamp(4.5 - g))
            return c, a
        cx, cy = px - size * 0.5, py - size * 0.5
        r = math.sqrt(cx * cx + cy * cy) / (size * 0.5)
        c = shade((44, 30, 36), 1.05 - 0.5 * r + 0.1 * fbm(px * 0.2, py * 0.2, seed, 2))
        if depth - frame < 4.0:
            c = shade(c, 0.5 + 0.5 * (depth - frame) / 4.0)
        return c, a

    img.paint(fn)
    return img


def screen_background(size=128, seed=91):
    """Dark warm stone that tiles without a seam, behind full-screen views."""
    img = Image(size, size)
    period = 8  # noise cells across the tile at the first octave

    def fn(px, py):
        m = fbm(px * period / size, py * period / size, seed, 4, period)
        crack = fbm(px * 2 * period / size, py * 2 * period / size, seed + 9, 3, 2 * period)
        c = shade((40, 29, 23), 0.7 + 0.6 * m)
        if 0.48 < crack < 0.52:
            c = shade(c, 0.75)
        return c, 1.0

    img.paint(fn)
    return img


def _sky(t):
    """Night blue overhead to sunset amber at the horizon (t = 1)."""
    if t < 0.55:
        return mix((20, 18, 46), (92, 50, 78), t / 0.55)
    return mix((92, 50, 78), (232, 150, 78), clamp((t - 0.55) / 0.45))


def _stars(c, px, py, t, seed):
    """Sparse stars that fade towards the horizon."""
    if t < 0.5 and _hash(int(px), int(py), seed) > 0.9965:
        return mix(c, (255, 246, 220), 0.8 * (1.0 - t / 0.5))
    return c


def _moon(c, px, py, moon, seed):
    """A pale, mottled moon inside a soft glow."""
    mx, my, mr = moon
    dx, dy = px - mx, py - my
    md = math.sqrt(dx * dx + dy * dy)
    if md < mr * 4.0:
        glow = 1.0 - md / (mr * 4.0)
        c = mix(c, (250, 230, 190), 0.35 * glow * glow)
    if md < mr + 0.5:
        spots = fbm(px * 0.15, py * 0.15, seed + 3, 3)
        c = mix(c, shade((244, 232, 200), 0.88 + 0.16 * spots), clamp(mr + 0.5 - md))
    return c


def _clouds(c, px, py, t, horizon, seed):
    """Streaks of cloud, lit from below by the sunset."""
    cl = fbm(px * 0.006, py * 0.03, seed + 11, 5)
    if cl > 0.55 and py < horizon:
        k = clamp((cl - 0.55) * 4.0) * 0.7
        c = mix(c, mix((70, 44, 70), (240, 160, 100), clamp(t * 1.1)), k)
    return c


def _ridge_line(x, base, height, seed, scale):
    return base - height * fbm(x * scale, 0.5, seed, 4)


def _ridges(c, px, py, horizon, seed):
    """The far ridge, hazy and light, then the darker middle one."""
    far = _ridge_line(px, horizon + 6.0, 64.0, seed + 20, 0.008)
    if py > far:
        c = mix((132, 82, 98), (170, 104, 98), clamp((py - far) / 50.0))
        haze = clamp(1.0 - (py - far) / 30.0) * 0.3
        c = mix(c, (238, 168, 110), haze)
    mid = _ridge_line(px, horizon + 40.0, 50.0, seed + 30, 0.012)
    if py > mid:
        c = mix((70, 42, 58), (54, 32, 44), clamp((py - mid) / 60.0))
    return c


def _battlements(px, py, tower_x, top, half):
    """The tower's crown: wider than the shaft, with merlons every 5 px."""
    if abs(px - tower_x) >= half + 3.0 or not top - 8.0 < py <= top + 6.0:
        return False
    if py > top:
        return True
    return int((px - tower_x + half + 3.0) // 5.0) % 2 == 0


def _mist(c, px, py, horizon, seed):
    """A band of mist where the far ridge meets the middle one."""
    mist = clamp(1.0 - abs(py - (horizon + 30.0)) / 18.0) * 0.25
    mist *= fbm(px * 0.01, py * 0.05, seed + 50, 3)
    return mix(c, (230, 190, 170), mist)


def _vignette(c, px, py, w, h):
    vx = (px / w - 0.5) * 2.0
    vy = (py / h - 0.5) * 2.0
    return shade(c, clamp(1.0 - 0.45 * (vx * vx * 0.7 + vy * vy)))


def title_backdrop(w=640, h=360, seed=101):
    """A dusk landscape: sky, moon, clouds, three ridges and a lone watchtower
    on the near hill, darkened at the edges."""
    img = Image(w, h)
    horizon = h * 0.62
    moon = (w * 0.72, h * 0.22, 22.0)
    tower_x = w * 0.5
    tower_half = 11.0

    def hill(x):
        dx = (x - tower_x) / (w * 0.5)
        return h * 0.80 + h * 0.08 * dx * dx - h * 0.02 * fbm(x * 0.02, 3.5, seed + 40, 3)

    tower_top = hill(tower_x) - 96.0

    def tower(px, py):
        if abs(px - tower_x) < tower_half and py > tower_top:
            return True
        return _battlements(px, py, tower_x, tower_top, tower_half)

    def lit_window(px, py):
        return abs(px - tower_x) < 2.5 and tower_top + 18.0 < py < tower_top + 28.0

    def fn(px, py):
        t = py / horizon
        c = _sky(t)
        c = _stars(c, px, py, t, seed)
        c = _moon(c, px, py, moon, seed)
        c = _clouds(c, px, py, t, horizon, seed)
        c = _ridges(c, px, py, horizon, seed)
        near = hill(px)
        if py > near or tower(px, py):
            c = mix((30, 18, 24), (14, 9, 12), clamp((py - near) / 40.0))
            if lit_window(px, py):
                c = (250, 190, 90)
        c = _mist(c, px, py, horizon, seed)
        return _vignette(c, px, py, w, h), 1.0

    img.paint(fn)
    return img


# name -> (draw, nine-patch margins [l, t, r, b], content margins [l, t, r, b])
PICTURES = {
    "panel": (framed_panel, [16, 16, 16, 16], [18, 16, 18, 16]),
    "hud_panel": (hud_panel, [10, 10, 10, 10], [8, 6, 8, 6]),
    "button_normal": (lambda: button("normal"), [12, 12, 12, 12], [14, 8, 14, 8]),
    "button_hover": (lambda: button("hover"), [12, 12, 12, 12], [14, 8, 14, 8]),
    "button_pressed": (lambda: button("pressed"), [12, 12, 12, 12], [14, 9, 14, 7]),
    "button_disabled": (lambda: button("disabled"), [12, 12, 12, 12], [14, 8, 14, 8]),
    "button_focus": (focus_ring, [12, 12, 12, 12], [14, 8, 14, 8]),
    "button_accent": (lambda: button("accent"), [12, 12, 12, 12], [14, 8, 14, 8]),
    "button_accent_hover": (lambda: button("accent_hover"), [12, 12, 12, 12], [14, 8, 14, 8]),
    "field": (field, [10, 10, 10, 10], [12, 6, 12, 6]),
    "bar_frame": (bar_frame, [8, 6, 8, 6], [0, 0, 0, 0]),
    "bar_fill_hp": (lambda: bar_fill((236, 92, 66), (118, 16, 18)), [8, 6, 8, 6], [0, 0, 0, 0]),
    "bar_fill_pw": (lambda: bar_fill((96, 156, 244), (20, 40, 124)), [8, 6, 8, 6], [0, 0, 0, 0]),
    "dock": (dock, [16, 16, 16, 16], [10, 14, 10, 6]),
    "portrait_frame": (portrait_frame, [16, 16, 16, 16], [12, 12, 12, 12]),
    "screen_background": (screen_background, [0, 0, 0, 0], [0, 0, 0, 0]),
    "title_backdrop": (title_backdrop, [0, 0, 0, 0], [0, 0, 0, 0]),
}


def build_all():
    """name -> PNG bytes, plus the metadata JSON text."""
    files = {}
    meta = {}
    for name, (draw, margins, content) in PICTURES.items():
        img = draw()
        files[name + ".png"] = (img.w, img.h, img.rgba8())
        meta[name] = {"file": name + ".png", "margins": margins, "content": content}
    text = json.dumps(meta, indent=1, sort_keys=True) + "\n"
    return files, text


def main(argv):
    mode = argv[0] if argv else ""
    if mode not in ("build", "check"):
        print(__doc__)
        return 2
    files, meta = build_all()
    if mode == "build":
        os.makedirs(OUT_DIR, exist_ok=True)
        for name, (w, h, rgba) in files.items():
            with open(os.path.join(OUT_DIR, name), "wb") as f:
                f.write(encode_png(w, h, rgba))
        with open(os.path.join(OUT_DIR, META), "w") as f:
            f.write(meta)
        print("wrote %d pictures and %s to %s" % (len(files), META, OUT_DIR))
        return 0
    bad = []
    for name, (w, h, rgba) in files.items():
        path = os.path.join(OUT_DIR, name)
        if not os.path.exists(path):
            bad.append(name + " is missing")
            continue
        cw, ch, crgba = decode_png(open(path, "rb").read())
        if (cw, ch) != (w, h):
            bad.append("%s is %dx%d, the generator draws %dx%d" % (name, cw, ch, w, h))
        elif crgba != rgba:
            bad.append(name + " differs from what the generator draws")
    meta_path = os.path.join(OUT_DIR, META)
    if not os.path.exists(meta_path) or open(meta_path).read() != meta:
        bad.append(META + " is stale")
    for line in bad:
        print("painted art: " + line)
    print("painted art: %s (%d pictures)" % ("ok" if not bad else "stale, run: python3 tools/ui/painted_art.py build",
                                             len(files)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
