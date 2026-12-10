"""Traps, drawn on a clear ground so the square's own terrain shows under
them (the map draws a trap over its terrain). The magical traps and the
fire trap have animation frames; the fire trap's brazier sits where the
terrain animator draws its flames (foot at 0.78 of the tile)."""

import dungeon
import volume
from palette import INK, WHITE, c, ramp_of, shift
from shapes import bevel, disc, ellipse, line, polygon, polyline, rect, shade_round
from sprite import Sprite, hash2, hashi, outline

# The traps drawn as glyphs on the ground: lit by their own glow, not by the room.
GLOWING = ("teleportation trap", "level teleporter", "magic portal", "magic trap", "anti-magic field",
           "polymorph trap", "vibrating square")
SOLID_DEPTH = 3      # how far in from its outline a trap's solid part keeps rounding
MOTES = 3            # sparks rising off a glyph, per frame


def _rounded(f):
    """A solid trap lit as rounded solids (volume.py), at half strength
    over its drawn shading: each ramp's part on its own, so a plate, a
    jaw and a rock each turn to the light. Voids and glints are left."""
    pts = {p for p in f.opaque() if f.get(*p) not in (INK, WHITE)}
    parts = {}
    for p in pts:
        parts.setdefault(ramp_of(f.get(*p))[0], set()).add(p)
    for part in parts.values():
        for (x, y), k in volume.steps(part, SOLID_DEPTH, flat=1.3).items():
            if k:
                f.set(x, y, shift(f.get(x, y), max(-1, min(1, k))))


def _glow(f, frame, seed):
    """A glyph's light spilling onto the ground round it -- every other
    pixel next to the glyph in its ramp's darkest tone -- and motes of
    light rising off it, placed afresh each frame."""
    pts = f.opaque()
    spill = {}
    for x, y in pts:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in pts and (q[0] + q[1] + frame) % 2 == 0:
                spill[q] = ramp_of(f.get(x, y))[0]
    for (x, y), r in sorted(spill.items()):
        f.set(x, y, c(r, 0))
    for i in range(MOTES):
        mx, my = 6 + hashi(frame, i, seed) % 20, 4 + hashi(frame, i, seed + 1) % 22
        f.set(mx, my, WHITE)
        f.set(mx, my + 1, c("magic", 3))

MAGIC_FRAMES = 4
FIRE_FRAMES = 3


def _new():
    return Sprite()


def _plate(s, cx=16, cy=22, w=9, h=4):
    """A square pressure plate set into the dungeon."""
    m = rect(cx - w, cy - h, cx + w, cy + h)
    for x, y in m:
        s.set(x, y, c("stone", 3))
    bevel(s, m, 1, -2)
    for x in range(cx - w + 3, cx + w - 3):      # a groove round its middle
        s.set(x, cy - h + 3, c("stone", 2))
        s.set(x, cy + h - 3, c("stone", 4))
    for x, y in ((cx - w + 2, cy - h + 1), (cx + w - 3, cy - h + 1),
                 (cx - w + 2, cy + h - 2), (cx + w - 3, cy + h - 2)):
        s.set(x, y, c("stone", 5))              # rivets, each with its shadow
        s.set(x + 1, y + 1, c("stone", 1))
    for x in (cx - w + 2, cx + w - 3):
        s.set(x, cy, c("stone", 5))


def _rock(s, cx, cy, r, ramp="stone"):
    m = ellipse(cx, cy, r, r * 0.8)
    shade_round(s, m, ramp, (1, 5))


def arrow_trap():
    s = _new()
    _plate(s)
    for x in range(10, 23):
        s.set(x, 22, INK)
    a = _new()
    for x, y in line(7, 15, 22, 9):
        a.set(x, y, c("earth", 3))
    for x, y in line(7, 16, 22, 10):
        a.set(x, y, c("earth", 1))
    for x, y in polygon([(21, 6), (27, 8), (22, 13)]):
        a.set(x, y, c("stone", 5))
    a.set(22, 8, c("white", 0))
    for x, y in ((5, 14), (6, 14), (4, 15), (5, 16), (6, 17), (4, 17)):
        a.set(x, y, c("blood", 3))
    s.paste(outline(a))
    return s


def dart_trap():
    s = _new()
    _plate(s)
    for x in (11, 16, 21):
        s.set(x, 22, INK)
        s.set(x + 1, 22, INK)
    a = _new()
    for x, y in line(10, 14, 20, 9):
        a.set(x, y, c("stone", 4))
    for x, y in polygon([(19, 7), (25, 7), (21, 12)]):
        a.set(x, y, c("stone", 5))
    for x, y in polygon([(7, 13), (11, 12), (10, 17)]):
        a.set(x, y, c("moss", 3))
    s.paste(outline(a))
    return s


