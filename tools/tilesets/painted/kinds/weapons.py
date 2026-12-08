"""Weapons, each laid on the diagonal, point to the top right, as a thing
lying on the floor. Hand-designed for each kind of weapon; the words of
its appearance pick the finish: "runed" is pale, leaf-shaped and faintly
engraved, "crude" dark and notched, "stout" and "broad" heavy, "silver"
bright."""

import math

from canvas import box, circle, ellipse, polygon, ring, segment, star, union
from items import grey, Turned, look, new, shadow, sparkle
from paint import draw, tone

STEEL = (172, 178, 190)
IRON = (112, 108, 110)
SILVER = (214, 218, 230)
ELVEN = (196, 214, 224)
WOOD = (132, 88, 50)
DARK_WOOD = (92, 60, 36)
LEATHER = (104, 64, 38)
GOLD = (222, 178, 64)
BRASS = (196, 160, 74)


def finish(words):
    """(blade colour, hilt colour, notched?, runed?) from an appearance."""
    if "silver" in words:
        return SILVER, GOLD, False, False
    if "runed" in words:
        return ELVEN, (120, 150, 90), False, True
    if "crude" in words:
        return IRON, (70, 50, 36), True, False
    return STEEL, LEATHER, False, False


def _runes(c, t, x, y0, y1):
    for i, y in enumerate(range(int(y0), int(y1), 5)):
        a = (x - 0.8, y) if i % 2 else (x + 0.8, y)
        t.fill(c, segment(a[0], a[1], x, y + 2.5, 0.45), (150, 230, 255, 0.85))


def _blade(top, bottom, w, tip, curve=0.0, notched=False, leaf=False):
    """An upright blade from y=bottom up to its point at y=top."""
    n = 10
    left, right = [], []
    for i in range(n + 1):
        f = i / n
        y = bottom + (top + tip - bottom) * f
        ww = w * (1.0 + (0.35 * math.sin(f * math.pi) if leaf else 0.0))
        if notched and i % 3 == 1:
            ww *= 0.78
        off = curve * f * f
        left.append((32 - ww / 2 + off, y))
        right.append((32 + ww / 2 + off, y))
    return polygon(left + [(32 + curve + (0.5 if curve else 0), top)] + right[::-1])


def sword(words, top=6, guard=40, w=6.0, grip=12, curve=0.0, guard_w=16, two_hand=False):
    blade, hilt, notched, runed = finish(words)
    if "broad" in words or "stout" in words:
        w *= 1.35
    c = new()
    t = Turned()
    shadow(c, 34, 50, 22, 5)
    gl = grip + (6 if two_hand else 0)
    t.draw(c, box(29.5, guard, 34.5, guard + gl, 1.5), hilt, width=1.2)
    for y in range(int(guard + 2), int(guard + gl), 3):
        t.fill(c, segment(29.8, y, 34.2, y + 1.5, 0.45), tone(hilt, 0.6) + (0.8,))
    t.draw(c, circle(32, guard + gl + 2.5, 3.2), BRASS if not notched else IRON, width=1.2)
    t.draw(c, _blade(top, guard, w, 6 if not curve else 4, curve, notched, runed), blade,
           width=1.2, rim=0.7)
    t.fill(c, segment(32 + curve * 0.2, guard - 2, 32 + curve * 0.6, top + 10, 0.6), tone(blade, 1.35) + (0.8,))
    if runed:
        _runes(c, t, 32, top + 12, guard - 4)
    gw = guard_w / 2
    if curve:
        t.draw(c, ellipse(32, guard + 0.5, 5, 2.4), BRASS, width=1.2)
    else:
        t.draw(c, box(32 - gw, guard - 1.5, 32 + gw, guard + 2, 1.5), BRASS if not notched else IRON, width=1.2)
    x, y = t.point(33, top + 9)
    sparkle(c, x, y, 2.5)
    return c


