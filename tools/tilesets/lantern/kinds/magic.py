"""Rings, amulets, potions, scrolls, spellbooks and wands: the appearance
families, each one shape varied only by its appearance word.

  rings       a band in the ring's material and build; a gem word sets a
              stone of its own colour and cut in it
  amulets     a chain and a pendant of the shape the word names, each in
              its own stone
  potions     a flask of one of four shapes; the word gives the liquid's
              colour and its look (swirly, bubbly, smoky, cloudy, fizzy,
              effervescent, milky, murky, clear)
  scrolls     a rolled parchment; the label's letters are written on it
              as marks, so every label reads differently; "stamped" is a
              sealed letter and "unlabeled" a blank sheet
  spellbooks  a closed book; colour words colour the cover, other words
              give it its surface (ragged, mottled, plaid, checkered...);
              each takes a binding (bands, corners, a strap, a frame)
  wands       a rod in the wand's material, or of the shape its word
              names, with a surface and a tip of its own

Rings, amulets, potions, spellbooks and wands are shuffled in every game,
so each appearance differs from the rest of its family in more than a
shade: tools/test_lantern_objects.py holds every pair to a count of
pixels a player can tell apart at 1x.

Nothing here sees what the object really is, so two objects NetHack shows
alike can only be drawn alike, and an unidentified one gives nothing away.
"""

from palette import c, ramp
from shapes import disc, ellipse, polygon, rect
from sprite import Sprite
from wares import COLOURS, grid, look, place, seed


def _lv(name, level):
    n = len(ramp(name))
    return c(name, max(0, min(n - 1, level)))


# --- rings ------------------------------------------------------------------------------

# Each ring word: its band (ramp, level, thickness, surface) and its stone
# (ramp, level, cut, marking) or None. Rings are shuffled in every game, so
# no two differ only by a shade: each differs from every other in its
# band's metal or build, or in its stone's colour and cut.
RINGS = {
    "wooden": (("earth", 3, "thick", "grain"), None),
    "granite": (("stone", 3, "thick", "speckle"), None),
    "clay": (("fire", 2, "thick", "dents"), None),
    "coral": (("blood", 3, "thick", "knobs"), None),
    "ivory": (("skin", 3, "thick", None), None),
    "jade": (("moss", 2, "thick", "notch"), None),
    "bronze": (("gold", 1, "mid", "signet"), None),
    "iron": (("stone", 2, "thin", None), None),
    "steel": (("water", 2, "mid", "ridge"), None),
    "silver": (("stone", 5, "mid", "glint"), None),
    "gold": (("gold", 2, "mid", "glint"), None),
    "brass": (("gold", 1, "mid", "grooves"), None),
    "copper": (("fire", 2, "mid", "verdigris"), None),
    "twisted": (("stone", 4, "mid", "twist"), None),
    "wire": (("stone", 4, "thin", "coil"), None),
    "shiny": (("water", 4, "mid", "rays"), None),
    "engagement": (("gold", 3, "thin", None), ("white", 0, "solitaire", None)),
    "ruby": (("gold", 2, "mid", None), ("blood", 2, "square", None)),
    "sapphire": (("stone", 5, "mid", None), ("water", 1, "round", None)),
    "emerald": (("gold", 2, "mid", None), ("moss", 3, "oblong", None)),
    "agate": (("stone", 5, "mid", None), ("fire", 3, "oval", "stripes")),
    "topaz": (("stone", 5, "mid", None), ("gold", 3, "marquise", None)),
    "tiger eye": (("gold", 2, "mid", None), ("earth", 3, "dome", "eye")),
    "black onyx": (("stone", 5, "mid", None), ("stone", 0, "flat", "line")),
    "moonstone": (("stone", 5, "mid", None), ("water", 5, "dome", "glow")),
    "opal": (("gold", 2, "mid", None), ("skin", 3, "round", "flecks")),
    "pearl": (("gold", 3, "thin", None), ("stone", 6, "sphere", None)),
    "diamond": (("stone", 6, "mid", None), ("white", 0, "big", "rays")),
}

THICK = {"thin": 1.7, "mid": 2.5, "thick": 3.5}
RCX, RCY, RRX, RRY = 10.0, 13.0, 9.0, 5.5


