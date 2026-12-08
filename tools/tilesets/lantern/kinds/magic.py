"""Rings, amulets, potions, scrolls, spellbooks and wands: the appearance
families, each one shape varied only by its appearance word.

  rings       a band in the ring's material; a gem material sets a stone
              in it, a metal or wood one is a plain or worked band
  amulets     a chain and a pendant of the shape the word names
  potions     one flask; the word gives the liquid's colour and its
              look (swirly, bubbly, smoky, cloudy, fizzy, effervescent,
              milky, murky, clear)
  scrolls     a rolled parchment; the label's letters are written on it
              as marks, so every label reads differently; "stamped" is a
              sealed letter and "unlabeled" a blank sheet
  spellbooks  a closed book; colour words colour the cover, other words
              give it its surface (ragged, mottled, plaid, checkered...)
  wands       a rod in the wand's material, or of the shape its word names

Nothing here sees what the object really is, so two objects NetHack shows
alike can only be drawn alike, and an unidentified one gives nothing away.
"""

from palette import c, ramp, ramp_of, shift
from shapes import disc, ellipse, polygon, rect
from sprite import Sprite
from wares import COLOURS, MATERIALS, grid, look, place, seed


def _lv(name, level):
    n = len(ramp(name))
    return c(name, max(0, min(n - 1, level)))


# --- rings ------------------------------------------------------------------------------

BAND = [
    "...455554...",
    ".45......54.",
    "45........43",
    "5..........3",
    "4..........3",
    "43........32",
    ".34......32.",
    "...333322...",
]

GEMS = {"opal", "coral", "black onyx", "moonstone", "tiger eye", "jade", "agate", "topaz",
        "sapphire", "ruby", "diamond", "pearl", "emerald", "engagement"}


def ring(word):
    band_ramp, band_lv = ("gold", 2) if word in GEMS else MATERIALS[word]
    if word == "engagement":
        band_ramp, band_lv = "gold", 3
    if word in ("pearl", "moonstone", "opal"):
        band_ramp, band_lv = "stone", 5
    s = Sprite(12, 12)
    b = grid(BAND)
    # recolour the band: stone levels 2..5 -> the material around its level
    for x, y in sorted(b.opaque()):
        lv = ramp_of(b.get(x, y))[1] - 4
        s.set(x, y + 3, _lv(band_ramp, band_lv + lv))
    if word == "twisted":
        for x, y in sorted(s.opaque()):
            if (x + y) % 2:
                s.set(x, y, shift(s.get(x, y), -2))
    if word == "wire":
        for x, y in sorted(s.opaque()):
            if y >= 9:
                s.set(x, y, None)
        for x in (3, 8):
            s.set(x, 4, _lv("stone", 6))
    if word == "shiny":
        for x, y in ((1, 5), (2, 4), (10, 6)):
            s.set(x, y, c("white", 0))
    if word in ("wooden", "granite", "clay", "ivory", "bronze", "coral"):
        # a thick band: a second row inside
        for x, y in sorted(b.opaque()):
            if 1 <= y <= 6 and b.get(x + (1 if x < 6 else -1), y) is None:
                s.set(x + (1 if x < 6 else -1), y + 3, _lv(band_ramp, band_lv - 1))
        if word == "wooden":
            for x in (2, 9):
                s.set(x, 7, c("earth", 1))
        if word == "granite":
            for x, y in sorted(s.opaque()):
                if (x * 3 + y) % 4 == 0:
                    s.set(x, y, c("stone", 1))
    if word in GEMS:
        gr, gl = MATERIALS.get(word, ("white", 0)) if word != "engagement" else ("white", 0)
        stone = [(4, 0, 1), (5, 0, 2), (6, 0, 1), (3, 1, 1), (4, 1, 2), (5, 1, 1), (6, 1, 0), (7, 1, -1),
                 (3, 2, 0), (4, 2, 0), (5, 2, -1), (6, 2, -1), (7, 2, -2), (4, 3, -1), (5, 3, -2), (6, 3, -2)]
        for x, y, d in stone:
            s.set(x + 0, y + 1, _lv(gr, gl + d))
        s.set(4, 1, c("white", 0))
        if word == "tiger eye":
            for x in range(3, 8):
                s.set(x, 3, c("earth", 1))
        if word == "agate":
            for x in range(3, 8):
                s.set(x, 2, c("stone", 5))
        if word == "black onyx":
            s.set(4, 1, c("stone", 3))
        if word == "pearl":
            for x, y, d in stone:
                s.set(x, y + 1, _lv("stone", 6 + d) if d < 1 else c("white", 0))
    return place(s, ground=24)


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
    for x, y in m:
        k = ((x - x0) + (y - y0)) * 4 // (2 * span)
        s.set(x, y, c("stone", 6 - k))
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

SURFACE = 8          # the liquid's top row in the flask

# The liquid's colour per word: (ramp, top level).
POTION_LIQUID = {
    "ruby": ("blood", 2), "pink": ("skin", 3), "orange": ("fire", 3), "yellow": ("gold", 2),
    "emerald": ("moss", 3), "dark green": ("moss", 1), "cyan": ("water", 4), "sky blue": ("water", 5),
    "brilliant blue": ("water", 3), "magenta": ("magic", 3), "purple-red": ("blood", 1), "puce": ("skin", 1),
    "milky": ("stone", 6), "swirly": ("magic", 4), "bubbly": ("moss", 4), "smoky": ("stone", 3),
    "cloudy": ("stone", 5), "effervescent": ("fire", 4), "black": ("stone", 0), "golden": ("gold", 3),
    "brown": ("earth", 2), "fizzy": ("water", 4), "dark": ("stone", 1), "white": ("white", 0),
    "murky": ("moss", 1), "clear": ("water", 5),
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
    "golden": ([(7, 10), (5, 12)], ("gold", 1)),
}