def dagger(words, kind="dagger"):
    blade, hilt, notched, runed = finish(words)
    c = new()
    t = Turned()
    shadow(c, 33, 48, 16, 4)
    if kind == "worm tooth":
        draw(c, polygon([(18, 46), (24, 30), (36, 18), (46, 14), (34, 26), (28, 40)]), (236, 226, 196), rim=0.6)
        return c
    if kind == "crysknife":
        t.draw(c, box(30, 38, 34, 50, 1.5), (226, 216, 186), width=1.2)
        t.draw(c, _blade(16, 38, 6.5, 6, 3.0), (236, 230, 206), width=1.2, rim=0.7)
        return c
    if kind == "scalpel":
        t.draw(c, box(30.5, 30, 33.5, 50, 1.2), SILVER, width=1.0)
        t.draw(c, polygon([(30.5, 30), (33.5, 30), (33, 22), (31, 18)]), STEEL, width=1.0)
        return c
    if kind == "knife":
        t.draw(c, box(29.5, 36, 34.5, 50, 2), DARK_WOOD, width=1.2)
        t.draw(c, polygon([(29.5, 36), (34.5, 36), (34.5, 22), (29.5, 16)]), STEEL, width=1.2, rim=0.7)
        return c
    if kind == "stiletto":
        t.draw(c, box(30, 38, 34, 50, 1.5), (40, 36, 40), width=1.2)
        t.draw(c, _blade(12, 38, 3.4, 7), STEEL, width=1.1, rim=0.7)
        t.draw(c, box(26, 37, 38, 39.5, 1), STEEL, width=1.0)
        return c
    if kind == "athame":
        t.draw(c, box(29.5, 36, 34.5, 50, 2), (30, 26, 32), width=1.2)
        t.draw(c, _blade(16, 36, 7.5, 7), STEEL, width=1.2, rim=0.7)
        t.draw(c, box(25, 35, 39, 38, 1.5), (30, 26, 32), width=1.0)
        t.draw(c, circle(32, 52, 3), (180, 30, 40), width=1.0)
        return c
    t.draw(c, box(30, 37, 34, 49, 1.5), hilt, width=1.2)
    t.draw(c, circle(32, 51, 2.6), BRASS if not notched else IRON, width=1.0)
    t.draw(c, _blade(16, 37, 6, 6, 0, notched, runed), blade, width=1.2, rim=0.7)
    t.fill(c, segment(32, 35, 32, 22, 0.5), tone(blade, 1.35) + (0.8,))
    if runed:
        _runes(c, t, 32, 24, 34)
    t.draw(c, box(26, 36, 38, 38.5, 1), BRASS if not notched else IRON, width=1.0)
    return c


def _shaft(c, t, y0, y1, colour=WOOD, r=1.8, bands=()):
    t.draw(c, segment(32, y0, 32, y1, r), colour, width=1.1, rim=0.6)
    for y in bands:
        t.fill(c, box(32 - r - 0.4, y, 32 + r + 0.4, y + 2), (90, 80, 76))


def spear(words, kind="spear"):
    blade, hilt, notched, runed = finish(words)
    c = new()
    t = Turned()
    shadow(c, 34, 50, 24, 5)
    shaft = (190, 180, 100) if "bamboo" in words else WOOD
    _shaft(c, t, 16, 62, shaft, 1.7 if kind != "javelin" else 1.3)
    if kind == "trident":
        for dx in (-6, 0, 6):
            t.draw(c, segment(32 + dx, 4 if dx == 0 else 7, 32 + dx, 18, 1.3), STEEL, width=1.0)
        t.draw(c, box(25, 16, 39, 19, 1.4), STEEL, width=1.0)
        return c
    w = 7.0 if "stout" not in words else 9.5
    head = _blade(2, 18, w, 7, 0, notched, runed)
    t.draw(c, head, blade, width=1.2, rim=0.7)
    t.fill(c, segment(32, 16, 32, 6, 0.5), tone(blade, 1.35) + (0.7,))
    t.draw(c, box(30, 17, 34, 21, 1), (90, 80, 76) if not runed else (120, 150, 90), width=1.0)
    return c


