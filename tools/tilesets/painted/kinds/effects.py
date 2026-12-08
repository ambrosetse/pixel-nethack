"""Effects: zap beams of each kind in each direction, the dig and flash
beams, the boomerang, the shield sparkles, the poison cloud, the
targeting marker, the inside of an engulfer, explosions of each colour
and the six warning levels. All on a clear background, over the map."""

import math

from canvas import Canvas, box, circle, clamp, ellipse, hash2, mix, noise, polygon, polyline, ring, segment, star, union
from paint import OUTLINE, TILE, draw, glow, tone


def _new(w=TILE, h=TILE):
    return Canvas(w, h)


# --- zap beams -----------------------------------------------------------------

# NetHack's directions: 0 vertical, 1 horizontal, 2 "\", 3 "/".
ENDS = {0: ((32, -6), (32, 70)), 1: ((-6, 32), (70, 32)),
        2: ((-6, -6), (70, 70)), 3: ((70, -6), (-6, 70))}

# kind: (halo, body, core)
ZAPS = {
    "missile": ((70, 120, 255), (120, 170, 255), (240, 248, 255)),
    "fire": ((230, 60, 20), (255, 150, 40), (255, 244, 180)),
    "frost": ((110, 200, 255), (190, 236, 255), (255, 255, 255)),
    "sleep": ((150, 110, 240), (196, 170, 255), (246, 240, 255)),
    "death": ((120, 40, 160), (40, 10, 50), (10, 0, 14)),
    "lightning": ((250, 230, 90), (255, 250, 200), (255, 255, 255)),
    "poison gas": ((170, 200, 40), (210, 230, 90), (246, 255, 200)),
    "acid": ((60, 200, 60), (140, 240, 90), (230, 255, 200)),
}


def _along(direction, t, off=0.0):
    (ax, ay), (bx, by) = ENDS[direction]
    dx, dy = bx - ax, by - ay
    ln = math.hypot(dx, dy)
    return ax + dx * t - dy / ln * off, ay + dy * t + dx / ln * off


def _beam(c, direction, halo, body, core, width=1.0):
    (ax, ay), (bx, by) = ENDS[direction]
    line = segment(ax, ay, bx, by, 0)

    def soft(col, r, strength):
        def f(x, y, depth):
            return col + (strength * clamp(depth / r) ** 1.5,)
        return f
    c.fill(line.grow(12 * width), soft(halo, 12 * width, 0.75))
    c.fill(line.grow(5 * width), soft(body, 5 * width, 1.0))
    c.fill(line.grow(1.8 * width), core)


def zap(kind, direction):
    c = _new()
    halo, body, core = ZAPS[kind]
    if kind == "lightning":
        pts = [_along(direction, i / 8.0, (8 if i % 2 else -8) * (0 if i in (0, 8) else 1)) for i in range(9)]
        c.fill(polyline(pts, 0).grow(10), lambda x, y, d: halo + (0.6 * clamp(d / 10.0) ** 1.5,))
        c.fill(polyline(pts, 2.6), body)
        c.fill(polyline(pts, 1.0), core)
        return c
    if kind == "poison gas":
        for i in range(6):
            x, y = _along(direction, 0.08 + i * 0.17, (hash2(i, direction, 7) - 0.5) * 10)
            c.fill(circle(x, y, 9), halo + (0.45,), soft=5)
            c.fill(circle(x - 2, y - 2, 4), core + (0.5,), soft=3)
        return c
    _beam(c, direction, halo, body, core, 1.2 if kind == "death" else 1.0)
    if kind == "missile":
        for i in range(4):
            x, y = _along(direction, 0.12 + i * 0.25, (hash2(i, direction, 3) - 0.5) * 14)
            c.fill(star(x, y, 4.5, 1.2, 4, 0.3), core)
    elif kind == "fire":
        for i in range(5):
            x, y = _along(direction, 0.1 + i * 0.2, (hash2(i, direction, 4) - 0.5) * 10)
            c.fill(circle(x, y, 3.5), body + (0.9,))
            c.fill(circle(x, y, 1.6), core)
    elif kind == "frost":
        for i in range(3):
            x, y = _along(direction, 0.18 + i * 0.32, (hash2(i, direction, 5) - 0.5) * 12)
            for k in range(3):
                a = k * math.pi / 3
                c.fill(segment(x - math.cos(a) * 4, y - math.sin(a) * 4, x + math.cos(a) * 4,
                               y + math.sin(a) * 4, 0.7), core)
    elif kind == "sleep":
        for i in range(5):
            x, y = _along(direction, 0.1 + i * 0.2, (hash2(i, direction, 6) - 0.5) * 14)
            c.fill(circle(x, y, 1.6), core + (0.9,))
    elif kind == "death":
        for i in range(4):
            x, y = _along(direction, 0.12 + i * 0.25, (hash2(i, direction, 8) - 0.5) * 12)
            c.fill(circle(x, y, 2.2), (170, 240, 120, 0.8))
    elif kind == "acid":
        for i in range(4):
            x, y = _along(direction, 0.12 + i * 0.25, (hash2(i, direction, 9) - 0.5) * 10)
            c.fill(union(circle(x, y + 1.5, 2.2), polygon([(x - 2, y + 1), (x, y - 4), (x + 2, y + 1)])), core)
    return c