def falling_rock_trap():
    s = _new()
    r = _new()
    for (cx, cy, rr) in ((11, 23, 4), (20, 24, 5), (15, 18, 3), (24, 18, 2)):
        _rock(r, cx, cy, rr)
    for i in range(7):
        r.set(6 + int(hash2(i, 0, 3) * 20), 27 + int(hash2(i, 1, 3) * 3), c("stone", 3))
    s.paste(outline(r))
    # dust falling from above
    for i in range(6):
        s.set(9 + i * 3, 3 + (i * 5) % 9, c("stone", 5))
    return s


def squeaky_board():
    s = _new()
    b = _new()
    m = rect(5, 17, 27, 24)
    for x, y in m:
        b.set(x, y, c("earth", 3 if (y - 17) % 3 else 2))
    bevel(b, m, 1, -1)
    for x in (7, 24):
        b.set(x, 20, c("stone", 5))
    s.paste(outline(b))
    for x, y in polyline([(9, 12), (11, 10), (13, 12), (15, 10)]) | polyline([(17, 12), (19, 10), (21, 12), (23, 10)]):
        s.set(x, y, c("gold", 3))
    return s


def bear_trap():
    """Steel jaws sprung open round a pan, teeth inward, and a chain."""
    s = _new()
    t = _new()
    ring = ellipse(16, 19, 12, 7) - ellipse(16, 19, 10, 5)
    for x, y in ring:
        t.set(x, y, c("stone", 5 if y < 19 else 3))
    for i in range(7):
        x = 8 + i * 3
        for k in range(3):
            if 0 <= k:
                t.set(x, 14 + k, c("stone", 6 - k))
                t.set(x, 24 - k, c("stone", 4 - k))
        t.set(x + 1, 15, c("stone", 4))
        t.set(x + 1, 23, c("stone", 2))
    pan = ellipse(16, 19, 3.5, 2)
    for x, y in pan:
        t.set(x, y, c("stone", 2))
    t.set(15, 18, c("stone", 4))
    for x in range(4, 7):
        t.set(x, 19, c("stone", 3))
    s.paste(outline(t))
    for x, y in ((3, 21), (2, 23), (2, 25), (3, 27)):
        s.set(x, y, c("stone", 3))
        s.set(x + 1, y, c("stone", 1))
    return s


def land_mine():
    s = _new()
    m = _new()
    dome = ellipse(16, 21, 8, 5)
    shade_round(m, dome, "stone", (1, 4))
    for x, y in ellipse(16, 24, 9, 2):
        m.set(x, y, c("earth", 1))
    for x, y in ((16, 15), (16, 14), (12, 16), (20, 16)):
        m.set(x, y, c("stone", 5))
    m.set(16, 13, c("blood", 3))
    s.paste(outline(m))
    return s


def rolling_boulder_trap():
    s = _new()
    _plate(s, 16, 25, 7, 3)
    b = _new()
    _rock(b, 15, 13, 8)
    b.set(12, 10, c("stone", 6))
    s.paste(outline(b))
    for y in (9, 13, 17):
        for x in range(25, 30):
            s.set(x, y, c("stone", 4))
    return s


def _vent(s):
    m = ellipse(16, 24, 7, 3)
    for x, y in m:
        s.set(x, y, c("stone", 2))
    for x in range(10, 23, 3):
        s.set(x, 24, INK)
        s.set(x + 1, 24, INK)
    for x, y in ellipse(16, 24, 8, 4) - m:
        s.set(x, y, c("stone", 4 if y < 24 else 1))


def sleeping_gas_trap():
    s = _new()
    _vent(s)
    puff = _new()
    for cx, cy, r in ((13, 15, 4), (19, 13, 5), (16, 8, 3)):
        shade_round(puff, disc(cx, cy, r), "magic", (2, 4))
    s.paste(outline(puff))
    for x, y in ((12, 4), (22, 6)):
        s.set(x, y, c("magic", 4))
    return s


def rust_trap():
    s = _new()
    _vent(s)
    for x, y in ((12, 10), (16, 7), (20, 11), (14, 15), (19, 16), (17, 12)):
        s.set(x, y, c("water", 4))
        s.set(x, y + 1, c("water", 3))
    for x, y in ((9, 21), (23, 22), (13, 21)):
        s.set(x, y, c("fire", 2))
        s.set(x + 1, y, c("earth", 3))
    return s