def arrow(words, kind="arrow"):
    blade, hilt, notched, runed = finish(words)
    c = new()
    t = Turned(45, 32, 32)
    shadow(c, 33, 48, 18, 4)
    shaft = (190, 180, 100) if "bamboo" in words else (170, 128, 76)
    if kind == "crossbow bolt":
        t.draw(c, segment(32, 16, 32, 48, 1.5), (150, 110, 70), width=1.0)
        t.draw(c, polygon([(28.5, 18), (35.5, 18), (32, 10)]), IRON, width=1.0)
        for s in (-1, 1):
            t.draw(c, polygon([(32, 40), (32 + s * 4.5, 46), (32 + s * 4.5, 50), (32, 47)]), (200, 60, 40), width=0.8)
        return c
    if kind == "dart":
        t.draw(c, segment(32, 22, 32, 40, 1.4), (120, 120, 130), width=1.0)
        t.draw(c, polygon([(30, 24), (34, 24), (32, 14)]), STEEL, width=1.0)
        for s in (-1, 1):
            t.draw(c, polygon([(32, 34), (32 + s * 5, 42), (32, 40)]), (220, 210, 190), width=0.8)
        return c
    t.draw(c, segment(32, 14, 32, 56, 1.1), shaft, width=1.0)
    t.draw(c, polygon([(28.5, 16), (35.5, 16), (32, 6)] if not notched else
                      [(28, 17), (31, 14), (30, 12), (32, 5), (34, 12), (33, 14), (36, 17)]), blade, width=1.0)
    fl = (240, 236, 220) if not runed else (150, 200, 130)
    if notched:
        fl = (60, 50, 40)
    for s in (-1, 1):
        t.draw(c, polygon([(32, 46), (32 + s * 4, 50), (32 + s * 4, 57), (32, 54)]), fl, width=0.8)
    return c


def throwing_star():
    c = new()
    shadow(c, 33, 46, 14, 4)
    s = star(32, 32, 16, 5.5, 4, 0.3)
    draw(c, s - circle(32, 32, 2.6), STEEL, rim=0.7)
    sparkle(c, 25, 24, 2.5)
    return c


def boomerang():
    c = new()
    shadow(c, 33, 46, 20, 5)
    s = union(segment(14, 42, 32, 18, 4.5), segment(32, 18, 50, 42, 4.5))
    draw(c, s, (176, 120, 66), rim=0.6)
    c.fill(segment(18, 40, 31, 22, 0.8), (226, 190, 130, 0.7))
    return c


def axe(words, double=False):
    blade, hilt, notched, runed = finish(words)
    c = new()
    t = Turned(35)
    shadow(c, 34, 50, 20, 5)
    _shaft(c, t, 10, 58, WOOD, 2.0)
    head = polygon([(33, 12), (46, 6), (50, 16), (46, 26), (33, 20)])
    if double:
        head = head | polygon([(31, 12), (18, 6), (14, 16), (18, 26), (31, 20)])
    t.draw(c, head, blade, width=1.2, rim=0.7)
    t.fill(c, segment(48, 9, 48, 23, 0.7), tone(blade, 1.4) + (0.8,))
    t.draw(c, box(29, 10, 35, 22, 1.5), IRON, width=1.0)
    return c


def polearm(kind):
    c = new()
    t = Turned()
    shadow(c, 34, 50, 24, 5)
    _shaft(c, t, 18, 62, WOOD, 1.6)
    hx = {
        "partisan": polygon([(32, 2), (36, 12), (42, 16), (36, 18), (34, 22), (30, 22), (28, 18), (22, 16), (28, 12)]),
        "ranseur": union(_blade(4, 20, 4, 6), polygon([(26, 14), (30, 18), (34, 18), (38, 14), (36, 20), (28, 20)])),
        "spetum": union(_blade(3, 20, 5, 6), polygon([(24, 10), (30, 17), (30, 20), (24, 15)]),
                        polygon([(40, 10), (34, 17), (34, 20), (40, 15)])),
        "glaive": polygon([(30, 22), (30, 8), (34, 2), (38, 10), (36, 22)]),
        "halberd": union(_blade(4, 22, 3.5, 5), polygon([(33, 10), (44, 6), (44, 22), (33, 18)]),
                         polygon([(31, 12), (24, 16), (31, 16)])),
        "bardiche": polygon([(33, 6), (42, 4), (42, 28), (36, 30), (33, 24)]),
        "voulge": polygon([(33, 4), (40, 10), (40, 26), (33, 22)]),
        "fauchard": polygon([(30, 22), (30, 10), (36, 2), (44, 6), (36, 8), (34, 22)]),
        "guisarme": union(polygon([(30, 22), (30, 8), (34, 4), (36, 22)]),
                          ring(39, 9, 4.5, 1.3) - box(34, 9, 44, 16)),
        "bill-guisarme": union(polygon([(30, 22), (30, 8), (34, 2), (37, 22)]),
                               polygon([(37, 12), (42, 8), (40, 14)]), polygon([(30, 14), (25, 10), (27, 16)])),
        "lucern hammer": union(_blade(4, 20, 3, 4), box(33, 13, 41, 19, 1), polygon([(31, 13), (24, 16), (31, 19)])),
        "bec de corbin": union(_blade(6, 20, 3, 4), polygon([(33, 12), (44, 18), (33, 18)]), box(27, 12, 31, 18, 1)),
    }[kind]
    t.draw(c, hx, STEEL, width=1.2, rim=0.7)
    t.draw(c, box(30, 20, 34, 24, 1), IRON, width=1.0)
    return c