def _band(s, ramp_name, lv, thick, surface):
    t = THICK[thick]
    outer = ellipse(RCX, RCY, RRX, RRY)
    inner = ellipse(RCX, RCY, RRX - t, max(1.0, RRY - t * 0.75))
    mask = outer - inner
    for x, y in mask:
        k = (x + 0.5 - RCX) / RRX + (y + 0.5 - RCY) / RRY
        d = 1 if k < -0.7 else 0 if k < 0.5 else -1
        if y + 0.5 < RCY and (x, y + 1) in inner:
            d -= 1          # the inside of the band's far side, in shade
        s.set(x, y, _lv(ramp_name, lv + d))
    pts = sorted(mask)
    if surface == "grain":
        for x, y in pts:
            if (x + 2 * y) % 5 == 0:
                s.set(x, y, _lv(ramp_name, lv - 2))
    elif surface == "speckle":
        for x, y in pts:
            if (x * 7 + y * 3) % 5 == 0:
                s.set(x, y, c("stone", 1 if (x + y) % 2 else 6))
    elif surface == "dents":
        for x, y in pts:
            if (x * 5 + y * 11) % 9 == 0:
                s.set(x, y, _lv(ramp_name, lv - 2))
    elif surface == "knobs":
        for x, y in pts:
            if (x + y) % 3 == 0 and y > RCY:
                s.set(x, y, _lv(ramp_name, lv - 2))
        for x in (3, 8, 13, 17):
            s.set(x, int(RCY - RRY), _lv(ramp_name, lv))
    elif surface == "notch":
        for x, y in pts:
            if x in (5, 10, 15):
                s.set(x, y, _lv(ramp_name, lv - 2))
    elif surface == "signet":
        for y in range(5, 10):
            for x in range(6, 15):
                edge = x in (6, 14) or y in (5, 9)
                s.set(x, y, _lv(ramp_name, lv - 1 if edge else lv + 1))
        for x, y in ((9, 7), (10, 6), (11, 7), (10, 8)):
            s.set(x, y, _lv(ramp_name, lv - 1))
    elif surface == "ridge":
        for x, y in pts:
            k = (x + 0.5 - RCX) / RRX
            if abs(((y + 0.5 - RCY) / RRY) ** 2 + k * k - 0.8) < 0.12:
                s.set(x, y, c("white", 0) if x < RCX else _lv(ramp_name, lv + 2))
    elif surface == "glint":
        for x, y in ((3, 11), (4, 10), (5, 9)):
            if (x, y) in mask:
                s.set(x, y, c("white", 0))
    elif surface == "grooves":
        for x, y in pts:
            if x % 3 == 0:
                s.set(x, y, _lv(ramp_name, lv - 2))
    elif surface == "verdigris":
        for x, y in pts:
            if (x * 3 + y * 5) % 7 == 0:
                s.set(x, y, c("moss", 3))
    elif surface == "twist":
        for x, y in pts:
            if (x + y) % 3 == 0:
                s.set(x, y, _lv(ramp_name, lv - 2))
            elif (x + y) % 3 == 1:
                s.set(x, y, _lv(ramp_name, lv + 2))
    elif surface == "rays":
        for x, y in ((0, 6), (1, 7), (19, 6), (18, 7), (10, 3), (10, 4), (2, 18), (18, 18)):
            s.set(x, y, c("white", 0))


