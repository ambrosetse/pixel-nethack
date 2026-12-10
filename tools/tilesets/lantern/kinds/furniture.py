"""Dungeon furniture, each standing on a plinth (a slab between the lit
and the dark floor's tones, so it suits either room): stairs and ladders
(plain and branch), altars of each alignment, the grave, the throne, the
sink and the fountain. Altars, the sink and the fountain have animation
frames.

Where the terrain animator draws over a piece (see
godot/scripts/game/terrain_animator.gd), the picture is laid out to meet
it, in fractions of the tile: the fountain's spout at (0.5, 0.35) and its
basin centred at (0.5, 0.62); the altar's candle at (0.5, 0.18); the
sink's tap at (0.5, 0.3)."""

import dungeon
from palette import INK, c, shift
from shapes import bevel, ellipse, rect, shade_round
from sprite import Sprite, hash2, outline

ALTAR_FRAMES = 2
SINK_FRAMES = 2
FOUNTAIN_FRAMES = 4


def _floor():
    return dungeon.plinth(dungeon.new_tile())


def _shadow(s, cx, cy, rx, ry):
    """A soft-edged contact shadow on the floor: the floor one level
    darker, two at its core."""
    for x, y in ellipse(cx, cy, rx, ry):
        v = s.get(x, y)
        if v is not None:
            s.set(x, y, shift(v, -1))
    for x, y in ellipse(cx, cy, rx - 2, max(1, ry - 1)):
        v = s.get(x, y)
        if v is not None:
            s.set(x, y, shift(v, -1))


# --- stairs and ladders ---------------------------------------------------------

def _branch_mark(s):
    """A blue pennant on a pole at the top right: this way is a branch."""
    pennant = Sprite.from_grid([
        "g.....",
        "wbbb..",
        "wbbbbb",
        "wbbb..",
        "w.....",
        "w.....",
        "w.....",
        "w.....",
        "w.....",
    ], {"g": ("gold", 3), "w": ("earth", 3), "b": ("water", 3)})
    pennant.set(2, 1, c("water", 4))
    s.paste(outline(pennant), 23, 1)


