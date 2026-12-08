"""Dungeon furniture, each on a lit room floor: stairs and ladders (plain
and branch), altars of each alignment, the grave, the throne, the sink
and the fountain. Altars, the sink and the fountain have animation
frames (candle flames, a drip, the fountain's water)."""

import math

import ground
from canvas import box, circle, clamp, ellipse, hash2, mix, polygon, ring, segment, union
from paint import OUTLINE, draw, glow, ground_shadow, tone

ALTAR_FRAMES = 2
SINK_FRAMES = 2
FOUNTAIN_FRAMES = 4
STONE = (150, 146, 140)


def _floor():
    c = ground.new_tile()
    ground.floor(c, True)
    return c


# --- stairs and ladders ---------------------------------------------------------

def _branch_flag(c):
    """A pennant on a pole in the top-right corner: this way leads to a
    branch of the dungeon."""
    draw(c, segment(52, 4, 52, 26, 1.0), (90, 66, 40), shadow=0.3, width=0.8)
    draw(c, polygon([(53, 5), (62, 9), (53, 13)]), (60, 110, 200), shadow=0.0, width=0.9)
    c.fill(circle(52, 4, 1.6), (230, 196, 90))


def stairs(up, branch=False):
    c = _floor()
    if up:
        # Steps rising away from the viewer, the top ones in the light.
        ground_shadow(c, 34, 56, 24, 4, 0.45)
        for i in range(5):
            y0 = 46 - i * 9
            inset = 6 + i * 2.5
            step = box(inset, y0, 64 - inset, y0 + 11, 1.5)
            draw(c, step, tone(STONE, 0.78 + i * 0.08), shadow=0.25 if i == 0 else 0.0, width=1.0, rim=0.6)
        draw(c, polygon([(32, 6), (39, 13), (25, 13)]), (236, 214, 150), shadow=0.2, width=0.9)
    else:
        # An opening with steps going down into the dark.
        hole = box(8, 8, 56, 56, 4)
        draw(c, hole.grow(2), tone(STONE, 0.9), shadow=0.35, rim=0.6)
        c.fill(hole, (14, 12, 16))
        for i in range(5):
            y0 = 10 + i * 9
            k = 1.0 - i * 0.18
            step = box(11 + i * 2, y0, 53 - i * 2, y0 + 6, 1)
            c.fill(step, tone(STONE, 0.4 + 0.6 * k) + (clamp(k + 0.1),))
            c.fill(box(11 + i * 2, y0, 53 - i * 2, y0 + 1.4), tone(STONE, 1.2) + (clamp(k),))
        draw(c, polygon([(32, 58), (39, 51), (25, 51)]), (236, 214, 150), shadow=0.2, width=0.9)
    if branch:
        _branch_flag(c)
    return c


def ladder(up, branch=False):
    c = _floor()
    wood = (150, 104, 60)
    if up:
        # A shaft of light from the hole above; the ladder rises into it.
        glow(c, 32, 12, 20, (255, 236, 180), 0.55, power=1.5)
        draw(c, ellipse(32, 10, 13, 6), (26, 22, 24), shadow=0.0, width=1.0, rim=0.0)
        c.fill(ellipse(32, 10, 10, 4), (250, 236, 196, 0.9))
        ground_shadow(c, 34, 58, 16, 3, 0.45)
        rails = (segment(22, 12, 20, 58, 1.8), segment(42, 12, 44, 58, 1.8))
    else:
        hole = box(14, 14, 50, 54, 5)
        draw(c, hole.grow(2), tone(STONE, 0.9), shadow=0.35)
        c.fill(hole, (12, 10, 14))
        rails = (segment(22, 6, 23, 46, 1.8), segment(42, 6, 41, 46, 1.8))
    for r in rails:
        draw(c, r, wood, shadow=0.0, width=1.0, rim=0.6)
    ys = range(18, 58, 8) if up else range(10, 46, 8)
    for y in ys:
        fade = 1.0 if up else clamp(1.2 - (y - 10) / 40.0)
        rung = segment(23, y, 41, y, 1.4)
        if fade >= 1.0:
            draw(c, rung, wood, shadow=0.0, width=0.9, rim=0.6)
        else:
            c.fill(rung, tone(wood, 0.5 + 0.5 * fade) + (fade,))
    if branch:
        _branch_flag(c)
    return c


# --- altars ----------------------------------------------------------------------