def mace(kind, words=()):
    c = new()
    t = Turned(40)
    shadow(c, 34, 50, 18, 5)
    metal = SILVER if "silver" in words else STEEL
    if kind == "club":
        t.draw(c, polygon([(30, 56), (34, 56), (38, 14), (32, 8), (26, 14)]), WOOD, width=1.2, rim=0.6)
        for y in (20, 30):
            t.draw(c, circle(32 + (y % 7) - 3, y, 1.4), DARK_WOOD, shadow=0.0, width=0.6)
        return c
    if kind == "aklys":
        t.draw(c, polygon([(30, 54), (34, 54), (37, 18), (32, 12), (27, 18)]), DARK_WOOD, width=1.2)
        c.fill(segment(*t.point(32, 54), *t.point(20, 60), 0.8), (150, 110, 70))
        c.fill(segment(*t.point(20, 60), *t.point(14, 50), 0.8), (150, 110, 70))
        return c
    if kind == "rubber hose":
        pts = [(12, 46), (18, 30), (30, 26), (40, 36), (50, 22), (52, 12)]
        draw(c, union(*[segment(a[0], a[1], b[0], b[1], 2.6) for a, b in zip(pts, pts[1:])]), (60, 56, 60), rim=0.5)
        return c
    if kind == "quarterstaff":
        t2 = Turned(45)
        shadow(c, 33, 50, 26, 5)
        t2.draw(c, segment(32, 2, 32, 62, 2.1), WOOD, width=1.1, rim=0.6)
        for y in (6, 58):
            t2.fill(c, box(29.6, y - 2, 34.4, y + 2, 1), IRON)
        return c
    _shaft(c, t, 22, 58, WOOD if kind != "war hammer" else DARK_WOOD, 1.9)
    t.draw(c, box(29, 50, 35, 58, 1.5), LEATHER, width=1.0)
    if kind == "mace":
        for a in range(0, 360, 60):
            ra = math.radians(a)
            t.draw(c, polygon([(32 + 4 * math.cos(ra - 0.3), 16 + 4 * math.sin(ra - 0.3)),
                               (32 + 9 * math.cos(ra), 16 + 9 * math.sin(ra)),
                               (32 + 4 * math.cos(ra + 0.3), 16 + 4 * math.sin(ra + 0.3))]), metal, width=1.0)
        t.draw(c, circle(32, 16, 6), metal, width=1.2, rim=0.7)
    elif kind == "morning star":
        for a in range(0, 360, 45):
            ra = math.radians(a)
            t.draw(c, polygon([(32 + 5 * math.cos(ra - 0.25), 14 + 5 * math.sin(ra - 0.25)),
                               (32 + 12 * math.cos(ra), 14 + 12 * math.sin(ra)),
                               (32 + 5 * math.cos(ra + 0.25), 14 + 5 * math.sin(ra + 0.25))]), STEEL, width=0.9)
        t.draw(c, circle(32, 14, 7), IRON, width=1.2, rim=0.7)
    elif kind == "war hammer":
        t.draw(c, box(24, 12, 40, 22, 1.5), STEEL, width=1.2, rim=0.7)
        t.draw(c, polygon([(32, 12), (35, 12), (33, 4)]), STEEL, width=1.0)
    elif kind == "flail":
        p0 = t.point(32, 22)
        links = [(p0[0] + 3 * i, p0[1] - 2 * i - 1) for i in range(1, 5)]
        for x, y in links:
            c.fill(ring(x, y, 1.8, 0.6), (90, 90, 96))
        bx, by = links[-1][0] + 6, links[-1][1] - 6
        for a in range(0, 360, 60):
            ra = math.radians(a)
            draw(c, segment(bx, by, bx + 9 * math.cos(ra), by + 9 * math.sin(ra), 1.0), STEEL, shadow=0, width=0.6)
        draw(c, circle(bx, by, 6), IRON, rim=0.7)
    return c