def fire_trap(frame):
    """A brazier on three feet, its coals glowing; the flames are the
    terrain animator's, so here they are low and change between frames."""
    s = _new()
    b = _new()
    bowl = polygon([(7, 24), (25, 24), (22, 29), (10, 29)])
    for x, y in bowl:
        b.set(x, y, c("stone", 3))
    bevel(b, bowl, 1, -1)
    for x in range(7, 26):
        b.set(x, 24, c("stone", 5))
    for x, y in line(11, 29, 10, 31) | line(21, 29, 22, 31) | line(16, 29, 16, 31):
        b.set(x, y, c("stone", 2))
    s.paste(outline(b))
    coals = [(10, 23), (13, 22), (16, 23), (19, 22), (22, 23), (12, 23), (15, 22), (18, 23), (21, 23)]
    for i, (x, y) in enumerate(coals):
        s.set(x, y, c("fire", 3 + ((i + frame) % 3)))
    tongues = [[(12, 21), (12, 20), (16, 21), (16, 20), (16, 19), (20, 21)],
               [(13, 21), (16, 21), (16, 20), (19, 21), (19, 20)],
               [(11, 21), (15, 21), (15, 20), (15, 19), (20, 21), (20, 20)]][frame]
    for x, y in tongues:
        s.set(x, y, c("fire", 4 if y > 19 else 5))
    return s