ALTARS = {
    # name: (stone, cloth, trim)
    "lawful altar": (STONE, (236, 232, 220), (214, 176, 70)),
    "neutral altar": (STONE, (96, 130, 92), (200, 200, 190)),
    "chaotic altar": (STONE, (40, 30, 34), (190, 36, 36)),
    "unaligned altar": ((60, 54, 62), None, (180, 40, 40)),
    "other altar": (STONE, (104, 70, 150), (214, 176, 70)),
}


def _flame(c, x, y, frame):
    lean = (-1.0, 1.0)[frame % 2]
    tall = (7.5, 6.0)[frame % 2]
    glow(c, x, y - 3, 9, (255, 200, 110), 0.35)
    c.fill(polygon([(x - 2.2, y), (x + lean, y - tall), (x + 2.2, y)]) | circle(x, y - 0.5, 2.2),
           (255, 170, 60))
    c.fill(circle(x, y - 1, 1.1), (255, 248, 200))


def altar(name, frame):
    c = _floor()
    stone, cloth, trim = ALTARS[name]
    ground_shadow(c, 34, 52, 26, 6, 0.5)
    front = box(10, 30, 54, 52, 2)
    draw(c, front, tone(stone, 0.8), shadow=0.0, rim=0.4)
    top = box(8, 18, 56, 34, 3)
    draw(c, top, stone, shadow=0.0, rim=0.6)
    if cloth is not None:
        draw(c, box(20, 17, 44, 47, 1.5), cloth, shadow=0.15, width=1.0, rim=0.4)
        c.fill(box(20, 41, 44, 43), trim)
        c.fill(box(20, 19, 44, 20.5), trim)
        sigil = {"lawful altar": "sun", "neutral altar": "leaf", "chaotic altar": "star",
                 "other altar": "eye"}[name]
        _sigil(c, sigil, 32, 31, trim)
    else:
        # The unaligned altar: bare black stone, a red sigil cut in it.
        for pts in ([(16, 24), (26, 30)], [(48, 22), (40, 32)], [(30, 44), (34, 50)]):
            c.fill(segment(pts[0][0], pts[0][1], pts[1][0], pts[1][1], 0.7), trim + (0.8,))
        _sigil(c, "star", 32, 26, trim)
    for x in (12, 52):
        draw(c, box(x - 2, 14, x + 2, 22, 1), (230, 222, 200), shadow=0.2, width=0.8)
        _flame(c, x, 14, frame if x == 12 else frame + 1)
    return c


def _sigil(c, kind, x, y, color):
    if kind == "sun":
        c.fill(circle(x, y, 3.5), color)
        for i in range(8):
            a = i * math.pi / 4
            c.fill(segment(x + math.cos(a) * 5, y + math.sin(a) * 5, x + math.cos(a) * 7.5,
                           y + math.sin(a) * 7.5, 0.8), color)
    elif kind == "leaf":
        c.fill(ellipse(x, y, 3.5, 6.5), color)
        c.fill(segment(x, y - 6, x, y + 7, 0.5), tone(color, 0.6))
    elif kind == "star":
        from canvas import star
        c.fill(star(x, y, 7, 3, 5), color)
    elif kind == "eye":
        c.fill(ellipse(x, y, 7, 3.6), color)
        c.fill(circle(x, y, 2.2), (40, 24, 60))


# --- grave, throne ---------------------------------------------------------------

def grave():
    c = _floor()
    ground_shadow(c, 34, 50, 22, 8, 0.45)
    draw(c, ellipse(32, 46, 20, 10), (96, 74, 52), shadow=0.0, rim=0.4)
    for i in range(6):
        x = 16 + hash2(i, 0, 55) * 32
        y = 42 + hash2(i, 1, 55) * 8
        c.fill(segment(x, y, x - 1, y - 3, 0.5), (96, 140, 70))
    stone = union(box(20, 18, 44, 46, 1), circle(32, 18, 12) & box(20, 4, 44, 20))
    draw(c, stone, (160, 158, 156), shadow=0.35, rim=0.6)
    c.fill(segment(32, 14, 32, 30, 1.0), (90, 88, 92))
    c.fill(segment(26, 20, 38, 20, 1.0), (90, 88, 92))
    c.fill(segment(24, 36, 40, 36, 0.6), (110, 108, 112))
    c.fill(segment(26, 40, 38, 40, 0.6), (110, 108, 112))
    return c


