"""Food: rations, meat, fruit and vegetables, sweets, globs and tins, each
hand-designed; the four globs share one drawing in their own colours."""

import math

from canvas import box, circle, ellipse, hash2, polygon, ring, segment, union
from items import grey, highlight, look, new, shadow
from paint import draw, tone

MEAT = (170, 70, 60)
BREAD = (214, 170, 100)
WRAP = (150, 140, 110)


def _blob(c, cx, cy, r, base, seed_value, wob=0.18, **kw):
    pts = []
    for i in range(14):
        a = i * math.pi * 2 / 14
        rr = r * (1 + wob * (hash2(i, 0, seed_value) - 0.5) * 2)
        pts.append((cx + rr * math.cos(a), cy + rr * 0.8 * math.sin(a)))
    s = polygon(pts)
    draw(c, s, base, **kw)
    return s


def tripe():
    c = new()
    shadow(c, 33, 50, 18, 4)
    s = _blob(c, 32, 38, 16, (200, 150, 140), 3)
    for i in range(6):
        c.fill(segment(20 + i * 4, 32, 22 + i * 4, 44, 0.6) & s, (150, 100, 90, 0.7))
    return c


def corpse():
    c = new()
    shadow(c, 33, 50, 22, 5)
    s = _blob(c, 32, 38, 19, (150, 70, 56), 11, 0.25)
    for i in range(5):
        c.fill(segment(18 + i * 6, 30, 20 + i * 6, 44, 1.0) & s, (236, 226, 200, 0.85))
    c.fill(ellipse(28, 34, 5, 3) & s, (190, 50, 50, 0.6))
    return c


def egg():
    c = new()
    shadow(c, 33, 48, 12, 3)
    s = ellipse(32, 36, 10, 13)
    draw(c, s, (240, 232, 214), rim=0.6)
    highlight(c, s)
    return c


def meatball(r=9):
    c = new()
    shadow(c, 33, 46 + r / 3, r + 4, 3)
    s = _blob(c, 32, 40 - r / 3, r, (130, 70, 50), 5, 0.08)
    c.fill(s, lambda x, y, d: (60, 30, 20, 0.5) if hash2(int(x), int(y), 3) > 0.8 else None)
    highlight(c, s, 0.3)
    return c


def meat_stick():
    c = new()
    shadow(c, 33, 48, 18, 4)
    draw(c, segment(16, 46, 48, 20, 3.2), (140, 60, 44), rim=0.6)
    for i in range(4):
        x, y = 20 + i * 8, 43 - i * 6.5
        c.fill(segment(x - 2, y - 2, x + 2, y + 2, 0.5), (90, 30, 20, 0.8))
    return c


def meat_ring():
    c = new()
    shadow(c, 33, 48, 16, 4)
    draw(c, ellipse(32, 38, 14, 9) - ellipse(32, 38, 7, 4), (140, 64, 50), rim=0.6)
    return c


def glob(col):
    c = new()
    shadow(c, 33, 50, 16, 4)
    s = _blob(c, 32, 40, 14, col, 17, 0.22)
    highlight(c, s, 0.6)
    c.fill(circle(24, 48, 2.2), col)
    return c


def leaf(col, kelp=False):
    c = new()
    shadow(c, 33, 48, 18, 4)
    if kelp:
        pts = [(20, 54), (26, 44), (22, 32), (30, 22), (28, 10)]
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            draw(c, segment(a[0], a[1], b[0], b[1], 4.0), col, shadow=0.0 if i else 0.3, rim=0.5)
        draw(c, ellipse(40, 30, 5, 10), tone(col, 0.9), shadow=0.0)
        return c
    s = polygon([(14, 46), (24, 30), (40, 20), (52, 16), (46, 32), (30, 44)])
    draw(c, s, col, rim=0.6)
    c.fill(segment(16, 45, 50, 18, 0.6), tone(col, 1.3))
    for i in range(4):
        x, y = 22 + i * 7, 39 - i * 5.5
        c.fill(segment(x, y, x - 2, y - 6, 0.4), tone(col, 1.2))
    return c


