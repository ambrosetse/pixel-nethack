"""Traps, drawn on a clear background so the floor under them shows
(the map draws a trap over its square's terrain). The magical traps and
the fire trap have animation frames."""

import math

import ground
from canvas import box, circle, clamp, ellipse, hash2, mix, polygon, polyline, ring, segment, star, union
from paint import OUTLINE, draw, glow, ground_shadow, tone

MAGIC_FRAMES = 4
FIRE_FRAMES = 3
IRON = (96, 96, 106)
STEEL = (170, 172, 184)
WOOD = (140, 96, 56)


def _new():
    return ground.new_tile()


def _plate(c, w=20, h=14):
    """A pressure plate set in the floor."""
    ground_shadow(c, 33, 44, w + 3, h * 0.45 + 2, 0.35)
    draw(c, box(32 - w, 40 - h * 0.5, 32 + w, 40 + h * 0.5, 3), IRON, shadow=0.0, rim=0.6)
    for x in (32 - w + 4, 32 + w - 4):
        draw(c, circle(x, 40, 1.4), STEEL, shadow=0.0, width=0.5)


def arrow_trap():
    c = _new()
    _plate(c)
    c.fill(box(18, 38, 46, 42, 1), (20, 18, 22))
    draw(c, segment(16, 22, 44, 14, 1.2), WOOD, shadow=0.35, width=0.9)
    draw(c, polygon([(44, 10), (52, 12), (45, 18)]), STEEL, shadow=0.0, width=0.8)
    draw(c, polygon([(12, 20), (18, 20), (16, 25), (10, 26)]), (214, 214, 220), shadow=0.0, width=0.7)
    return c


def dart_trap():
    c = _new()
    _plate(c)
    for x in (24, 32, 40):
        c.fill(circle(x, 40, 2), (20, 18, 22))
    draw(c, segment(20, 26, 38, 16, 1.0), (110, 110, 120), shadow=0.35, width=0.8)
    draw(c, polygon([(38, 13), (46, 13), (40, 19)]), STEEL, shadow=0.0, width=0.7)
    draw(c, polygon([(16, 25), (22, 23), (21, 29)]), (60, 150, 80), shadow=0.0, width=0.7)
    return c


def _rock(c, x, y, r, seed):
    pts = []
    for i in range(7):
        a = i * 2 * math.pi / 7
        rr = r * (0.8 + 0.35 * hash2(i, seed, 5))
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr * 0.85))
    draw(c, polygon(pts), (132, 124, 116), shadow=0.35, rim=0.6)


def falling_rock_trap():
    c = _new()
    ground_shadow(c, 32, 46, 20, 6, 0.4)
    c.fill(ellipse(32, 46, 16, 5), (40, 34, 30, 0.6))
    _rock(c, 24, 42, 7, 1)
    _rock(c, 40, 44, 6, 2)
    _rock(c, 32, 16, 8, 3)
    for x in (24, 32, 40):
        c.fill(segment(x, 4, x + 1, 9, 0.5), (230, 220, 200, 0.6))
    return c


def squeaky_board():
    c = _new()
    ground_shadow(c, 33, 42, 24, 8, 0.35)
    for i, y in enumerate((30, 40, 50)):
        draw(c, box(10, y - 4.5, 54, y + 4.5, 1.5), tone(WOOD, 1.0 + 0.08 * (i - 1)), shadow=0.0, width=1.0, rim=0.4)
        for x in (14, 50):
            c.fill(circle(x, y, 1.0), (60, 54, 50))
    for i, r in enumerate((5, 9)):
        c.fill(ring(32, 18, r, 0.8) & box(20, 4, 44, 16), (246, 232, 180, 0.9 - i * 0.3))
    return c


def bear_trap():
    c = _new()
    ground_shadow(c, 33, 40, 24, 10, 0.4)
    draw(c, ring(32, 36, 17, 2.4), STEEL, shadow=0.0, rim=0.7)
    for i in range(12):
        a = i * math.pi / 6
        x, y = 32 + math.cos(a) * 14.5, 36 + math.sin(a) * 14.5
        tip = (32 + math.cos(a) * 9, 36 + math.sin(a) * 9)
        side = (math.cos(a + math.pi / 2) * 2.2, math.sin(a + math.pi / 2) * 2.2)
        draw(c, polygon([(x + side[0], y + side[1]), tip, (x - side[0], y - side[1])]), STEEL,
             shadow=0.0, width=0.6, rim=0.4)
    draw(c, circle(32, 36, 3.5), IRON, shadow=0.0, width=0.8)
    draw(c, polyline([(49, 36), (54, 40), (58, 38), (60, 44)], 1.0), IRON, shadow=0.2, width=0.6)
    return c