def pick(words):
    c = new()
    t = Turned(30)
    shadow(c, 34, 50, 20, 5)
    _shaft(c, t, 12, 60, WOOD, 2.0)
    head = polygon([(32, 10), (50, 18), (52, 22), (36, 18), (28, 18), (12, 22), (14, 18)])
    if "broad" in words:
        head = polygon([(32, 8), (52, 14), (54, 24), (36, 18), (28, 18), (10, 24), (12, 14)])
    t.draw(c, head, IRON if "broad" in words else STEEL, width=1.2, rim=0.7)
    return c


def lance():
    c = new()
    t = Turned()
    shadow(c, 34, 50, 26, 5)
    t.draw(c, polygon([(32, 2), (36, 40), (28, 40)]), (200, 196, 190), width=1.2, rim=0.7)
    for y in range(8, 40, 7):
        t.fill(c, segment(29 + (y - 2) / 10, y, 35 - (y - 2) / 10, y + 3, 0.6), (170, 40, 40, 0.8))
    t.draw(c, ellipse(32, 42, 9, 3), STEEL, width=1.2)
    t.draw(c, box(29.5, 44, 34.5, 60, 1.5), LEATHER, width=1.0)
    return c


def bow(words, long=False):
    c = new()
    shadow(c, 33, 52, 20, 4)
    wood = (180, 160, 110) if "runed" in words else (90, 60, 40) if "crude" in words else (150, 100, 56)
    r = 26 if long else 22
    arc = ring(48, 32 if not long else 32, r, 2.2) & box(0, 32 - r - 4, 32, 32 + r + 4)
    draw(c, arc, wood, rim=0.6)
    tip = r * 0.82
    y0, y1 = 32 - tip, 32 + tip
    x = 48 - math.sqrt(r * r - tip * tip)
    c.fill(segment(x, y0, x, y1, 0.55), (236, 230, 210))
    c.fill(box(48 - r - 3, 28, 48 - r + 3, 36, 1.5), LEATHER)
    if "runed" in words:
        c.fill(segment(48 - r - 0.5, 20, 48 - r - 0.5, 26, 0.4), (150, 230, 255, 0.8))
    return c


def crossbow():
    c = new()
    t = Turned()
    shadow(c, 34, 50, 20, 5)
    t.draw(c, box(29, 14, 35, 58, 2), DARK_WOOD, width=1.2, rim=0.6)
    arc = ring(32, 30, 18, 2.0) & box(10, 10, 54, 22)
    t.draw(c, arc, STEEL, width=1.1)
    t.fill(c, segment(15, 21, 32, 30, 0.5), (230, 226, 210))
    t.fill(c, segment(49, 21, 32, 30, 0.5), (230, 226, 210))
    t.draw(c, box(30.5, 36, 33.5, 44, 1), IRON, width=0.8)
    return c


def sling():
    c = new()
    shadow(c, 33, 48, 16, 4)
    c.fill(segment(14, 14, 28, 36, 0.8), (150, 110, 70))
    c.fill(segment(50, 12, 36, 36, 0.8), (150, 110, 70))
    draw(c, ellipse(32, 38, 8, 5), LEATHER, rim=0.5)
    draw(c, circle(14, 14, 2.2), LEATHER)
    return c


def whip():
    c = new()
    shadow(c, 33, 48, 20, 4)
    draw(c, ring(30, 34, 11, 1.4), LEATHER, rim=0.5)
    draw(c, ring(32, 36, 7, 1.2), LEATHER, shadow=0.0, rim=0.5)
    draw(c, segment(40, 26, 52, 12, 2.4), DARK_WOOD, rim=0.5)
    c.fill(segment(19, 36, 10, 50, 0.7), (130, 84, 50))
    return c


