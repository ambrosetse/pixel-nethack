"""The ground the dungeon is built of: room floors (lit and dark),
corridors, solid rock, and walls in three-quarter view, in every style
and join NetHack's tiles have. Used by kinds/terrain.py for the tiles
themselves and by the other sheets that stand things on a floor.

Every ground tile joins its neighbours seamlessly, whichever variant each
cell shows: the slab joints and brick courses repeat every TILE pixels,
and details that cross an edge wrap round to the other side.

Floors are slabs each of its own tone, worn, stained, pitted, with the odd
chipped corner and moss in the grout; walls are stone
courses with recessed mortar, rounded corners, chisel marks and grain, under
a weathered cap.

Walls are seen in three-quarter view: a lit top face (the cap) and, on a
wall with nothing joining it from the south, a darker front face of
stone courses below it. So a room's top wall shows its face to the room,
its bottom wall and the foot of each side wall show theirs to the
outside, and the side walls are caps -- the rooms read as solid blocks.
An edge of the cap with no wall joining it there is rimmed: dark at the
very edge, lit (top, left) or shaded (right) just inside.
"""

from palette import INK, c, shift
from shapes import polyline, rect
from sprite import Sprite, TILE, hash2, hashi

N, S, E, W = "N", "S", "E", "W"

# Which sides each join of a wall reaches, by NetHack's tile name.
JOINS = {
    "vertical": (N, S), "horizontal": (E, W),
    "tlcorn": (E, S), "trcorn": (W, S), "blcorn": (N, E), "brcorn": (N, W),
    "cross wall": (N, S, E, W), "tuwall": (N, E, W), "tdwall": (S, E, W),
    "tlwall": (N, S, W), "trwall": (N, S, E),
}

CAP = 12          # rows of cap above a front face
SLAB = 16         # floor slab size; rows of slabs offset by half


# --- floors -------------------------------------------------------------------

# How much of a floor slab is worn pale, stained dark, pitted, and of its
# grout mossy: kept low, so a room of floor reads calm under what stands on it.
WEAR = 0.04
STAIN = 0.025
PITS = 0.014
GROUT_MOSS = 0.03

FLOOR_LIT = {"grout": 1, "slab": 3, "dark": 2, "light": 4}
FLOOR_DARK = {"grout": 0, "slab": 1, "dark": 0, "light": 2}


