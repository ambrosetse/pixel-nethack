"""Effects: zaps of every type in every direction, the dig and flash
beams, the thrown boomerang, the resistance shimmer, the poison cloud,
explosions of every type (all nine cells), the swallow frame and the six
warning levels.

Beams cross the whole tile on their axis -- 0 is vertical, 1 horizontal,
2 runs top left to bottom right, 3 bottom left to top right -- and their
patterns repeat with the tile, so a beam several cells long joins up
without a seam. An explosion and the swallow frame are each one picture
three tiles square, cut into its cells, so the nine cells meet. Every
pixel is a palette colour or clear: glow is drawn as bands of a ramp,
never as transparency.
"""

from palette import INK, c, ramp
from sprite import TILE, Sprite, hashi, outline
from wares import KIT_OF

N = TILE


def _lv(name, level):
    n = len(ramp(name))
    return c(name, max(0, min(n - 1, level)))


# --- beams ----------------------------------------------------------------------------

# Per zap type: the ramp, and the profile across the beam -- (half width,
# level) from the core out -- and a texture.
ZAPS = {
    "missile": ("magic", [(1, 9), (2, 4), (3, 3), (4, 1)], "sparks"),
    "fire": ("fire", [(1, 5), (2, 4), (4, 3), (5, 2), (6, 1)], "flame"),
    "frost": ("water", [(1, 9), (2, 5), (3, 4), (5, 3)], "shards"),
    "sleep": ("water", [(1, 4), (2, 3), (4, 2), (5, 1)], "wave"),
    "death": ("magic", [(1, -9), (2, 0), (4, 1), (5, 2)], "smoke"),
    "lightning": ("gold", [(1, 9), (2, 3), (3, 2)], "bolt"),
    "poison gas": ("moss", [(1, 4), (3, 4), (5, 3), (6, 2)], "puff"),
    "acid": ("moss", [(1, 4), (2, 3), (4, 2), (5, 1)], "drip"),
}


def _colour(ramp_name, level):
    if level >= 9:
        return c("white", 0)
    if level <= -9:
        return INK
    return _lv(ramp_name, level)


def _axis(direction, x, y):
    """(distance across the beam, position along it) of pixel (x, y)'s
    centre, in pixels, for a beam through the tile's centre. Along-axis
    positions repeat with the tile."""
    px, py = x + 0.5 - N / 2.0, y + 0.5 - N / 2.0
    if direction == 0:
        return px, y
    if direction == 1:
        return py, x
    if direction == 2:
        return (px - py) * 0.7071, (x + y) % (2 * N)
    return (px + py) * 0.7071, (x - y) % (2 * N)


def _wobble(kind, t, period):
    """A sideways offset of the core along the beam, repeating with the tile."""
    if kind == "bolt":
        k = int(t) % 8
        return [0, 1, 2, 1, 0, -1, -2, -1][k]
    if kind == "wave":
        k = int(t) % 16
        return [0, 0, 1, 1, 1, 1, 0, 0, 0, 0, -1, -1, -1, -1, 0, 0][k]
    if kind == "flame":
        return 0
    return 0