def pit(spiked=False):
    s = _new()
    m = ellipse(16, 18, 13, 10)
    for x, y in m:
        s.set(x, y, INK)
    inner_wall = ellipse(16, 18, 13, 10) - ellipse(16, 20, 12, 8)
    for x, y in inner_wall:
        if y < 18:
            lv = 2 if y < 13 else 1
            if (y + x // 4) % 3 == 0:
                lv -= 1                         # the earth's strata
            elif hash2(x, y, 9) < 0.12:
                lv += 1                         # a stone in the wall
            s.set(x, y, c("earth", lv))
    for x, y in ((9, 10), (10, 11), (10, 12), (22, 9), (22, 10), (23, 11)):
        s.set(x, y, c("umber", 4))              # roots hanging in
    for x, y in ellipse(16, 18, 14, 11) - m:
        lv = 4 if y < 18 else 2
        if hash2(x, y, 11) < 0.2:
            lv -= 1                             # crumbling lip
        s.set(x, y, c("earth", lv))
    for x, y in ellipse(16, 18, 15, 12) - ellipse(16, 18, 14, 11):
        s.set(x, y, c("earth", 0))
    if spiked:
        for cx in (9, 14, 19, 24, 12, 21):
            base = 24 if cx in (9, 14, 19, 24) else 20
            for k in range(5):
                s.set(cx, base - k, c("stone", 5 if k > 2 else 3))
                if k < 2:
                    s.set(cx + 1, base - k, c("stone", 2))
    return s


def hole():
    s = _new()
    pts = [(5, 15), (9, 8), (16, 6), (24, 9), (28, 16), (25, 25), (16, 28), (8, 25)]
    m = polygon(pts)
    for x, y in m:
        s.set(x, y, INK)
    edge = polygon([(x + (1 if x > 16 else -1), y + (1 if y > 16 else -1)) for x, y in pts]) - m
    for x, y in edge:
        lv = 4 if y < 17 else 1
        if hash2(x, y, 13) < 0.25:
            lv += -1 if y < 17 else 1           # broken, jagged flags
        s.set(x, y, c("stone", lv))
    for x, y in polyline([(6, 16), (10, 11), (16, 9), (23, 11), (26, 16)]):
        if (x, y) in m:
            s.set(x, y, c("stone", 1))
    return s


def trap_door():
    s = _new()
    m = rect(6, 6, 26, 26)
    for x, y in m:
        lv = 3 if (x - 6) % 5 else 1
        if (x - 6) % 5 == 1:
            lv = 4                              # each plank's lit edge
        elif lv == 3 and hash2(x, y // 3, 15) < 0.12:
            lv = 2                              # grain
        s.set(x, y, c("earth", lv))
    bevel(s, m, 1, -1)
    for y in (10, 21):
        for x in range(6, 26):
            s.set(x, y, c("stone", 2))
    for x, y in ((8, 10), (23, 10), (8, 21), (23, 21)):
        s.set(x, y, c("stone", 5))
    for x, y in disc(16, 16, 2) - disc(16, 16, 1):
        s.set(x, y, c("gold", 2))
    s = outline(s)
    return s


def _glyph_circle(s, ramp, frame, r=11, spokes=6, lit=4):
    """A magic circle cut into the ground, its runes glowing in turn."""
    ring = disc(16, 17, r) - disc(16, 17, r - 1.5)
    for x, y in ring:
        s.set(x, y, c(ramp, 2))
    inner = disc(16, 17, r - 4) - disc(16, 17, r - 5.2)
    for x, y in inner:
        s.set(x, y, c(ramp, 1))
    # runes round the ring: one lit per frame step
    pts = [(16, 6), (25, 11), (25, 23), (16, 28), (7, 23), (7, 11)][:spokes]
    for i, (x, y) in enumerate(pts):
        lv = lit if (i + frame) % 3 == 0 else lit - 2
        s.set(x, y, c(ramp, lv))
        s.set(x + 1, y, c(ramp, lv - 1))
    return s


def teleportation_trap(frame):
    s = _new()
    _glyph_circle(s, "magic", frame)
    for x, y in polyline([(12, 17), (14, 13), (18, 13), (20, 17), (18, 21), (14, 21), (13, 18)]):
        s.set(x, y, c("magic", 3 if frame % 2 else 4))
    s.set(16, 17, c("white", 0))
    return s


def level_teleporter(frame):
    s = _new()
    _glyph_circle(s, "magic", frame, r=12)
    for k in range(3):
        y = 13 + k * 4
        for x in range(12 + k, 21 - k):
            s.set(x, y, c("magic", 3 + ((k + frame) % 2)))
    return s


def magic_portal(frame):
    s = _new()
    for x, y in ellipse(16, 17, 12, 12):
        dx, dy = x - 16, y - 17
        ring = (dx * dx + dy * dy) // 9
        lv = 4 - (ring + frame) % 4
        s.set(x, y, c("magic", lv) if (ring + frame) % 2 else c("water", lv))
    for x, y in ellipse(16, 17, 13, 13) - ellipse(16, 17, 12, 12):
        s.set(x, y, c("magic", 0))
    s.set(16, 17, c("white", 0))
    return s


def web():
    s = _new()
    w = c("stone", 6)
    for (x1, y1) in ((2, 2), (16, 1), (30, 3), (30, 16), (29, 30), (16, 30), (2, 29), (1, 16)):
        for x, y in line(16, 16, x1, y1):
            s.set(x, y, w)
    for r in (4, 8, 12):
        pts = [(16, 16 - r), (16 + r, 16 - r), (16 + r, 16), (16 + r, 16 + r), (16, 16 + r),
               (16 - r, 16 + r), (16 - r, 16), (16 - r, 16 - r), (16, 16 - r)]
        sag = [(x + (1 if x < 16 else -1 if x > 16 else 0), y + (1 if y < 16 else -1 if y > 16 else 0))
               for x, y in pts]
        for x, y in polyline(sag):
            s.set(x, y, c("stone", 5))
    return s


def statue_trap():
    s = _new()
    p = _new()
    base = rect(8, 22, 24, 28)
    for x, y in base:
        p.set(x, y, c("stone", 3))
    bevel(p, base, 2, -2)
    fig = ellipse(16, 13, 4, 4) | rect(12, 16, 20, 22) | rect(10, 17, 12, 21) | rect(20, 17, 22, 21)
    shade_round(p, fig, "stone", (2, 5))
    s.paste(outline(p))
    for x, y in polyline([(11, 26), (13, 24), (14, 27)]):
        s.set(x, y, c("stone", 1))
    return s


def magic_trap(frame):
    s = _new()
    _glyph_circle(s, "gold", frame, r=10, spokes=6, lit=3)
    star = [(16, 11), (16, 12), (16, 22), (16, 23), (11, 17), (12, 17), (20, 17), (21, 17),
            (16, 13), (16, 21), (13, 17), (19, 17), (15, 16), (17, 16), (15, 18), (17, 18), (16, 17)]
    for i, (x, y) in enumerate(star):
        s.set(x, y, c("gold", 3) if (i + frame) % 4 else c("white", 0))
    return s


def anti_magic_field(frame):
    s = _new()
    hexa = [(16, 5), (26, 11), (26, 23), (16, 29), (6, 23), (6, 11), (16, 5)]
    for x, y in polyline(hexa):
        s.set(x, y, c("water", 2))
    for x, y in polyline([(16, 9), (22, 13), (22, 21), (16, 25), (10, 21), (10, 13), (16, 9)]):
        s.set(x, y, c("water", 1 + (frame % 2)))
    for x, y in line(11, 12, 21, 22, 2):
        s.set(x, y, c("blood", 2))
    for i, (x, y) in enumerate(hexa[:-1]):
        s.set(x, y, c("water", 4 if (i + frame) % 3 == 0 else 3))
    return s


def polymorph_trap(frame):
    s = _new()
    ramps = ["moss", "magic", "fire", "water"]
    for i in range(4):
        rmp = ramps[(i + frame) % 4]
        r = 11 - i * 3
        for x, y in disc(16, 17, r) - disc(16, 17, r - 1.5):
            s.set(x, y, c(rmp, 3))
    s.set(16, 17, c("white", 0))
    return s


def vibrating_square(frame=0):
    s = _new()
    for x, y in rect(9, 10, 23, 24) - rect(11, 12, 21, 22):
        s.set(x, y, c("magic", 3))
    for x, y in rect(7, 8, 25, 26) - rect(8, 9, 24, 25):
        s.set(x, y, c("magic", 1))
    for x, y in rect(13, 14, 19, 20):
        s.set(x, y, c("gold", 3))
    return s


def trapped_door():
    """A standing door with a warning rune burnt into it."""
    s = _new()
    d = _new()
    leaf = rect(9, 5, 23, 29) | rect(10, 4, 22, 5) | rect(11, 3, 21, 4)
    for x, y in leaf:
        d.set(x, y, c("earth", 3 if (x - 9) % 5 else 1))
    bevel(d, leaf, 1, -1)
    for y in (9, 24):
        for x in range(9, 23):
            d.set(x, y, c("stone", 2))
    d.set(20, 17, c("gold", 3))
    for x, y in polyline([(13, 13), (16, 19), (19, 13)]) | polyline([(13, 19), (19, 19)]):
        d.set(x, y, c("blood", 3))
    s.paste(outline(d))
    return s


def trapped_chest():
    s = _new()
    ch = _new()
    box = rect(7, 14, 25, 26)
    for x, y in box:
        ch.set(x, y, c("earth", 3 if y > 17 else 4))
    bevel(ch, box, 1, -2)
    for x in range(7, 25):
        ch.set(x, 18, c("gold", 1))
    for y in range(14, 26):
        ch.set(10, y, c("gold", 2))
        ch.set(21, y, c("gold", 2))
    ch.fill(rect(15, 17, 18, 21), c("gold", 3))
    s.paste(outline(ch))
    for x, y in ((24, 10), (25, 9), (26, 11), (23, 8)):
        s.set(x, y, c("fire", 5))
    return s


def sprites(tiles):
    table = {
        "arrow trap": arrow_trap, "dart trap": dart_trap, "falling rock trap": falling_rock_trap,
        "squeaky board": squeaky_board, "bear trap": bear_trap, "land mine": land_mine,
        "rolling boulder trap": rolling_boulder_trap, "sleeping gas trap": sleeping_gas_trap,
        "rust trap": rust_trap, "fire trap": lambda: [fire_trap(f) for f in range(FIRE_FRAMES)],
        "pit": pit, "spiked pit": lambda: pit(True), "hole": hole, "trap door": trap_door,
        "teleportation trap": lambda: [teleportation_trap(f) for f in range(MAGIC_FRAMES)],
        "level teleporter": lambda: [level_teleporter(f) for f in range(MAGIC_FRAMES)],
        "magic portal": lambda: [magic_portal(f) for f in range(MAGIC_FRAMES)],
        "web": web, "statue trap": statue_trap,
        "magic trap": lambda: [magic_trap(f) for f in range(MAGIC_FRAMES)],
        "anti-magic field": lambda: [anti_magic_field(f) for f in range(MAGIC_FRAMES)],
        "polymorph trap": lambda: [polymorph_trap(f) for f in range(MAGIC_FRAMES)],
        "vibrating square": vibrating_square, "trapped door": trapped_door, "trapped chest": trapped_chest,
    }
    out = {}
    for tile in tiles:
        if tile.section == "other" and tile.name in table and tile.key not in out:
            v = table[tile.name]()
            for n, f in enumerate(v if isinstance(v, list) else [v]):
                if tile.name in GLOWING:
                    _glow(f, n, len(tile.name))
                else:
                    _rounded(f)
                    dungeon.weather(f, "stone", seed=7)
                    dungeon.weather(f, "earth", seed=8)
            out[tile.key] = v
    return out
