"""Tools, each hand-designed: containers, light sources, instruments,
digging tools and the oddments. Tools NetHack shows alike (a bag, a
candle, a lamp, a whistle, a flute, a horn, a harp, a drum) are one
picture for their appearance."""

import math

from canvas import box, circle, ellipse, hash2, polygon, ring, segment, star, union
from items import grey, Turned, highlight, look, new, shadow, shiny, sparkle
from paint import draw, glow, tone

WOOD = (140, 94, 54)
DARK_WOOD = (96, 62, 38)
IRON = (110, 108, 112)
STEEL = (172, 178, 190)
BRASS = (204, 166, 76)
GOLD = (226, 180, 60)
LEATHER = (124, 78, 44)
SILVER = (210, 214, 226)


def _chest(lid_round, body_col, band_col, lid_col=None):
    c = new()
    shadow(c, 33, 54, 24, 4)
    draw(c, box(10, 30, 54, 54, 2), body_col, rim=0.5)
    for x in range(10, 54, 6):
        c.fill(segment(x, 31, x, 53, 0.35), tone(body_col, 0.7) + (0.6,))
    lid = (ellipse(32, 30, 22, 12) & box(0, 16, 64, 31)) if lid_round else box(9, 22, 55, 31, 2)
    draw(c, lid, lid_col or tone(body_col, 1.08), shadow=0.0, rim=0.6)
    for x in (14, 50):
        c.fill(box(x - 2, 20 if lid_round else 22, x + 2, 54), band_col)
    draw(c, box(28, 28, 36, 36, 1), band_col, shadow=0.0, width=0.8)
    c.fill(circle(32, 33, 1.2), (30, 24, 20))
    return c


def ice_box():
    c = new()
    shadow(c, 33, 54, 24, 4)
    draw(c, box(10, 22, 54, 54, 3), (220, 232, 240), rim=0.6)
    draw(c, box(9, 18, 55, 26, 2), (190, 214, 230), shadow=0.0)
    c.fill(box(26, 28, 38, 32, 1), (120, 140, 160))
    for x, y in ((18, 40), (44, 44), (30, 46)):
        c.fill(star(x, y, 3.5, 1.2, 6), (150, 200, 240, 0.8))
    return c


def bag():
    c = new()
    shadow(c, 33, 55, 18, 4)
    s = union(ellipse(32, 42, 16, 13), polygon([(26, 30), (38, 30), (36, 18), (28, 18)]))
    draw(c, s, (170, 130, 80), rim=0.5)
    c.fill(box(25, 22, 39, 25, 1.2), (100, 70, 40))
    c.fill(ellipse(32, 17, 6, 3), (150, 110, 70))
    for i in range(4):
        c.fill(segment(24 + i * 5, 34, 22 + i * 6, 52, 0.4), (130, 96, 56, 0.6))
    return c


def key():
    c = new()
    shadow(c, 33, 48, 16, 4)
    t = Turned(45)
    t.draw(c, ring(32, 46, 6, 2.0), BRASS, width=1.0, rim=0.7)
    t.draw(c, box(30.5, 14, 33.5, 40, 1), BRASS, width=1.0, rim=0.7)
    t.draw(c, box(33, 14, 39, 18, 0.5), BRASS, width=1.0)
    t.draw(c, box(33, 21, 37, 24, 0.5), BRASS, width=1.0)
    return c


def lock_pick():
    c = new()
    shadow(c, 33, 48, 16, 4)
    t = Turned(45)
    t.draw(c, box(29, 40, 35, 54, 2), DARK_WOOD, width=1.0)
    t.draw(c, segment(32, 14, 32, 40, 0.9), STEEL, width=0.9)
    t.draw(c, segment(32, 14, 35, 11, 0.9), STEEL, width=0.9, shadow=0.0)
    return c


def credit_card():
    c = new()
    shadow(c, 33, 48, 18, 4)
    s = polygon([(14, 26), (46, 18), (52, 38), (20, 46)])
    draw(c, s, (40, 90, 180), rim=0.6)
    c.fill(polygon([(15, 30), (47, 22), (48, 26), (16, 34)]), (20, 20, 30))
    c.fill(polygon([(22, 36), (30, 34), (31, 38), (23, 40)]), (230, 190, 70))
    c.fill(s, lambda x, y, d: (255, 255, 255, 0.3 * math.exp(-((x - y - 4) ** 2) / 20)))
    return c