def land_mine():
    c = _new()
    ground_shadow(c, 33, 42, 20, 7, 0.45)
    c.fill(ellipse(32, 42, 18, 6), (70, 56, 44, 0.7))
    dome = ellipse(32, 36, 15, 10) & box(10, 20, 54, 40)
    draw(c, dome | box(17, 36, 47, 41, 1.5), (86, 96, 72), shadow=0.0, rim=0.7)
    draw(c, box(30, 20, 34, 28, 1), STEEL, shadow=0.0, width=0.8)
    glow(c, 41, 32, 6, (255, 60, 40), 0.6)
    c.fill(circle(41, 32, 1.8), (255, 90, 70))
    return c


def rolling_boulder_trap():
    c = _new()
    ground_shadow(c, 36, 52, 16, 5, 0.45)
    draw(c, circle(36, 34, 16), (128, 120, 112), rim=0.6, tex=__import__("canvas").noise(52, 8), tex_amp=0.2)
    for i, y in enumerate((26, 34, 42)):
        c.fill(segment(4 + i * 2, y, 14 + i, y, 1.0), (236, 226, 200, 0.75))
    return c


def _vent(c):
    ground_shadow(c, 33, 46, 18, 6, 0.35)
    draw(c, box(16, 38, 48, 50, 3), IRON, shadow=0.0, rim=0.6)
    for x in range(20, 46, 5):
        c.fill(box(x, 41, x + 2.4, 47, 1), (18, 16, 20))


def sleeping_gas_trap():
    c = _new()
    _vent(c)
    puff = union(circle(26, 28, 8), circle(36, 22, 9), circle(42, 30, 7), circle(32, 14, 6))
    c.fill(puff, (178, 140, 220, 0.55), soft=4)
    c.fill(union(circle(30, 22, 4), circle(38, 18, 3)), (230, 210, 255, 0.5), soft=3)
    return c


def rust_trap():
    c = _new()
    _vent(c)
    for i in range(7):
        x = 20 + i * 4
        top = 12 + hash2(i, 0, 3) * 10
        c.fill(segment(x, top, x + 1, 36, 0.8), (130, 180, 220, 0.7))
        c.fill(circle(x + 1, top, 1.4), (210, 236, 255, 0.9))
    c.fill(ellipse(32, 52, 14, 3), (160, 80, 40, 0.6))
    return c


def fire_trap(frame):
    c = _new()
    _vent(c)
    glow(c, 32, 34, 22, (255, 140, 40), 0.45)
    for i in range(5):
        x = 20 + i * 6
        tall = 18 + 8 * hash2(i, frame, 7)
        lean = (hash2(i, frame + 9, 7) - 0.5) * 6
        flame = polygon([(x - 4, 40), (x + lean, 40 - tall), (x + 4, 40)]) | circle(x, 37, 4)
        c.fill(flame, (240, 96, 30))
        inner = polygon([(x - 2, 40), (x + lean * 0.6, 40 - tall * 0.6), (x + 2, 40)]) | circle(x, 38, 2)
        c.fill(inner, (255, 214, 110))
    return c


def pit(spiked=False):
    c = _new()
    rim = ellipse(32, 36, 26, 20)
    draw(c, rim, (104, 84, 64), shadow=0.35, rim=0.6, tex=__import__("canvas").noise(53, 8), tex_amp=0.2)

    def inside(x, y, depth):
        return mix((70, 54, 42), (8, 6, 8), clamp(depth / 12.0))
    c.fill(ellipse(32, 38, 21, 15), inside)
    if spiked:
        for i in range(7):
            x = 18 + i * 4.6
            y = 46 - abs(i - 3) * 1.5
            draw(c, polygon([(x - 2, y), (x, y - 11), (x + 2, y)]), STEEL, shadow=0.0, width=0.6, rim=0.6)
    return c


def hole():
    c = _new()
    pts = []
    for i in range(10):
        a = i * 2 * math.pi / 10
        r = 20 * (0.8 + 0.35 * hash2(i, 1, 41))
        pts.append((32 + math.cos(a) * r, 34 + math.sin(a) * r * 0.85))
    shape = polygon(pts)
    draw(c, shape.grow(3), (98, 80, 62), shadow=0.35, rim=0.5)
    c.fill(shape, lambda x, y, d: mix((40, 30, 26), (0, 0, 2), clamp(d / 8.0)))
    return c