def throne():
    c = _floor()
    gold, red = (212, 168, 60), (164, 30, 40)
    ground_shadow(c, 34, 56, 22, 5, 0.5)
    back = union(box(16, 6, 48, 40, 3), circle(32, 8, 9))
    draw(c, back, gold, shadow=0.35, rim=0.6)
    draw(c, box(21, 12, 43, 38, 2), red, shadow=0.0, width=1.0)
    draw(c, box(12, 34, 52, 54, 3), gold, shadow=0.0, rim=0.6)
    draw(c, box(18, 36, 46, 48, 3), red, shadow=0.0, width=1.0)
    for x in (12, 52):
        draw(c, box(x - 4, 28, x + 4, 50, 2), gold, shadow=0.0, rim=0.6)
    draw(c, circle(32, 8, 3), (90, 160, 220), shadow=0.0, width=0.8)
    return c


# --- sink, fountain --------------------------------------------------------------

def sink(frame):
    c = _floor()
    metal = (170, 172, 180)
    ground_shadow(c, 34, 50, 22, 7, 0.45)
    draw(c, ellipse(32, 38, 22, 15), metal, shadow=0.0, rim=0.7)
    c.fill(ellipse(32, 40, 16, 10), (70, 80, 94))
    c.fill(ellipse(32, 41, 13, 7.5), (90, 124, 156))
    draw(c, box(28, 12, 36, 26, 2), metal, shadow=0.25, width=1.0)
    draw(c, box(30, 22, 34, 30, 1.5), metal, shadow=0.0, width=0.9)
    draw(c, box(22, 12, 42, 16, 2), metal, shadow=0.0, width=0.9)
    # The drip: forming at the tap, then falling.
    y = 32 if frame == 0 else 37
    c.fill(ellipse(32, y, 1.4, 2.0), (200, 230, 255, 0.95))
    if frame == 1:
        c.fill(ring(32, 41, 4, 0.5), (210, 236, 255, 0.6))
    return c


def fountain(frame, frames=FOUNTAIN_FRAMES):
    c = _floor()
    ground_shadow(c, 34, 52, 26, 8, 0.45)
    basin = ellipse(32, 38, 27, 18)
    draw(c, basin, STONE, shadow=0.0, rim=0.6)
    water = ellipse(32, 39, 21, 12.5)
    phase = frame / float(frames)

    def wcol(x, y, depth):
        r = math.hypot((x - 32) / 21.0, (y - 39) / 12.5)
        wave = math.sin(2 * math.pi * (r * 2.5 - phase))
        k = 1.0 + 0.12 * wave - 0.15 * (y - 30) / 20.0
        col = tone((54, 112, 176), k)
        return mix(col, (210, 236, 250), clamp((wave - 0.7) * 3) * 0.6)
    c.fill(water, wcol)
    draw(c, box(28, 18, 36, 40, 2), tone(STONE, 1.05), shadow=0.0, width=1.0, rim=0.5)
    draw(c, ellipse(32, 18, 7, 3.5), STONE, shadow=0.0, width=1.0)
    # Water thrown up from the spout, arcing down into the basin.
    for side in (-1, 1):
        pts = []
        for i in range(9):
            t = i / 8.0
            pts.append((32 + side * 16 * t, 16 - 12 * t + 26 * t * t))
        for a, b in zip(pts, pts[1:]):
            c.fill(segment(a[0], a[1], b[0], b[1], 1.2), (170, 214, 246, 0.8))
        for i in range(3):
            t = ((i / 3.0) + phase) % 1.0
            x = 32 + side * 16 * t
            y = 16 - 12 * t + 26 * t * t
            c.fill(circle(x, y, 1.5), (236, 248, 255, 0.95))
    c.fill(circle(32, 14, 2.5), (226, 244, 255, 0.9))
    return c


def _table():
    t = {
        "staircase up": lambda: stairs(True),
        "staircase down": lambda: stairs(False),
        "branch staircase up": lambda: stairs(True, True),
        "branch staircase down": lambda: stairs(False, True),
        "ladder up": lambda: ladder(True),
        "ladder down": lambda: ladder(False),
        "branch ladder up": lambda: ladder(True, True),
        "branch ladder down": lambda: ladder(False, True),
        "grave": grave,
        "throne": throne,
        "sink": lambda: [sink(f) for f in range(SINK_FRAMES)],
        "fountain": lambda: [fountain(f) for f in range(FOUNTAIN_FRAMES)],
    }
    for name in ALTARS:
        t[name] = (lambda n: lambda: [altar(n, f) for f in range(ALTAR_FRAMES)])(name)
    return t


def sprites(tiles):
    table = _table()
    out = {}
    for tile in tiles:
        if tile.section == "other" and tile.name in table and tile.key not in out:
            out[tile.key] = table[tile.name]()
    return out