def beam(zap, direction):
    ramp_name, profile, kind = ZAPS[zap]
    s = Sprite()
    period = N if direction in (0, 1) else 2 * N
    for y in range(N):
        for x in range(N):
            d, t = _axis(direction, x, y)
            d -= _wobble(kind, t, period)
            a = abs(d)
            level = None
            for half, lv in profile:
                if a < half:
                    level = lv
                    break
            # textures at the edge
            h = hashi(int(t) % period, int(d + 8), zap.__len__(), direction & 1)
            if kind == "flame" and level is None and a < 8 and (h % 7 == 0) and (int(t) % 4 < 2):
                level = 2
            if kind == "sparks" and level is None and a < 7 and h % 23 == 0:
                level = 9
            if kind == "shards" and level is None and a < 7 and h % 13 == 0:
                level = 5
            if kind == "smoke" and level is None and a < 7 and h % 9 == 0:
                level = 0
            if kind == "puff" and level is None and a < 8 and (int(t) // 4 + int(d)) % 5 == 0 and h % 3 == 0:
                level = 3
            if kind == "drip" and level is None and 4 <= d < 8 and int(t) % 8 == 3:
                level = 3
            if level is not None:
                if kind == "flame" and level < 5 and (int(t) + int(a)) % 6 == 0:
                    level += 1
                s.set(x, y, _colour(ramp_name, level))
    return s


def dig_beam():
    """Digging: a rushing stream of grit and stone chips."""
    s = Sprite()
    for y in range(N):
        for x in range(N):
            h = hashi(x, y, 77)
            dx = abs(x + 0.5 - N / 2.0)
            dy = abs(y + 0.5 - N / 2.0)
            r = max(dx, dy)
            if r < 11 and h % 5 == 0:
                s.set(x, y, c("earth", 3 + (h >> 4) % 3))
            elif r < 7 and h % 3 == 0:
                s.set(x, y, c("stone", 4 + (h >> 5) % 3))
    return s


def flash_beam():
    """A camera's flash: a white star with gold rays."""
    s = Sprite()
    cx = cy = N // 2
    for k in range(-13, 14):
        a = abs(k)
        lv = 3 if a < 4 else 2 if a < 8 else 1
        s.set(cx + k, cy, c("gold", lv))
        s.set(cx, cy + k, c("gold", lv))
        if a < 9:
            s.set(cx + k, cy + k, c("gold", lv - 1))
            s.set(cx + k, cy - k, c("gold", lv - 1))
    for y in range(cy - 4, cy + 5):
        for x in range(cx - 4, cx + 5):
            if (x - cx) ** 2 + (y - cy) ** 2 <= 14:
                s.set(x, y, c("white", 0) if (x - cx) ** 2 + (y - cy) ** 2 <= 6 else c("gold", 3))
    return s


BOOMERANG = [
    "........eddc..",
    ".......eddcb..",
    "......eddcb...",
    ".....eddcb....",
    "....eddcb.....",
    "...eddcb......",
    "..eddcb.......",
    ".edddddddddc..",
    "..ccccccccccb.",
]


def boom(left):
    from wares import grid
    s = grid(BOOMERANG)
    if left:
        s = s.flipped_h()
    out = Sprite()
    out.paste(s, (N - s.w) // 2, (N - s.h) // 2)
    # motion streaks behind it
    for k in range(3):
        y = N // 2 - 3 + k * 3
        for x in range(4, 9):
            xx = x if not left else N - 1 - x
            out.set(xx + (k % 2), y, c("stone", 5 - k))
    return outline(out)


def shield(n):
    """Resistance shimmer, frame n of 4: sparkles turning about the centre."""
    s = Sprite()
    pts = [(16, 4), (26, 9), (28, 19), (21, 27), (10, 27), (4, 19), (6, 9)]
    for i, (x, y) in enumerate(pts):
        k = (i + n) % 4
        if k == 0:
            for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                s.set(x + dx, y + dy, c("white", 0) if (dx, dy) == (0, 0) else c("magic", 4))
            for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
                s.set(x + dx, y + dy, c("magic", 3))
        elif k == 1:
            for dx, dy in ((0, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                s.set(x + dx, y + dy, c("magic", 4) if (dx, dy) == (0, 0) else c("magic", 2))
        elif k == 2:
            s.set(x, y, c("water", 5))
    s.set(16 + (n % 2), 16, c("white", 0))
    return s


def poison_cloud():
    """A drifting cloud filling the cell, puffs lit from the top left."""
    s = Sprite()
    puffs = [(9, 10, 8), (20, 8, 7), (24, 18, 8), (12, 21, 8), (17, 15, 9), (5, 18, 5), (27, 26, 5), (6, 28, 4)]
    for y in range(N):
        for x in range(N):
            best = None
            for px, py, r in puffs:
                dx, dy = x + 0.5 - px, y + 0.5 - py
                q = (dx * dx + dy * dy) / float(r * r)
                if q <= 1.0 and (best is None or q < best[0]):
                    best = (q, (dx + dy) / r)    # lit: negative to the top left
            if best is None:
                continue
            q, lit = best
            lv = 4 if (lit < -0.75 and q > 0.25) else 3 if lit < -0.1 else 2 if lit < 0.6 else 1
            s.set(x, y, c("moss", lv))
    return outline(s)


# --- explosions ------------------------------------------------------------------------

EXPLOSIONS = {
    "dark": ("magic", "ink"),
    "noxious": ("moss", "gold"),
    "muddy": ("earth", "stone"),
    "wet": ("water", "white"),
    "magical": ("magic", "white"),
    "fiery": ("fire", "white"),
    "frosty": ("water", "white"),
}

CELLS = ["top left", "top center", "top right", "middle left", "middle center", "middle right",
         "bottom left", "bottom center", "bottom right"]


def _turn(dx, dy):
    """A pseudo-angle of (dx, dy) in [0, 4), exact arithmetic only."""
    a = abs(dx) + abs(dy)
    if a == 0:
        return 0.0
    p = dy / a
    if dx < 0:
        p = 2.0 - p
    elif dy < 0:
        p = 4.0 + p
    return p


def _tongue(p, salt, lobes=12):
    """A smooth bump in [0, 1] round the burst: flame tongues by angle."""
    t = p * lobes / 4.0
    i = int(t)
    f = t - i
    a = (hashi(i % lobes, salt) % 1000) / 1000.0
    b = (hashi((i + 1) % lobes, salt) % 1000) / 1000.0
    f = f * f * (3 - 2 * f)
    return a + (b - a) * f


def explosion(kind):
    """The whole 3x3 burst as one 96 px picture: a core, three bands of its
    ramp with tongued edges, lit from the top left, and a few chunks
    thrown clear."""
    main, core = EXPLOSIONS[kind]
    W = 3 * N
    s = Sprite(W, W)
    cx = cy = W / 2.0
    n = len(ramp(main))
    salt = sum(ord(ch) for ch in kind)
    for y in range(W):
        for x in range(W):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            r = (dx * dx + dy * dy) ** 0.5
            p = _turn(dx, dy)
            tg = _tongue(p, salt)
            edge = 33 + 14 * tg
            if r > edge:
                continue
            lit = (dx + dy) / (abs(dx) + abs(dy) + 1.0)
            f = r / edge * (1.0 + 0.16 * lit)
            inner = _tongue(p, salt + 7, 7)
            if f < 0.30 + 0.08 * inner:
                band = 0
            elif f < 0.52 + 0.08 * inner:
                band = 1
            elif f < 0.76 + 0.06 * tg:
                band = 2
            else:
                band = 3
            if band == 0:
                v = c("white", 0) if core == "white" else (INK if core == "ink" else _lv(core, len(ramp(core)) - 1))
            else:
                lv = n - band
                v = _lv(main, lv)
            if kind == "dark" and band >= 1:
                v = _lv("magic", 3 - band) if band < 3 else INK
            if kind == "muddy" and band >= 2 and hashi(x // 3, y // 3, salt) % 5 == 0:
                v = c("stone", 3 if lit > 0 else 4)
            if kind == "frosty" and band >= 1 and hashi(x // 2, y // 2, salt) % 13 == 0:
                v = c("white", 0)
            if kind == "noxious" and band == 2 and hashi(x // 3, y // 3, salt) % 4 == 0:
                v = c("gold", 2)
            if kind == "wet" and band >= 2 and (x + 2 * y) % 9 == 0:
                v = _lv("water", 5)
            s.set(x, y, v)
    # chunks thrown clear: 2x2 lumps just past the edge
    for i in range(14):
        h = hashi(i, salt, 3)
        p = (h % 4000) / 1000.0
        r = 40 + (h >> 12) % 6
        # a point at pseudo-angle p and radius r (inverse of _turn)
        q = p % 1.0
        quad = int(p)
        ux, uy = [(1 - q, q), (-q, 1 - q), (-(1 - q), -q), (q, -(1 - q))][quad]
        norm = (ux * ux + uy * uy) ** 0.5
        px, py = int(cx + ux / norm * r), int(cy + uy / norm * r)
        v = _lv(main, n - 2) if kind != "dark" else _lv("magic", 2)
        for ddx, ddy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            s.set(px + ddx, py + ddy, v if (ddx, ddy) != (1, 1) else _lv(main, 1))
    return s


def cut(big, i):
    col, row = i % 3, i // 3
    s = Sprite()
    for y in range(N):
        for x in range(N):
            s.set(x, y, big.get(col * N + x, row * N + y))
    return s


# --- swallow ---------------------------------------------------------------------------

SWALLOW = ["top left", "top center", "top right", "middle left", "middle right",
           "bottom left", "bottom center", "bottom right"]


def gullet():
    """The engulfer's insides seen from within: a ring of wet, ridged
    flesh round the hero's cell, as one 96 px picture."""
    W = 3 * N
    s = Sprite(W, W)
    cx = cy = W / 2.0
    for y in range(W):
        for x in range(W):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            # a rounded square: flesh from the cell's edge out
            r = max(abs(dx), abs(dy)) * 0.6 + (dx * dx + dy * dy) ** 0.5 * 0.4
            if r < 20:
                continue
            ridge = int(r) % 7
            lit = (dx + dy) / (abs(dx) + abs(dy) + 1.0)
            lv = 2 if ridge < 3 else 1
            if ridge == 0:
                lv = 3
            if lit > 0.4:
                lv -= 1
            if r < 23:
                lv = 3 if lit < 0 else 2
            v = _lv("blood", lv)
            if r > 23 and hashi(x // 2, y // 2, 91) % 29 == 0:
                v = c("skin", 3)
            if r > 40:
                v = _lv("blood", 0) if (x + y) % 2 else _lv("blood", 1)
            s.set(x, y, v)
    return s


# --- warnings --------------------------------------------------------------------------

WARN = [("stone", 6), ("skin", 3), ("blood", 3), ("blood", 2), ("magic", 3), ("magic", 4)]


def warning(level):
    """A floating sigil: bigger, hotter and more spiked as the level rises,
    with one pip beneath it per level."""
    s = Sprite()
    rname, top = WARN[level]
    cx, cy = 16, 13
    r = 3 + level
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = abs(x - cx) + abs(y - cy)
            if d <= r:
                edge = d >= r - 1
                lit = (x - cx) + (y - cy) < 0
                lv = top if (lit and not edge) else top - 1 if not edge else top - 2
                s.set(x, y, _lv(rname, lv))
    # the eye at its centre
    s.set(cx, cy, INK)
    s.set(cx - 1, cy, INK)
    s.set(cx + 1, cy, INK)
    s.set(cx, cy - 1, c("white", 0))
    # spikes from level 3
    if level >= 3:
        for k in range(1, level - 1):
            for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                s.set(cx + dx * (r + k), cy + dy * (r + k), _lv(rname, top - 1))
    for i in range(level + 1):
        x = cx - level + i * 2
        s.set(x, 27, _lv(rname, top))
        s.set(x, 28, _lv(rname, top - 2))
    return outline(s, lit=True)


# --- the sheet ---------------------------------------------------------------------------

def sprites(tiles):
    out = {}
    want = {t.key for t in tiles if t.kind == "effect"}
    for zap in ZAPS:
        for n in range(4):
            idx = list(ZAPS).index(zap) + 1
            key = "%s zap %d %d" % (zap, idx, n)
            out[key] = beam(zap, n)
    out["dig beam"] = dig_beam()
    out["flash beam"] = flash_beam()
    out["boom left"] = boom(True)
    out["boom right"] = boom(False)
    for n in range(4):
        out["shield%d" % (n + 1)] = shield(n)
    out["poison cloud"] = poison_cloud()
    flesh = gullet()
    for i, name in enumerate(CELLS):
        if name == "middle center":
            continue
        out["swallow " + name] = cut(flesh, i)
    for kind in EXPLOSIONS:
        big = explosion(kind)
        for i, name in enumerate(CELLS):
            out["explosion %s %s" % (kind, name)] = cut(big, i)
    for level in range(6):
        out["warning %d" % level] = warning(level)
    return {k: kitted(v) for k, v in out.items() if k in want}


def kitted(s):
    """An effect in the kit's palette (wares.KIT_OF): the same picture, each
    colour moved to its kit ramp's longer, hue-shifted tones, so zaps and
    blasts sit with the objects and creatures drawn to the kit."""
    return s.recoloured(KIT_OF)