def _slab_at(x, y):
    """(slab id, x within, y within) of a floor pixel: rows of SLAB-square
    slabs, every other row offset by half a slab."""
    row = y // SLAB
    off = (SLAB // 2) * (row % 2)
    col = ((x - off) % TILE) // SLAB
    return (row, col), (x - off) % SLAB, y % SLAB


def _slab_tone(sid, lit):
    """A slab's own tone: most at the floor's slab level, a few a shade
    worn (lighter) or stained (darker), so the floor is not one flat grey."""
    tone = FLOOR_LIT if lit else FLOOR_DARK
    k = hashi(sid[0], sid[1], 59) % 6
    return tone["slab"] + (1 if k == 0 and lit else (-1 if k == 1 else 0))


def floor(s, lit=True, variant=0, area=None, ramp="stone"):
    """Flagstones: slabs with grout, each slab its own tone with a lit
    top-left lip and a soft shaded lower-right edge, mottled with wear
    (lighter, towards the top left, where feet polish it) and stain,
    pitted, the odd chipped corner, and moss in the grout. `area` limits it to (x0, y0, x1, y1)."""
    tone = FLOOR_LIT if lit else FLOOR_DARK
    x0, y0, x1, y1 = area or (0, 0, TILE, TILE)
    for y in range(y0, y1):
        for x in range(x0, x1):
            sid, u, v = _slab_at(x, y)
            base = _slab_tone(sid, lit)
            if u == 0 or v == 0:
                lv = tone["grout"] - (1 if u == 0 and v == 0 and lit else 0)
            elif u == SLAB - 1 or v == SLAB - 1:
                lv = tone["dark"]
            elif u == 1 or v == 1:
                lv = tone["light"] if base >= tone["slab"] else base + 1
            else:
                lv = base
                n = hash2(x // 2, y, 61 + sid[0] * 3 + sid[1])
                if n < WEAR and u + v < SLAB + 2 and lit:
                    lv = base + 1
                elif n > 1 - STAIN:
                    lv = base - 1
            s.set(x, y, c(ramp, lv))
    # Pits in the stone: a dark pixel with a lit one below right of it.
    for y in range(y0, y1):
        for x in range(x0, x1):
            sid, u, v = _slab_at(x, y)
            if 2 <= u < SLAB - 3 and 2 <= v < SLAB - 3 and hash2(x, y, 13) < PITS:
                s.set(x, y, c(ramp, tone["dark"] - 1))
                s.set(x + 1, y + 1, c(ramp, tone["light"]))
    # A chipped corner on some slabs: the grout eats into it.
    for row in range(2):
        for col in range(2):
            seed = hashi(row, col, 17)
            if seed % 3:
                continue
            ox = (col * SLAB + (SLAB // 2) * (row % 2)) % TILE
            oy = row * SLAB
            for dx, dy in ((1, 1), (2, 1), (1, 2)):
                x, y = (ox + dx) % TILE, oy + dy
                if x0 <= x < x1 and y0 <= y < y1:
                    s.set(x, y, c(ramp, tone["grout"]))
    # Moss in the grout, here and there.
    for y in range(max(1, y0), y1):
        for x in range(max(1, x0), x1):
            sid, u, v = _slab_at(x, y)
            if (u == 0) != (v == 0) and hash2(x, y, 83) < GROUT_MOSS:
                s.set(x, y, c("moss", 1 if lit else 0))
                if lit and hash2(x, y, 89) < 0.4:
                    s.set(x, y, c("moss", 2))
    if variant:
        floor_detail(s, lit, variant, ramp)
    return s


def _blob(cx, cy, rx, ry, seed):
    """A ragged patch: an ellipse with its rim nibbled by noise."""
    pts = []
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            d = ((x - cx) / (rx + 0.5)) ** 2 + ((y - cy) / (ry + 0.5)) ** 2
            if d <= 1 and (d < 0.55 or hash2(x, y, seed) < 0.6):
                pts.append((x, y))
    return pts


def floor_detail(s, lit, variant, ramp="stone"):
    """The per-variant detail on a floor: a branching crack with grit, moss
    creeping out of the grout, a sunk and split slab, pebbles and grit, a
    chipped corner beside a damp stain."""
    tone = FLOOR_LIT if lit else FLOOR_DARK
    g = c(ramp, tone["grout"])
    lt = c(ramp, tone["light"])
    dk = c(ramp, tone["dark"])
    if variant == 1:        # a crack across one slab, branching, with grit
        crack = set(polyline([(3, 4), (6, 6), (7, 9), (10, 10), (12, 13)]))
        crack |= polyline([(7, 9), (5, 12), (4, 14)])
        for x, y in sorted(crack):
            s.set(x, y, g)
        if lit:
            for x, y in sorted(crack):
                if (x + 1, y + 1) not in crack:
                    s.set(x + 1, y + 1, lt)
        for x, y in ((9, 13), (11, 6), (13, 11)):
            s.set(x, y, dk)
            s.set(x - 1, y - 1, lt)
    elif variant == 2:      # moss in the grout, creeping out onto the slabs
        for i in range(9):
            x = (18 + i * 2 + int(hash2(i, 1, 23) * 2)) % TILE
            y = 16 if i < 5 else (16 + i - 4)
            s.set(x, y, c("moss", 2 if lit else 1))
            if hash2(i, 2, 23) < 0.5:
                s.set(x, y - 1, c("moss", 1 if lit else 0))
        for x, y in _blob(25, 18, 3, 2, 97):
            if 1 <= x < TILE and 1 <= y < TILE:
                k = hash2(x, y, 101)
                lv = (1 if k < 0.3 else 2 if k < 0.75 else 3) - (0 if lit else 1)
                if y < 17 and k > 0.6 and lit:
                    lv = 4
                s.set(x, y, c("moss", max(0, lv)))
        s.set(24, 15, c("moss", 3 if lit else 2))
        if lit:
            s.set(23, 15, c("moss", 4))
    elif variant == 3:      # a slab split across, its lower piece sunk
        for x in range(10, 23):
            y = 24 + (1 if 14 <= x < 18 else 0)
            s.set(x, y, g)
            if lit:
                s.set(x, y + 1, lt)
        for x in range(9, 24):
            for y in range(27, 31):
                _, u, v = _slab_at(x, y)
                if 1 < u < SLAB - 1 and 1 < v < SLAB - 1:
                    s.set(x, y, shift(s.get(x, y), -1))
    elif variant == 4:      # loose pebbles and grit
        for px, py in ((21, 6), (26, 10)):
            s.set(px, py, c(ramp, tone["light"] + 1))
            s.set(px + 1, py, c(ramp, tone["slab"]))
            s.set(px, py + 1, c(ramp, tone["slab"]))
            s.set(px + 1, py + 1, c(ramp, tone["dark"]))
            s.set(px + 1, py + 2, c(ramp, tone["grout"]))
            s.set(px + 2, py + 1, c(ramp, max(0, tone["grout"] - 1)))
        for i in range(6):
            s.set(18 + int(hash2(i, 0, 29) * 10), 3 + int(hash2(i, 1, 29) * 9), c(ramp, tone["dark"]))
        for i in range(4):
            gx, gy = 5 + int(hash2(i, 2, 31) * 8), 20 + int(hash2(i, 3, 31) * 8)
            s.set(gx, gy, c(ramp, tone["light"]))
            s.set(gx, gy + 1, dk)
    elif variant == 5:      # a chipped slab corner and its chip, and a damp stain
        for x, y in ((22, 17), (23, 17), (24, 17), (22, 18), (23, 18), (22, 19)):
            s.set(x, y, g)
        s.set(26, 21, c(ramp, tone["light"]))
        s.set(27, 21, c(ramp, tone["dark"]))
        for x, y in sorted(_blob(9, 8, 4, 2, 103)):
            s.set(x, y, c(ramp, tone["slab"] - 1))


def plinth(s):
    """One broad slab filling the square, in a tone between the lit and the
    dark floor, bevelled and set in grout: the ground furniture stands on,
    so it sits as well in a dark room as in a lit one."""
    for y in range(TILE):
        for x in range(TILE):
            if x == 0 or y == 0:
                lv = 1
            elif x == TILE - 1 or y == TILE - 1:
                lv = 2
            elif x == 1 or y == 1:
                lv = 4
            elif x == TILE - 2 or y == TILE - 2:
                lv = 2
            else:
                lv = 3
            s.set(x, y, c("stone", lv))
    for y in range(3, TILE - 3):
        for x in range(3, TILE - 3):
            n = hash2(x // 2, y // 2, 21)
            if n < 0.1 and x + y < TILE + 4:
                s.set(x, y, c("stone", 4))      # polished by wear
            elif n > 0.94:
                s.set(x, y, c("stone", 2))
    for y in range(3, TILE - 3):
        for x in range(3, TILE - 3):
            if hash2(x, y, 19) < 0.018:
                s.set(x, y, c("stone", 2))
                s.set(x + 1, y + 1, c("stone", 4))
    # An incised border just inside the bevel: a dark cut with a lit lip.
    for i in range(4, TILE - 4):
        for x, y in ((i, 4), (4, i)):
            s.set(x, y, c("stone", 2))
        for x, y in ((i, TILE - 5), (TILE - 5, i)):
            s.set(x, y, c("stone", 2))
        for x, y in ((i + 1, 5), (5, i + 1), (i + 1, TILE - 4), (TILE - 4, i + 1)):
            if 5 <= x < TILE - 3 and 5 <= y < TILE - 3:
                s.set(x, y, c("stone", 4))
    return s


def weather(s, ramp="stone", seed=0, mask=None):
    """Stone texture on a drawn sprite: pits (a tone down) and grain
    glints (a tone up, in the upper half) on each inner pixel of `ramp`,
    never on its edges, so a carved block reads as stone, not plaster."""
    from palette import ramp_of
    pts = mask if mask is not None else s.opaque()
    ys = [p[1] for p in pts] or [0]
    mid = (min(ys) + max(ys)) // 2
    for x, y in sorted(pts):
        v = s.get(x, y)
        if v is None or ramp_of(v)[0] != ramp:
            continue
        if any(s.get(x + dx, y + dy) != v for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1))):
            continue
        h = hash2(x, y, 151 + seed)
        if h < 0.07:
            s.set(x, y, shift(v, -1))
        elif h > 0.93 and y <= mid:
            s.set(x, y, shift(v, 1))
    return s


# --- corridors and rock ---------------------------------------------------------

def corridor(s, lit=False, variant=0):
    """Packed earth with cobbles trodden into it."""
    base = 2 if lit else 1
    for y in range(TILE):
        for x in range(TILE):
            h = hash2(x, y, 31)
            n = hash2(x // 2, y, 33)
            lv = base
            if h < 0.06 or n < 0.07:
                lv = base - 1           # damp, trodden hollows
            elif h > 0.96 or (n > 0.9 and h > 0.5):
                lv = base + 1           # dry, raised earth
            s.set(x, y, c("earth", lv))
    # Grit: single pebbles with a lit top and a shadow under them.
    for i in range(9):
        gx, gy = int(hash2(i, 0, 35) * TILE), int(hash2(i, 1, 35) * TILE)
        s.set_wrap(gx, gy, c("stone", 3 if lit else 2))
        s.set_wrap(gx, gy + 1, c("earth", base - 1))
    rng = 101 + variant * 17
    stones = []
    for i in range(5):
        cx = (i * 13 + int(hash2(i, 0, rng) * 8)) % TILE
        cy = (i * TILE) // 5 + int(hash2(i, 1, rng) * 4)
        rx = 2 + int(hash2(i, 2, rng) * 2)
        ry = 1 + int(hash2(i, 3, rng) * 1.5)
        stones.append((cx, cy, rx, ry))
    sl = 3 if lit else 2
    for cx, cy, rx, ry in stones:
        pts = [(cx + dx, cy + dy) for dy in range(-ry, ry + 1) for dx in range(-rx, rx + 1)
               if (dx * dx) * (ry * ry) + (dy * dy) * (rx * rx) <= (rx * rx) * (ry * ry) + rx * ry]
        ps = set(pts)
        for x, y in pts:
            lv = sl
            if (x, y - 1) not in ps or (x - 1, y) not in ps:
                lv = sl + 1
            if (x, y + 1) not in ps or (x + 1, y) not in ps:
                lv = sl - 1
            elif hash2(x, y, rng + 5) < 0.12:
                lv = sl - 1             # the cobble's pitted face
            s.set_wrap(x, y, c("stone", lv))
        hx, hy = min(pts)               # a worn shine on its upper left
        s.set_wrap(hx + 1, hy, c("stone", sl + 2))
        for x, y in pts:          # the earth packed dark under its lower edge
            if (x, y + 1) not in ps:
                s.set_wrap(x, y + 1, c("earth", base - 1))
    if variant == 2:              # a rut
        for x in range(3, 29):
            y = 22 + (1 if hash2(x, 0, 37) < 0.3 else 0)
            s.set(x, y, c("earth", base - 1))
            if lit and hash2(x, 1, 37) < 0.6:
                s.set(x, y + 1, c("earth", base + 1))
    if variant == 3:              # a tuft of weeds
        for dx, dy, lv in ((0, 0, 2), (1, -1, 3), (-1, -1, 2), (0, -2, 3), (2, 0, 1), (-2, 0, 1)):
            s.set(9 + dx, 10 + dy, c("moss", lv - (0 if lit else 1)))
    return s


def rock(s, variant=0):
    """Solid rock: almost black, faint grain."""
    for y in range(TILE):
        for x in range(TILE):
            h = hash2(x, y, 41 + variant)
            n = hash2((x + y) // 3, (y - x) // 5, 43 + variant)    # faint strata
            v = c("stone", 1) if h < 0.06 else (c("stone", 0) if h < 0.55 or n < 0.15 else INK)
            s.set(x, y, v)
    for i in range(2):                  # a fleck of mica
        s.set(int(hash2(i, 0, 47 + variant) * TILE), int(hash2(i, 1, 47 + variant) * TILE), c("stone", 3))
    return s


# --- walls --------------------------------------------------------------------

class Style:
    """How one wall style looks: the ramps of its cap and its face, the
    joints of its courses, and the level band its stones take."""

    def __init__(self, name, cap, face, courses, stone_levels, mortar, seed, extra=None, cap_level=3):
        self.name, self.cap, self.face = name, cap, face
        self.cap_level = cap_level
        self.courses = courses          # [(rows, [joint x, ...]), ...] from the top of the face
        self.stone_levels = stone_levels
        self.mortar = mortar            # (ramp, level)
        self.seed = seed
        self.extra = extra


# A face is the TILE - CAP rows below the cap: a shadow row under the lip,
# the courses, and a dark foot row; each style's course heights fill it.
_MAIN_COURSES = [(5, [0, 11, 22]), (5, [6, 17, 27]), (6, [2, 13, 24])]
_BIG_COURSES = [(8, [0, 16]), (8, [8, 24])]
_MINES_COURSES = [(6, [0, 9, 21]), (4, [4, 15, 26]), (6, [1, 12, 20, 28])]
_NEAT_COURSES = [(4, [0, 8, 16, 24]), (3, [4, 12, 20, 28]), (4, [0, 8, 16, 24]), (2, [4, 12, 20, 28])]


def _gehennom_extra(s, face_rows, variant):
    """Embers glowing in Gehennom's mortar."""
    for i in range(4):
        x = int(hash2(i, variant, 71) * TILE)
        y = face_rows[int(hash2(i, 9, 71) * len(face_rows))]
        s.set(x, y, c("fire", 2 + (i % 2)))


STYLES = {
    "main": Style("main", "stone", "stone", _MAIN_COURSES, (2, 3), ("stone", 1), 51),
    "mines": Style("mines", "earth", "earth", _MINES_COURSES, (1, 3), ("earth", 0), 52, cap_level=3),
    "gehennom": Style("gehennom", "stone", "blood", _MAIN_COURSES, (0, 1), ("fire", 0), 53, _gehennom_extra,
                      cap_level=2),
    "knox": Style("knox", "stone", "stone", _BIG_COURSES, (3, 4), ("stone", 1), 54, cap_level=5),
    "sokoban": Style("sokoban", "stone", "water", _NEAT_COURSES, (1, 2), ("water", 0), 55, cap_level=4),
}


def _cap(s, st, joins, y1):
    """The wall's top face, rows 0..y1-1: one smooth capstone per tile
    along the wall's run, lit from the top left, with rims on the sides
    no wall joins and a bright lip over a front face."""
    r = st.cap
    base = st.cap_level
    for y in range(y1):
        for x in range(TILE):
            h = hash2(x, y, st.seed)
            lv = base - 1 if h < 0.04 else (base + 1 if h > 0.975 else base)
            n = hash2(x // 3, y // 2, st.seed + 7)
            if n < 0.08:
                lv = base - 1           # weathered hollows, in patches
            elif n > 0.95 and lv == base:
                lv = base + 1           # worn smooth
            s.set(x, y, c(r, lv))
    if y1 == TILE:                      # a long cap: a joint half way down its run
        for x in range(3, TILE - 3):
            if hash2(x, 16, st.seed + 11) < 0.85:
                s.set(x, 16, c(r, base - 1))
                s.set(x, 17, c(r, base + 1))
    # The joints between capstones, where the wall runs on.
    if W in joins:
        for y in range(y1):
            s.set(0, y, c(r, base - 1))
            s.set(1, y, c(r, base + 1))
    if N in joins:
        for x in range(TILE):
            s.set(x, 0, c(r, base - 1))
            s.set(x, 1, c(r, base + 1))
    if N not in joins:
        for x in range(TILE):
            s.set(x, 0, c(r, 0))
            s.set(x, 1, c(r, base + 1))
    if W not in joins:
        for y in range(y1):
            s.set(0, y, c(r, 0))
            if y > 0:
                s.set(1, y, c(r, base + 1))
    if E not in joins:
        for y in range(y1):
            s.set(TILE - 1, y, c(r, 0))
            if y > 0 or N in joins:
                s.set(TILE - 2, y, c(r, base - 1))
    if y1 < TILE:                       # the lip over a front face
        for x in range(TILE):
            if (x == 0 and W not in joins) or (x == TILE - 1 and E not in joins):
                continue
            s.set(x, y1 - 1, c(r, base + 2))
    if st.name == "knox":               # a gilded coping
        for x in range(TILE):
            if y1 < TILE and s.get(x, y1 - 1) != c(r, 0):
                s.set(x, y1 - 1, c("gold", 2 if x % 8 else 3))


def _face(s, st, joins, variant):
    """The front face below the cap: courses of stones, each lit along its
    top and left, shaded at its right, with a shadow under the lip and a
    dark foot."""
    r = st.face
    lo, hi = st.stone_levels
    mortar = c(*st.mortar)
    s.fill(rect(0, CAP, TILE, CAP + 1), c(r, max(0, lo - 1)) if lo else c(r, 0))
    y = CAP + 1
    rows = []
    stones = []
    for ci, (h, joints) in enumerate(st.courses):
        if y >= TILE - 1:
            break
        h = min(h, TILE - 1 - y)
        cuts = sorted(joints)
        for ji, jx in enumerate(cuts):
            nx = cuts[(ji + 1) % len(cuts)] + (TILE if ji + 1 == len(cuts) else 0)
            stones.append((ci, jx, nx, y, y + h))
        y += h
        if y < TILE - 1:
            s.fill(rect(0, y, TILE, y + 1), mortar)
            rows.append(y)
            y += 1
    for n, (ci, x0, x1, y0, y1) in enumerate(stones):
        k = hashi(ci, x0, st.seed)
        lv = lo + (k % (hi - lo + 1))
        for yy in range(y0, y1):
            for xx in range(x0, x1):
                if xx == x0:
                    s.set_wrap(xx, yy, mortar)
                    continue
                v = lv
                if yy == y0:
                    v = lv + 1
                    if xx == x0 + 1:
                        v = lv          # a rounded corner
                elif xx == x0 + 1:
                    v = lv + (1 if yy < y1 - 2 else 0)   # the lit left edge
                elif xx == x1 - 1 or yy == y1 - 1:
                    v = lv - 1
                elif hash2(xx, yy, st.seed + 3) < 0.08:
                    v = lv - 1
                elif hash2(xx // 2, yy, st.seed + 5) < 0.06 and yy < y1 - 2:
                    v = lv + 1          # a glint of the stone's grain
                s.set_wrap(xx, yy, c(r, v))
        # Chisel marks: a short diagonal stroke on the larger stones.
        if x1 - x0 >= 8 and y1 - y0 >= 4 and k % 3 == 0:
            mx, my = x0 + 3 + (k >> 5) % max(1, x1 - x0 - 6), y0 + 1 + (k >> 9) % max(1, y1 - y0 - 3)
            s.set_wrap(mx, my, c(r, lv - 1))
            s.set_wrap(mx + 1, my + 1, c(r, lv - 1))
            s.set_wrap(mx + 1, my, c(r, lv + 1))
    for y in rows:                      # the mortar's lower lip catches the light
        for x in range(TILE):
            if hash2(x, y, st.seed + 13) < 0.3:
                s.set(x, y, shift(mortar, 1))
    if st.name in ("mines", "gehennom"):      # rough stones: knock their corners off
        for ci, x0, x1, y0, y1 in stones:
            for xx, yy in ((x0 + 1, y0), (x1 - 1, y0), (x0 + 1, y1 - 1), (x1 - 1, y1 - 1)):
                s.set_wrap(xx, yy, mortar)
    s.fill(rect(0, TILE - 1, TILE, TILE), c(r, 0))
    if W not in joins:
        for yy in range(CAP, TILE):
            s.set(0, yy, c(r, 0))
    if E not in joins:
        for yy in range(CAP, TILE):
            s.set(TILE - 1, yy, c(r, 0))
    if st.extra:
        st.extra(s, rows, variant)
    return stones


def wall(s, style, joins, variant=0):
    """A wall tile of `style` reaching `joins` (a subset of N S E W)."""
    st = STYLES[style]
    has_face = S not in joins
    _cap(s, st, joins, CAP if has_face else TILE)
    stones = _face(s, st, joins, variant) if has_face else []
    if variant:
        _wall_detail(s, st, joins, variant, stones)
    return s


def _crack(seed, x0, y0, steps):
    """A short crack wandering down from (x0, y0): [(x, y), ...]."""
    pts, x = [], x0
    for i in range(steps):
        pts.append((x, y0 + i))
        turn = hashi(seed, i, 3) % 5
        x += -1 if turn == 0 else (1 if turn == 1 else 0)
    return pts


def _wall_detail(s, st, joins, variant, stones):
    """A crack, a sunken stone or hollow, or moss (embers in Gehennom, a
    glint of ore in the Mines): one subtle thing per variant, its place
    and shape drawn from the style, join and variant, so neighbouring
    walls do not show the same mark."""
    r = st.face if stones else st.cap
    code = sum(bit for side, bit in ((N, 1), (S, 2), (E, 4), (W, 8)) if side in joins)
    k = hashi(st.seed, code, variant)
    if variant == 1:            # a short crack
        if stones:
            x0, y0, n = 4 + k % 22, CAP + 2 + (k >> 5) % 4, 4 + (k >> 9) % 4
        else:
            x0, y0, n = 5 + k % 20, 4 + (k >> 5) % 16, 4 + (k >> 9) % 5
        crack = _crack(k, x0, y0, n)
        for x, y in crack:
            s.set(x, y, c(r, 0))
        if st.name == "gehennom":
            for x, y in crack[1::2]:
                s.set(x, y, c("fire", 3))
        else:
            for x, y in crack:
                if (x + 1, y) not in crack and s.get(x + 1, y) is not None:
                    s.set(x + 1, y, shift(s.get(x + 1, y), 1))
    elif variant == 2:          # a sunken, chipped stone, or a hollow in the cap
        if stones:
            ci, x0, x1, y0, y1 = stones[k % len(stones)]
            for yy in range(y0, y1):
                for xx in range(x0 + 1, x1):
                    v = s.get_wrap(xx, yy)
                    s.set_wrap(xx, yy, c(r, 0) if yy == y0 else shift(v, -1))
            for xx, yy in ((x1 - 2, y1 - 1), (x1 - 3, y1 - 1), (x1 - 2, y1 - 2)):
                s.set_wrap(xx, yy, c(r, 0))
        else:
            hx, hy = 5 + k % 20, 5 + (k >> 6) % 18
            for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 1))[:3 + (k >> 11) % 3]:
                s.set(hx + dx, hy + dy, c(r, max(0, st.cap_level - 2)))
            s.set(hx + 1, hy + 2, c(r, st.cap_level + 1))
    elif variant == 3:
        if stones:
            fx, fy = 3 + k % 24, CAP + 3 + (k >> 5) % 14
        else:
            fx, fy = 4 + k % 22, 4 + (k >> 5) % 22
        if st.name == "mines":  # a glint of ore
            for dx, dy, lv in ((0, 0, 2), (1, 0, 3), (0, 1, 1)):
                s.set(fx + dx, fy + dy, c("gold", lv))
        elif st.name == "gehennom":
            for dx, dy in ((0, 0), (1, 1), (5 - (k >> 8) % 3, -2)):
                s.set(fx + dx, fy + dy, c("fire", 4))
        else:                   # a patch of moss: at the foot of a face, or on the cap
            fy = TILE - 2 if stones else fy
            width = 3 + (k >> 12) % 4
            for i in range(width):
                depth = hashi(k, i, 61) % 3 if 0 < i < width - 1 else 0
                for d in range(depth + 1):
                    s.set(fx + i, fy - d, c("moss", 2 - (d > 0)))
                if depth == 2:
                    s.set(fx + i, fy - 3, c("moss", 3))


def new_tile(fill=None):
    return Sprite(TILE, TILE, fill)
