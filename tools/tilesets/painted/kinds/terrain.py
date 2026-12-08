"""Terrain: rock, floors, corridors, walls of every style and join, doors,
iron bars, trees, water, ice, lava, air, cloud, drawbridges, and the dark
and unexplored squares. Water, lava and the Plane of Water's water have
animation frames."""

import math

import ground
from canvas import box, circle, clamp, ellipse, hash2, mix, noise, polyline, segment, union
from ground import E, N, S, W
from paint import OUTLINE, TILE, draw, glow, ground_shadow, tone

WATER_FRAMES = 4
LAVA_FRAMES = 4


def _new():
    return ground.new_tile()


# --- floors and corridors -----------------------------------------------------

def floor_tile(lit=True):
    c = _new()
    ground.floor(c, lit)
    return c


def corridor_tile(lit=False):
    c = _new()
    ground.corridor(c, lit)
    return c


def engraving(c, dark=(40, 30, 26), light=(214, 196, 160)):
    """Runes scratched into the ground: a pale cut with a dark shadow."""
    strokes = [
        [(14, 20), (14, 36), (20, 30)], [(24, 22), (30, 36), (34, 22)],
        [(40, 20), (40, 36)], [(40, 28), (48, 22)], [(40, 28), (48, 36)],
        [(18, 44), (46, 44)], [(22, 48), (28, 44)], [(36, 48), (42, 44)],
    ]
    for s in strokes:
        c.fill(polyline([(x + 0.8, y + 0.8) for x, y in s], 1.1), dark + (0.75,))
    for s in strokes:
        c.fill(polyline(s, 0.8), light + (0.85,))


def stone():
    c = _new()
    ground.rock(c)
    return c


def dark_part():
    c = _new()
    ground.floor(c, lit=False)
    return c


def unexplored():
    """Not yet seen: a deep, faintly swirling dark."""
    c = _new()
    tex = noise(91, 32)

    def f(x, y):
        k = tex[(int(y) % TILE) * TILE + int(x) % TILE]
        return (10 + 10 * k, 10 + 9 * k, 16 + 14 * k, 1.0)
    c.shade(f)
    return c


def nothing():
    c = _new()
    tex = noise(93, 16)

    def f(x, y):
        k = tex[(int(y) % TILE) * TILE + int(x) % TILE]
        return (4 + 5 * k, 4 + 5 * k, 7 + 6 * k, 1.0)
    c.shade(f)
    return c


# --- walls and doors -----------------------------------------------------------

def wall_tile(style, join):
    c = _new()
    ground.wall(c, style, ground.JOINS[join])
    return c


WOOD = (132, 84, 46)
IRON = (74, 74, 82)


def _planks(c, x0, y0, x1, y1, vertical, base=WOOD):
    """A door leaf of planks with two iron straps."""
    leaf = box(x0, y0, x1, y1, 2.0)
    draw(c, leaf, base, shadow=0.0, rim=0.35)
    n = 4
    tex = noise(61, 8)
    for i in range(1, n):
        if vertical:
            x = x0 + (x1 - x0) * i / n
            c.fill(segment(x, y0 + 1, x, y1 - 1, 0.6), OUTLINE + (0.8,))
        else:
            y = y0 + (y1 - y0) * i / n
            c.fill(segment(x0 + 1, y, x1 - 1, y, 0.6), OUTLINE + (0.8,))
    # Grain.
    for i in range(10):
        if vertical:
            x = x0 + 2 + hash2(i, 0, 61) * (x1 - x0 - 4)
            y = y0 + 2 + hash2(i, 1, 61) * (y1 - y0 - 10)
            c.fill(segment(x, y, x, y + 6, 0.35), tone(base, 0.75) + (0.6,))
        else:
            x = x0 + 2 + hash2(i, 0, 61) * (x1 - x0 - 10)
            y = y0 + 2 + hash2(i, 1, 61) * (y1 - y0 - 4)
            c.fill(segment(x, y, x + 6, y, 0.35), tone(base, 0.75) + (0.6,))
    del tex
    for t in (0.25, 0.75):
        if vertical:
            y = y0 + (y1 - y0) * t
            draw(c, box(x0 + 1, y - 2, x1 - 1, y + 2, 1), IRON, shadow=0.0, width=0.8)
            for x in (x0 + 4, x1 - 4):
                draw(c, circle(x, y, 1.2), (150, 150, 160), shadow=0.0, width=0.5)
        else:
            x = x0 + (x1 - x0) * t
            draw(c, box(x - 2, y0 + 1, x + 2, y1 - 1, 1), IRON, shadow=0.0, width=0.8)
            for y in (y0 + 4, y1 - 4):
                draw(c, circle(x, y, 1.2), (150, 150, 160), shadow=0.0, width=0.5)


