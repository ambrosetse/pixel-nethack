"""The appearance families: rings by material, amulets by shape, potions by
colour and glass, scrolls by label, spellbooks by cover and wands by
material. Each is one parametric drawing fed only the appearance's
words, so every object with the same appearance gets the same picture
and nothing about what it really is shows."""

import math

from canvas import box, circle, ellipse, hash2, mix, polygon, ring, segment, star, union
from items import COLOURS, grey, MATERIALS, METALS, Turned, colour, highlight, look, new, seed, shadow, shiny, sparkle
from paint import OUTLINE, draw, lit, tone

GOLD = (226, 180, 60)
PAPER = (232, 214, 172)


# --- rings ------------------------------------------------------------------------

GEM_RINGS = {"opal", "black onyx", "moonstone", "tiger eye", "jade", "agate", "topaz",
             "sapphire", "ruby", "diamond", "pearl", "emerald"}


def ring_pic(app):
    c = new()
    shadow(c, 33, 48, 16, 4)
    band = ring(32, 38, 13, 2.6 if app not in ("wire",) else 1.2)
    band = band & ellipse(32, 38, 17, 17)
    if app in GEM_RINGS:
        metal = GOLD if app not in ("moonstone", "pearl", "black onyx") else MATERIALS["silver"]
        draw(c, ellipse(32, 40, 14, 9) - ellipse(32, 40, 10.5, 5.6), metal, rim=0.7)
        stone = MATERIALS.get(app) or COLOURS[app]
        draw(c, polygon([(26, 31), (38, 31), (36, 27), (28, 27)]), metal, shadow=0.0, width=1.0)
        gem = ellipse(32, 24, 7, 6) if app in ("pearl", "moonstone", "opal", "tiger eye", "jade") else \
            polygon([(25, 24), (28, 18), (36, 18), (39, 24), (32, 31)])
        draw(c, gem, stone, shadow=0.0, rim=0.8, width=1.1)
        if app == "tiger eye":
            c.fill(segment(28, 23, 36, 25, 0.8), (240, 200, 110, 0.8))
        if app == "opal":
            c.fill(gem, lambda x, y, d: (120 + 80 * math.sin(x), 200, 160 + 60 * math.cos(y * 1.3), 0.45))
        highlight(c, gem, 0.6)
        if app in ("diamond", "sapphire", "ruby", "emerald", "topaz"):
            sparkle(c, 29, 20, 2.5)
        return c
    base = MATERIALS.get(app, (226, 226, 230))
    outer = ellipse(32, 36, 16, 11)
    inner = ellipse(32, 36, 11.5, 6.5)
    if app == "wire":
        for i in range(3):
            c.fill(ring(32, 36 - i * 1.6, 13, 0.6) & ellipse(32, 36 - i * 1.6, 17, 10), (190, 150, 90))
        draw(c, ellipse(32, 36, 14, 9) - ellipse(32, 36, 12.6, 7.6), (200, 160, 100), rim=0.6, width=0.8)
        return c
    if app == "twisted":
        draw(c, outer - inner, (190, 190, 200), rim=0.7)
        for i in range(16):
            a = i * math.pi / 8
            x, y = 32 + 13.7 * math.cos(a), 36 + 8.7 * math.sin(a)
            c.fill(segment(x - 1.5, y - 1.5, x + 1.5, y + 1.5, 0.8), (226, 180, 60))
        return c
    if app == "engagement":
        draw(c, outer - inner, GOLD, rim=0.7)
        draw(c, polygon([(26, 26), (29, 20), (35, 20), (38, 26), (32, 32)]), MATERIALS["diamond"], shadow=0.0, rim=0.8)
        sparkle(c, 30, 21, 3)
        return c
    if app == "shiny":
        draw(c, outer - inner, (236, 238, 246), rim=0.9)
        c.fill(outer - inner, shiny((236, 238, 246)))
        sparkle(c, 22, 30, 3)
        sparkle(c, 44, 40, 2)
        return c
    thick = outer.grow(1.5) - inner if app in ("granite", "clay", "coral", "ivory", "wooden") else outer - inner
    draw(c, thick, base, rim=0.7)
    if app in METALS:
        c.fill(thick, shiny(base))
        sparkle(c, 22, 31, 2.2)
    if app == "wooden":
        for i in range(5):
            c.fill(ring(32, 37, 14 + i * 0.5, 0.25) & thick, tone(base, 0.7) + (0.7,))
    if app in ("granite",):
        c.fill(thick, lambda x, y, d: (30, 30, 30, 0.5) if hash2(int(x), int(y), 4) > 0.85 else None)
    return c