def fruit(col, shape="round", leafy=True):
    c = new()
    shadow(c, 33, 50, 14, 4)
    if shape == "pear":
        s = union(circle(32, 40, 11), circle(32, 28, 7))
    elif shape == "melon":
        s = ellipse(32, 38, 18, 13)
    else:
        s = circle(32, 38, 12)
    draw(c, s, col, rim=0.6)
    if shape == "melon":
        for i in range(-3, 4):
            c.fill(ellipse(32 + i * 5, 38, 1.0, 12) & s, tone(col, 0.7) + (0.6,))
    if shape == "orange":
        c.fill(s, lambda x, y, d: (0, 0, 0, 0.12) if hash2(int(x), int(y), 1) > 0.7 else None)
    highlight(c, s, 0.55)
    top = 24 if shape != "pear" else 20
    if shape != "melon":
        c.fill(segment(32, top + 2, 34, top - 4, 0.9), (90, 60, 30))
    if leafy:
        draw(c, ellipse(38, top - 2, 5, 2.4), (60, 140, 50), shadow=0.0, width=0.8)
    return c


def banana():
    c = new()
    shadow(c, 33, 48, 18, 4)
    s = ring(32, 18, 24, 4.2) & box(10, 30, 56, 50)
    draw(c, s, (240, 210, 60), rim=0.6)
    c.fill(circle(12, 33, 2), (90, 70, 30))
    c.fill(circle(52, 33, 2), (90, 70, 30))
    return c


def carrot():
    c = new()
    shadow(c, 33, 48, 18, 4)
    draw(c, polygon([(20, 22), (28, 18), (52, 50)]).grow(1), (236, 120, 30), rim=0.6)
    for i in range(3):
        c.fill(segment(28 + i * 5, 28 + i * 7, 32 + i * 5, 26 + i * 7, 0.5), (180, 80, 20))
    for dx in (-4, 0, 4):
        draw(c, segment(23, 20, 16 + dx, 8, 1.3), (70, 150, 60), shadow=0.0, width=0.6)
    return c


def wolfsbane():
    c = new()
    shadow(c, 33, 52, 12, 3)
    c.fill(segment(32, 54, 32, 16, 1.0), (70, 120, 50))
    for i in range(5):
        y = 16 + i * 7
        draw(c, ellipse(32 + (3 if i % 2 else -3), y, 4, 3), (110, 70, 180), shadow=0.0, width=0.8)
    draw(c, ellipse(24, 44, 6, 2.5), (70, 130, 50), shadow=0.0)
    return c


def garlic():
    c = new()
    shadow(c, 33, 50, 12, 3)
    s = union(ellipse(32, 40, 11, 10), polygon([(30, 32), (34, 32), (32, 18)]))
    draw(c, s, (240, 232, 214), rim=0.6)
    for dx in (-5, 0, 5):
        c.fill(segment(32 + dx * 0.4, 31, 32 + dx, 48, 0.4), (200, 186, 160))
    return c


def slime_mold():
    c = new()
    shadow(c, 33, 50, 14, 4)
    s = _blob(c, 32, 40, 12, (150, 180, 60), 23, 0.25)
    for i in range(4):
        c.fill(circle(26 + hash2(i, 1, 4) * 12, 34 + hash2(i, 2, 4) * 10, 1.6), (220, 236, 120, 0.8))
    highlight(c, s, 0.4)
    return c


def royal_jelly():
    c = new()
    shadow(c, 33, 50, 14, 4)
    s = _blob(c, 32, 40, 11, (240, 210, 120), 9, 0.15)
    c.fill(s, (255, 236, 160, 0.4))
    highlight(c, s, 0.7)
    return c


def cream_pie():
    c = new()
    shadow(c, 33, 50, 20, 4)
    draw(c, polygon([(12, 38), (52, 38), (48, 48), (16, 48)]), BREAD)
    draw(c, ellipse(32, 36, 20, 7), (250, 246, 236), shadow=0.0)
    for x in range(16, 50, 6):
        c.fill(circle(x, 34, 2.4), (255, 252, 246))
    c.fill(circle(32, 30, 3), (200, 30, 40))
    return c


def candy_bar():
    c = new()
    shadow(c, 33, 48, 20, 4)
    draw(c, polygon([(12, 30), (48, 22), (52, 34), (16, 42)]), (90, 50, 140), rim=0.5)
    c.fill(polygon([(26, 27), (36, 25), (40, 37), (30, 39)]), (240, 220, 160))
    c.fill(polygon([(10, 28), (14, 30), (16, 42), (12, 44)]), (110, 70, 40))
    return c