# --- single effects ---------------------------------------------------------------

def dig_beam():
    c = _new()
    glow(c, 32, 32, 26, (200, 160, 110), 0.45)
    for i in range(14):
        a = i * 2 * math.pi / 14 + hash2(i, 0, 11)
        r = 8 + hash2(i, 1, 11) * 18
        x, y = 32 + math.cos(a) * r, 32 + math.sin(a) * r
        s = 1.6 + hash2(i, 2, 11) * 2
        draw(c, polygon([(x - s, y), (x, y - s), (x + s, y + s * 0.6)]), (150, 120, 90), shadow=0.0, width=0.6)
    c.fill(circle(32, 32, 5), (250, 230, 190, 0.9))
    return c


def flash_beam():
    c = _new()
    glow(c, 32, 32, 30, (255, 255, 230), 0.8, power=1.5)
    for i in range(8):
        a = i * math.pi / 4
        c.fill(segment(32, 32, 32 + math.cos(a) * 26, 32 + math.sin(a) * 26, 1.2), (255, 255, 240, 0.85))
    c.fill(star(32, 32, 14, 4, 4, math.pi / 4), (255, 255, 255))
    return c


def boomerang(left):
    c = _new()
    s = -1 if left else 1
    arm1 = segment(32, 32, 32 - s * 18, 14, 4.2)
    arm2 = segment(32, 32, 32 - s * 18, 50, 4.2)
    glow(c, 32, 32, 26, (255, 240, 200), 0.25)
    draw(c, arm1 | arm2, (176, 120, 66), rim=0.6)
    for i, a in enumerate((0.6, 1.4)):
        c.fill(ring(32, 32, 20 + i * 5, 0.7) & (box(32, 0, 64, 64) if left else box(0, 0, 32, 64)),
               (255, 250, 230, 0.5 - i * 0.2))
    return c


def shield(n):
    c = _new()
    glow(c, 32, 32, 28, (255, 236, 150), 0.25)
    c.fill(ring(32, 32, 22, 1.2), (255, 230, 140, 0.6))
    for i in range(5):
        a = n * math.pi / 8 + i * 2 * math.pi / 5
        r = 22 - (i % 2) * 8
        x, y = 32 + math.cos(a) * r, 32 + math.sin(a) * r
        c.fill(star(x, y, 4.5 - (i % 2), 1.0, 4, a), (255, 252, 230))
    return c


def poison_cloud():
    c = _new()
    tex = noise(101, 16)
    blob = union(circle(24, 30, 14), circle(40, 26, 15), circle(34, 42, 14), circle(18, 42, 9), circle(48, 40, 10))

    def f(x, y, depth):
        n = tex[(int(y) % 64) * 64 + int(x) % 64]
        return mix((110, 150, 30), (220, 240, 120), n * (1 - (x + y) / 160)) + (0.75 * clamp(depth / 6),)
    c.fill(blob, f, soft=3)
    return c


def valid_position():
    c = _new()
    gold = (250, 214, 90)
    c.fill(ring(32, 32, 18, 1.4), OUTLINE + (0.6,))
    c.fill(ring(32, 32, 18, 1.0), gold)
    for a in range(4):
        ang = a * math.pi / 2
        x0, y0 = 32 + math.cos(ang) * 10, 32 + math.sin(ang) * 10
        x1, y1 = 32 + math.cos(ang) * 26, 32 + math.sin(ang) * 26
        c.fill(segment(x0, y0, x1, y1, 1.8), OUTLINE + (0.6,))
        c.fill(segment(x0, y0, x1, y1, 1.1), gold)
    c.fill(circle(32, 32, 2), gold)
    return c