def _jambs(c, vertical):
    """Wall stubs either side of a doorway: north and south for a door in
    a vertical wall, west and east for one in a horizontal wall."""
    lo, hi = ground.BAND
    if vertical:
        ground.wall(c, "main", (N,), lo, hi)
        c2 = _new()
        ground.wall(c2, "main", (S,), lo, hi)
        _clip(c, lambda x, y: y < 15)
        _clip(c2, lambda x, y: y >= 49)
    else:
        ground.wall(c, "main", (W,), lo, hi)
        c2 = _new()
        ground.wall(c2, "main", (E,), lo, hi)
        _clip(c, lambda x, y: x < 15)
        _clip(c2, lambda x, y: x >= 49)
    c.paste(c2)


def _clip(c, keep):
    for i in range(c.w * c.h):
        if not keep(i % c.w + 0.5, i // c.w + 0.5):
            c.a[i] = 0.0


def doorway(vertical):
    """The floor of a doorway between two jambs."""
    c = _new()
    lo, hi = ground.BAND
    area = (lo, 0, hi, TILE) if vertical else (0, lo, TILE, hi)
    ground.floor(c, True, area)
    j = _new()
    _jambs(j, vertical)
    c.paste(j)
    return c


def door(vertical, state):
    c = doorway(vertical)
    lo, hi = ground.BAND
    if state == "closed":
        if vertical:
            _planks(c, lo + 3, 14, hi - 3, 50, vertical=False)
            draw(c, circle(hi - 9, 32, 2.6), (180, 150, 70), shadow=0.2, width=0.8)
        else:
            _planks(c, 14, lo + 3, 50, hi - 3, vertical=True)
            draw(c, circle(32, hi - 9, 2.6), (180, 150, 70), shadow=0.2, width=0.8)
    elif state == "open":
        # The leaf swung back against the jamb, seen edge-on.
        if vertical:
            leaf = box(lo + 2, 15, lo + 8, 50, 1.5)
        else:
            leaf = box(15, lo + 2, 50, lo + 8, 1.5)
        draw(c, leaf, WOOD, shadow=0.4)
    return c


def iron_bars():
    c = floor_tile()
    ground_shadow(c, 34, 50, 26, 5, 0.35)
    for x in (12, 22, 32, 42, 52):
        draw(c, box(x - 2, 6, x + 2, 58, 2), IRON, shadow=0.3, width=1.0, rim=0.7)
    for y in (16, 46):
        draw(c, box(8, y - 2.5, 56, y + 2.5, 1.5), (84, 82, 92), shadow=0.2, width=1.0)
    return c


def tree():
    c = _new()
    grass = (64, 104, 52)
    tex = noise(71, 8)
    c.shade(lambda x, y: tone(grass, 1.0 + 0.3 * (tex[(int(y) % 64) * 64 + int(x) % 64] - 0.5) * 2) + (1.0,))
    ground_shadow(c, 36, 54, 20, 6, 0.5)
    draw(c, box(28, 34, 36, 56, 2), (96, 64, 40), shadow=0.0)
    crown = union(circle(32, 24, 15), circle(20, 30, 10), circle(44, 30, 10), circle(26, 16, 9), circle(40, 17, 9))
    draw(c, crown, (58, 118, 50), tex=noise(72, 8), tex_amp=0.22, light=0.4)
    for i in range(14):
        x = 18 + hash2(i, 0, 73) * 28
        y = 12 + hash2(i, 1, 73) * 24
        c.fill(circle(x, y, 2.2), mix((58, 118, 50), (196, 220, 120), 0.4 + 0.3 * (1 - (x + y) / 80)) + (0.7,))
    return c


# --- liquids, ice, air -----------------------------------------------------------

def _waves(x, y, phase, k1=2, k2=3):
    a = math.sin(2 * math.pi * (k1 * x / 64.0 + 0.5 * math.sin(2 * math.pi * y / 64.0) + phase))
    b = math.sin(2 * math.pi * (k2 * y / 64.0 + 0.4 * math.sin(2 * math.pi * x / 64.0 * 2) - phase))
    return a, b


def water(frame, frames, deep=False):
    c = _new()
    base = (34, 70, 132) if not deep else (20, 44, 104)
    tex = noise(81 if not deep else 84, 16)
    phase = frame / float(frames)

    def f(x, y):
        a, b = _waves(x, y, phase)
        n = tex[(int(y) % 64) * 64 + int(x) % 64]
        k = 1.0 + 0.10 * a + 0.08 * b + 0.18 * (n - 0.5)
        col = tone(base, k)
        crest = clamp((a * b - 0.55) * 4)
        col = mix(col, (190, 226, 246), crest * 0.55)
        return col + (1.0,)
    c.shade(f)
    if deep:
        for i in range(5):
            bx = 8 + hash2(i, 0, 85) * 48
            by = (8 + hash2(i, 1, 85) * 48 - phase * 64) % 64
            c.fill(circle(bx, by, 1.6 + hash2(i, 2, 85)), (200, 230, 255, 0.55))
            c.fill(circle(bx - 0.5, by - 0.5, 0.6), (255, 255, 255, 0.8))
    return c


def ice():
    c = _new()
    base = (176, 214, 232)
    tex = noise(87, 32)

    def f(x, y):
        k = 1.0 + 0.10 * (tex[(int(y) % 64) * 64 + int(x) % 64] - 0.5) * 2
        sheen = clamp(1 - abs(((x - y) % 64) - 20) / 10.0)
        return mix(tone(base, k), (250, 254, 255), 0.45 * sheen) + (1.0,)
    c.shade(f)
    for pts in ([(6, 18), (18, 24), (26, 20), (34, 30)], [(18, 24), (20, 38), (30, 46)],
                [(40, 8), (46, 22), (58, 26)], [(44, 44), (52, 52), (60, 50)]):
        c.fill(polyline(pts, 0.6), (96, 140, 170, 0.8))
        c.fill(polyline([(x + 0.8, y + 0.8) for x, y in pts], 0.5), (240, 250, 255, 0.7))
    return c


def lava(frame, frames, wall=False):
    c = _new()
    crust = noise(95, 16)
    flow = noise(96, 8)
    phase = frame / float(frames)

    def f(x, y):
        i = (int(y) % 64) * 64 + int(x) % 64
        if wall:
            j = (int(y - phase * 64) % 64) * 64 + int(x) % 64
            heat = 0.55 + 0.45 * math.sin(2 * math.pi * (x / 16.0 + flow[j] * 0.6))
        else:
            heat = 0.5 + 0.5 * math.sin(2 * math.pi * (flow[i] * 1.5 + phase))
        crusted = clamp((crust[i] - 0.56) * 9)
        hot = mix((196, 40, 12), (255, 214, 92), heat)
        rock = tone((52, 34, 30), 0.9 + 0.3 * crust[i])
        return mix(hot, rock, crusted) + (1.0,)
    c.shade(f)
    if wall:
        # Rock ribs the lava pours down between.
        for x in (4, 36):
            draw(c, box(x, -4, x + 8, 68, 3), (58, 40, 36), shadow=0.3, rim=0.5)
    return c


def air():
    c = _new()

    def f(x, y):
        return mix((132, 184, 232), (196, 224, 248), y / 64.0) + (1.0,)
    c.shade(f)
    puff = union(circle(18, 22, 7), circle(26, 18, 8), circle(34, 22, 6))
    c.fill(puff, (255, 255, 255, 0.55), soft=4)
    puff = union(circle(40, 44, 6), circle(48, 41, 7), circle(54, 45, 5))
    c.fill(puff, (255, 255, 255, 0.45), soft=4)
    return c


def cloud():
    c = _new()
    tex = noise(97, 16)

    def f(x, y):
        n = tex[(int(y) % 64) * 64 + int(x) % 64]
        k = 0.75 + 0.5 * n - 0.15 * (x + y) / 128.0
        return mix((120, 124, 136), (236, 238, 242), clamp(k - 0.3)) + (1.0,)
    c.shade(f)
    return c


# --- drawbridges ---------------------------------------------------------------

def drawbridge(vertical, open_):
    c = water(0, WATER_FRAMES)
    if open_:
        # The lowered bridge: planks across the moat, rails along it.
        if vertical:
            deck = box(10, -2, 54, 66)
        else:
            deck = box(-2, 10, 66, 54)
        draw(c, deck, (120, 82, 50), shadow=0.45, rim=0.3)
        for i in range(1, 8):
            t = i * 8
            if vertical:
                c.fill(segment(11, t, 53, t, 0.6), OUTLINE + (0.7,))
            else:
                c.fill(segment(t, 11, t, 53, 0.6), OUTLINE + (0.7,))
        for off in (13, 51):
            rail = segment(off, 0, off, 64, 1.4) if vertical else segment(0, off, 64, off, 1.4)
            draw(c, rail, IRON, shadow=0.0, width=0.6)
    else:
        # The raised bridge: a heavy studded gate in the wall line.
        lo, hi = 8, 56
        gate = box(lo, -2, hi, 66) if vertical else box(-2, lo, 66, hi)
        draw(c, gate, (104, 70, 42), shadow=0.5, rim=0.35)
        for i in range(4):
            for j in range(6):
                if vertical:
                    x, y = lo + 8 + i * 10.5, 5 + j * 10.5
                else:
                    x, y = 5 + j * 10.5, lo + 8 + i * 10.5
                draw(c, circle(x, y, 1.6), (150, 150, 160), shadow=0.15, width=0.5)
        for t in (20, 44):
            band = box(lo, t - 2.5, hi, t + 2.5) if vertical else box(t - 2.5, lo, t + 2.5, hi)
            draw(c, band, IRON, shadow=0.0, width=0.8)
    return c


# --- the module's table -----------------------------------------------------------

def _table():
    t = {
        "stone": stone,
        "floor of a room": lambda: floor_tile(True),
        "dark part of a room": dark_part,
        "corridor": lambda: corridor_tile(False),
        "lit corridor": lambda: corridor_tile(True),
        "unexplored": unexplored,
        "nothing": nothing,
        "no door": lambda: doorway(False),
        "vertical open door": lambda: door(True, "open"),
        "horizontal open door": lambda: door(False, "open"),
        "vertical closed door": lambda: door(True, "closed"),
        "horizontal closed door": lambda: door(False, "closed"),
        "iron bars": iron_bars,
        "tree": tree,
        "pool": lambda: [water(f, WATER_FRAMES) for f in range(WATER_FRAMES)],
        "water": lambda: [water(f, WATER_FRAMES, deep=True) for f in range(WATER_FRAMES)],
        "ice": ice,
        "molten lava": lambda: [lava(f, LAVA_FRAMES) for f in range(LAVA_FRAMES)],
        "wall of lava": lambda: [lava(f, LAVA_FRAMES, wall=True) for f in range(LAVA_FRAMES)],
        "air": air,
        "cloud": cloud,
        "vertical open drawbridge": lambda: drawbridge(True, True),
        "horizontal open drawbridge": lambda: drawbridge(False, True),
        "vertical closed drawbridge": lambda: drawbridge(True, False),
        "horizontal closed drawbridge": lambda: drawbridge(False, False),
    }

    def engraved(fn):
        def f():
            c = fn()
            engraving(c)
            return c
        return f
    t["engraving in a room"] = engraved(lambda: floor_tile(True))
    t["engraving in a corridor"] = engraved(lambda: corridor_tile(False))
    for style in ground.STYLES:
        for join in ground.JOINS:
            t["%s walls %s" % (style, join)] = (lambda s, j: lambda: wall_tile(s, j))(style, join)
    return t


def sprites(tiles):
    table = _table()
    out = {}
    for tile in tiles:
        if tile.section == "other" and tile.name in table and tile.key not in out:
            out[tile.key] = table[tile.name]()
    return out