def stairs(up, branch=False):
    s = _floor()
    if up:
        # Steps rising away from the viewer, each tread lit, each riser
        # in shade; the top step brightest.
        _shadow(s, 16, 28, 13, 3)
        steps = Sprite()
        for i in range(5):
            y0 = 22 - i * 5
            x0, x1 = 4 + i, 28 - i
            for x in range(x0, x1):
                steps.set(x, y0, c("stone", 4 + (i > 2)))           # tread edge
                steps.set(x, y0 + 1, c("stone", 4))
                for y in range(y0 + 2, y0 + 5):
                    steps.set(x, y, c("stone", 2 if i < 4 else 3))      # riser
                steps.set(x, y0 + 4, c("stone", 1))
            steps.set(x0, y0 + 2, c("stone", 3))
            # the riser's joints, staggered step to step, and the tread
            # worn pale in the middle where feet fall
            for jx in range(x0 + 3 + (i % 2) * 3, x1 - 2, 7):
                steps.set(jx, y0 + 2, c("stone", 1))
                steps.set(jx, y0 + 3, c("stone", 1))
            for x in range(13 + i // 2, 19 - i // 2):
                steps.set(x, y0 + 1, c("stone", 5))
            if i < 4:
                steps.set(x1 - 2, y0, c("stone", 3))     # a chipped edge
        for x in range(9, 23):
            steps.set(x, 26, c("stone", 2))
            steps.set(x, 27, c("stone", 1))
        dungeon.weather(steps, seed=1)
        s.paste(outline(steps))
        arrow = Sprite.from_grid(["..w..", ".www.", "ww.ww"], {"w": ("gold", 3)})
        s.paste(outline(arrow), 14, 2)
    else:
        # An opening in the floor, steps going down into the dark.
        hole = rect(5, 6, 27, 28)
        for x, y in hole:
            s.set(x, y, INK)
        for i in range(5):
            y0 = 7 + i * 4
            for x in range(6 + i, 26 - i):
                lv = 4 - i
                if lv >= 0:
                    s.set(x, y0, c("stone", lv + 1 if lv < 4 else 5))
                    s.set(x, y0 + 1, c("stone", max(0, lv)))
                    if lv >= 1:
                        s.set(x, y0 + 2, c("stone", lv - 1))
        for y in range(7, 27):          # the stairwell's left wall, in shade
            for x in range(5, 5 + max(0, (y - 5) // 4)):
                s.set(x, y, c("stone", 1 if (x + y) % 3 else 0))
        rim = rect(4, 5, 28, 29) - rect(5, 6, 27, 28)
        for x, y in rim:
            s.set(x, y, c("stone", 5 if (y == 5 or x == 4) else 2))
        for x in range(6, 27, 5):       # the rim's stones
            s.set(x, 5, c("stone", 3))
        for x in range(5, 28):
            s.set(x, 29, c("stone", 2))
        arrow = Sprite.from_grid(["ww.ww", ".www.", "..w.."], {"w": ("gold", 3)})
        s.paste(outline(arrow), 14, 27)
    if branch:
        _branch_mark(s)
    return s


def ladder(up, branch=False):
    s = _floor()
    if up:
        # The ladder rises to a lit hole in the ceiling above the tile.
        _shadow(s, 16, 29, 10, 2)
        hole = ellipse(16, 4, 9, 3.5)
        for x, y in hole:
            s.set(x, y, c("gold", 3) if y >= 3 else c("white", 0))
        for x, y in ellipse(16, 4, 10, 4.5) - hole:
            s.set(x, y, c("stone", 1))
        y_top, y_bot = 4, 29
    else:
        hole = ellipse(16, 17, 11, 11)
        for x, y in hole:
            s.set(x, y, INK)
        for x, y in ellipse(16, 17, 12, 12) - hole:
            s.set(x, y, c("stone", 5 if y < 17 else 2))
        y_top, y_bot = 3, 22
    lad = Sprite()
    for y in range(y_top, y_bot):
        for x, lv in ((9, 4), (10, 3), (21, 4), (22, 2)):
            lad.set(x, y, c("earth", lv))
    for y in range(y_top + 3, y_bot - 1, 4):
        for x in range(11, 21):
            lad.set(x, y, c("earth", 4))
            lad.set(x, y + 1, c("earth", 2))
    if not up:                       # the far rungs fade into the hole
        for y in range(16, y_bot):
            for x in range(9, 23):
                v = lad.get(x, y)
                if v is not None:
                    lad.set(x, y, shift(v, -2))
    s.paste(outline(lad))
    if branch:
        _branch_mark(s)
    return s


# --- altars ---------------------------------------------------------------------

ALTAR_CLOTH = {
    "lawful": ("white", "gold"), "neutral": ("stone", "stone"), "chaotic": ("blood", "fire"),
    "unaligned": (None, None), "other": ("magic", "magic"),
}

CANDLE_FLAMES = [
    ["..f..", ".fhf.", ".fhf.", "..f.."],
    ["..f..", "..f..", ".fhf.", ".fhf."],
]


def altar(alignment, frame):
    """A stone altar block lit from the top left, a cloth of its
    alignment's colour on top and a candle in the middle whose flame
    flickers."""
    s = _floor()
    _shadow(s, 16, 27, 14, 3)
    a = Sprite()
    top = rect(4, 11, 28, 17)
    front = rect(5, 17, 27, 27)
    for x, y in top:
        a.set(x, y, c("stone", 5))
    for x, y in front:
        a.set(x, y, c("stone", 3))
    for x in range(5, 27):
        a.set(x, 17, c("stone", 2))
        a.set(x, 26, c("stone", 1))
    for y in range(17, 27):
        a.set(5, y, c("stone", 4))
        a.set(26, y, c("stone", 2))
    for x in range(4, 28):
        a.set(x, 11, c("stone", 6))
    # carved panel on the front
    for x in range(10, 22):
        a.set(x, 19, c("stone", 2))
        a.set(x, 24, c("stone", 4))
    for y in range(19, 25):
        a.set(10, y, c("stone", 2))
        a.set(21, y, c("stone", 4))
    dungeon.weather(a, seed=2)
    for x, y in ((6, 13), (7, 14), (25, 20), (24, 21), (24, 22)):     # old chips
        a.set(x, y, c("stone", 2))
    cloth, trim = ALTAR_CLOTH[alignment]
    if cloth:
        lv_hi = 0 if cloth == "white" else 2
        for y in range(11, 22):
            for x in range(8, 24):
                if y < 17 or 11 <= x < 21:
                    lv = lv_hi if cloth == "white" else (lv_hi if y < 17 else lv_hi - 1)
                    if cloth != "white" and y >= 17 and x in (13, 18):
                        lv -= 1                 # the hanging cloth's folds
                    elif cloth != "white" and y < 17 and x == 9:
                        lv += 1                 # its lit edge
                    a.set(x, y, c(cloth, lv))
        for x in range(11, 21):
            a.set(x, 21, c(trim, 2 if trim != "stone" else 5))
        for y in range(12, 21):
            a.set(8 if y < 17 else 11, y, c(trim, 2 if trim != "stone" else 5))
        if cloth == "white":
            for y in range(17, 21):
                for x in range(11, 21):
                    a.set(x, y, c("stone", 6))
    # the candle, its wick at (16, 7)
    for y in range(8, 13):
        a.set(15, y, c("white", 0))
        a.set(16, y, c("stone", 6))
    a.set(15, 12, c("stone", 5))
    a.set(16, 12, c("stone", 4))
    s.paste(outline(a))
    flame = Sprite.from_grid(CANDLE_FLAMES[frame % len(CANDLE_FLAMES)], {"f": ("fire", 4), "h": ("fire", 5)})
    s.paste(flame, 13, 3)
    s.set(16, 7, c("stone", 0))
    return s


# --- grave, throne, sink, fountain ---------------------------------------------------

GRAVE = [
    "....aaaaaa....",
    "...abbbbbbc...",
    "..abbbbbbbbc..",
    "..abbbddbbbc..",
    "..abbddddbbc..",
    "..abbbddbbbc..",
    "..abbbddbbbc..",
    "..abbbbbbbbc..",
    "..abbbbbbbbc..",
    "..abbbbbbbbc..",
    "..accccccccc..",
]


def grave():
    s = _floor()
    # The mound of earth, then the headstone at its head.
    mound = ellipse(16, 23, 9, 6)
    shade_round(s, mound, "earth", (1, 3))
    for i in range(6):
        x = 9 + int(hash2(i, 0, 5) * 14)
        y = 19 + int(hash2(i, 1, 5) * 8)
        if (x, y) in mound:
            s.set(x, y, c("moss", 2))
    for x, y in mound:                  # clods in the turned earth
        if hash2(x, y, 7) < 0.1:
            s.set(x, y, c("earth", 0 if y > 23 else 4))
    stone = Sprite.from_grid(GRAVE, {"a": ("stone", 6), "b": ("stone", 4), "c": ("stone", 2), "d": ("stone", 2)})
    dungeon.weather(stone, seed=3)
    for x, y in ((9, 7), (10, 8), (10, 9)):     # a crack down its face
        stone.set(x, y, c("stone", 2))
    for x, y in ((3, 10), (4, 10), (3, 9), (10, 10)):  # lichen at its foot
        stone.set(x, y, c("moss", 2 if y == 10 else 3))
    s.paste(outline(stone), 9, 4)
    return s


THRONE = [
    "......gg......",
    ".....gGGg.....",
    "....grrrrg....",
    "....grRrrg....",
    "....grRrrg....",
    "....grRrrg....",
    "....grrrrg....",
    "....grrrrg....",
    "ggggggggggggg.",
    "gGGGGGGGGGGGg.",
    "grRRRRRRRRRrg.",
    "grrrrrrrrrrrg.",
    "ggggggggggggg.",
    "gdg.......gdg.",
    "gdg.......gdg.",
    "gdg.......gdg.",
    "ddd.......ddd.",
]


def throne():
    s = _floor()
    _shadow(s, 16, 28, 12, 3)
    t = Sprite.from_grid(THRONE, {"g": ("gold", 2), "G": ("gold", 3), "r": ("blood", 1), "R": ("blood", 2),
                                  "d": ("gold", 0)})
    for x, y in ((5, 9), (1, 9), (11, 9), (5, 1)):     # polished gold catches the light
        t.set(x, y, c("gold", 3) if (x, y) != (5, 1) else c("white", 0))
    for x in range(2, 11, 4):           # studs along the seat
        t.set(x, 11, c("gold", 3))
    for y in (3, 5):                    # the back's quilting
        t.set(7, y, c("blood", 0))
    s.paste(outline(t), 9, 9)
    s.set(15, 9, c("blood", 3))
    return s


SINK = [
"........ttt.........",
"........tTt.........",
"........ttt.........",
"........ttt.........",
"..ssssssssssssssss..",
".sSSSSSSSSSSSSSSSSs.",
"sSSwwwwwwwwwwwwwwSSs",
"sSwwwwwwwwwwwwwwwwSs",
"sSwWwwwwwwwwwwwwwwSs",
"sSwwwwwwwwwwwwwwwwSs",
".sSSwwwwwwwwwwwwSSs.",
"..ssSSSSSSSSSSSSss..",
"....sssssssssssss...",
"......sSSSSSs.......",
"......sSSSSss.......",
"......sSSSSss.......",
"......sSSSSss.......",
".....ssssssssss.....",
]


def sink(frame):
    """A basin on two legs, its tap at (16, 9): the client draws the drip,
    and the water in the basin stirs between the frames."""
    s = _floor()
    _shadow(s, 16, 28, 9, 2)
    sk = Sprite.from_grid(SINK, {"t": ("stone", 4), "T": ("stone", 6), "s": ("stone", 3), "S": ("stone", 5),
                                 "w": ("water", 2), "W": ("water", 4)})
    for x, y in ((7, 8), (8, 8), (9, 9), (12, 9)) if frame else ((9, 8), (10, 8), (5, 9), (13, 7)):
        sk.set(x, y, c("water", 3))
    dungeon.weather(sk, seed=4)
    s.paste(outline(sk), 6, 7)
    return s


def fountain(frame):
    """A round stone basin centred at (16, 20), water in it, and a short
    column with a spout at (16, 11). The water's light rings move out
    through the frames."""
    s = _floor()
    _shadow(s, 16, 26, 13, 3)
    f = Sprite()
    rim = ellipse(16, 20, 13, 7.5)
    for x, y in rim:
        f.set(x, y, c("stone", 4))
    bevel(f, rim, 2, -2)
    pool = ellipse(16, 19.5, 10.5, 5)
    for x, y in pool:
        f.set(x, y, c("water", 2 if y > 18 else 1))
    # ripples: a ring moving out from the column, by frame
    r = 3 + frame * 2
    for x, y in ellipse(16, 20, r + 1, (r + 1) / 2.0) - ellipse(16, 20, r, r / 2.0):
        if (x, y) in pool:
            f.set(x, y, c("water", 3 + (frame < 2)))
    # the column and its spout
    for y in range(11, 21):
        f.set(14, y, c("stone", 5))
        f.set(15, y, c("stone", 4))
        f.set(16, y, c("stone", 4))
        f.set(17, y, c("stone", 2))
    for x in range(13, 19):
        f.set(x, 11, c("stone", 6))
        f.set(x, 12, c("stone", 3))
    f.set(16, 10, c("water", 4))
    f.set(15, 10, c("water", 5))
    for y in range(13, 19):         # water running down the column
        if (y + frame) % 3 == 0:
            f.set(15, y, c("water", 4))
    for y in (15, 16):              # a carved band round the column
        for x in range(14, 18):
            f.set(x, y, c("stone", 6 if x == 14 else 3 if x < 17 else 1))
    dungeon.weather(f, seed=5)
    for x, y in ((9 + frame, 17), (22 - frame, 21), (12, 22 - (frame % 2))):
        if (x, y) in pool:          # glints on the water
            f.set(x, y, c("water", 5))
    s.paste(outline(f))
    return s


def sprites(tiles):
    table = {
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
    for al in ALTAR_CLOTH:
        table["%s altar" % al] = (lambda a: lambda: [altar(a, f) for f in range(ALTAR_FRAMES)])(al)
    out = {}
    for tile in tiles:
        if tile.section == "other" and tile.name in table and tile.key not in out:
            out[tile.key] = table[tile.name]()
    return out
