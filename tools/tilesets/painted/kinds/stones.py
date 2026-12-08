"""Gold, gems and stones, the boulder, the statue, the iron ball and chain,
venom and the strange object. Gems are drawn by their colour alone: a
diamond and a worthless piece of white glass are one picture, and the
gray stones are one smooth pebble. The statue is a figure in stone on a
plinth that shows no particular monster."""

import math

from canvas import box, circle, ellipse, hash2, polygon, ring, segment, union
from items import COLOURS, grey, highlight, look, new, shadow, sparkle
from paint import draw, glow, tone

GOLD = (232, 186, 60)
STONE = (150, 144, 136)
IRON = (84, 84, 90)


def coins():
    c = new()
    shadow(c, 33, 50, 20, 4)
    spots = [(22, 44), (36, 46), (44, 40), (28, 38), (38, 34), (30, 30), (20, 36)]
    for i, (x, y) in enumerate(spots):
        s = ellipse(x, y, 7, 4)
        draw(c, s, GOLD, shadow=0.0, rim=0.8, width=1.0)
        c.fill(ellipse(x, y, 4.5, 2.4), tone(GOLD, 0.82) + (0.7,))
        c.fill(ellipse(x, y + 4, 7, 1.4) & s.grow(1.2), tone(GOLD, 0.6))
    sparkle(c, 27, 28, 3)
    sparkle(c, 42, 38, 2)
    return c


def gem(col):
    c = new()
    shadow(c, 33, 48, 12, 3)
    cx, cy = 32, 36
    outline = polygon([(cx - 11, cy - 3), (cx - 6, cy - 10), (cx + 6, cy - 10), (cx + 11, cy - 3), (cx, cy + 11)])
    draw(c, outline, col, rim=0.5)
    c.fill(polygon([(cx - 6, cy - 10), (cx + 6, cy - 10), (cx + 4, cy - 3), (cx - 4, cy - 3)]), tone(col, 1.35) + (0.9,))
    c.fill(polygon([(cx - 11, cy - 3), (cx - 4, cy - 3), (cx, cy + 11)]), tone(col, 1.15) + (0.8,))
    c.fill(polygon([(cx + 11, cy - 3), (cx + 4, cy - 3), (cx, cy + 11)]), tone(col, 0.7) + (0.8,))
    for a, b in (((cx - 11, cy - 3), (cx + 11, cy - 3)), ((cx - 4, cy - 3), (cx, cy + 11)), ((cx + 4, cy - 3), (cx, cy + 11))):
        c.fill(segment(a[0], a[1], b[0], b[1], 0.35), tone(col, 1.5) + (0.6,))
    sparkle(c, cx - 4, cy - 8, 3)
    return c


def pebble():
    c = new()
    shadow(c, 33, 48, 12, 3)
    s = ellipse(32, 38, 11, 8)
    draw(c, s, (120, 122, 128), rim=0.6)
    highlight(c, s, 0.35)
    return c


def rock():
    c = new()
    shadow(c, 33, 48, 12, 3)
    s = polygon([(22, 42), (24, 32), (32, 28), (40, 31), (43, 40), (36, 46), (26, 46)])
    draw(c, s, STONE, rim=0.6)
    c.fill(segment(28, 34, 34, 38, 0.5), tone(STONE, 0.6))
    return c


