"""Terrain: rock, room floors (lit and dark), corridors, walls of every
style and join, doors in every state, iron bars, trees, water, ice, lava,
air, cloud, drawbridges, engravings, and the "other" squares (unexplored,
nothing, the valid-position marker). Pool, water, molten lava and the
wall of lava have animation frames; floors, corridors and walls have
variants."""

import dungeon
import volume
from dungeon import CAP, E, N, S, W
from palette import INK, c, shift
from shapes import bevel, disc, ellipse, polygon, polyline, rect, shade_round, wave
from sprite import TILE, Sprite, hash2, hashi, outline

WATER_FRAMES = 4
LAVA_FRAMES = 4
FLOOR_VARIANTS = 5          # room floor: the tile and 5 more
CORRIDOR_VARIANTS = 3
LIQUID_VARIANTS = 3         # still pictures of water and lava laid out differently
WALL_VARIANTS = 3


def _new(fill=None):
    return dungeon.new_tile(fill)


# --- floors and corridors -----------------------------------------------------

def floor_tile(lit=True, variant=0):
    return dungeon.floor(_new(), lit, variant)


def corridor_tile(lit=False, variant=0):
    return dungeon.corridor(_new(), lit, variant)


def engraving(s, lit=True):
    """Runes cut into the ground: a dark cut with a lit lower lip."""
    strokes = [
        [(6, 8), (6, 16)], [(6, 9), (9, 11), (6, 13)],                 # a thorn
        [(13, 8), (13, 16)], [(11, 10), (15, 14)], [(15, 10), (11, 14)],  # a staff crossed
        [(20, 16), (20, 8), (22, 10), (24, 8), (24, 16)],              # a fork
        [(8, 21), (11, 24), (14, 21), (17, 24)], [(20, 21), (23, 24)],   # a scratched line
        [(23, 21), (26, 21)],
    ]
    cut = c("stone", 1 if lit else 0)
    lip = c("stone", 5 if lit else 3)
    pts = set()
    for st in strokes:
        pts |= polyline(st)
    for x, y in sorted(pts):
        if (x + 1, y + 1) not in pts:
            s.set(x + 1, y + 1, lip)
    for x, y in sorted(pts):
        s.set(x, y, cut)
    return s


def stone():
    return dungeon.rock(_new())


def unexplored():
    return _new(INK)


def nothing():
    s = _new(INK)
    for i in range(6):
        s.set(int(hash2(i, 0, 3) * TILE), int(hash2(i, 1, 3) * TILE), c("stone", 0))
    return s


def valid_position():
    """The marker for a square a choice can land on: four gold corner
    brackets on a clear dungeon."""
    s = _new()
    g = c("gold", 3)
    for x0, y0, dx, dy in ((2, 2, 1, 1), (29, 2, -1, 1), (2, 29, 1, -1), (29, 29, -1, -1)):
        for i in range(6):
            s.set(x0 + dx * i, y0, g)
            s.set(x0, y0 + dy * i, g)
    s.set(16, 16, c("gold", 2))
    return outline(s)


# --- walls and doors -----------------------------------------------------------

def wall_tile(style, join, variant=0):
    return dungeon.wall(_new(), style, dungeon.JOINS[join], variant)


WOOD = "earth"