def fortune_cookie():
    c = new()
    shadow(c, 33, 48, 16, 4)
    s = ellipse(32, 38, 15, 9) - circle(32, 46, 6)
    draw(c, s, (226, 180, 100), rim=0.6)
    c.fill(box(30, 38, 46, 41), (250, 250, 246))
    return c


def pancake():
    c = new()
    shadow(c, 33, 48, 20, 4)
    for i in range(3):
        draw(c, ellipse(32, 44 - i * 4, 18, 6), (220, 170, 90), shadow=0.0 if i else 0.3, rim=0.5)
    c.fill(ellipse(32, 35, 10, 3), (180, 110, 30, 0.8))
    draw(c, box(28, 30, 36, 34, 1), (250, 230, 140), shadow=0.0, width=0.6)
    return c


def wafer():
    c = new()
    shadow(c, 33, 48, 18, 4)
    draw(c, polygon([(16, 30), (44, 22), (50, 40), (22, 48)]), (236, 214, 160), rim=0.5)
    c.fill(polygon([(16, 30), (44, 22), (46, 27), (18, 35)]), (100, 150, 80))
    c.fill(segment(22, 40, 46, 33, 0.4), (200, 170, 120))
    return c


def ration(col, label=None, size=1.0):
    c = new()
    shadow(c, 33, 50, 20, 4)
    w, h = 18 * size, 12 * size
    draw(c, box(32 - w, 40 - h, 32 + w, 48, 2), col, rim=0.5)
    draw(c, polygon([(32 - w, 40 - h), (32 + w, 40 - h), (32 + w - 4, 36 - h), (32 - w + 4, 36 - h)]), tone(col, 1.15), shadow=0.0)
    c.fill(box(32 - w, 41 - h / 2, 32 + w, 43 - h / 2), (240, 230, 200))
    if label:
        c.fill(box(26, 44 - h + 2, 38, 44 - h + 8), label)
    return c


def tin():
    c = new()
    shadow(c, 33, 52, 14, 4)
    draw(c, box(20, 26, 44, 50, 2), (180, 184, 190), rim=0.7)
    draw(c, ellipse(32, 26, 12, 4), (200, 204, 210), shadow=0.0)
    c.fill(box(20, 32, 44, 44), (200, 60, 50))
    for y in (28, 46):
        c.fill(segment(20, y, 44, y, 0.4), (120, 124, 130))
    return c


def table():
    t = {
        "tripe ration": tripe, "corpse": corpse, "egg": egg, "meatball": meatball,
        "meat stick": meat_stick, "enormous meatball": lambda: meatball(17), "meat ring": meat_ring,
        "glob of gray ooze": lambda: glob((140, 140, 146)),
        "glob of brown pudding": lambda: glob((120, 80, 40)),
        "glob of green slime": lambda: glob((110, 200, 60)),
        "glob of black pudding": lambda: glob((40, 36, 44)),
        "kelp frond": lambda: leaf((60, 120, 60), kelp=True),
        "eucalyptus leaf": lambda: leaf((110, 160, 140)),
        "apple": lambda: fruit((200, 40, 40)),
        "orange": lambda: fruit((240, 140, 30), "orange"),
        "pear": lambda: fruit((190, 200, 70), "pear"),
        "melon": lambda: fruit((120, 180, 80), "melon", False),
        "banana": banana, "carrot": carrot, "sprig of wolfsbane": wolfsbane,
        "clove of garlic": garlic, "slime mold": slime_mold, "lump of royal jelly": royal_jelly,
        "cream pie": cream_pie, "candy bar": candy_bar, "fortune cookie": fortune_cookie,
        "pancake": pancake, "lembas wafer": wafer,
        "cram ration": lambda: ration((170, 150, 110)),
        "food ration": lambda: ration((150, 120, 80), size=1.15),
        "K-ration": lambda: ration((110, 120, 80), (230, 230, 220), 0.8),
        "C-ration": lambda: ration((120, 110, 80), (200, 60, 50), 0.8),
        "tin": tin,
    }
    t["generic food"] = lambda: grey(fruit((200, 40, 40)))
    return t


def sprites(tiles):
    tab = table()
    out, made = {}, {}
    for tile in tiles:
        if tile.section != "objects":
            continue
        app = look(tile)
        if tile.oclass == "generic" and app == "food":
            app = "generic food"
        elif tile.oclass != "food":
            continue
        if app not in made:
            made[app] = tab[app]()
        out[tile.key] = [made[app]]
    return out
