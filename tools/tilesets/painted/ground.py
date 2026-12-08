"""Ground and masonry the dungeon-feature modules share: room floors,
corridors, bare rock, and the five wall styles.

Every pattern here repeats every 64 px in both directions and is drawn
from the pixel's position, so a floor or a wall continues across the
edge of one tile into the next.
"""

import math

from canvas import Canvas, box, clamp, hash2, mix, noise, union
from paint import OUTLINE, TILE, tone

N, S, E, W = "N", "S", "E", "W"


# --- room floor --------------------------------------------------------------

LIT_FLOOR = (152, 128, 98)
DARK_FLOOR = (38, 40, 52)
JOINT = (52, 40, 32)


def _flagstone(x, y, base, joint, seed, var=0.10, tex=None, bevel=0.32):
    """Running-bond flagstones, 32x16, rounded and bevelled."""
    row = int(y) // 16
    sx = (x + (16 if row % 2 else 0)) % TILE
    col = int(sx) // 32
    u, v = sx - col * 32, y - row * 16
    # Distance inside a stone with rounded corners.
    qx, qy = abs(u - 16) - 13.5, abs(v - 8) - 5.5
    dist = math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - 2.0
    if dist > 0.5:
        return joint
    k = 1.0 + var * (hash2(row % 4, col, seed) - 0.5) * 2
    depth = -dist
    if depth < 2.5:
        edge = (1 - depth / 2.5) * bevel
        if qy > qx:
            k += edge if v < 8 else -edge
        else:
            k += edge * 0.8 if u < 16 else -edge * 0.8
    if tex is not None:
        k *= 1.0 + 0.16 * (tex[(int(y) % TILE) * TILE + int(x) % TILE] - 0.5) * 2
    c = tone(base, k)
    if dist > -0.5:
        c = mix(c, joint, dist + 0.5)
    return c


def floor(c, lit=True, area=None):
    """A room floor over all of `c` (or the box `area`)."""
    tex = noise(11, 16)
    if lit:
        c.shade(lambda x, y: _flagstone(x, y, LIT_FLOOR, JOINT, 3, tex=tex) + (1.0,), area)
        return
    # Remembered, unlit floor: darker and nearly flat, the joints only a
    # hint, so it never reads as the brick of a wall beside it.
    joint = tone(DARK_FLOOR, 0.82)
    c.shade(lambda x, y: _flagstone(x, y, DARK_FLOOR, joint, 3, var=0.04, tex=tex, bevel=0.06) + (1.0,), area)


# --- corridor ----------------------------------------------------------------

LIT_CORRIDOR = (122, 100, 74)
DARK_CORRIDOR = (70, 58, 46)


def corridor(c, lit=False):
    tex = noise(21, 16)
    fine = noise(22, 4, octaves=2)
    base = LIT_CORRIDOR if lit else DARK_CORRIDOR

    def f(x, y):
        i = (int(y) % TILE) * TILE + int(x) % TILE
        k = 1.0 + 0.22 * (tex[i] - 0.5) * 2 + 0.12 * (fine[i] - 0.5) * 2
        k += 0.06 * (0.5 - (x + y) / 128.0)
        return tone(base, k) + (1.0,)
    c.shade(f)
    # Pebbles, each lit from the top left.
    from paint import draw
    from canvas import ellipse
    for n in range(7):
        px = 6 + hash2(n, 1, 77) * 52
        py = 6 + hash2(n, 2, 77) * 52
        r = 1.6 + hash2(n, 3, 77) * 2.2
        draw(c, ellipse(px, py, r * 1.3, r), mix(base, (150, 140, 128), 0.5), shadow=0.25, width=0.8, rim=0.6)


# --- bare rock ---------------------------------------------------------------

def rock(c, base=(40, 36, 38), seed=31):
    tex = noise(seed, 16)
    fine = noise(seed + 1, 4, octaves=2)

    def f(x, y):
        i = (int(y) % TILE) * TILE + int(x) % TILE
        k = 1.0 + 0.35 * (tex[i] - 0.5) * 2 + 0.15 * (fine[i] - 0.5) * 2
        return tone(base, k) + (1.0,)
    c.shade(f)


# --- walls -------------------------------------------------------------------

# Which sides each join of a wall reaches, by NetHack's tile name.
JOINS = {
    "vertical": (N, S), "horizontal": (E, W),
    "tlcorn": (E, S), "trcorn": (W, S), "blcorn": (N, E), "brcorn": (N, W),
    "cross wall": (N, S, E, W), "tuwall": (N, E, W), "tdwall": (S, E, W),
    "tlwall": (N, S, W), "trwall": (N, S, E),
}
# The wall band: this far from each edge of the tile.
BAND = (6, 58)


def wall_shape(dirs, lo=BAND[0], hi=BAND[1]):
    """The wall's outline: a centre block and an arm to each side it joins,
    running past the tile's edge so the arm has no bevel there."""
    parts = [box(lo, lo, hi, hi, 3.0)]
    if N in dirs:
        parts.append(box(lo, -20, hi, hi))
    if S in dirs:
        parts.append(box(lo, lo, hi, TILE + 20))
    if W in dirs:
        parts.append(box(-20, lo, hi, hi))
    if E in dirs:
        parts.append(box(lo, lo, TILE + 20, hi))
    return union(*parts)