def _planks(s, x0, y0, x1, y1, vertical=True):
    """A wooden door leaf, [x0, x1) x [y0, y1): planks, two iron bands,
    lit along its top and left."""
    leaf = rect(x0, y0, x1, y1)
    for x, y in leaf:
        u = (x - x0) if vertical else (y - y0)
        lv = 3
        if u % 5 == 0:
            lv = 1
        elif u % 5 == 1:
            lv = 4                      # each plank's lit edge
        elif hash2(x // 2 if not vertical else x, y if not vertical else y // 3, 5) < 0.12:
            lv = 2
        elif hash2(x if vertical else x // 4, y // 4 if vertical else y, 7) < 0.08:
            lv = 2                      # the grain's streaks
        s.set(x, y, c(WOOD, lv))
    bevel(s, leaf, 1, -1)
    for t in (0.25, 0.72):
        if vertical:
            yy = y0 + int((y1 - y0) * t)
            for x in range(x0, x1):
                s.set(x, yy, c("stone", 2))
                s.set(x, yy + 1, c("stone", 1))
            for x in range(x0 + 2, x1 - 2, 5):     # a nail in each plank
                s.set(x, yy, c("stone", 5))
                s.set(x, yy + 1, c("stone", 3))
        else:
            xx = x0 + int((x1 - x0) * t)
            for y in range(y0, y1):
                s.set(xx, y, c("stone", 2))
                s.set(xx + 1, y, c("stone", 1))
            for y in (y0 + 2, y1 - 3):
                s.set(xx, y, c("stone", 5))


def _jamb_face(s, x0, x1):
    """A stub of front face (columns x0..x1-1) beside a doorway in a
    horizontal wall: the wall's courses, cut off by the opening."""
    full = dungeon.wall(_new(), "main", (E, W))
    for y in range(CAP, TILE):
        for x in range(x0, x1):
            s.set(x, y, full.get(x, y))


def _arch(s):
    """The cap and lintel over a doorway in a horizontal wall: the cap
    runs on, and the opening below it starts in shadow."""
    full = dungeon.wall(_new(), "main", (E, W))
    for y in range(CAP):
        for x in range(TILE):
            s.set(x, y, full.get(x, y))


def doorway():
    """A doorway through a horizontal wall: the cap overhead, jambs of wall
    face either side, and the floor going through. NetHack shows a broken
    door as this too."""
    s = floor_tile(True)
    _arch(s)
    _jamb_face(s, 0, 5)
    _jamb_face(s, 27, TILE)
    for x in range(5, 27):
        s.set(x, CAP, c("stone", 1))
        s.set(x, CAP + 1, c("stone", 2))
    for y in range(CAP, TILE):           # jambs' inner edges
        s.set(5, y, c("stone", 1))
        s.set(26, y, c("stone", 0))
    return s


def door(vertical, state):
    """A door, open or closed, in a vertical or horizontal wall."""
    if not vertical:
        s = doorway()
        if state == "closed":
            _planks(s, 6, CAP + 1, 26, TILE - 1, vertical=True)
            for x in range(6, 26):
                s.set(x, TILE - 1, c("earth", 0))
            s.fill(disc(21, 22, 1.6), c("gold", 2))
            s.set(20, 21, c("gold", 3))
            s.set(21, 23, c("gold", 0))
        else:
            # The leaf swung back into the room against the left jamb,
            # seen edge-on: a narrow lit plank.
            for y in range(CAP + 1, TILE - 1):
                s.set(6, y, c(WOOD, 4))
                s.set(7, y, c(WOOD, 3))
                s.set(8, y, c(WOOD, 2))
                s.set(9, y, c(WOOD, 1))
            for y in (CAP + 4, TILE - 6):
                s.set(7, y, c("stone", 4))
        return s
    # A door in a vertical wall: the wall is a cap there, so the door is
    # seen from above -- the cap runs on top and bottom, the floor goes
    # through between.
    s = floor_tile(True)
    capw = dungeon.wall(_new(), "main", (N, S))
    for y in list(range(0, 6)) + list(range(26, TILE)):
        for x in range(TILE):
            s.set(x, y, capw.get(x, y))
    for x in range(TILE):
        s.set(x, 6, c("stone", 1))
        s.set(x, 25, c("stone", 5))
    leaf = Sprite()
    if state == "closed":
        # The leaf standing in the opening, seen edge-on from above: a
        # thick plank wall north-south, lit on its left, with iron hinges.
        for y in range(3, 29):
            for x, lv in ((12, 4), (13, 3), (14, 3), (15, 3), (16, 2), (17, 2), (18, 1)):
                v = lv - 1 if (x in (14, 16) and hash2(x, y // 3, 9) < 0.3) else lv
                leaf.set(x, y, c(WOOD, v))
        for y in (7, 23):
            for x in range(11, 20):
                leaf.set(x, y, c("stone", 2))
                leaf.set(x, y + 1, c("stone", 1))
            leaf.set(12, y, c("stone", 5))
        leaf.set(17, 15, c("gold", 3))
        leaf.set(17, 16, c("gold", 1))
        for y in range(6, 26):           # its shadow on the floor
            for x in (20, 21):
                v = s.get(x, y)
                s.set(x, y, shift(v, -1))
    else:
        # Open: the leaf swung back flat against the top jamb.
        for x in range(3, 29):
            for y, lv in ((6, 4), (7, 3), (8, 3), (9, 2), (10, 1)):
                leaf.set(x, y, c(WOOD, lv))
        for x in (6, 24):
            for y in range(6, 11):
                leaf.set(x, y, c("stone", 2))
            leaf.set(x, 6, c("stone", 5))
        for x in range(4, 28):
            v = s.get(x, 12)
            s.set(x, 12, shift(v, -1))
    s.paste(outline(leaf))
    return s


def iron_bars():
    """Iron bars on the floor of a room: posts between two rails, lit on
    their left."""
    s = floor_tile(True)
    for y in (6, 24):
        for x in range(2, 30):
            s.set(x, y - 1, c("stone", 0))
            s.set(x, y, c("stone", 3))
            s.set(x, y + 1, c("stone", 1))
    for x in (5, 11, 17, 23, 29):
        for y in range(2, 30):
            s.set(x - 2, y, c("stone", 0))
            s.set(x - 1, y, c("stone", 5) if y % 7 else c("stone", 4))
            s.set(x, y, c("stone", 3))
            s.set(x + 1, y, c("stone", 0))
        s.set(x - 1, 2, c("stone", 0))
        s.set(x, 2, c("stone", 0))
    return s


def _grass(s):
    """Grass under a tree: two tones of turf with blades standing out of
    it, each lit at its tip, and the odd flower."""
    for y in range(TILE):
        for x in range(TILE):
            h = hash2(x, y, 81)
            s.set(x, y, c("moss", 1 if h < 0.6 else (2 if h < 0.93 else 0)))
    for i in range(22):
        bx, by = hashi(i, 0, 84) % TILE, hashi(i, 1, 84) % TILE
        s.set_wrap(bx, by, c("moss", 2))
        s.set_wrap(bx, by - 1, c("moss", 3))
    for i in range(3):
        fx, fy = hashi(i, 2, 84) % TILE, 22 + hashi(i, 3, 84) % 9
        s.set_wrap(fx, fy, c("gold", 3) if i % 2 else c("white", 0))


def _trunk(s):
    """The trunk: bark in vertical furrows, lit on the left, with roots
    spreading into the grass."""
    for x, y in rect(14, 17, 19, 29):
        lv = 3 if x == 14 else (1 if x == 18 else 2)
        if (x + y // 3) % 3 == 0 and 14 < x < 18:
            lv -= 1
        s.set(x, y, c("earth", lv))
    for x, y in ((13, 28), (12, 29), (19, 28), (20, 29), (16, 29)):
        s.set(x, y, c("earth", 1))
    s.set(13, 27, c("earth", 3))


def _leaves(crown):
    """Leaf texture on a crown: small lit leaf tips on its upper side, dark
    gaps between leaf clusters on its lower side."""
    pts = crown.opaque()
    for x, y in sorted(pts):
        if (x, y - 1) not in pts or (x, y + 1) not in pts:
            continue
        k = hashi(x // 2, y, 85) % 6
        v = crown.get(x, y)
        if k == 0:
            crown.set(x, y, shift(v, 1 if y < 12 else -1))
        elif k == 1 and y >= 12:
            crown.set(x, y, shift(v, -1))


def tree():
    """A tree on a patch of grass: a furrowed trunk and a round crown of
    leaf clumps, each clump lit from the top left with leaves picked out,
    the crown's underside in its own shade, outlined in deep green."""
    s = _new()
    _grass(s)
    for x, y in ellipse(17, 28, 10, 3):
        s.set(x, y, c("moss", 0))
    _trunk(s)
    crown = Sprite()
    clumps = [(16, 11, 9), (9, 14, 6), (23, 14, 6), (12, 7, 5), (20, 7, 5), (16, 17, 6)]
    for cx, cy, r in clumps:
        shade_round(crown, disc(cx, cy, r), "forest", (1, 5), 13, 8, 14, 13)
    for cx, cy, r in clumps:            # each clump's own lit crest
        for x, y in disc(cx - r // 3, cy - r // 2, max(1, r // 3)):
            v = crown.get(x, y)
            if v is not None:
                crown.set(x, y, shift(v, 1))
    _leaves(crown)
    s.paste(outline(crown))
    return s


# --- liquids, ice, air -----------------------------------------------------------

def _dashes(seed, n, lo, hi):
    """Short horizontal strokes anywhere in a tile: (x, y, length) each,
    scattered by a hash. A stroke running off an edge is cut there, not
    wrapped, so it never has to meet a neighbour's: every cell joins
    every other whatever its layout, and no empty margin outlines the
    cells."""
    out = []
    for i in range(n):
        length = lo + hashi(i, 2, seed) % (hi - lo + 1)
        x = hashi(i, 0, seed) % TILE - length // 3
        y = (i * TILE) // n + hashi(i, 1, seed) % max(1, TILE // n)
        out.append((x, y % TILE, length))
    return out


def _ripple(x, y, ph):
    """The tone step of a liquid's surface at (x, y): +1 on a thin bright
    ripple line, -1 on a thin dark trough line, 0 between. Both families
    of lines undulate across the tile and repeat every TILE pixels, so
    every cell joins every other; `ph` (0 .. 1) rolls them."""
    crest = wave(3 * y / float(TILE) + 0.4 * wave(x / float(TILE) + ph) + ph)
    trough = wave(2 * y / float(TILE) - 0.5 * wave(2 * x / float(TILE) - ph) + 0.5 + ph)
    if crest > RIPPLE:
        return 1
    if trough < -TROUGH:
        return -1
    return 0


RIPPLE = 0.93      # how near its peak a crest line is drawn: higher, thinner lines
TROUGH = 0.95


def water(frame, frames, deep=False, layout=0):
    """Water: ripple lines rolling across it (the same everywhere, so any
    cell joins any other), long faint swell lines and short bright crests
    placed by `layout`, and a sparkle. The ripples roll and the crests
    rise and fall through the frames."""
    base = 1 if deep else 2
    ph = frame / float(frames)
    s = _new()
    for y in range(TILE):
        for x in range(TILE):
            s.set(x, y, c("water", base + _ripple(x, y, ph)))
    seed = (85 if deep else 81) + 7 * layout
    for x, y, n in _dashes(seed, 8, 4, 11):
        for k in range(1, n - 1):
            s.set(x + k, y + 1, c("water", base - 1))
    for i, (x, y, n) in enumerate(_dashes(seed + 3, 5, 2, 4)):
        up = (i + frame) % frames < frames // 2
        for k in range(n):
            lift = 1 if (0 < k < n - 1 and up) else 0
            s.set(x + k, y - lift, c("water", base + 2 + (1 if lift and not deep else 0)))
    gx, gy = hashi(frame, layout, 86) % 28 + 2, hashi(frame, layout, 87) % 28 + 2
    s.set(gx, gy, c("white", 0) if not deep else c("water", 4))
    return s


def _frost(x, y):
    """The ice's frosting at (x, y), -1 .. 1, repeating every TILE pixels."""
    return 0.6 * wave((2 * x + y) / float(TILE)) + 0.4 * wave((x - 3 * y) / float(TILE) + 0.3)


FROST = 0.82      # how far from even the ice must be to show frosted or clear


def ice():
    """Ice: frosted and clear patches, a polished streak, cracks with a
    white lip, bubbles frozen in it and the odd glint."""
    s = _new()
    for y in range(TILE):
        for x in range(TILE):
            f = _frost(x, y)
            lv = 4 if f > -FROST else 3
            if f > FROST or (x + 2 * y) % 32 < 2:
                lv = 5
            elif hash2(x, y, 87) < 0.05:
                lv = 3
            s.set(x, y, c("water", lv))
    for pts in ([(3, 9), (9, 12), (13, 10), (17, 15)], [(9, 12), (10, 19), (15, 23)],
                [(20, 4), (23, 11), (29, 13)], [(22, 22), (26, 26), (30, 25)]):
        crack = sorted(polyline(pts))
        for x, y in crack:
            s.set(x, y, c("water", 2))
        for x, y in crack:
            if (x + 1, y + 1) not in crack:
                s.set(x + 1, y + 1, c("white", 0))
    for bx, by in ((6, 22), (25, 6), (18, 27)):
        s.set(bx, by, c("water", 3))
        s.set(bx + 1, by, c("water", 3))
        s.set(bx, by - 1, c("white", 0))
    for gx, gy in ((12, 4), (28, 19)):
        s.set(gx, gy, c("white", 0))
    return s


def _plates(layout):
    """Crust plates for one lava layout: four or five irregular polygons
    of different sizes, placed by a hash and kept inside the tile so any
    cell joins any other."""
    out = []
    count = 4 + hashi(layout, 9, 7) % 2
    for i in range(count):
        r = (3 + hashi(layout, i, 3) % 3) if i == 0 else (1 + hashi(layout, i, 3) % 3)
        cx = r + 2 + hashi(layout, i, 1) % (TILE - 2 * r - 4)
        band = TILE // count
        cy = min(TILE - r - 2, max(r + 2, i * band + band // 2 + hashi(layout, i, 2) % 7 - 3))
        corners = 5 + hashi(layout, i, 4) % 3
        pts = []
        for k in range(corners):
            ang = k / float(corners)
            reach = r * (0.7 + 0.5 * hash2(layout * 31 + i, k, 5))
            pts.append((cx + reach * wave(ang + 0.25) * 1.4, cy + reach * wave(ang)))
        out.append(pts)
    return out


def lava(frame, frames, wall=False, layout=0):
    """Molten lava: rolling bands of melt, plates of cooling crust of
    every size floating on it, and the hottest melt hugging each plate;
    the glow pulses through the frames. `layout` places the plates
    differently, for the variants. The wall of lava pours down between
    ribs of rock."""
    s = _new()
    ph = frame / float(frames)
    if wall:
        for y in range(TILE):
            for x in range(TILE):
                heat = 0.5 + 0.5 * wave(x / 8.0 + 0.3 * wave((y + ph * 32) / 32.0) - ph)
                s.set(x, y, c("fire", max(2, 2 + int(heat * 3.99) + _ripple(y, x, ph))))
        for x0 in (2, 18):
            for y in range(TILE):
                for x in range(x0, x0 + 6):
                    lv = 3 if x == x0 + 1 else (0 if x == x0 + 5 else (2 if x == x0 + 2 else 1))
                    s.set(x, y, c("stone", lv))
                s.set(x0, y, c("fire", 1))
                s.set(x0 + 6, y, c("fire", 2))
        return s
    for y in range(TILE):
        for x in range(TILE):
            s.set(x, y, c("fire", 3 + _ripple(x, y, ph)))
    seed = 61 + 5 * layout
    for i, (x, y, n) in enumerate(_dashes(seed, 16, 3, 10)):
        hot = wave(ph + i / 6.0) > 0
        lv = 4 if i % 3 else 2
        for k in range(n):
            s.set(x + k, y, c("fire", lv))
        if hot and lv == 4:
            s.set(x + n // 2, y, c("fire", 5))
    crust = set()
    for shape in _plates(layout):
        crust |= polygon(shape)
    _crust(s, crust, layout)
    for x, y in crust:          # the hottest melt hugs each plate
        for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            if (x + dx, y + dy) not in crust:
                s.set(x + dx, y + dy, c("fire", 5 if wave(ph + (x + y) / 24.0) > -0.2 else 4))
    return s


def _crust(s, crust, layout):
    """Plates of cooling crust: each rounded by the volume light in the
    stone's dark tones, rimmed in dull red where it is thin, and split by
    a glowing seam across the larger plates."""
    form = volume.steps(crust, 3, flat=1.2)
    for (x, y), k in form.items():
        s.set(x, y, c("stone", 2 + max(-1, min(1, k))))
        if hash2(x, y, 95 + layout) < 0.1:
            s.set(x, y, c("fire", 1))
    for x, y in crust:
        if (x, y + 1) not in crust or (x + 1, y) not in crust:
            s.set(x, y, c("fire", 0))
    for x, y in crust:
        if form[(x, y)] >= 0 and (x - y + layout) % 9 == 0 and all(
                q in crust for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))):
            s.set(x, y, c("fire", 4))


def air():
    s = _new()
    for y in range(TILE):
        for x in range(TILE):
            s.set(x, y, c("water", 4 if y < 20 else 5) if hash2(x, y, 89) > 0.04 else c("water", 3))
    for cx, cy, r in ((10, 11, 4), (14, 9, 4), (18, 11, 3), (22, 24, 3), (25, 22, 3), (28, 24, 2)):
        for x, y in disc(cx, cy, r):
            s.set_wrap(x, y, c("white", 0))
    return s


def cloud():
    """Thick cloud: billows, each lit on its top and shaded beneath,
    wrapped so a bank of cloud joins up."""
    s = _new(c("stone", 4))
    puffs = [disc(cx, cy, r) for cx, cy, r in
             ((7, 8, 6), (17, 5, 5), (26, 10, 6), (12, 19, 7), (25, 24, 6), (4, 28, 5), (17, 30, 4))]
    wrap = [{(x % TILE, y % TILE) for x, y in p} for p in puffs]
    bank = set().union(*wrap)
    for x, y in bank:
        s.set(x, y, c("stone", 5))
    for p in wrap:                       # each billow's underside
        for x, y in p:
            if (x, (y + 1) % TILE) not in p:
                s.set(x, y, c("stone", 4))
    for x, y in bank:                    # the bank's lit top
        if (x, (y - 1) % TILE) not in bank:
            s.set(x, y, c("stone", 6))
    return s


# --- drawbridges ---------------------------------------------------------------

def drawbridge(vertical, lowered):
    """A lowered drawbridge: a deck of planks across the moat with iron
    rails. A raised one: the studded gate standing in the wall line."""
    s = water(0, WATER_FRAMES, deep=True)
    if lowered:
        deck = rect(4, 0, 28, TILE) if vertical else rect(0, 4, TILE, 28)
        for x, y in deck:
            u = y if vertical else x
            lv = 3 if u % 6 else 1
            if lv == 3 and hash2(x if vertical else x // 3, y // 3 if vertical else y, 91) < 0.1:
                lv = 2
            s.set(x, y, c("earth", lv))
        for i in range(TILE):
            if vertical:
                s.set(4, i, c("earth", 4))
                s.set(27, i, c("earth", 0))
                s.set(6, i, c("stone", 3))
                s.set(25, i, c("stone", 2))
            else:
                s.set(i, 4, c("earth", 4))
                s.set(i, 27, c("earth", 0))
                s.set(i, 6, c("stone", 3))
                s.set(i, 25, c("stone", 2))
        return s
    gate = Sprite()
    _planks(gate, 3, 2, 29, 30, vertical=True)
    for y in (6, 16, 26):
        for x in range(3, 29):
            gate.set(x, y, c("stone", 2))
    for y in (6, 16, 26):
        for x in range(5, 28, 5):
            gate.set(x, y, c("stone", 5))
    if vertical:
        gate = gate.rotated()
    s.paste(outline(gate))
    return s


# --- the module's table -----------------------------------------------------------

def _table():
    t = {
        "stone": stone,
        "floor of a room": lambda: floor_tile(True),
        "dark part of a room": lambda: floor_tile(False),
        "corridor": lambda: corridor_tile(False),
        "lit corridor": lambda: corridor_tile(True),
        "unexplored": unexplored,
        "nothing": nothing,
        "valid position": valid_position,
        "no door": doorway,
        "vertical open door": lambda: door(True, "open"),
        "horizontal open door": lambda: door(False, "open"),
        "vertical closed door": lambda: door(True, "closed"),
        "horizontal closed door": lambda: door(False, "closed"),
        "iron bars": iron_bars,
        "tree": tree,
        "pool": lambda: [water(f, WATER_FRAMES) for f in range(WATER_FRAMES)],
        "water": lambda: [water(f, WATER_FRAMES, deep=True) for f in range(WATER_FRAMES)],
        "ice": ice,
        "molten lava": lambda: [lava(f, LAVA_FRAMES) for f in range(LAVA_FRAMES)],
        "wall of lava": lambda: [lava(f, LAVA_FRAMES, wall=True) for f in range(LAVA_FRAMES)],
        "air": air,
        "cloud": cloud,
        "vertical open drawbridge": lambda: drawbridge(True, True),
        "horizontal open drawbridge": lambda: drawbridge(False, True),
        "vertical closed drawbridge": lambda: drawbridge(True, False),
        "horizontal closed drawbridge": lambda: drawbridge(False, False),
        "engraving in a room": lambda: engraving(floor_tile(True)),
        "engraving in a corridor": lambda: engraving(corridor_tile(False), lit=False),
    }
    for style in dungeon.STYLES:
        for join in dungeon.JOINS:
            t["%s walls %s" % (style, join)] = (lambda s, j: lambda: wall_tile(s, j))(style, join)
    return t


def _variant_table():
    t = {
        "floor of a room": lambda: [floor_tile(True, v) for v in range(1, FLOOR_VARIANTS + 1)],
        "dark part of a room": lambda: [floor_tile(False, v) for v in range(1, FLOOR_VARIANTS + 1)],
        "corridor": lambda: [corridor_tile(False, v) for v in range(1, CORRIDOR_VARIANTS + 1)],
        "lit corridor": lambda: [corridor_tile(True, v) for v in range(1, CORRIDOR_VARIANTS + 1)],
        "pool": lambda: [water(0, WATER_FRAMES, layout=v) for v in range(1, LIQUID_VARIANTS + 1)],
        "water": lambda: [water(0, WATER_FRAMES, True, v) for v in range(1, LIQUID_VARIANTS + 1)],
        "molten lava": lambda: [lava(0, LAVA_FRAMES, layout=v) for v in range(1, LIQUID_VARIANTS + 1)],
    }
    for style in dungeon.STYLES:
        for join in dungeon.JOINS:
            t["%s walls %s" % (style, join)] = (
                lambda s, j: lambda: [wall_tile(s, j, v) for v in range(1, WALL_VARIANTS + 1)])(style, join)
    return t


def sprites(tiles):
    table = _table()
    out = {}
    for tile in tiles:
        if tile.section == "other" and tile.name in table and tile.key not in out:
            out[tile.key] = table[tile.name]()
    return out


def variants(tiles):
    table = _variant_table()
    out = {}
    for tile in tiles:
        if tile.section == "other" and tile.name in table and tile.key not in out:
            out[tile.key] = table[tile.name]()
    return out