def candle():
    c = new()
    shadow(c, 33, 54, 12, 3)
    glow(c, 32, 16, 16, (255, 210, 120), 0.45)
    draw(c, box(27, 24, 37, 52, 2), (236, 226, 196), rim=0.6)
    c.fill(polygon([(30, 24), (33, 24), (32, 31)]), (226, 214, 180))
    c.fill(segment(32, 24, 32, 20, 0.5), (40, 30, 30))
    c.fill(ellipse(32, 15, 3, 5.5), (255, 190, 70, 0.95))
    c.fill(ellipse(32, 16.5, 1.5, 3), (255, 250, 220))
    return c


def lantern():
    c = new()
    shadow(c, 33, 55, 14, 4)
    glow(c, 32, 36, 20, (255, 210, 120), 0.5)
    c.fill(ring(32, 14, 5, 1.0) & box(0, 0, 64, 14), BRASS)
    draw(c, polygon([(24, 22), (40, 22), (36, 16), (28, 16)]), BRASS, rim=0.6)
    c.fill(box(24, 22, 40, 48, 2), (255, 220, 140, 0.85))
    c.fill(ellipse(32, 36, 3, 5), (255, 250, 220))
    for x in (24, 32, 40):
        c.fill(box(x - 1.2, 22, x + 1.2, 48), BRASS)
    draw(c, box(22, 47, 42, 53, 1.5), BRASS, shadow=0.0, rim=0.6)
    return c


def lamp():
    c = new()
    shadow(c, 33, 50, 20, 4)
    s = union(ellipse(30, 40, 16, 8), polygon([(42, 38), (56, 32), (56, 36), (44, 44)]))
    draw(c, s, BRASS, rim=0.7)
    c.fill(s, shiny(BRASS))
    draw(c, ring(14, 38, 5, 1.4) & box(0, 30, 16, 50), BRASS, shadow=0.0)
    draw(c, ellipse(30, 32, 6, 2.5), tone(BRASS, 0.9), shadow=0.0)
    c.fill(ellipse(56, 27, 2, 4), (255, 190, 70, 0.9))
    return c


def camera():
    c = new()
    shadow(c, 33, 52, 20, 4)
    draw(c, box(12, 24, 52, 48, 3), (40, 38, 44), rim=0.5)
    draw(c, box(18, 19, 30, 25, 1), (60, 58, 64), shadow=0.0)
    draw(c, circle(34, 36, 9), (70, 70, 80), shadow=0.0)
    c.fill(circle(34, 36, 6), (30, 50, 90))
    c.fill(circle(32, 34, 2), (200, 220, 255, 0.8))
    c.fill(box(44, 27, 49, 31, 1), (230, 230, 240))
    return c


def mirror():
    c = new()
    shadow(c, 33, 54, 16, 4)
    t = Turned(30)
    t.draw(c, box(30, 38, 34, 58, 1.5), DARK_WOOD, width=1.0)
    t.draw(c, ellipse(32, 24, 13, 16), GOLD, width=1.2)
    t.fill(c, ellipse(32, 24, 10.5, 13.5), (180, 210, 230))
    t.fill(c, ellipse(32, 24, 10.5, 13.5), lambda x, y, d: (255, 255, 255, 0.6 * math.exp(-((x - y + 2) ** 2) / 20)))
    return c


def crystal_ball():
    c = new()
    shadow(c, 33, 54, 16, 4)
    draw(c, polygon([(20, 52), (44, 52), (40, 44), (24, 44)]), DARK_WOOD)
    s = circle(32, 30, 15)
    draw(c, s, (170, 200, 236), rim=0.6, alpha=0.9)
    c.fill(circle(34, 32, 8), (220, 200, 255, 0.35))
    highlight(c, s, 0.7)
    sparkle(c, 25, 22, 3)
    return c


def lenses():
    c = new()
    shadow(c, 33, 48, 20, 4)
    for x in (22, 42):
        c.fill(circle(x, 34, 8), (180, 220, 240, 0.4))
        draw(c, ring(x, 34, 8, 1.3), (60, 50, 40), shadow=0.2, width=0.6)
        c.fill(segment(x - 4, 30, x - 1, 28, 0.8), (255, 255, 255, 0.7))
    c.fill(segment(29, 32, 35, 32, 1.0), (60, 50, 40))
    c.fill(segment(14, 32, 8, 28, 0.9), (60, 50, 40))
    c.fill(segment(50, 32, 56, 28, 0.9), (60, 50, 40))
    return c


