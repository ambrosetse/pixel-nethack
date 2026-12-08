"""Armour: helmets, body armour, shirts, cloaks, shields, gloves and boots,
each drawn from its appearance. Body armour is one tunic shape with the
make of its armour worked over it (plates, links, rings, scales,
splints, bands, studs); dragon scale mail and loose dragon scales take
the dragon's colour."""

import math

from canvas import box, circle, clamp, ellipse, hash2, polygon, ring, segment, star, union
from items import grey, MATERIALS, highlight, look, new, shadow, sparkle
from paint import draw, lit, tone

STEEL = (168, 174, 186)
IRON = (116, 114, 118)
LEATHER = (124, 78, 44)
DARK_LEATHER = (84, 52, 32)
GOLD = (222, 178, 64)
BRASS = (196, 160, 74)

DRAGONS = {
    "gray": (128, 128, 134), "gold": (220, 172, 50), "silver": (206, 212, 224),
    "shimmering": (150, 210, 220), "red": (186, 36, 30), "white": (232, 236, 240),
    "orange": (226, 118, 30), "black": (40, 36, 44), "blue": (40, 80, 196),
    "green": (40, 150, 60), "yellow": (226, 206, 50),
}

TUNIC = [(23, 9), (41, 9), (51, 14), (55, 28), (47, 31), (46, 54), (18, 54), (17, 31), (9, 28), (13, 14)]
NECK = ellipse(32, 9, 7, 4.5)


def _tunic():
    return polygon(TUNIC) - NECK


def _patterned(c, shape, base, pattern, light=0.32):
    """Fill `shape`: base lit as usual, darkened along the lines of
    `pattern(x, y)` -> shade multiplier (1 = none)."""
    shade = lit(base, shape, light=light, rim=0.5)

    def f(x, y, depth):
        col = shade(x, y, depth)
        k = pattern(x, y)
        return tone(col[:3], k)
    draw(c, shape, base, shadow=0.35)
    c.fill(shape, f)