def _bricks(x, y, base, mortar, seed, bw=32, bh=16, var=0.14, tex=None, gap=1.2, bevel=0.3):
    row = int(y) // bh
    sx = (x + (bw // 2 if row % 2 else 0)) % TILE
    col = int(sx) // bw
    u, v = sx - col * bw, y - row * bh
    edge = min(u, bw - u, v, bh - v)
    if edge < gap:
        return mortar, True
    k = 1.0 + var * (hash2(row % (TILE // bh), col, seed) - 0.5) * 2
    if edge < gap + 2.5:
        e = (1 - (edge - gap) / 2.5) * bevel
        k += e if min(u, v) < min(bw - u, bh - v) else -e
    if tex is not None:
        k *= 1.0 + 0.14 * (tex[(int(y) % TILE) * TILE + int(x) % TILE] - 0.5) * 2
    return tone(base, k), False


def _cells(x, y, seed, cell=16):
    """Distance to the nearest and second-nearest of a jittered grid of
    points that repeats every tile, and the nearest's index."""
    gx, gy = int(x) // cell, int(y) // cell
    n = TILE // cell
    best, second, which = 1e9, 1e9, 0
    for j in (-1, 0, 1):
        for i in (-1, 0, 1):
            cx, cy = gx + i, gy + j
            wx, wy = cx % n, cy % n
            px = cx * cell + 3 + hash2(wx, wy, seed) * (cell - 6)
            py = cy * cell + 3 + hash2(wx, wy, seed + 1) * (cell - 6)
            d = math.hypot(x - px, y - py)
            if d < best:
                best, second, which = d, best, wy * n + wx
            elif d < second:
                second = d
    return best, second, which


class WallStyle:
    def __init__(self, name, seed):
        self.name = name
        self.tex = noise(seed, 16)

    def surface(self, x, y):
        raise NotImplementedError


class MainWall(WallStyle):
    base, mortar = (118, 116, 128), (46, 42, 50)

    def surface(self, x, y):
        c, _ = _bricks(x, y, self.base, self.mortar, 5, tex=self.tex)
        return c


class MinesWall(WallStyle):
    base = (124, 98, 72)

    def surface(self, x, y):
        d1, d2, which = _cells(x, y, 9)
        crack = d2 - d1
        if crack < 1.4:
            return (48, 36, 28)
        k = 1.0 + 0.18 * (hash2(which, 0, 9) - 0.5) * 2
        k += 0.28 * clamp(1 - crack / 6.0) * -1 + 0.10
        k *= 1.0 + 0.16 * (self.tex[(int(y) % TILE) * TILE + int(x) % TILE] - 0.5) * 2
        return tone(self.base, k)


class GehennomWall(WallStyle):
    base, mortar = (74, 44, 42), (236, 104, 34)

    def surface(self, x, y):
        c, joint = _bricks(x, y, self.base, self.mortar, 13, bw=32, bh=16, tex=self.tex, gap=1.0, bevel=0.35)
        if joint:
            glow = 0.75 + 0.25 * self.tex[(int(y) % TILE) * TILE + int(x) % TILE]
            return tuple(v * glow for v in self.mortar)
        return c


class KnoxWall(WallStyle):
    base, mortar = (184, 176, 158), (206, 162, 64)

    def surface(self, x, y):
        c, joint = _bricks(x, y, self.base, self.mortar, 17, bw=32, bh=32, var=0.06,
                           tex=self.tex, gap=1.4, bevel=0.35)
        if not joint:
            # A polished sheen across each block.
            u = ((x + y) % 32) / 32.0
            c = mix(c, (255, 250, 236), 0.18 * clamp(1 - abs(u - 0.3) * 5))
        return c


class SokobanWall(WallStyle):
    base, mortar = (64, 112, 146), (26, 36, 58)

    def surface(self, x, y):
        c, _ = _bricks(x, y, self.base, self.mortar, 19, bw=16, bh=16, var=0.10,
                       tex=self.tex, gap=1.2, bevel=0.45)
        return c


STYLES = {"main": MainWall("main", 41), "mines": MinesWall("mines", 42),
          "gehennom": GehennomWall("gehennom", 43), "knox": KnoxWall("knox", 44),
          "sokoban": SokobanWall("sokoban", 45)}


def wall(c, style, dirs, lo=BAND[0], hi=BAND[1]):
    """A wall of `style` joining `dirs`, over whatever `c` holds."""
    shape = wall_shape(dirs, lo, hi)
    st = STYLES[style]
    c.fill(shape.move(2, 3), (8, 6, 10, 0.45), soft=3.0)
    c.fill(shape.grow(1.5), OUTLINE)
    d = shape.d

    def col(x, y, depth):
        base = st.surface(x, y)
        if depth < 3.0:
            gx = d(x + 0.5, y) - d(x - 0.5, y)
            gy = d(x, y + 0.5) - d(x, y - 0.5)
            ln = math.hypot(gx, gy) or 1.0
            k = 1.0 + 0.45 * (-0.6 * gx - 0.8 * gy) / ln * (1 - depth / 3.0)
            base = tone(base, k)
        return base
    c.fill(shape, col)


def new_tile():
    return Canvas(TILE, TILE)