def blindfold():
    c = new()
    shadow(c, 33, 48, 20, 4)
    draw(c, box(14, 28, 50, 38, 4), (36, 34, 40), rim=0.5)
    c.fill(segment(14, 33, 6, 44, 1.4), (36, 34, 40))
    c.fill(segment(50, 33, 58, 44, 1.4), (36, 34, 40))
    return c


def towel():
    c = new()
    shadow(c, 33, 50, 22, 4)
    s = box(12, 24, 52, 46, 3)
    draw(c, s, (236, 120, 110), rim=0.4)
    for y in (28, 42):
        c.fill(box(12, y, 52, y + 2), (250, 240, 236))
    c.fill(s, lambda x, y, d: (255, 255, 255, 0.12) if hash2(int(x), int(y), 2) > 0.5 else None)
    return c


def saddle():
    c = new()
    shadow(c, 33, 52, 22, 4)
    draw(c, polygon([(10, 34), (18, 24), (30, 30), (46, 22), (54, 28), (48, 44), (16, 44)]), LEATHER, rim=0.6)
    draw(c, ellipse(14, 24, 4, 5), tone(LEATHER, 1.1), shadow=0.0)
    c.fill(segment(30, 42, 30, 54, 0.8), (150, 110, 60))
    draw(c, box(26, 52, 34, 56, 1.5), STEEL, shadow=0.0, width=0.8)
    return c


def leash():
    c = new()
    shadow(c, 33, 48, 18, 4)
    draw(c, ring(24, 36, 10, 1.8), LEATHER, rim=0.5)
    c.fill(segment(34, 36, 52, 22, 1.0), (150, 110, 60))
    draw(c, ring(52, 20, 3, 1.0), STEEL, shadow=0.0)
    return c


def stethoscope():
    c = new()
    shadow(c, 33, 48, 18, 4)
    pts = [(20, 14), (18, 30), (26, 42), (36, 40), (44, 30)]
    for a, b in zip(pts, pts[1:]):
        c.fill(segment(a[0], a[1], b[0], b[1], 1.4), (50, 50, 56))
    c.fill(segment(20, 14, 14, 12, 1.2), STEEL)
    c.fill(segment(20, 14, 26, 10, 1.2), STEEL)
    draw(c, circle(46, 26, 5), STEEL, rim=0.7)
    return c


def tinning_kit():
    c = new()
    shadow(c, 33, 52, 22, 4)
    draw(c, box(12, 28, 52, 50, 3), (110, 120, 110), rim=0.5)
    draw(c, box(26, 22, 38, 28, 1.5), (80, 86, 80), shadow=0.0)
    draw(c, ellipse(22, 40, 5, 6), STEEL, shadow=0.0)
    draw(c, ellipse(40, 40, 5, 6), STEEL, shadow=0.0)
    return c


def tin_opener():
    c = new()
    shadow(c, 33, 48, 16, 4)
    t = Turned(45)
    t.draw(c, box(29.5, 30, 34.5, 54, 2), DARK_WOOD, width=1.0)
    t.draw(c, polygon([(30, 30), (34, 30), (34, 14), (38, 12), (32, 10), (30, 14)]), STEEL, width=1.0)
    return c


def grease():
    c = new()
    shadow(c, 33, 54, 14, 4)
    draw(c, box(22, 22, 42, 52, 2), (160, 150, 60), rim=0.6)
    c.fill(box(22, 30, 42, 42), (230, 220, 190))
    c.fill(ellipse(32, 36, 5, 3), (90, 80, 40))
    draw(c, box(28, 14, 36, 22, 1), (100, 100, 106), shadow=0.0)
    c.fill(ellipse(32, 52, 10, 2), (60, 50, 30, 0.6))
    return c


def figurine():
    c = new()
    shadow(c, 33, 54, 14, 4)
    stone = (180, 170, 150)
    draw(c, box(22, 48, 42, 54, 1.5), tone(stone, 0.8))
    draw(c, union(circle(32, 18, 5), ellipse(32, 34, 7, 12)), stone, shadow=0.0, rim=0.6)
    c.fill(segment(26, 28, 22, 38, 1.6), tone(stone, 0.9))
    c.fill(segment(38, 28, 42, 38, 1.6), tone(stone, 0.9))
    return c


def marker():
    c = new()
    shadow(c, 33, 48, 18, 4)
    t = Turned(45)
    t.draw(c, box(28, 18, 36, 52, 3), (230, 230, 236), width=1.1)
    t.draw(c, box(28, 10, 36, 22, 3), (200, 40, 40), width=1.1)
    t.fill(c, box(28, 34, 36, 40), (200, 40, 40))
    return c