def trap_door():
    c = _new()
    ground_shadow(c, 33, 38, 26, 22, 0.3)
    door = box(10, 10, 54, 54, 2)
    draw(c, door, (124, 86, 52), shadow=0.0, rim=0.4)
    for x in (21, 32, 43):
        c.fill(segment(x, 11, x, 53, 0.6), OUTLINE + (0.7,))
    c.fill(box(10, 50, 54, 54), (10, 8, 10, 0.9))
    for y in (18, 46):
        draw(c, box(11, y - 2, 53, y + 2, 1), IRON, shadow=0.0, width=0.7)
    draw(c, ring(32, 30, 3.5, 0.9), (180, 150, 70), shadow=0.0, width=0.5)
    return c


def _circle_rune(c, color, frame, frames, points=6, inner=None):
    """A magic circle of runes, turning one step a frame."""
    turn = 2 * math.pi * frame / float(frames) / points
    glow(c, 32, 34, 28, color, 0.35)
    c.fill(ring(32, 34, 22, 1.2), color + (0.95,))
    c.fill(ring(32, 34, 16, 0.8), color + (0.8,))
    for i in range(points):
        a = turn + i * 2 * math.pi / points
        x, y = 32 + math.cos(a) * 19, 34 + math.sin(a) * 19
        c.fill(star(x, y, 2.8, 1.1, 4, a), mix(color, (255, 255, 255), 0.5))
    if inner is not None:
        inner(c, turn)
    return c


def teleportation_trap(frame):
    c = _new()
    col = (90, 200, 240)
    return _circle_rune(c, col, frame, MAGIC_FRAMES, 6,
                        lambda c, t: c.fill(star(32, 34, 9, 4, 6, t), mix(col, (255, 255, 255), 0.6)))


def level_teleporter(frame):
    c = _new()
    col = (160, 110, 240)

    def inner(c, t):
        c.fill(polygon([(32, 24), (40, 34), (35, 34), (35, 44), (29, 44), (29, 34), (24, 34)]),
               mix(col, (255, 255, 255), 0.6))
    return _circle_rune(c, col, frame, MAGIC_FRAMES, 8, inner)


def magic_portal(frame):
    c = _new()
    turn = 2 * math.pi * frame / float(MAGIC_FRAMES)
    glow(c, 32, 32, 30, (190, 120, 255), 0.5)

    def swirl(x, y, depth):
        dx, dy = x - 32, y - 32
        r = math.hypot(dx, dy)
        a = math.atan2(dy, dx)
        band = 0.5 + 0.5 * math.sin(a * 3 + r * 0.35 - turn)
        return mix((40, 10, 80), (230, 180, 255), band * clamp(1 - r / 24)) + (clamp(1.2 - r / 24),)
    c.fill(circle(32, 32, 24), swirl)
    c.fill(circle(32, 32, 4), (255, 250, 255, 0.9))
    return c


def web():
    c = _new()
    col = (236, 236, 240, 0.85)
    spokes = 8
    for i in range(spokes):
        a = i * 2 * math.pi / spokes + 0.2
        c.fill(segment(32, 32, 32 + math.cos(a) * 30, 32 + math.sin(a) * 30, 0.6), col)
    for r in (6, 11, 16, 21, 26):
        pts = []
        for i in range(spokes + 1):
            a = i * 2 * math.pi / spokes + 0.2
            rr = r * (0.92 + 0.12 * hash2(i % spokes, r, 8))
            pts.append((32 + math.cos(a) * rr, 32 + math.sin(a) * rr))
        c.fill(polyline(pts, 0.5), col)
    return c


def statue_trap():
    c = _new()
    ground_shadow(c, 34, 54, 16, 4, 0.45)
    stone = (150, 148, 146)
    draw(c, box(18, 46, 46, 56, 2), tone(stone, 0.85), shadow=0.0, rim=0.5)
    figure = union(circle(32, 14, 6), box(24, 20, 40, 40, 4), box(26, 38, 38, 47, 1))
    draw(c, figure, stone, shadow=0.0, rim=0.6)
    c.fill(polyline([(26, 26), (31, 32), (28, 38)], 0.6), (70, 66, 64))
    return c


def magic_trap(frame):
    c = _new()
    col = (250, 200, 90)
    turn = 2 * math.pi * frame / float(MAGIC_FRAMES) / 5
    glow(c, 32, 34, 24, col, 0.4)
    c.fill(star(32, 34, 20, 8, 5, turn), col + (0.9,))
    c.fill(star(32, 34, 10, 4, 5, turn), (255, 250, 220))
    return c