def potion(word):
    f = grid(FLASK)
    s = f.copy()
    lr, ll = POTION_LIQUID.get(word, ("stone", 4))
    if word != "clear":
        for y in range(SURFACE, f.h - 1):
            row = [x for x in range(f.w) if f.get(x, y) is not None]
            for x in range(min(row) + 1, max(row)):
                d = 0 if x < 5 else -1 if x < 8 else -2
                d += -1 if y >= 12 else 0
                s.set(x, y, _lv(lr, ll + d))
        for x in range(1, 11):
            if f.get(x, SURFACE) is None and s.get(x, SURFACE) is not None:
                s.set(x, SURFACE, _lv(lr, ll + 1) if lr != "white" else c("white", 0))
        if word == "fizzy":
            for x in range(2, 10):
                s.set(x, SURFACE - 1, c("white", 0) if x % 2 else c("water", 5))
    pts, colour = POTION_MARKS.get(word, ([], None))
    for x, y in pts:
        s.set(x, y, c(*colour))
    # the glass glint
    s.set(2, 9, c("white", 0))
    s.set(2, 10, c("white", 0))
    s.set(3, 8, c("white", 0))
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
    "bronze": ("earth", 4), "copper": ("fire", 2), "silver": ("stone", 5), "gold": ("gold", 2),
})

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
        # a corner fitting or a band
        band = (h >> 4) % 3
        if band == 0:
            for x in range(4, 17):
                s.set(x, 3, ink)
                s.set(x, 13, ink)
        elif band == 1:
            for x, y in ((15, 1), (16, 1), (16, 2), (15, 15), (16, 15), (16, 14)):
                s.set(x, y, ink)
    if word == "paperback":
        for x in range(5, 15):
            s.set(x, 5, c("white", 0))
            s.set(x, 7, c("stone", 5))
        for x in range(6, 13):
            s.set(x, 11, c("blood", 2))
    return place(s)


# --- wands ------------------------------------------------------------------------------

WOODS = {"balsa", "maple", "pine", "redwood", "oak", "ebony"}


def wand(word):
    wr, wl = MATERIALS.get(word, ("stone", 4))
    shape = word if word not in MATERIALS else "plain"
    s = Sprite()
    length = {"short": 12, "long": 22}.get(shape, 17)
    x0, y0 = 7, 25
    pts = [(x0 + k, y0 - k) for k in range(length)]
    if shape == "curved":
        pts = [(x0 + k, y0 - k + (k * (length - k)) // 28) for k in range(length)]
    for i, (x, y) in enumerate(pts):
        s.set(x, y, _lv(wr, wl + 1))
        s.set(x + 1, y, _lv(wr, wl))
        s.set(x + 1, y + 1, _lv(wr, wl - 1))
    tx, ty = pts[-1]
    if shape == "plain" or shape in ("short", "long", "curved"):
        s.set(tx + 1, ty - 1, c("white", 0))
        s.set(tx + 2, ty - 1, _lv(wr, wl + 1))
    # a grip band near the butt
    bx, by = pts[3]
    for dx, dy in ((0, 0), (1, 0), (1, 1), (2, 1)):
        s.set(bx + dx, by + dy, c("gold", 2) if wr != "gold" else c("stone", 2))
    if shape == "hexagonal":
        for i, (x, y) in enumerate(pts):
            if i % 3 == 0:
                s.set(x + 1, y, _lv(wr, wl - 2))
    if shape == "runed":
        for i, (x, y) in enumerate(pts):
            if i % 3 == 1 and i > 4:
                s.set(x + 1, y, c("water", 5))
    if shape == "forked":
        for dx, dy in ((0, -1), (-1, -2), (-1, -3), (2, 0), (3, -1), (4, -1)):
            s.set(tx + dx, ty + dy, _lv(wr, wl + 1))
    if shape == "spiked":
        for i, (x, y) in enumerate(pts):
            if i % 4 == 2 and i > 3:
                s.set(x - 1, y - 1, _lv(wr, wl + 2))
                s.set(x + 2, y + 2, _lv(wr, wl - 1))
    if shape == "jeweled":
        for dx, dy, lv in ((1, -1, 3), (2, -1, 2), (1, -2, 4), (2, -2, 3), (2, 0, 1)):
            s.set(tx + dx, ty + dy, c("blood", lv))
        for i, (x, y) in enumerate(pts):
            if i % 5 == 2 and i > 4:
                s.set(x, y, c("water", 4))
    if word == "crystal" or word == "glass":
        for i, (x, y) in enumerate(pts):
            if i % 4 == 0:
                s.set(x, y, c("white", 0))
    if word in WOODS:
        for i, (x, y) in enumerate(pts):
            if i % 3 == 2 and i > 4:
                s.set(x + 1, y, _lv(wr, wl - 1))
    if word == "marble":
        for i, (x, y) in enumerate(pts):
            if i % 3 == 0:
                s.set(x + 1, y, c("stone", 3))
    if word == "uranium":
        s.set(tx + 1, ty - 1, c("moss", 4))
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