def land_mine():
    c = new()
    shadow(c, 33, 46, 18, 4)
    draw(c, ellipse(32, 38, 16, 7), (80, 90, 60), rim=0.6)
    draw(c, ellipse(32, 34, 12, 5), (96, 106, 72), shadow=0.0)
    draw(c, box(29, 26, 35, 34, 1.5), (60, 60, 60), shadow=0.0)
    return c


def beartrap():
    c = new()
    shadow(c, 33, 46, 22, 5)
    draw(c, ring(32, 38, 16, 1.6) & ellipse(32, 38, 22, 9), IRON)
    for i in range(10):
        a = math.pi * (1.05 + i * 0.09)
        x, y = 32 + 16 * math.cos(a), 38 + 6 * math.sin(a)
        c.fill(polygon([(x - 2, y), (x + 2, y), (x, y - 6)]), STEEL)
    draw(c, ellipse(32, 40, 16, 5) - ellipse(32, 40, 13, 3.5), IRON, shadow=0.0)
    draw(c, circle(32, 42, 3), (90, 88, 90), shadow=0.0)
    return c


def whistle():
    c = new()
    shadow(c, 33, 46, 14, 4)
    s = union(circle(36, 36, 8), box(14, 28, 36, 36, 2))
    draw(c, s, (190, 190, 200), rim=0.7)
    c.fill(s, shiny((190, 190, 200)))
    c.fill(box(26, 28, 30, 31), (40, 40, 50))
    draw(c, ring(44, 26, 3, 1.0), (190, 190, 200), shadow=0.0)
    return c


def flute():
    c = new()
    shadow(c, 33, 48, 22, 4)
    t = Turned(55)
    t.draw(c, box(29.5, 4, 34.5, 60, 2.5), (180, 130, 80), width=1.1, rim=0.6)
    for y in range(18, 50, 6):
        t.fill(c, circle(32, y, 1.2), (60, 40, 30))
    return c


def horn():
    c = new()
    shadow(c, 33, 50, 20, 4)
    pts = [(12, 40), (20, 36), (30, 32), (40, 26), (48, 18)]
    shape = union(*[circle(x, y, 2 + i * 1.8) for i, (x, y) in enumerate(pts)],
                  *[segment(a[0], a[1], b[0], b[1], 2 + i * 1.8) for i, (a, b) in enumerate(zip(pts, pts[1:]))])
    draw(c, shape, (226, 210, 170), rim=0.6)
    for i, (x, y) in enumerate(pts[1:4]):
        c.fill(segment(x - 3, y - 4 - i, x + 2, y + 4 + i, 0.8), tone((226, 210, 170), 0.7))
    c.fill(circle(48, 18, 6), (90, 70, 50))
    return c


def harp():
    c = new()
    shadow(c, 33, 54, 18, 4)
    frame = union(segment(18, 52, 18, 14, 2.4), segment(18, 14, 46, 20, 2.4), segment(46, 20, 46, 52, 1.0),
                  segment(18, 52, 46, 52, 2.0))
    draw(c, frame, (180, 130, 70), rim=0.6)
    for i in range(6):
        x = 22 + i * 4
        c.fill(segment(x, 16 + i * 0.9, x, 50, 0.4), (240, 230, 200))
    return c


def bell(metal=BRASS):
    c = new()
    shadow(c, 33, 54, 16, 4)
    s = polygon([(26, 18), (38, 18), (40, 30), (46, 46), (18, 46), (24, 30)]) | ellipse(32, 18, 6, 4)
    draw(c, s, metal, rim=0.7)
    c.fill(s, shiny(metal))
    draw(c, ellipse(32, 46, 14, 3), tone(metal, 0.7), shadow=0.0)
    draw(c, circle(32, 49, 2.6), tone(metal, 0.8), shadow=0.0)
    draw(c, ring(32, 12, 3, 1.0), metal, shadow=0.0)
    return c


def bugle():
    c = new()
    shadow(c, 33, 50, 20, 4)
    c.fill(segment(14, 36, 40, 36, 1.6), BRASS)
    c.fill(ring(30, 30, 6, 1.4), BRASS)
    draw(c, polygon([(40, 33), (52, 26), (52, 46), (40, 39)]), BRASS, rim=0.7)
    c.fill(ellipse(52, 36, 2, 10), tone(BRASS, 0.6))
    draw(c, box(10, 34, 15, 38, 1), tone(BRASS, 1.2), shadow=0.0)
    return c