def boulder():
    c = new()
    shadow(c, 33, 56, 26, 5, 0.5)
    pts = []
    for i in range(16):
        a = i * math.pi / 8
        r = 24 * (1 + 0.08 * (hash2(i, 0, 61) - 0.5) * 2)
        pts.append((32 + r * math.cos(a), 33 + r * 0.92 * math.sin(a)))
    s = polygon(pts)
    draw(c, s, (140, 132, 122), rim=0.7)
    c.fill(s, lambda x, y, d: (40, 36, 34, 0.35) if hash2(int(x) // 3, int(y) // 3, 62) > 0.78 else None)
    for a, b in (((20, 26), (28, 34)), ((28, 34), (26, 44)), ((40, 20), (44, 30))):
        c.fill(segment(a[0], a[1], b[0], b[1], 0.7), (70, 64, 60, 0.8))
    highlight(c, s, 0.25)
    return c


def statue():
    c = new()
    shadow(c, 33, 57, 20, 4, 0.45)
    stone = (170, 166, 158)
    draw(c, box(16, 48, 48, 57, 1.5), tone(stone, 0.8), rim=0.6)
    draw(c, box(14, 46, 50, 50, 1.5), tone(stone, 0.9), shadow=0.0)
    figure = union(circle(32, 12, 5.5), ellipse(32, 28, 8, 11), box(26, 30, 38, 46, 2),
                   segment(25, 22, 20, 36, 2.4), segment(39, 22, 44, 36, 2.4))
    draw(c, figure, stone, shadow=0.0, rim=0.7)
    c.fill(segment(32, 34, 32, 46, 0.5), tone(stone, 0.65))
    c.fill(figure, lambda x, y, d: (60, 56, 52, 0.3) if hash2(int(x), int(y), 66) > 0.85 else None)
    return c


def iron_ball():
    c = new()
    shadow(c, 33, 52, 18, 4, 0.5)
    s = circle(30, 36, 14)
    draw(c, s, IRON, rim=0.8)
    highlight(c, s, 0.4)
    for i in range(3):
        c.fill(ring(46 + i * 5, 32 - i * 3, 2.6, 0.9), (110, 110, 116))
    return c


def chain():
    c = new()
    shadow(c, 33, 46, 22, 4)
    for i in range(6):
        x, y = 12 + i * 8, 40 - i * 3
        if i % 2:
            s = ellipse(x, y, 5, 2.4) - ellipse(x, y, 3, 0.9)
        else:
            s = ellipse(x, y, 5, 3.8) - ellipse(x, y, 2.6, 1.6)
        draw(c, s, IRON, shadow=0.0 if i else 0.3, rim=0.7, width=1.0)
    return c


def venom():
    c = new()
    s = union(circle(32, 36, 9), *[circle(32 + 14 * math.cos(a), 36 + 9 * math.sin(a), 2.5 + hash2(i, 0, 5) * 2)
                                   for i, a in enumerate(x * math.pi / 4 + 0.3 for x in range(8))])
    c.fill(s, (130, 200, 60, 0.85))
    c.fill(circle(29, 33, 3), (220, 255, 170, 0.7))
    return c


def strange():
    """Something NetHack cannot say what it is."""
    c = new()
    shadow(c, 33, 50, 14, 4)
    glow(c, 32, 34, 18, (200, 160, 255), 0.4)
    q = union(ring(32, 26, 7, 2.2) - box(22, 26, 32, 36), segment(32, 33, 32, 38, 2.2), circle(32, 45, 2.4))
    draw(c, q, (220, 200, 250), rim=0.6)
    return c


def table():
    t = {
        ("coin", "gold piece"): coins,
        ("rock", "boulder"): boulder,
        ("rock", "statue"): statue,
        ("ball", "heavy iron ball"): iron_ball,
        ("chain", "iron chain"): chain,
        ("venom", "splash of venom"): venom,
        ("gem", "rock"): rock,
        ("gem", "gray"): pebble,
        ("generic", "strange object"): strange,
        ("generic", "strange"): strange,
        ("generic", "coin"): lambda: grey(coins()),
        ("generic", "gem"): lambda: grey(gem((200, 200, 200))),
        ("generic", "large rock"): lambda: grey(boulder()),
        ("generic", "iron ball"): lambda: grey(iron_ball()),
        ("generic", "iron chain"): lambda: grey(chain()),
        ("generic", "venom"): lambda: grey(venom()),
    }
    for name in ("white", "red", "orange", "blue", "black", "green", "yellow", "yellowish brown", "violet"):
        t[("gem", name)] = (lambda col: lambda: gem(col))(COLOURS[name])
    return t


def sprites(tiles):
    tab = table()
    out, made = {}, {}
    for tile in tiles:
        if tile.section != "objects":
            continue
        k = (tile.oclass, look(tile))
        if k not in tab:
            continue
        if k[1] == "strange":
            k = ("generic", "strange object")
        if k not in made:
            made[k] = tab[k]()
        out[tile.key] = [made[k]]
    return out