def _stone(s, ramp_name, lv, cut, mark):
    cx, top = 10, 3
    shapes_ = {
        "square": rect(7, top + 1, 13, top + 6),
        "round": disc(10, top + 3.5, 3.2),
        "oblong": rect(5, top + 2, 15, top + 6),
        "oval": ellipse(10, top + 3.5, 4.5, 3),
        "marquise": polygon([(10, top - 2), (13.5, top + 3.5), (10, top + 8), (6.5, top + 3.5)]),
        "dome": ellipse(10, top + 4.5, 4.5, 3.5),
        "flat": rect(6, top + 2, 15, top + 7),
        "sphere": disc(10, top + 3, 3.6),
        "big": polygon([(6, top), (14, top), (16, top + 3), (10, top + 9), (4, top + 3)]),
        "solitaire": polygon([(8, top - 1), (12, top - 1), (13, top + 1), (10, top + 4), (7, top + 1)]),
    }
    m = shapes_[cut]
    # the setting: prongs of the band's colour under the stone
    for x, y in sorted(m):
        k = (x - cx) + (y - (top + 3))
        d = 1 if k < -2 else 0 if k < 2 else -1
        s.set(x, y, _lv(ramp_name, lv + d) if ramp_name != "white" else (c("white", 0) if d >= 0 else c("water", 5)))
    if cut == "solitaire":
        for x, y in ((8, top + 4), (12, top + 4), (9, top + 5), (11, top + 5)):
            s.set(x, y, c("gold", 3))
    if cut in ("big", "square", "marquise", "solitaire"):
        # facets: a lit table and a shaded pavilion line
        ys = sorted({y for _, y in m})
        mid = ys[len(ys) // 2]
        for x, y in sorted(m):
            if y == mid:
                s.set(x, y, _lv(ramp_name, lv - 1) if ramp_name != "white" else c("water", 4))
    if mark == "stripes":
        for x, y in sorted(m):
            if y % 2 == 0:
                s.set(x, y, c("stone", 6))
    elif mark == "eye":
        for x, y in sorted(m):
            if y == top + 4:
                s.set(x, y, c("gold", 3))
            elif y == top + 5:
                s.set(x, y, c("earth", 1))
    elif mark == "line":
        for x in range(7, 14):
            s.set(x, top + 4, c("stone", 4))
    elif mark == "glow":
        for x, y in ((10, top + 1), (5, top + 3), (15, top + 3), (10, top - 1)):
            s.set(x, y, c("white", 0))
    elif mark == "flecks":
        for (x, y), col in zip(((9, top + 2), (11, top + 3), (10, top + 5), (8, top + 4)),
                               (("moss", 4), ("water", 4), ("magic", 4), ("fire", 4))):
            s.set(x, y, c(*col))
    elif mark == "rays":
        for x, y in ((10, top - 2), (10, top - 3), (2, top + 1), (3, top + 2), (18, top + 1), (17, top + 2)):
            s.set(x, y, c("white", 0))
    if cut not in ("flat",):
        s.set(min(x for x, _ in m) + 1, min(y for _, y in m) + 1, c("white", 0))


def ring(word):
    s = Sprite(20, 20)
    band, stone = RINGS[word]
    _band(s, *band)
    if stone:
        _stone(s, *stone)
    return place(s, ground=26)


# --- amulets ----------------------------------------------------------------------------

def _chain(s):
    """A fine chain hanging in a loop to the pendant's bail at (16, 13)."""
    left = [(9, 2), (8, 3), (8, 4), (8, 5), (9, 6), (9, 7), (10, 8), (11, 9), (12, 10), (13, 11), (14, 12), (15, 13)]
    for i, (x, y) in enumerate(left):
        s.set(x, y, c("gold", 3 if i % 2 else 1))
        s.set(32 - x, y, c("gold", 2 if i % 2 else 1))
    for x in range(10, 23):
        s.set(x, 1, c("gold", (3 if x < 16 else 2) if x % 2 else 1))
    s.set(16, 13, c("gold", 3))
    s.set(16, 14, c("gold", 2))


def pendant_mask(word, cx, cy):
    r = 5
    if word == "circular":
        m = disc(cx, cy, r)
        return m - disc(cx, cy, 2.2)
    if word == "spherical":
        return disc(cx, cy, r)
    if word == "oval":
        return ellipse(cx, cy, 4, 6)
    if word == "triangular":
        return polygon([(cx, cy - 6), (cx + 6, cy + 5), (cx - 6, cy + 5)])
    if word == "pyramidal":
        return polygon([(cx, cy - 6), (cx + 6, cy + 4), (cx, cy + 6), (cx - 6, cy + 4)])
    if word == "square":
        return rect(cx - 5, cy - 5, cx + 5, cy + 5)
    if word == "concave":
        return disc(cx, cy, r) - disc(cx + 2, cy - 2, 3)
    if word == "hexagonal":
        return polygon([(cx - 3, cy - 5), (cx + 3, cy - 5), (cx + 6, cy), (cx + 3, cy + 5), (cx - 3, cy + 5), (cx - 6, cy)])
    if word == "octagonal":
        return polygon([(cx - 2, cy - 5), (cx + 2, cy - 5), (cx + 5, cy - 2), (cx + 5, cy + 2), (cx + 2, cy + 5),
                        (cx - 2, cy + 5), (cx - 5, cy + 2), (cx - 5, cy - 2)])
    if word == "perforated":
        m = disc(cx, cy, r + 0.5)
        for dx, dy in ((-2, -2), (2, -2), (-2, 2), (2, 2), (0, 0)):
            m.discard((cx + dx, cy + dy))
        return m
    if word == "cubical":
        return rect(cx - 4, cy - 4, cx + 5, cy + 5)
    return disc(cx, cy, r)


# Each pendant's material (ramp, top level). Amulets are shuffled in every
# game, so shapes that read alike at 1x are also cut from different stone.
PENDANTS = {
    "circular": ("gold", 3), "spherical": ("water", 5), "oval": ("blood", 3), "triangular": ("moss", 4),
    "pyramidal": ("skin", 3), "square": ("earth", 5), "concave": ("magic", 4), "hexagonal": ("fire", 4),
    "octagonal": ("stone", 6), "perforated": ("earth", 3), "cubical": ("stone", 5),
}


def amulet(word):
    s = Sprite()
    _chain(s)
    cx, cy = 16, 19
    if word == "Amulet of Yendor":
        m = disc(cx, cy, 6)
        for x, y in m:
            d = (x - cx + 1) + (y - cy + 1)
            s.set(x, y, c("gold", 3 if d < -3 else 2 if d < 2 else 1 if d < 6 else 0))
        for x, y in disc(cx, cy, 3):
            d = (x - cx) + (y - cy)
            s.set(x, y, c("magic", 4 if d < -1 else 3 if d < 1 else 2))
        s.set(cx - 1, cy - 2, c("white", 0))
        return place(s, ground=27)
    m = pendant_mask(word, cx, cy)
    xs = [p[0] for p in m]
    ys = [p[1] for p in m]
    x0, y0 = min(xs), min(ys)
    span = max(max(xs) - x0, max(ys) - y0) + 1
    pr, pl = PENDANTS.get(word, ("stone", 6))
    for x, y in m:
        k = ((x - x0) + (y - y0)) * 4 // (2 * span)
        s.set(x, y, _lv(pr, pl - k))
    if word == "cubical":
        for x in range(cx - 4, cx + 5):
            s.set(x, cy - 4, c("stone", 6))
        for y in range(cy - 4, cy + 5):
            s.set(cx + 4, y, c("stone", 2))
        s.set(cx, cy, c("stone", 3))
    if word == "pyramidal":
        for y in range(cy - 6, cy + 6):
            if (cx, y) in m:
                s.set(cx, y, c("stone", 3))
    if word == "concave":
        s.set(cx + 1, cy - 1, c("stone", 2))
    return place(s, ground=27)


# --- potions ----------------------------------------------------------------------------

FLASK = [
    ".....dc.....",      # cork
    ".....dc.....",
    "....6665....",      # lip and neck: glass
    ".....65.....",
    ".....64.....",
    "....6..5....",
    "...6....5...",
    "..6......4..",
    ".6........4.",
    "6..........4",
    "6..........3",
    "5..........3",
    ".5........3.",
    "..4......3..",
    "...443333...",
]

VIAL = [
    "....dc....",
    "....dc....",
    "...6665...",
    "...6..5...",
    "...6..5...",
    "..6....4..",
    "..6....4..",
    "..6....4..",
    "..6....3..",
    "..6....3..",
    "..5....3..",
    "..5....3..",
    "..5....3..",
    "..5....3..",
    "...4433...",
]

JAR = [
    "....dddc....",
    "...666665...",
    "..6......4..",
    ".6........4.",
    "6..........4",
    "6..........4",
    "6..........3",
    "6..........3",
    "5..........3",
    "5..........3",
    ".5444333333.",
]

CONE = [
    ".....dc.....",
    ".....dc.....",
    "....6665....",
    ".....65.....",
    ".....64.....",
    ".....64.....",
    "....6..4....",
    "....6..4....",
    "...6....4...",
    "...6....3...",
    "..6......3..",
    "..5......3..",
    ".5........3.",
    ".5........3.",
    "54443333333.",
]

# Each flask: its grid and its liquid's top row. Potions are shuffled in
# every game, so colours that sit close in the palette take different flasks.
FLASKS = {"round": (FLASK, 8), "vial": (VIAL, 5), "jar": (JAR, 4), "cone": (CONE, 8)}
POTION_FLASK = {
    "dark green": "vial", "black": "jar", "dark": "cone", "murky": "round",
    "pink": "vial", "yellow": "jar", "golden": "round",
    "puce": "cone", "brown": "jar", "purple-red": "vial", "fizzy": "round",
    "ruby": "round", "emerald": "cone", "bubbly": "round",
    "milky": "jar", "cloudy": "round", "smoky": "vial",
    "cyan": "jar", "sky blue": "cone", "brilliant blue": "vial",
    "magenta": "jar", "swirly": "round", "orange": "cone",
    "effervescent": "vial", "white": "cone", "clear": "round",
}

# The liquid's colour per word: (ramp, top level).
POTION_LIQUID = {
    "ruby": ("blood", 2), "pink": ("skin", 3), "orange": ("fire", 3), "yellow": ("gold", 3),
    "emerald": ("moss", 3), "dark green": ("moss", 1), "cyan": ("water", 4), "sky blue": ("water", 5),
    "brilliant blue": ("water", 3), "magenta": ("magic", 3), "purple-red": ("blood", 1), "puce": ("skin", 1),
    "milky": ("stone", 6), "swirly": ("magic", 4), "bubbly": ("moss", 4), "smoky": ("stone", 3),
    "cloudy": ("stone", 5), "effervescent": ("fire", 4), "black": ("stone", 0), "golden": ("gold", 2),
    "brown": ("earth", 3), "fizzy": ("fire", 1), "dark": ("magic", 0), "white": ("white", 0),
    "murky": ("moss", 2), "clear": ("water", 5),
}

# Marks over the liquid, in flask coordinates.
POTION_MARKS = {
    "swirly": ([(4, 10), (5, 11), (6, 11), (7, 10), (7, 9), (6, 9), (5, 10), (3, 11), (8, 12)], ("water", 4)),
    "bubbly": ([(3, 11), (7, 10), (5, 9), (6, 12), (8, 11), (4, 13)], ("moss", 2)),
    "fizzy": ([(3, 11), (7, 10), (5, 12), (8, 12), (6, 13)], ("white", 0)),
    "effervescent": ([(4, 11), (7, 10), (5, 6), (6, 4), (6, 12), (8, 12)], ("white", 0)),
    "smoky": ([(4, 6), (5, 7), (6, 6), (7, 7), (5, 5), (6, 5)], ("stone", 5)),
    "cloudy": ([(3, 10), (4, 10), (7, 11), (6, 12), (2, 11), (8, 10)], ("stone", 6)),
    "murky": ([(3, 11), (7, 10), (6, 12), (5, 9), (8, 12)], ("earth", 1)),
    "milky": ([(4, 10), (7, 11)], ("water", 5)),
    "clear": ([(4, 12), (7, 11), (5, 13), (8, 12)], ("water", 5)),
    "brilliant blue": ([(7, 11), (4, 12)], ("water", 5)),
    "purple-red": ([(3, 11), (6, 12), (8, 10), (5, 10)], ("magic", 2)),
    "puce": ([(4, 11), (7, 12)], ("magic", 1)),
    "golden": ([(7, 10), (5, 12), (3, 11), (8, 9), (6, 13), (4, 9)], ("white", 0)),
    "dark": ([(4, 11), (7, 10), (6, 13), (8, 12)], ("magic", 4)),
}


def potion(word):
    flask, surface = FLASKS[POTION_FLASK.get(word, "round")]
    f = grid(flask)
    s = f.copy()
    dy = 15 - f.h           # marks are placed for the round flask's 15 rows
    lr, ll = POTION_LIQUID.get(word, ("stone", 4))
    mid = f.w // 2
    if word != "clear":
        for y in range(surface, f.h - 1):
            row = [x for x in range(f.w) if f.get(x, y) is not None]
            for x in range(min(row) + 1, max(row)):
                d = 0 if x < mid - 1 else -1 if x < mid + 2 else -2
                d += -1 if y >= f.h - 3 else 0
                s.set(x, y, _lv(lr, ll + d))
        for x in range(1, f.w - 1):
            if f.get(x, surface) is None and s.get(x, surface) is not None:
                s.set(x, surface, _lv(lr, ll + 1) if lr != "white" else c("white", 0))
        if word == "murky":
            for y in range(f.h - 4, f.h - 1):
                row = [x for x in range(f.w) if f.get(x, y) is not None]
                for x in range(min(row) + 1, max(row)):
                    s.set(x, y, c("earth", 1 if (x + y) % 3 else 0))
        if word == "fizzy":
            for x in range(2, f.w - 2):
                if s.get(x, surface - 1) is None:
                    s.set(x, surface - 1, c("white", 0) if x % 2 else c("water", 5))
    pts, colour = POTION_MARKS.get(word, ([], None))
    sx = (f.w - 12) // 2
    for x, y in pts:
        x, y = x + sx, max(surface, y - dy)
        if 0 <= x < f.w and y < f.h - 1 and f.get(x, y) is None and s.get(x, y) is not None:
            s.set(x, y, c(*colour))
    # the glass glint, on the lit left wall
    for y in range(surface - 1, surface + 2):
        row = [x for x in range(f.w) if f.get(x, y) is not None]
        if row:
            s.set(min(row) + 1, y, c("white", 0))
    return place(s)


# --- scrolls ----------------------------------------------------------------------------

def _letter_marks(ch):
    """A letter as a 2x3 mark: a stable pattern of its code."""
    n = (ord(ch) * 37 + 11) % 63 + 1
    return [(i % 2, i // 2) for i in range(6) if n >> i & 1]


def scroll(word):
    s = Sprite(24, 14)
    paper = [("skin", 3), ("skin", 3), ("skin", 2), ("skin", 2), ("skin", 2), ("skin", 2), ("skin", 2),
             ("skin", 2), ("skin", 1)]
    # the sheet
    for y in range(3, 12):
        for x in range(3, 21):
            s.set(x, y, c(*paper[y - 3]))
    # the rolls at either end
    for x0 in (0, 20):
        for y in range(1, 14):
            for x in range(x0, x0 + 4):
                lv = 3 if x == x0 else 2 if x == x0 + 1 else 1
                if y == 1 or y == 13:
                    lv -= 1
                s.set(x, y, c("skin", max(0, lv)))
        s.set(x0 + 1, 2, c("white", 0) if x0 == 0 else c("skin", 3))
    if word == "unlabeled":
        return place(s)
    # the label: letter marks along two lines
    letters = [ch for ch in word.upper() if ch.isalnum() or ch == " "]
    x, y = 5, 5
    for ch in letters:
        if ch == " ":
            x += 2
            continue
        if x > 17:
            x, y = 5, y + 4
        if y > 9:
            break
        for dx, dy in _letter_marks(ch):
            s.set(x + dx, y + dy, c("earth", 1))
        x += 3
    h = seed(word)
    seal = [("blood", 2), ("magic", 2), ("water", 2), ("moss", 2), ("gold", 1)][h % 5]
    for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        s.set(17 + dx, 10 + dy, c(seal[0], seal[1] - (dx + dy) // 2 + 1))
    return place(s)


ENVELOPE = [
    "6666666666666666",
    "6W55666666665565",
    "65.55666666655.5",
    "65...556655...45",
    "65.....55.....45",
    "65............45",
    "65..........tu45",
    "65..........ts45",
    "5444444444444444",
]


def mail():
    return place(grid(ENVELOPE))


# --- spellbooks -------------------------------------------------------------------------

BOOK_COLOURS = dict(COLOURS)
BOOK_COLOURS.update({
    "parchment": ("skin", 3), "vellum": ("skin", 2), "ragged": ("earth", 3), "dog eared": ("earth", 4),
    "mottled": ("moss", 2), "stained": ("earth", 3), "cloth": ("water", 2), "leathery": ("earth", 2),
    "velvet": ("blood", 1), "plaid": ("blood", 2), "wrinkled": ("skin", 2), "dusty": ("stone", 4),
    "glittering": ("magic", 2), "shining": ("water", 4), "dull": ("stone", 3), "thin": ("fire", 2),
    "thick": ("earth", 1), "checkered": ("stone", 5), "plain": ("stone", 5), "paperback": ("water", 3),
    "papyrus": ("gold", 2), "white": ("stone", 6), "pink": ("skin", 3), "red": ("blood", 2),
    "turquoise": ("water", 4), "cyan": ("water", 5), "light blue": ("water", 4),
    "bronze": ("earth", 4), "copper": ("fire", 2), "silver": ("stone", 5), "gold": ("gold", 3),
})
BOOK_COLOURS.update({"pink": ("blood", 3), "violet": ("magic", 1), "shining": ("fire", 4)})

# Each book's binding: 0 gilt bands, 1 corner fittings, 2 a clasped strap,
# 3 a gilt frame. Spellbooks are shuffled in every game, so books whose
# covers sit close in the palette take different bindings.
BINDINGS = {
    "parchment": 0, "pink": 2, "magenta": 1, "violet": 2, "yellow": 0, "gold": 3, "leathery": 2,
    "thick": 1, "silver": 3, "turquoise": 1, "shining": 0, "dog eared": 0, "light brown": 2,
    "vellum": 1, "wrinkled": 2, "purple": 1, "glittering": 2, "ragged": 1, "stained": 2,
    "dark brown": 3, "orange": 3, "light green": 2, "dark green": 1, "bronze": 3,
}

EMBLEMS = [
    [(0, -2), (-1, -1), (0, -1), (1, -1), (-2, 0), (-1, 0), (1, 0), (2, 0), (-1, 1), (0, 1), (1, 1), (0, 2)],  # star
    [(0, -2), (-1, -1), (1, -1), (-2, 0), (2, 0), (-1, 1), (1, 1), (0, 2)],                                     # diamond
    [(0, -2), (0, -1), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (0, 1), (0, 2)],                               # cross
    [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)],                                     # ring
    [(-2, 0), (-1, -1), (0, -1), (1, -1), (2, 0), (-1, 1), (0, 1), (1, 1), (0, 0)],                             # eye
]


def spellbook(word):
    br, bl = BOOK_COLOURS.get(word, ("magic", 2))
    s = Sprite(20, 18)
    # pages (the right and bottom edge seen in three-quarter view)
    for y in range(3, 16):
        s.set(17, y, c("skin", 3 if y % 2 else 2))
        s.set(18, y + 1, c("skin", 2))
    for x in range(3, 18):
        s.set(x, 16, c("skin", 3 if x % 2 else 2))
        s.set(x + 1, 17, c("skin", 1))
    # the cover
    for y in range(1, 16):
        for x in range(1, 17):
            d = 1 if (x < 4 or y < 3) else (-1 if (x > 14 or y > 13) else 0)
            s.set(x, y, _lv(br, bl + d))
    # the spine
    for y in range(1, 16):
        s.set(1, y, _lv(br, bl - 1))
        s.set(2, y, _lv(br, bl + 1))
        s.set(3, y, _lv(br, bl - 1) if y % 4 == 0 else _lv(br, bl))
    if word in ("plaid", "checkered"):
        for y in range(2, 15):
            for x in range(4, 16):
                if word == "plaid" and (x % 4 == 0 or y % 4 == 0):
                    s.set(x, y, c("moss", 1))
                if word == "checkered" and ((x // 2) + (y // 2)) % 2:
                    s.set(x, y, c("stone", 1))
    if word in ("mottled", "stained", "dusty"):
        for y in range(2, 15):
            for x in range(4, 16):
                if (x * 7 + y * 3 + seed(word)) % 9 == 0:
                    s.set(x, y, _lv(br, bl - 2) if word != "dusty" else c("stone", 5))
    if word in ("ragged", "dog eared", "wrinkled"):
        s.set(16, 1, None)
        s.set(15, 1, None)
        s.set(16, 2, None)
        s.set(15, 2, c("skin", 3))
        s.set(16, 3, c("skin", 2))
        if word == "ragged":
            for x in (6, 10, 13):
                s.set(x, 15, None)
        if word == "wrinkled":
            for x, y in ((6, 5), (7, 6), (9, 9), (10, 10), (12, 7)):
                s.set(x, y, _lv(br, bl - 1))
    if word in ("glittering", "shining"):
        for x, y in ((6, 4), (12, 6), (9, 11), (14, 12), (5, 13)):
            s.set(x, y, c("white", 0))
    if word == "thin":
        for x in range(0, 20):
            s.set(x, 15, None)
            s.set(x, 16, None) if x > 1 else None
    if word == "papyrus":
        for y in range(2, 15, 2):
            for x in range(4, 16):
                s.set(x, y, c("gold", 1))
    if word not in ("plain", "paperback", "thin", "papyrus", "dull", "checkered", "plaid"):
        h = seed(word)
        em = EMBLEMS[h % len(EMBLEMS)]
        ink = c("gold", 3) if br not in ("gold",) else c("earth", 1)
        for dx, dy in em:
            s.set(10 + dx, 8 + dy, ink)
        band = BINDINGS.get(word, (h >> 4) % 4)
        if band == 0:
            for x in range(4, 17):
                s.set(x, 3, ink)
                s.set(x, 13, ink)
        elif band == 1:
            for x, y in ((15, 1), (16, 1), (16, 2), (15, 15), (16, 15), (16, 14),
                         (14, 1), (16, 3), (14, 15), (16, 13)):
                s.set(x, y, ink)
        elif band == 2:
            for x in range(12, 19):
                for y in (7, 8, 9):
                    s.set(x, y, c("earth", 1 if y != 7 else 2))
            for x, y in ((13, 7), (14, 7), (13, 9), (14, 9), (13, 8)):
                s.set(x, y, c("gold", 3))
        else:
            for x in range(4, 16):
                s.set(x, 2, ink)
                s.set(x, 14, ink)
            for y in range(2, 15):
                s.set(4, y, ink)
                s.set(15, y, ink)
    if word == "paperback":
        for x in range(5, 15):
            s.set(x, 5, c("white", 0))
            s.set(x, 7, c("stone", 5))
        for x in range(6, 13):
            s.set(x, 11, c("blood", 2))
    return place(s)


# --- wands ------------------------------------------------------------------------------

# Each wand word: (ramp, level, surface, tip, length, bend). Wands are
# shuffled in every game, so each differs from the rest in colour and in a
# mark visible at 1x: a surface (grain, ribs, veins, bands, runes...) or a
# tip (knob, star, gem, fork, bulb...).
WANDS = {
    "glass": ("water", 5, "hollow", "bulb", 17, 0),
    "crystal": ("magic", 4, "facets", "point", 17, 0),
    "balsa": ("earth", 5, None, "cut", 17, 0),
    "maple": ("earth", 4, "knots", "cap", 17, 0),
    "pine": ("gold", 1, "grain", "cut", 17, 0),
    "redwood": ("blood", 1, "grain", "cap", 17, 0),
    "oak": ("earth", 2, "bark", "acorn", 17, 0),
    "ebony": ("stone", 0, None, "goldcaps", 17, 0),
    "marble": ("skin", 3, "veins", "cut", 17, 0),
    "tin": ("stone", 4, "ribs", "cut", 17, 0),
    "brass": ("gold", 3, None, "knob", 17, 0),
    "copper": ("fire", 2, "verdigris", "knob", 17, 0),
    "silver": ("stone", 5, "polish", "star", 17, 0),
    "platinum": ("stone", 6, "polish", "bluegem", 17, 0),
    "iridium": ("magic", 3, "iridescent", "point", 17, 0),
    "zinc": ("water", 3, "spiral", "cut", 17, 0),
    "aluminum": ("water", 4, None, "ring", 17, 0),
    "uranium": ("moss", 4, "glow", "point", 17, 0),
    "iron": ("stone", 2, "rust", "cap", 17, 0),
    "steel": ("water", 2, "polish", "point", 17, 0),
    "hexagonal": ("magic", 2, "facets", "cut", 17, 0),
    "short": ("earth", 3, None, "goldcaps", 11, 0),
    "runed": ("magic", 1, "runes", "point", 17, 0),
    "long": ("stone", 1, "goldbands", "point", 22, 0),
    "curved": ("skin", 3, None, "point", 17, 1),
    "forked": ("earth", 4, None, "fork", 17, 0),
    "spiked": ("blood", 0, "spikes", "point", 17, 0),
    "jeweled": ("gold", 2, "gems", "redgem", 17, 0),
}


def wand(word):
    wr, wl, surface, tip, length, bend = WANDS[word]
    s = Sprite()
    x0, y0 = 6, 26
    pts = [(x0 + k, y0 - k + ((k * (length - k)) // 24 if bend else 0)) for k in range(length)]
    for i, (x, y) in enumerate(pts):
        s.set(x, y, _lv(wr, wl + 1))
        s.set(x + 1, y, _lv(wr, wl))
        s.set(x + 1, y + 1, _lv(wr, wl - 1))
        s.set(x + 2, y + 1, _lv(wr, wl - 1))
    body = list(enumerate(pts))
    for i, (x, y) in body:
        if surface == "hollow":
            s.set(x + 1, y, c("white", 0) if i % 4 == 0 else _lv(wr, wl - 1))
        elif surface == "facets" and i % 2:
            s.set(x, y, _lv(wr, wl - 2))
            s.set(x + 1, y, c("white", 0) if i % 4 == 1 else _lv(wr, wl + 1))
        elif surface == "knots" and i % 5 == 2:
            s.set(x + 1, y, _lv(wr, wl - 3))
            s.set(x + 1, y + 1, _lv(wr, wl - 3))
        elif surface == "grain" and i % 3 == 1:
            s.set(x + 1, y, _lv(wr, wl - 2))
        elif surface == "bark" and i % 2:
            s.set(x, y, _lv(wr, wl - 1))
            s.set(x + 2, y + 1, _lv(wr, wl - 2))
        elif surface == "veins" and i % 3 == 0:
            s.set(x + 1, y + (i % 2), c("stone", 3))
        elif surface == "ribs" and i % 2 == 0:
            for dx, dy in ((0, 0), (1, 0), (1, 1), (2, 1)):
                s.set(x + dx, y + dy, _lv(wr, wl - 2))
        elif surface == "verdigris" and i % 4 == 1:
            s.set(x + 1, y, c("moss", 3))
            s.set(x + 1, y + 1, c("moss", 2))
        elif surface == "polish":
            s.set(x, y, c("white", 0) if 3 < i < length - 3 else _lv(wr, wl + 1))
        elif surface == "iridescent":
            band = ("water", 4) if (i // 2) % 2 else ("magic", 3)
            s.set(x + 1, y, c(*band))
        elif surface == "spiral" and i % 3 == 0:
            s.set(x, y, _lv(wr, wl - 2))
            s.set(x + 2, y + 1, _lv(wr, wl + 2))
        elif surface == "glow" and i % 4 == 0:
            s.set(x - 1, y - 1, c("moss", 4))
            s.set(x + 3, y + 2, c("moss", 3))
        elif surface == "rust" and i % 4 == 1:
            s.set(x + 1, y, c("earth", 2))
            s.set(x + 2, y + 1, c("earth", 1))
        elif surface == "runes" and i % 3 == 1 and 2 < i < length - 2:
            s.set(x + 1, y, c("water", 5))
        elif surface == "goldbands" and i % 6 == 3:
            for dx, dy in ((0, 0), (1, 0), (1, 1), (2, 1)):
                s.set(x + dx, y + dy, c("gold", 2))
        elif surface == "spikes" and i % 4 == 2 and i > 2:
            s.set(x - 1, y - 1, _lv(wr, wl + 2))
            s.set(x + 3, y + 2, _lv(wr, wl - 1))
        elif surface == "gems" and i % 5 == 3:
            s.set(x + 1, y, c("water", 4))
    tx, ty = pts[-1]
    bx, by = pts[0]
    if tip == "bulb":
        for dx, dy, v in ((1, -1, c("water", 5)), (2, -1, c("white", 0)), (2, -2, c("water", 4)),
                          (3, -1, c("water", 4)), (1, -2, c("white", 0)), (3, -2, c("water", 3))):
            s.set(tx + dx, ty + dy, v)
    elif tip == "point":
        s.set(tx + 2, ty - 1, c("white", 0))
        s.set(tx + 1, ty - 1, _lv(wr, wl + 1))
    elif tip == "cap":
        for dx, dy in ((1, 0), (1, 1), (2, 1), (0, 0)):
            s.set(tx + dx, ty + dy, _lv(wr, wl - 2))
    elif tip == "acorn":
        for dx, dy, v in ((1, -1, c("moss", 2)), (2, -1, c("moss", 3)), (2, -2, c("earth", 3)), (3, -2, c("earth", 2))):
            s.set(tx + dx, ty + dy, v)
    elif tip in ("goldcaps", "knob"):
        for px, py in ((tx, ty), (bx, by)) if tip == "goldcaps" else ((tx, ty),):
            for dx, dy in ((0, 0), (1, 0), (1, 1), (2, 1)):
                s.set(px + dx, py + dy, c("gold", 3 if dx == 0 else 2))
        if tip == "knob":
            for dx, dy, lv in ((1, -1, 3), (2, -1, 2), (2, -2, 3), (3, -1, 1), (1, -2, 3)):
                s.set(tx + dx, ty + dy, _lv(wr, wl + lv - 2))
    elif tip == "star":
        for dx, dy in ((2, -2), (1, -2), (3, -2), (2, -1), (2, -3)):
            s.set(tx + dx, ty + dy, c("white", 0))
    elif tip == "bluegem":
        for dx, dy, lv in ((1, -1, 4), (2, -1, 3), (2, -2, 4), (1, -2, 5)):
            s.set(tx + dx, ty + dy, c("water", lv))
    elif tip == "redgem":
        for dx, dy, lv in ((1, -1, 3), (2, -1, 2), (2, -2, 3), (1, -2, 2), (3, -2, 1)):
            s.set(tx + dx, ty + dy, c("blood", lv))
    elif tip == "ring":
        for dx, dy in ((1, -2), (2, -3), (3, -2), (2, -1), (0, -1), (3, -1)):
            s.set(tx + dx, ty + dy, _lv(wr, wl - 1))
    elif tip == "fork":
        for dx, dy in ((0, -1), (-1, -2), (-1, -3), (2, 0), (3, -1), (4, -1)):
            s.set(tx + dx, ty + dy, _lv(wr, wl + 1))
    # a grip band near the butt, on every wand but the capped ones
    if tip != "goldcaps" and surface != "goldbands":
        gx, gy = pts[3]
        for dx, dy in ((0, 0), (1, 0), (1, 1), (2, 1)):
            s.set(gx + dx, gy + dy, c("stone", 1) if wr == "gold" else c("gold", 2))
    return place(s)


# --- the sheet --------------------------------------------------------------------------

def sprites(tiles):
    cache, out = {}, {}
    makers = {"ring": ring, "amulet": amulet, "potion": potion, "scroll": scroll,
              "spellbook": spellbook, "wand": wand}
    for t in tiles:
        if t.oclass not in makers:
            continue
        a = look(t)
        k = (t.oclass, a)
        if k not in cache:
            if t.oclass == "scroll" and a == "stamped":
                cache[k] = mail()
            else:
                cache[k] = makers[t.oclass](a)
        out[t.key] = cache[k]
    return out