def anti_magic_field(frame):
    c = _new()
    col = (130, 140, 170)

    def inner(c, t):
        c.fill(segment(20, 22, 44, 46, 1.6), (60, 64, 90))
        c.fill(segment(44, 22, 20, 46, 1.6), (60, 64, 90))
    return _circle_rune(c, col, frame, MAGIC_FRAMES, 4, inner)


def polymorph_trap(frame):
    c = _new()
    turn = 2 * math.pi * frame / float(MAGIC_FRAMES)
    hues = [(240, 80, 80), (250, 200, 60), (80, 200, 100), (70, 140, 240), (190, 90, 230)]
    glow(c, 32, 34, 26, (220, 160, 240), 0.35)
    for i, col in enumerate(hues):
        a = turn / 5 + i * 2 * math.pi / 5
        pts = [(32 + math.cos(a + t * 0.25) * (4 + t * 3.2), 34 + math.sin(a + t * 0.25) * (4 + t * 3.2))
               for t in range(6)]
        c.fill(polyline(pts, 2.0), col + (0.9,))
    c.fill(circle(32, 34, 3.5), (255, 255, 255))
    return c


def vibrating_square():
    c = _new()
    col = (200, 90, 220)
    glow(c, 32, 32, 28, col, 0.35)
    draw(c, box(18, 18, 46, 46, 2), (60, 30, 70), shadow=0.0, width=1.2)
    for i, r in enumerate((4, 8, 12)):
        c.fill(box(32 - r, 32 - r, 32 + r, 32 + r, 1) - box(32 - r + 1.6, 32 - r + 1.6, 32 + r - 1.6, 32 + r - 1.6),
               mix(col, (255, 230, 255), 0.3 * i) + (0.9,))
    return c


def _danger(c, x, y):
    """A red warning mark: this is known to be trapped."""
    glow(c, x, y, 10, (255, 60, 40), 0.5)
    draw(c, polygon([(x, y - 7), (x + 7, y + 5), (x - 7, y + 5)]), (210, 40, 30), shadow=0.2, width=1.0)
    c.fill(segment(x, y - 2, x, y + 1.5, 0.9), (255, 236, 200))
    c.fill(circle(x, y + 3.2, 0.9), (255, 236, 200))


def trapped_door():
    import importlib.util
    import os
    spec = importlib.util.spec_from_file_location("painted_terrain_door", os.path.join(os.path.dirname(__file__), "terrain.py"))
    terrain = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(terrain)
    c = terrain.door(False, "closed")
    _danger(c, 50, 14)
    return c


def trapped_chest():
    c = _new()
    ground_shadow(c, 33, 50, 22, 5, 0.45)
    draw(c, box(12, 30, 52, 52, 2), WOOD, shadow=0.0, rim=0.4)
    draw(c, union(box(12, 22, 52, 32, 2), ellipse(32, 22, 20, 7) & box(12, 14, 52, 24)), tone(WOOD, 1.1),
         shadow=0.0, rim=0.5)
    for x in (18, 46):
        draw(c, box(x - 2, 16, x + 2, 52, 1), IRON, shadow=0.0, width=0.7)
    draw(c, box(28, 28, 36, 36, 1), (200, 164, 70), shadow=0.0, width=0.8)
    _danger(c, 50, 12)
    return c


def _table():
    frames = lambda fn, n: (lambda: [fn(f) for f in range(n)])  # noqa: E731
    return {
        "arrow trap": arrow_trap, "dart trap": dart_trap, "falling rock trap": falling_rock_trap,
        "squeaky board": squeaky_board, "bear trap": bear_trap, "land mine": land_mine,
        "rolling boulder trap": rolling_boulder_trap, "sleeping gas trap": sleeping_gas_trap,
        "rust trap": rust_trap, "fire trap": frames(fire_trap, FIRE_FRAMES),
        "pit": pit, "spiked pit": lambda: pit(True), "hole": hole, "trap door": trap_door,
        "teleportation trap": frames(teleportation_trap, MAGIC_FRAMES),
        "level teleporter": frames(level_teleporter, MAGIC_FRAMES),
        "magic portal": frames(magic_portal, MAGIC_FRAMES), "web": web, "statue trap": statue_trap,
        "magic trap": frames(magic_trap, MAGIC_FRAMES),
        "anti-magic field": frames(anti_magic_field, MAGIC_FRAMES),
        "polymorph trap": frames(polymorph_trap, MAGIC_FRAMES),
        "vibrating square": vibrating_square, "trapped door": trapped_door, "trapped chest": trapped_chest,
    }


def sprites(tiles):
    table = _table()
    out = {}
    for tile in tiles:
        if tile.section == "other" and tile.name in table and tile.key not in out:
            out[tile.key] = table[tile.name]()
    return out