def table():
    """{appearance: function drawing it}."""
    t = {}
    for name in ("arrow", "runed arrow", "crude arrow", "silver arrow", "bamboo arrow"):
        t[name] = (lambda n: lambda: arrow(n.split()))(name)
    t["crossbow bolt"] = lambda: arrow([], "crossbow bolt")
    t["dart"] = lambda: arrow([], "dart")
    t["throwing star"] = throwing_star
    t["boomerang"] = boomerang
    for name in ("spear", "runed spear", "crude spear", "stout spear", "silver spear"):
        t[name] = (lambda n: lambda: spear(n.split()))(name)
    t["throwing spear"] = lambda: spear([], "javelin")
    t["trident"] = lambda: spear([], "trident")
    for name in ("dagger", "runed dagger", "crude dagger", "silver dagger"):
        t[name] = (lambda n: lambda: dagger(n.split()))(name)
    for name in ("athame", "scalpel", "knife", "stiletto", "worm tooth", "crysknife"):
        t[name] = (lambda n: lambda: dagger([], n))(name)
    t["axe"] = lambda: axe([])
    t["double-headed axe"] = lambda: axe([], True)
    for name in ("short sword", "runed short sword", "crude short sword", "broad short sword"):
        t[name] = (lambda n: lambda: sword(n.split(), top=14, w=6.5, guard=40, guard_w=14))(name)
    t["curved sword"] = lambda: sword([], top=8, w=6, curve=6, guard_w=10)
    t["silver saber"] = lambda: sword(["silver"], top=6, w=5, curve=4, guard_w=12)
    t["broadsword"] = lambda: sword(["broad"], top=8, w=8, guard_w=18)
    t["runed broadsword"] = lambda: sword(["runed", "broad"], top=8, w=8, guard_w=18)
    t["long sword"] = lambda: sword([], top=4, w=6)
    t["two-handed sword"] = lambda: sword([], top=0, w=7, guard=36, guard_w=20, two_hand=True)
    t["samurai sword"] = lambda: sword([], top=4, w=4.5, curve=3, guard_w=7)
    t["long samurai sword"] = lambda: sword([], top=0, w=4.5, curve=4, guard=36, guard_w=7, two_hand=True)
    for app, kind in (("vulgar polearm", "partisan"), ("hilted polearm", "ranseur"),
                      ("forked polearm", "spetum"), ("single-edged polearm", "glaive"),
                      ("angled poleaxe", "halberd"), ("long poleaxe", "bardiche"),
                      ("pole cleaver", "voulge"), ("pole sickle", "fauchard"),
                      ("pruning hook", "guisarme"), ("hooked polearm", "bill-guisarme"),
                      ("pronged polearm", "lucern hammer"), ("beaked polearm", "bec de corbin")):
        t[app] = (lambda k: lambda: polearm(k))(kind)
    t["broad pick"] = lambda: pick(["broad"])
    t["lance"] = lance
    t["mace"] = lambda: mace("mace")
    t["silver mace"] = lambda: mace("mace", ["silver"])
    for name in ("morning star", "war hammer", "club", "rubber hose", "flail"):
        t[name] = (lambda n: lambda: mace(n))(name)
    t["staff"] = lambda: mace("quarterstaff")
    t["thonged club"] = lambda: mace("aklys")
    t["bullwhip"] = whip
    for name in ("bow", "runed bow", "crude bow"):
        t[name] = (lambda n: lambda: bow(n.split()))(name)
    t["long bow"] = lambda: bow([], True)
    t["sling"] = sling
    t["crossbow"] = crossbow
    return t


def sprites(tiles):
    tab = table()
    tab["generic weapon"] = lambda: grey(sword([], top=4, w=6))
    out, made = {}, {}
    for tile in tiles:
        if tile.section != "objects":
            continue
        app = look(tile)
        if tile.oclass == "generic" and app == "weapon":
            app = "generic weapon"
        elif tile.oclass != "weapon":
            continue
        if app not in made:
            made[app] = tab[app]()
        out[tile.key] = [made[app]]
    return out