def drum():
    c = new()
    shadow(c, 33, 54, 18, 4)
    draw(c, box(16, 26, 48, 50, 3), (170, 50, 40), rim=0.5)
    for i in range(5):
        x = 16 + i * 8
        c.fill(segment(x, 28, x + 8, 48, 0.5), (240, 220, 180))
    draw(c, ellipse(32, 26, 16, 5), (236, 220, 190), shadow=0.0)
    c.fill(segment(40, 22, 54, 10, 1.0), (120, 90, 60))
    return c


def pick_axe():
    c = new()
    shadow(c, 34, 50, 20, 5)
    t = Turned(30)
    t.draw(c, segment(32, 12, 32, 60, 2.0), WOOD, width=1.1)
    t.draw(c, polygon([(32, 10), (52, 18), (54, 22), (36, 17), (28, 17), (10, 22), (12, 18)]), STEEL, width=1.2, rim=0.7)
    return c


def grappling_hook():
    c = new()
    shadow(c, 33, 50, 18, 4)
    c.fill(segment(32, 40, 18, 10, 0.9), (190, 160, 110))
    draw(c, segment(32, 34, 32, 50, 1.6), IRON)
    for s in (-1, 1):
        draw(c, ring(32 + s * 6, 48, 6, 1.4) & box(0, 48, 64, 64), IRON, shadow=0.0)
        draw(c, polygon([(32 + s * 12, 47), (32 + s * 14, 42), (32 + s * 10, 47)]), IRON, shadow=0.0)
    return c


def unicorn_horn():
    c = new()
    shadow(c, 33, 50, 20, 4)
    t = Turned(45)
    s = polygon([(28, 56), (36, 56), (32, 4)])
    t.draw(c, s, (240, 236, 226), width=1.2, rim=0.7)
    for y in range(12, 54, 5):
        w = (y - 4) / 52 * 4
        t.fill(c, segment(32 - w, y, 32 + w, y + 3, 0.45), (190, 180, 160, 0.8))
    return c


def candelabrum():
    c = new()
    shadow(c, 33, 56, 16, 4)
    glow(c, 32, 16, 24, (255, 210, 120), 0.35)
    draw(c, union(box(22, 50, 42, 54, 1.5), segment(32, 24, 32, 50, 1.6), ring(32, 24, 12, 1.4) & box(0, 24, 64, 40)), GOLD, rim=0.7)
    for i, x in enumerate((20, 24, 28, 32, 36, 40, 44)):
        y = 22 if x == 32 else 24
        c.fill(box(x - 1.2, y - 8, x + 1.2, y), (236, 226, 196))
        c.fill(ellipse(x, y - 11, 1.3, 2.4), (255, 200, 80))
    return c


def table():
    return {
        "large box": lambda: _chest(False, (150, 104, 60), (90, 84, 80)),
        "chest": lambda: _chest(True, (120, 74, 40), BRASS),
        "ice box": ice_box,
        "bag": bag,
        "key": key,
        "lock pick": lock_pick,
        "credit card": credit_card,
        "candle": candle,
        "brass lantern": lantern,
        "lamp": lamp,
        "expensive camera": camera,
        "looking glass": mirror,
        "glass orb": crystal_ball,
        "lenses": lenses,
        "blindfold": blindfold,
        "towel": towel,
        "saddle": saddle,
        "leash": leash,
        "stethoscope": stethoscope,
        "tinning kit": tinning_kit,
        "tin opener": tin_opener,
        "can of grease": grease,
        "figurine": figurine,
        "magic marker": marker,
        "land mine": land_mine,
        "beartrap": beartrap,
        "whistle": whistle,
        "flute": flute,
        "horn": horn,
        "harp": harp,
        "bell": bell,
        "bugle": bugle,
        "drum": drum,
        "pick-axe": pick_axe,
        "grappling hook": grappling_hook,
        "unicorn horn": unicorn_horn,
        "candelabrum": candelabrum,
        "silver bell": lambda: bell(SILVER),
    }


def sprites(tiles):
    tab = table()
    tab["generic tool"] = lambda: grey(pick_axe())
    out, made = {}, {}
    for tile in tiles:
        if tile.section != "objects":
            continue
        app = look(tile)
        if tile.oclass == "generic" and app == "tool":
            app = "generic tool"
        elif tile.oclass != "tool":
            continue
        if app not in made:
            made[app] = tab[app]()
        out[tile.key] = [made[app]]
    return out