# --- amulets ----------------------------------------------------------------------

def amulet_pic(app):
    c = new()
    shadow(c, 33, 52, 14, 4)
    for i in range(24):
        a = math.pi * (0.95 + i / 23.0 * 1.1)
        x, y = 32 + 15 * math.cos(a), 26 + 18 * math.sin(a)
        c.fill(circle(x, y, 1.3), (200, 170, 80))
        c.fill(circle(x - 0.4, y - 0.4, 0.5), (255, 240, 180, 0.8))
    metal = (206, 176, 80)
    cx, cy = 32, 42
    if app == "Amulet of Yendor":
        draw(c, ellipse(cx, cy, 10, 12), (226, 180, 50), rim=0.8)
        draw(c, ellipse(cx, cy, 5, 6), (40, 120, 200), shadow=0.0, rim=0.8)
        for a in range(0, 360, 45):
            r = math.radians(a)
            c.fill(circle(cx + 8 * math.cos(r), cy + 10 * math.sin(r), 1.0), (180, 30, 40))
        sparkle(c, 29, 39, 2.5)
        return c
    shapes = {
        "circular": circle(cx, cy, 9),
        "spherical": circle(cx, cy, 8.5),
        "oval": ellipse(cx, cy, 7, 10),
        "triangular": polygon([(cx, cy - 10), (cx + 10, cy + 8), (cx - 10, cy + 8)]),
        "pyramidal": polygon([(cx, cy - 11), (cx + 10, cy + 7), (cx, cy + 10), (cx - 10, cy + 7)]),
        "square": box(cx - 8, cy - 8, cx + 8, cy + 8, 1),
        "concave": circle(cx, cy, 9),
        "hexagonal": polygon([(cx + 9 * math.cos(math.pi / 3 * i), cy + 9 * math.sin(math.pi / 3 * i)) for i in range(6)]),
        "octagonal": polygon([(cx + 9.5 * math.cos(math.pi / 4 * i + math.pi / 8), cy + 9.5 * math.sin(math.pi / 4 * i + math.pi / 8)) for i in range(8)]),
        "perforated": circle(cx, cy, 9),
        "cubical": polygon([(cx - 8, cy - 4), (cx, cy - 9), (cx + 8, cy - 4), (cx + 8, cy + 6), (cx, cy + 11), (cx - 8, cy + 6)]),
    }
    s = shapes[app]
    if app == "perforated":
        for a in range(0, 360, 60):
            r = math.radians(a)
            s = s - circle(cx + 5 * math.cos(r), cy + 5 * math.sin(r), 1.6)
        s = s - circle(cx, cy, 1.6)
    draw(c, s, metal, rim=0.8)
    c.fill(box(cx - 1.5, cy - 14, cx + 1.5, cy - 8), (180, 150, 70))
    if app == "spherical":
        c.fill(s, lambda x, y, d: (255, 250, 230, 0.6 * math.exp(-((x - cx + 3) ** 2 + (y - cy + 3) ** 2) / 10)))
    elif app == "concave":
        c.fill(circle(cx + 1, cy + 1, 6), lambda x, y, d: tone(metal, 0.65 + 0.06 * (x - cx + y - cy)))
    elif app == "cubical":
        c.fill(polygon([(cx - 8, cy - 4), (cx, cy - 9), (cx + 8, cy - 4), (cx, cy + 1)]), tone(metal, 1.3))
        c.fill(polygon([(cx, cy + 1), (cx + 8, cy - 4), (cx + 8, cy + 6), (cx, cy + 11)]), tone(metal, 0.7))
    elif app == "pyramidal":
        c.fill(polygon([(cx, cy - 11), (cx + 10, cy + 7), (cx, cy + 10)]), tone(metal, 0.72))
    else:
        c.fill(s.grow(-3), tone(metal, 0.8) + (0.5,))
    return c