def body(kind, base, extra=None):
    c = new()
    shadow(c, 33, 56, 22, 4)
    s = _tunic()

    def plates(x, y):
        k = 1.0
        if int(y) in (22, 23, 36, 37):
            k = 0.62
        if abs(x - 32) < 0.8 and y > 12:
            k = 0.7
        return k * (1.0 + 0.35 * math.exp(-((x - 26) ** 2) / 30.0))

    def links(x, y, cell=3.0):
        u, v = (x / cell) % 1.0, ((y / cell) + (0.5 if int(x / cell) % 2 else 0)) % 1.0
        d = math.hypot(u - 0.5, v - 0.5)
        return 0.62 if abs(d - 0.32) < 0.12 else 1.08

    def rings(x, y):
        return links(x, y, 5.0)

    def scales(x, y, cell=5.0):
        row = int(y / cell)
        u = (x / cell + (0.5 if row % 2 else 0)) % 1.0
        v = (y / cell) % 1.0
        d = math.hypot(u - 0.5, v)
        return 0.6 if abs(d - 0.55) < 0.1 else 1.0 + 0.25 * (1 - v)

    def splints(x, y):
        return 0.6 if int(x) % 5 == 0 and y > 14 else 1.0 + 0.2 * ((x % 5) / 5.0)

    def bands(x, y):
        return 0.6 if int(y) % 6 == 0 else 1.0 + 0.25 * (1 - (y % 6) / 6.0)

    def studs(x, y):
        u, v = x % 6.0, y % 6.0
        return 1.55 if math.hypot(u - 3, v - 3) < 1.1 else 1.0

    def stitch(x, y):
        return 0.7 if (abs(x - 21) < 0.5 or abs(x - 43) < 0.5) and int(y) % 3 == 0 and y > 14 else 1.0

    def wraps(x, y):
        k = (y + x * 0.35) % 7.0
        return 0.68 if k < 0.9 else 1.0 + 0.04 * hash2(int(x) // 3, int(y) // 7, 5)

    def plain(x, y):
        return 1.0

    pattern = {"plate": plates, "chain": links, "ring": rings, "scale": scales, "splint": splints,
               "banded": bands, "studded": studs, "leather": stitch, "mummy": wraps,
               "plain": plain, "mithril": lambda x, y: links(x, y, 2.2)}.get(kind, plain)
    if kind == "crystal":
        draw(c, s, base, shadow=0.25)
        c.fill(s, lambda x, y, d: tone(base, 1.0 + 0.5 * math.exp(-((x - y * 0.6 - 10) ** 2) / 40.0)) + (0.75,))
        c.fill(segment(22, 18, 28, 44, 1.2), (255, 255, 255, 0.6))
        sparkle(c, 24, 16, 3)
        return c
    _patterned(c, s, base, pattern)
    if kind == "plate":
        c.fill(segment(24, 14, 24, 50, 1.0), (255, 250, 236, 0.35))
    if kind in ("chain", "ring", "scale", "mithril", "splint", "banded"):
        c.fill(box(18, 50, 46, 54), tone(LEATHER, 0.9))
    if extra:
        extra(c)
    return c


def shirt(kind):
    c = new()
    shadow(c, 33, 56, 22, 4)
    if kind == "T-shirt":
        s = polygon([(23, 10), (41, 10), (52, 16), (56, 26), (47, 29), (46, 52), (18, 52), (17, 29), (8, 26), (12, 16)]) - NECK
        draw(c, s, (236, 234, 226))
        c.fill(ring(32, 9, 7, 1.0) & box(20, 9, 44, 16), (200, 200, 196))
        return c
    if kind == "Hawaiian shirt":
        s = polygon(TUNIC) - polygon([(26, 9), (38, 9), (32, 20)])
        draw(c, s, (40, 150, 170))
        for i in range(9):
            x = 16 + hash2(i, 1, 77) * 32
            y = 16 + hash2(i, 2, 77) * 34
            fl = star(x, y, 3.6, 1.6, 5, i * 0.4)
            c.fill(fl & s, ((236, 90, 120), (250, 200, 60), (250, 240, 230))[i % 3])
            c.fill(circle(x, y, 0.9) & s, (250, 220, 80))
        c.fill(segment(32, 20, 32, 52, 0.5), (20, 80, 90))
        return c
    if kind == "leather jacket":
        s = polygon(TUNIC) - polygon([(26, 9), (38, 9), (32, 22)])
        draw(c, s, (52, 40, 38))
        c.fill(polygon([(26, 9), (32, 22), (22, 18)]), tone((52, 40, 38), 1.3))
        c.fill(polygon([(38, 9), (32, 22), (42, 18)]), tone((52, 40, 38), 1.2))
        c.fill(segment(33, 22, 35, 52, 0.6), (190, 190, 196))
        return c
    raise KeyError(kind)


def cloak(base, hood=False, tattered=False, trim=None, clasp=GOLD, sleeves=False, belt=None, sheen=False):
    c = new()
    shadow(c, 33, 57, 22, 4)
    hem = []
    for i in range(9):
        x = 12 + i * 5
        y = 56 if not tattered else 50 + 6 * hash2(i, 3, 41)
        hem.append((x, y))
    pts = [(26, 10), (38, 10), (46, 22), (52, 56)] + hem[::-1][1:-1] + [(12, 56), (18, 22)]
    if sleeves:
        pts = [(26, 10), (38, 10), (48, 16), (56, 34), (50, 36), (46, 28), (48, 56), (16, 56), (18, 28), (14, 36), (8, 34), (16, 16)]
    s = polygon(pts)

    def folds(x, y):
        return 1.0 - 0.22 * (0.5 + 0.5 * math.sin((x - 32) * 0.55 + y * 0.05)) * clamp((y - 18) / 30.0)
    _patterned(c, s, base, folds)
    if sheen:
        c.fill(s, lambda x, y, d: (255, 255, 255, 0.35 * math.exp(-((x - y * 0.5 - 6) ** 2) / 30.0)))
    if trim:
        c.fill(s - s.grow(-2.2), trim + (0.9,))
    if hood:
        draw(c, ellipse(32, 12, 10, 7), tone(base, 0.85), shadow=0.0)
        c.fill(ellipse(32, 13, 6, 4), tone(base, 0.4))
    else:
        draw(c, box(24, 8, 40, 13, 3), tone(base, 0.9), shadow=0.0)
    if belt:
        c.fill(box(17, 33, 47, 36) & s, belt)
    if clasp:
        draw(c, circle(32, 15, 2.2), clasp, shadow=0.0, width=0.8)
    return c


def apron():
    c = new()
    shadow(c, 33, 56, 18, 4)
    c.fill(segment(22, 10, 32, 4, 0.7), (230, 226, 216))
    c.fill(segment(42, 10, 32, 4, 0.7), (230, 226, 216))
    s = polygon([(22, 10), (42, 10), (42, 24), (48, 26), (46, 56), (18, 56), (16, 26), (22, 24)])
    draw(c, s, (226, 222, 210))
    draw(c, box(24, 34, 40, 44, 1.5), (210, 204, 190), shadow=0.0, width=0.8)
    for i, col in enumerate(((120, 200, 90), (200, 60, 120))):
        c.fill(circle(28 + i * 8, 20, 2.2), col + (0.6,))
    c.fill(segment(14, 27, 6, 34, 0.7), (230, 226, 216))
    c.fill(segment(50, 27, 58, 34, 0.7), (230, 226, 216))
    return c


def cloth():
    c = new()
    shadow(c, 33, 50, 22, 4)
    s = polygon([(12, 22), (40, 14), (54, 26), (50, 46), (22, 50), (10, 38)])
    _patterned(c, s, (176, 150, 196), lambda x, y: 1.0 - 0.18 * (0.5 + 0.5 * math.sin(x * 0.4 - y * 0.3)))
    return c


def helmet(kind):
    c = new()
    shadow(c, 33, 52, 20, 4)
    if kind == "leather hat":
        draw(c, ellipse(32, 44, 22, 6), LEATHER)
        draw(c, ellipse(32, 34, 14, 14) & box(0, 0, 64, 44), (150, 110, 60))
        c.fill(polygon([(40, 30), (52, 20), (44, 34)]), (120, 160, 80))
    elif kind == "iron skull cap":
        draw(c, ellipse(32, 40, 18, 16) & box(0, 0, 64, 42), IRON)
        c.fill(box(14, 38, 50, 42), tone(IRON, 0.7))
        for x in range(18, 48, 6):
            c.fill(circle(x, 40, 1.0), (170, 170, 170))
    elif kind == "hard hat":
        draw(c, ellipse(32, 44, 22, 5), (220, 190, 40))
        draw(c, ellipse(32, 40, 16, 16) & box(0, 0, 64, 44), (232, 200, 50), rim=0.7)
        c.fill(box(30, 24, 34, 42, 1), (250, 230, 120, 0.7))
    elif kind == "fedora":
        draw(c, ellipse(32, 44, 24, 6), (90, 70, 56))
        draw(c, polygon([(20, 44), (22, 24), (32, 20), (42, 24), (44, 44)]), (110, 86, 66))
        c.fill(box(21, 36, 43, 41), (40, 30, 28))
        c.fill(segment(26, 22, 38, 22, 1.0), (70, 54, 44))
    elif kind == "conical hat":
        draw(c, ellipse(32, 48, 22, 5), (60, 50, 120))
        draw(c, polygon([(18, 48), (34, 4), (46, 48)]), (76, 64, 150))
        for x, y in ((30, 26), (36, 36), (28, 40), (38, 18)):
            c.fill(star(x, y, 2.6, 1.0, 5), (250, 220, 100))
    elif kind == "dented pot":
        draw(c, polygon([(16, 26), (48, 26), (46, 50), (18, 50)]), (120, 116, 114), rim=0.7)
        c.fill(ellipse(32, 26, 16, 4), (60, 56, 56))
        c.fill(ellipse(26, 38, 4, 3), (80, 76, 76, 0.7))
        draw(c, segment(48, 30, 58, 26, 1.8), (90, 86, 86), shadow=0)
    else:
        metal = {"crystal helmet": (200, 230, 246), "plumed helmet": STEEL, "etched helmet": STEEL,
                 "crested helmet": STEEL, "visored helmet": STEEL}[kind]
        if kind == "crested helmet":
            draw(c, polygon([(22, 18), (32, 8), (44, 18), (40, 24), (24, 24)]), (180, 40, 40))
        if kind == "plumed helmet":
            draw(c, ellipse(40, 14, 10, 5), (200, 40, 50))
            c.fill(segment(32, 22, 46, 10, 1.0), (240, 90, 90, 0.8))
        hs = ellipse(32, 38, 16, 17) & box(0, 0, 64, 50)
        draw(c, hs, metal, rim=0.7, alpha=0.8 if kind == "crystal helmet" else 1.0)
        c.fill(box(16, 44, 48, 50, 1), tone(metal, 0.7))
        if kind == "visored helmet":
            c.fill(box(19, 34, 45, 38, 1), (30, 26, 30))
            for x in range(22, 44, 4):
                c.fill(segment(x, 39, x, 44, 0.6), (40, 36, 40))
        elif kind == "etched helmet":
            for i in range(5):
                c.fill(ring(32, 38, 6 + i * 2.4, 0.35) & box(16, 24, 48, 44), (60, 56, 70, 0.6))
            c.fill(box(29, 34, 35, 48), (40, 36, 40))
        elif kind == "crystal helmet":
            sparkle(c, 25, 28, 3)
        else:
            c.fill(polygon([(29, 32), (35, 32), (34, 48), (30, 48)]), (40, 36, 40))
        highlight(c, hs, 0.4)
    return c


def dragon_scales(base):
    c = new()
    shadow(c, 33, 50, 22, 4)
    for i, (x, y) in enumerate(((22, 32), (38, 28), (30, 40), (44, 42), (18, 44))):
        s = polygon([(x - 7, y - 4), (x, y - 9), (x + 7, y - 4), (x + 5, y + 6), (x, y + 9), (x - 5, y + 6)])
        draw(c, s, tone(base, 0.95 + 0.05 * i), width=1.2, rim=0.7)
        c.fill(segment(x, y - 7, x, y + 7, 0.5), tone(base, 0.6) + (0.7,))
    if base == DRAGONS["shimmering"]:
        c.map(lambda r, g, b, a, x, y: (r * 0.8 + 50 * math.sin(x * 0.3), g, b * 0.8 + 50 * math.cos(y * 0.3), a))
    return c


def shield(kind):
    c = new()
    shadow(c, 33, 54, 20, 4)
    if kind in ("large round shield", "polished silver shield"):
        s = circle(32, 32, 20)
        metal = MATERIALS["silver"] if kind == "polished silver shield" else IRON
        draw(c, s, metal, rim=0.8)
        if kind == "polished silver shield":
            c.fill(s, lambda x, y, d: (255, 255, 255, 0.5 * math.exp(-((x - y - 6) ** 2) / 40.0)))
            sparkle(c, 22, 20, 4)
        else:
            c.fill(ring(32, 32, 14, 1.0), tone(IRON, 0.6))
            draw(c, circle(32, 32, 5), STEEL, shadow=0.0)
        return c
    s = polygon([(14, 12), (50, 12), (50, 30), (32, 56), (14, 30)])
    if kind == "wooden shield":
        _patterned(c, s, (150, 104, 60), lambda x, y: 0.7 if int(x) % 7 == 0 else 1.0)
        draw(c, circle(32, 28, 4), IRON, shadow=0.0)
        return c
    if kind == "large shield":
        s = box(14, 6, 50, 58, 4)
        draw(c, s, (130, 120, 116), rim=0.7)
        c.fill(s - s.grow(-3), STEEL)
        c.fill(segment(32, 10, 32, 54, 1.5), tone(STEEL, 0.8))
        c.fill(segment(18, 32, 46, 32, 1.5), tone(STEEL, 0.8))
        return c
    if kind == "blue and green shield":
        s = ellipse(32, 32, 16, 22)
        draw(c, s, (40, 90, 170))
        c.fill(s & polygon([(0, 64), (64, 0), (64, 64)]), (40, 140, 80))
        c.fill(star(32, 32, 7, 3, 6), (220, 230, 236))
        return c
    if kind == "white-handed shield":
        draw(c, s, (30, 28, 30))
        hand = union(box(27, 26, 37, 36, 2), *[segment(28 + i * 2.6, 26, 28 + i * 2.6, 18, 1.1) for i in range(4)],
                     segment(27, 31, 23, 27, 1.2))
        c.fill(hand, (240, 238, 230))
        return c
    if kind == "red-eyed shield":
        draw(c, s, (70, 60, 50))
        c.fill(ellipse(32, 28, 9, 5), (220, 40, 30))
        c.fill(ellipse(32, 28, 2, 4.5), (20, 10, 10))
        return c
    raise KeyError(kind)


def gloves(base, cuff, studs=False, fingerless=False):
    c = new()
    shadow(c, 33, 54, 18, 4)
    for dx, flip in ((-6, 0), (6, 1)):
        x0 = 26 + dx
        hand = union(box(x0 - 6, 24, x0 + 6, 42, 3),
                     *[segment(x0 - 4.5 + i * 3, 24, x0 - 4.5 + i * 3, 12 + abs(i - 1.5) * 2 if not fingerless else 20, 1.4) for i in range(4)],
                     segment(x0 + (6 if not flip else -6), 34, x0 + (10 if not flip else -10), 26, 1.6))
        draw(c, hand.move(4 if flip else 0, 4 if flip else 0), base, width=1.2)
        draw(c, box(x0 - 6.5, 42, x0 + 6.5, 50, 1.5).move(4 if flip else 0, 4 if flip else 0), cuff, shadow=0.0, width=1.0)
        if studs:
            for i in range(4):
                c.fill(circle(x0 - 4.5 + i * 3 + (4 if flip else 0), 26 + (4 if flip else 0), 0.9), (220, 220, 230))
    return c


def boot(base, height=1.0, sole=(50, 40, 34), extra=None):
    c = new()
    shadow(c, 33, 56, 22, 4)
    top = 52 - 38 * height
    for dx in (-6, 6):
        s = polygon([(20 + dx, top), (34 + dx, top), (34 + dx, 44), (48 + dx, 46), (50 + dx, 52), (20 + dx, 52)])
        draw(c, s.move(0, -2 if dx < 0 else 0), base, width=1.2)
        c.fill(box(19 + dx, 51 - (2 if dx < 0 else 0), 51 + dx, 54 - (2 if dx < 0 else 0), 1.2), sole)
        if extra:
            extra(c, dx, top - (2 if dx < 0 else 0))
    return c


def _buckle(c, dx, top):
    draw(c, box(22 + dx, 36, 32 + dx, 41, 1), GOLD, shadow=0.0, width=0.8)
    c.fill(box(25 + dx, 37.5, 29 + dx, 39.5), (60, 50, 40))


def _laces(c, dx, top):
    for y in range(int(top) + 4, 44, 4):
        c.fill(segment(30 + dx, y, 34 + dx, y + 2, 0.5), (236, 226, 200))


def _fur(c, dx, top):
    draw(c, box(18 + dx, top - 2, 36 + dx, top + 6, 3), (236, 236, 236), shadow=0.0, width=0.8)


def _spur(c, dx, top):
    c.fill(segment(20 + dx, 44, 15 + dx, 44, 0.8), (210, 200, 160))
    c.fill(star(14 + dx, 44, 2.5, 1, 5), (210, 200, 160))


def _hob(c, dx, top):
    draw(c, box(20 + dx, 44, 50 + dx, 52, 2), (130, 130, 136), shadow=0.0, width=1.0)


def _mud(c, dx, top):
    for i in range(6):
        c.fill(circle(22 + dx + hash2(i, 1, 9) * 26, 42 + hash2(i, 2, 9) * 8, 2.0), (90, 70, 40, 0.8))


def table():
    t = {
        "leather hat": lambda: helmet("leather hat"),
        "iron skull cap": lambda: helmet("iron skull cap"),
        "hard hat": lambda: helmet("hard hat"),
        "fedora": lambda: helmet("fedora"),
        "conical hat": lambda: helmet("conical hat"),
        "dented pot": lambda: helmet("dented pot"),
    }
    for h in ("crystal helmet", "plumed helmet", "etched helmet", "crested helmet", "visored helmet"):
        t[h] = (lambda k: lambda: helmet(k))(h)
    for colour, base in DRAGONS.items():
        t["%s dragon scale mail" % colour] = (lambda b: lambda: body("scale", b))(base)
        t["%s dragon scales" % colour] = (lambda b: lambda: dragon_scales(b))(base)
    t.update({
        "plate mail": lambda: body("plate", STEEL),
        "crystal plate mail": lambda: body("crystal", (200, 230, 246)),
        "bronze plate mail": lambda: body("plate", MATERIALS["bronze"]),
        "splint mail": lambda: body("splint", STEEL),
        "banded mail": lambda: body("banded", (150, 150, 160)),
        "dwarvish mithril-coat": lambda: body("mithril", (196, 204, 220)),
        "elven mithril-coat": lambda: body("mithril", (220, 232, 246)),
        "chain mail": lambda: body("chain", (150, 154, 164)),
        "crude chain mail": lambda: body("chain", (100, 92, 86)),
        "scale mail": lambda: body("scale", (150, 150, 156)),
        "studded leather armor": lambda: body("studded", LEATHER),
        "ring mail": lambda: body("ring", (140, 140, 146)),
        "crude ring mail": lambda: body("ring", (96, 88, 80)),
        "leather armor": lambda: body("leather", LEATHER),
        "leather jacket": lambda: shirt("leather jacket"),
        "Hawaiian shirt": lambda: shirt("Hawaiian shirt"),
        "T-shirt": lambda: shirt("T-shirt"),
        "mummy wrapping": lambda: body("mummy", (214, 204, 172)),
        "faded pall": lambda: cloak((150, 160, 150), hood=True, clasp=(200, 210, 220)),
        "coarse mantelet": lambda: cloak((110, 96, 70), clasp=(90, 80, 70)),
        "hooded cloak": lambda: cloak((110, 76, 50), hood=True),
        "slippery cloak": lambda: cloak((60, 90, 70), sheen=True),
        "robe": lambda: cloak((160, 40, 40), sleeves=True, belt=(220, 176, 60), clasp=None),
        "apron": apron,
        "leather cloak": lambda: cloak(LEATHER, clasp=BRASS),
        "tattered cape": lambda: cloak((90, 80, 110), tattered=True),
        "opera cloak": lambda: cloak((26, 24, 30), trim=(180, 30, 40)),
        "ornamental cope": lambda: cloak((120, 30, 120), trim=GOLD),
        "piece of cloth": cloth,
        "wooden shield": lambda: shield("wooden shield"),
        "blue and green shield": lambda: shield("blue and green shield"),
        "white-handed shield": lambda: shield("white-handed shield"),
        "red-eyed shield": lambda: shield("red-eyed shield"),
        "large shield": lambda: shield("large shield"),
        "large round shield": lambda: shield("large round shield"),
        "polished silver shield": lambda: shield("polished silver shield"),
        "old gloves": lambda: gloves((130, 96, 60), (110, 80, 50)),
        "padded gloves": lambda: gloves((200, 190, 160), (170, 160, 130)),
        "riding gloves": lambda: gloves((70, 46, 30), (150, 100, 50)),
        "fencing gloves": lambda: gloves((236, 232, 220), (60, 60, 70), studs=True),
        "walking shoes": lambda: boot((110, 70, 40), 0.25),
        "hard shoes": lambda: boot((120, 120, 128), 0.3, (70, 70, 76)),
        "jackboots": lambda: boot((40, 34, 36), 1.0),
        "combat boots": lambda: boot((80, 84, 60), 0.7, extra=_laces),
        "jungle boots": lambda: boot((60, 100, 60), 0.75, extra=_laces),
        "hiking boots": lambda: boot((150, 100, 50), 0.6, extra=_hob),
        "mud boots": lambda: boot((50, 80, 60), 0.8, extra=_mud),
        "buckled boots": lambda: boot((90, 56, 34), 0.75, extra=_buckle),
        "riding boots": lambda: boot((70, 40, 26), 1.0, extra=_spur),
        "snow boots": lambda: boot((150, 120, 90), 0.75, extra=_fur),
    })
    return t


def sprites(tiles):
    tab = table()
    tab["generic armor"] = lambda: grey(body("chain", (150, 154, 164)))
    out, made = {}, {}
    for tile in tiles:
        if tile.section != "objects":
            continue
        app = look(tile)
        if tile.oclass == "generic" and app == "armor":
            app = "generic armor"
        elif tile.oclass != "armor":
            continue
        if app not in made:
            made[app] = tab[app]()
        out[tile.key] = [made[app]]
    return out