# --- three-by-three pictures --------------------------------------------------------

PARTS = ["top left", "top center", "top right", "middle left", "middle center", "middle right",
         "bottom left", "bottom center", "bottom right"]


def _cut(big):
    return {PARTS[i]: big.crop((i % 3) * TILE, (i // 3) * TILE, TILE, TILE) for i in range(9)}


def swallow():
    """The inside of an engulfer, around the hero's square: a ring of
    folded, glistening flesh."""
    big = _new(TILE * 3, TILE * 3)
    cx = cy = TILE * 1.5
    wall = ring(cx, cy, 62, 30)

    def f(x, y, depth):
        dx, dy = x - cx, y - cy
        r = math.hypot(dx, dy)
        a = math.atan2(dy, dx)
        fold = 0.5 + 0.5 * math.sin(a * 14 + r * 0.08)
        k = 0.75 + 0.35 * fold - 0.25 * (dx + dy) / 180.0
        col = tone((176, 70, 84), k)
        shine = clamp((fold - 0.85) * 6) * clamp(1 - abs(r - 50) / 20)
        return mix(col, (255, 220, 220), shine * 0.6)
    big.fill(wall.grow(1.6), OUTLINE)
    big.fill(wall, f)
    out = _cut(big)
    del out["middle center"]
    return out


EXPLOSIONS = {
    # colour: (core, outer)
    "dark": ((150, 110, 190), (24, 6, 36)),
    "noxious": ((236, 255, 130), (70, 120, 20)),
    "muddy": ((214, 176, 116), (80, 52, 24)),
    "wet": ((226, 244, 255), (30, 90, 210)),
    "magical": ((255, 226, 255), (160, 40, 210)),
    "fiery": ((255, 250, 200), (220, 50, 10)),
    "frosty": ((255, 255, 255), (110, 186, 240)),
}


def explosion(colour):
    big = _new(TILE * 3, TILE * 3)
    core, outer = EXPLOSIONS[colour]
    cx = cy = TILE * 1.5
    tex = noise(103, 16)
    tex2 = noise(104, 8)

    def f(x, y, depth):
        dx, dy = x - cx, y - cy
        r = math.hypot(dx, dy) / 92.0
        i = (int(y) % 64) * 64 + int(x) % 64
        lump = r + 0.22 * (tex[i] - 0.5) + 0.10 * (tex2[i] - 0.5)
        if lump > 1.0:
            return None
        col = mix(core, outer, clamp(lump * 1.1) ** 0.8)
        col = mix(col, tone(outer, 0.6), clamp((lump - 0.7) * 3) * 0.6)
        return col + (clamp((1.0 - lump) * 6),)
    big.fill(circle(cx, cy, 96), f)
    return _cut(big)


# --- warnings -------------------------------------------------------------------------

WARNINGS = [(220, 230, 255), (250, 150, 200), (250, 120, 60), (230, 40, 40), (200, 50, 200), (255, 90, 255)]


def warning(level):
    c = _new()
    col = WARNINGS[level]
    glow(c, 32, 32, 18 + level * 2.4, col, 0.45 + level * 0.07)
    draw(c, star(32, 32, 12 + level, 6, 3 + level), col, shadow=0.0, width=1.2, rim=0.5)
    c.fill(circle(32, 32, 3.5), (255, 255, 255))
    return c


# --- the module's table -----------------------------------------------------------------

def sprites(tiles):
    want = {t.name: t.key for t in tiles if t.section == "other"}
    out = {}

    def put(name, pic):
        if name in want:
            out[want[name]] = pic
    for n, kind in enumerate(ZAPS, 1):
        for d in range(4):
            put("%s zap %d %d" % (kind, n, d), zap(kind, d))
    put("dig beam", dig_beam())
    put("flash beam", flash_beam())
    put("boom left", boomerang(True))
    put("boom right", boomerang(False))
    for n in range(1, 5):
        put("shield%d" % n, shield(n))
    put("poison cloud", poison_cloud())
    put("valid position", valid_position())
    for part, pic in swallow().items():
        put("swallow " + part, pic)
    for colour in EXPLOSIONS:
        for part, pic in explosion(colour).items():
            put("explosion %s %s" % (colour, part), pic)
    for level in range(6):
        put("warning %d" % level, warning(level))
    return out