# --- potions -----------------------------------------------------------------------

FLASKS = ("round", "tall", "cone", "squat")


def _flask(kind):
    """(glass shape, neck top y, body top y)."""
    if kind == "round":
        return union(circle(32, 40, 13), box(28, 16, 36, 30, 1)), 16, 28
    if kind == "tall":
        return union(box(23, 24, 41, 54, 5), box(28, 14, 36, 26, 1)), 14, 24
    if kind == "cone":
        return union(polygon([(29, 24), (35, 24), (47, 52), (17, 52)]).grow(1.5), box(28, 14, 36, 26, 1)), 14, 26
    return union(ellipse(32, 44, 16, 10), box(28, 22, 36, 36, 1)), 22, 34


def potion_pic(app):
    c = new()
    shadow(c, 33, 54, 16, 4)
    kind = FLASKS[seed(app) % len(FLASKS)]
    glass, neck, top = _flask(kind)
    liquid_col = COLOURS.get(app, (150, 150, 150))
    c.fill(glass.grow(1.4), OUTLINE)
    c.fill(glass, (200, 220, 230, 0.35))
    level = top + 6 if app != "clear" else top + 4
    liquid = glass.grow(-1.5) & box(0, level, 64, 64)
    if app == "clear":
        c.fill(liquid, (210, 232, 246, 0.35))
    elif app == "swirly":
        c.fill(liquid, lambda x, y, d: mix((150, 70, 210), (240, 200, 90), 0.5 + 0.5 * math.sin((x + y * 0.6) * 0.5 + math.hypot(x - 32, y - 42) * 0.6)) + (0.95,))
    elif app == "milky":
        c.fill(liquid, lit(liquid_col, liquid, light=0.2, rim=0.2))
    elif app == "cloudy":
        c.fill(liquid, lambda x, y, d: mix((170, 176, 190), (246, 246, 250), hash2(int(x) // 3, int(y) // 3, 7)) + (0.85,))
    elif app == "murky":
        c.fill(liquid, lambda x, y, d: tone(liquid_col, 0.8 + 0.4 * hash2(int(x) // 2, int(y) // 2, 9)) + (0.95,))
    else:
        c.fill(liquid, lambda x, y, d: tone(liquid_col, 1.15 - (y - level) * 0.012) + (0.9,))
    c.fill(liquid & box(0, level, 64, level + 1.6), tone(liquid_col, 1.4) + (0.8,))
    if app in ("bubbly", "effervescent", "fizzy"):
        n = {"bubbly": 6, "effervescent": 10, "fizzy": 14}[app]
        for i in range(n):
            x = 24 + hash2(i, 1, len(app)) * 16
            y = level + 3 + hash2(i, 2, len(app)) * 14
            r = 1.8 if app == "bubbly" else 0.9
            c.fill(ring(x, y, r, 0.4), (255, 255, 255, 0.8))
    if app == "smoky":
        for i in range(3):
            c.fill(circle(30 + i * 3, neck - 4 - i * 4, 3 + i), (190, 190, 196, 0.45))
    # glass highlight and the cork
    c.fill(segment(26, top + 4, 24 if kind != "cone" else 27, top + 14, 1.2) & glass, (255, 255, 255, 0.7))
    draw(c, box(28.5, neck - 4, 35.5, neck + 1, 1.5), (160, 120, 80), shadow=0.0, width=1.0)
    return c


# --- scrolls ------------------------------------------------------------------------

def _glyph(c, ch, x, y, colour):
    """A rune-like mark for one letter of a label: shaped by the letter
    only, so a label reads the same wherever it is."""
    h = (ord(ch) * 2654435761) & 0xFFFFFFFF
    strokes = [((0, 0), (0, 4)), ((0, 0), (2.4, 0)), ((0, 2), (2.4, 2)), ((0, 4), (2.4, 4)),
               ((2.4, 0), (2.4, 4)), ((0, 0), (2.4, 4)), ((0, 4), (2.4, 0))]
    used = 0
    for i, (a, b) in enumerate(strokes):
        if (h >> (i * 3)) & 3 == 0 or (used == 0 and i == len(strokes) - 1):
            c.fill(segment(x + a[0], y + a[1], x + b[0], y + b[1], 0.42), colour)
            used += 1


def scroll_pic(app):
    c = new()
    shadow(c, 33, 50, 22, 4)
    sheet = box(14, 20, 50, 44, 1)
    draw(c, sheet, PAPER, rim=0.3)
    c.fill(sheet, lambda x, y, d: (120, 90, 50, 0.16 * hash2(int(x) // 3, int(y) // 3, 13)))
    for x0 in (14, 50):
        roll = box(x0 - 4, 17, x0 + 4, 47, 3.8)
        draw(c, roll, tone(PAPER, 0.95), shadow=0.0, rim=0.6, width=1.0)
        c.fill(ellipse(x0, 17.8, 3.6, 1.6), tone(PAPER, 0.7))
    if app == "unlabeled":
        return c
    if app == "stamped":
        draw(c, box(36, 23, 46, 33, 0.5), (200, 60, 50), shadow=0.0, width=0.8)
        c.fill(box(38, 25, 44, 31), (240, 220, 190))
        for i in range(3):
            pts = [(22 + k * 2, 28 + i * 3 + (1 if k % 2 else -1) * 0.7) for k in range(8)]
            for a, b in zip(pts, pts[1:]):
                c.fill(segment(a[0], a[1], b[0], b[1], 0.4), (40, 40, 60, 0.8))
        c.fill(box(20, 38, 44, 39), (60, 50, 40, 0.5))
        return c
    ink = (60, 36, 30, 0.95)
    letters = [ch for ch in app if ch != " "]
    lines = [letters[i:i + 9] for i in range(0, len(letters), 9)][:3]
    y = 32 - len(lines) * 3.2
    for line in lines:
        x = 32 - len(line) * 1.8
        for ch in line:
            _glyph(c, ch, x, y, ink)
            x += 3.6
        y += 6.4
    sc = seed(app)
    wax = ((170, 30, 40), (40, 80, 160), (40, 120, 60), (120, 40, 140))[sc % 4]
    draw(c, circle(32, 46, 3.6), wax, shadow=0.0, width=1.0)
    c.fill(segment(31, 49, 29, 54, 1.0), wax)
    c.fill(segment(33, 49, 35, 54, 1.0), wax)
    return c


# --- spellbooks ----------------------------------------------------------------------

def book_pic(app):
    c = new()
    shadow(c, 34, 52, 22, 5)
    sc = seed(app)
    base = colour(app, None) if app not in ("parchment", "vellum", "papyrus") else None
    thick = 9 if app != "thin" else 4
    if app == "thick":
        thick = 14
    cover_col = {
        "parchment": (220, 200, 150), "vellum": (236, 226, 196), "ragged": (130, 110, 90),
        "dog eared": (150, 120, 90), "mottled": (120, 130, 90), "stained": (170, 150, 110),
        "cloth": (110, 120, 150), "leathery": (110, 70, 40), "velvet": (120, 20, 50),
        "plaid": (160, 40, 40), "wrinkled": (160, 140, 120), "dusty": (150, 140, 120),
        "glittering": (90, 60, 150), "shining": (220, 220, 240), "dull": (110, 106, 100),
        "thin": (70, 90, 120), "thick": (90, 60, 40), "checkered": (40, 40, 44),
        "plain": (200, 190, 170), "paperback": (220, 90, 50), "papyrus": (210, 190, 130),
    }.get(app, base or (128, 128, 128))
    if app == "papyrus":
        draw(c, box(10, 22, 54, 44, 2), (210, 190, 130))
        for x in range(12, 54, 3):
            c.fill(segment(x, 23, x, 43, 0.35), (170, 150, 90, 0.6))
        draw(c, box(6, 19, 14, 47, 3.8), (196, 176, 116), shadow=0.0, width=1.0)
        draw(c, box(50, 19, 58, 47, 3.8), (196, 176, 116), shadow=0.0, width=1.0)
        return c
    pages = polygon([(16, 18 + thick), (48, 14 + thick), (52, 18 + thick), (52, 46), (20, 52), (16, 48)])
    draw(c, pages, (236, 228, 206), rim=0.2)
    for i in range(1, 4):
        c.fill(segment(20, 52 - i * 2, 52, 46 - i * 2, 0.3), (190, 180, 160, 0.7))
    cover = polygon([(14, 16), (46, 10), (52, 14), (52, 42 - thick), (20, 50 - thick), (14, 46 - thick)])
    if app == "dog eared":
        cover = cover - polygon([(52, 14), (52, 22), (44, 12)])
    draw(c, cover, cover_col, rim=0.6)
    if app in ("bronze", "copper", "silver", "gold"):
        c.fill(cover, shiny(cover_col))
    elif app == "plaid":
        c.fill(cover, lambda x, y, d: (20, 40, 20, 0.35) if int(x) % 6 < 2 or int(y) % 6 < 2 else None)
    elif app == "checkered":
        c.fill(cover, lambda x, y, d: (230, 230, 230, 0.9) if (int(x) // 4 + int(y) // 4) % 2 else None)
    elif app == "mottled":
        c.fill(cover, lambda x, y, d: (70, 60, 40, 0.5) if hash2(int(x) // 3, int(y) // 3, 2) > 0.6 else None)
    elif app == "stained":
        c.fill(ellipse(34, 26, 7, 5) & cover, (100, 70, 40, 0.5))
    elif app == "ragged":
        for i in range(4):
            c.fill(circle(14 + hash2(i, 1, 3) * 36, 14 + hash2(i, 2, 3) * 28, 1.8) & cover, (60, 46, 36, 0.8))
    elif app == "glittering":
        for i in range(10):
            sparkle(c, 18 + hash2(i, 1, 21) * 30, 16 + hash2(i, 2, 21) * 22, 1.6, alpha=0.9)
    elif app == "shining":
        c.fill(cover, lambda x, y, d: (255, 255, 255, 0.55 * math.exp(-((x - y - 6) ** 2) / 30.0)))
        sparkle(c, 22, 18, 3)
    elif app == "wrinkled":
        for i in range(5):
            c.fill(segment(16 + i * 7, 16, 20 + i * 6, 36, 0.4) & cover, tone(cover_col, 0.6) + (0.7,))
    elif app == "dusty":
        c.fill(cover, lambda x, y, d: (200, 196, 180, 0.35) if hash2(int(x), int(y), 6) > 0.6 else None)
    elif app == "velvet":
        c.fill(cover, lambda x, y, d: tone(cover_col, 0.85 + 0.3 * hash2(int(x), int(y), 8)) + (0.6,))
    elif app == "leathery":
        c.fill(cover, lambda x, y, d: (40, 20, 10, 0.3) if hash2(int(x) // 2, int(y) // 2, 5) > 0.7 else None)
    # spine band and an emblem set by the cover alone
    c.fill(polygon([(14, 16), (18, 15.3), (24, 49 - thick), (20, 50 - thick), (14, 46 - thick)]),
           tone(cover_col, 0.7) + (0.8,))
    trim = GOLD if app not in ("plain", "paperback", "dull") else tone(cover_col, 0.7)
    ex, ey = 35, 28 - thick / 4
    emblem = (circle(ex, ey, 4.5), star(ex, ey, 5.5, 2.4, 5), polygon([(ex, ey - 6), (ex + 5, ey), (ex, ey + 6), (ex - 5, ey)]),
              ring(ex, ey, 4.5, 0.9))[sc % 4]
    if app == "paperback":
        c.fill(box(26, 20, 44, 30), (250, 240, 200))
        c.fill(segment(28, 24, 42, 24, 0.6), (40, 40, 40))
    else:
        c.fill(emblem, trim + (0.9,))
    return c


# --- wands ------------------------------------------------------------------------

WAND_SHAPES = {"hexagonal", "short", "runed", "long", "curved", "forked", "spiked", "jeweled"}


def wand_pic(app):
    c = new()
    shadow(c, 33, 50, 18, 4)
    t = Turned(45)
    mat = MATERIALS.get(app, (80, 56, 40))
    if app in WAND_SHAPES:
        mat = {"hexagonal": (90, 90, 110), "short": (120, 80, 50), "runed": (60, 50, 70),
               "long": (150, 110, 70), "curved": (110, 80, 50), "forked": (100, 70, 44),
               "spiked": (70, 70, 76), "jeweled": (40, 36, 60)}[app]
    top, bot, r = 12, 54, 2.3
    if app == "short":
        top, bot = 22, 46
    if app == "long":
        top, bot, r = 4, 60, 2.0
    if app == "curved":
        pts = [(32 + 6 * math.sin((y - 12) / 42 * math.pi), y) for y in range(12, 56, 4)]
        rod = union(*[segment(a[0], a[1], b[0], b[1], r) for a, b in zip(pts, pts[1:])])
    else:
        rod = segment(32, top, 32, bot, r)
    if app == "forked":
        rod = union(segment(32, 20, 32, bot, r), segment(32, 22, 27, 8, 1.6), segment(32, 22, 37, 8, 1.6))
    glassy = app in ("glass", "crystal")
    t.draw(c, rod, mat, width=1.1, rim=0.8, alpha=0.75 if glassy else 1.0)
    if app in METALS:
        t.fill(c, rod, shiny(mat))
    if app in ("balsa", "maple", "pine", "redwood", "oak", "ebony"):
        for y in range(top + 3, bot, 5):
            t.fill(c, segment(31, y, 33, y + 3, 0.35), tone(mat, 0.7) + (0.6,))
    if app == "marble":
        t.fill(c, segment(31, 18, 33, 40, 0.45), (150, 150, 160, 0.7))
    if app == "hexagonal":
        t.fill(c, segment(31.2, top + 1, 31.2, bot - 1, 0.45), tone(mat, 1.5) + (0.8,))
        t.fill(c, segment(33, top + 1, 33, bot - 1, 0.45), tone(mat, 0.6) + (0.8,))
    if app == "runed":
        for y in range(top + 4, bot - 6, 6):
            t.fill(c, segment(31, y, 33, y + 3, 0.4), (150, 230, 255, 0.9))
    if app == "spiked":
        for y in range(top + 4, bot - 4, 7):
            for s in (-1, 1):
                t.draw(c, polygon([(32 + s * 2, y), (32 + s * 6, y - 3), (32 + s * 2, y + 2.5)]), (180, 180, 190), shadow=0.0, width=0.6)
    if app == "jeweled":
        for y, col in ((20, (200, 40, 60)), (30, (40, 160, 80)), (40, (60, 80, 220))):
            t.fill(c, circle(32, y, 1.9), col)
    if app not in ("forked",):
        t.draw(c, circle(32 if app != "curved" else 32, top if app != "curved" else 12, r + 0.8),
               tone(mat, 1.3) if not glassy else (236, 248, 255), shadow=0.0, width=0.9)
    if glassy:
        x, y = t.point(32, top)
        sparkle(c, x, y, 3)
    return c


# --- the table ---------------------------------------------------------------------

DRAW = {"ring": ring_pic, "amulet": amulet_pic, "potion": potion_pic, "scroll": scroll_pic,
        "spellbook": book_pic, "wand": wand_pic}
# The picture for an object only known by its class.
GENERIC = {"ring": lambda: grey(ring_pic("iron")), "amulet": lambda: grey(amulet_pic("circular")),
           "potion": lambda: grey(potion_pic("brown")), "scroll": lambda: grey(scroll_pic("unlabeled")),
           "spellbook": lambda: grey(book_pic("plain")), "wand": lambda: grey(wand_pic("oak"))}


def sprites(tiles):
    out, made = {}, {}
    for tile in tiles:
        if tile.section != "objects":
            continue
        app = look(tile)
        if tile.oclass in DRAW:
            key = (tile.oclass, app)
            if key not in made:
                made[key] = DRAW[tile.oclass](app)
        elif tile.oclass == "generic" and app in GENERIC:
            key = ("generic", app)
            if key not in made:
                made[key] = GENERIC[app]()
        else:
            continue
        out[tile.key] = [made[key]]
    return out
