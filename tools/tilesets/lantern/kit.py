"""The Lantern kit: shading, outline and size rules shared by every sheet
drawn to the v0.7.0 standard (heroes first; monsters and items after).

A picture is drawn flat, as a material map -- each pixel a material slot
("skin", "top", "metal", ...) and an optional hand step -- and the kit
lights it the same way every time:

    from kit import Mat, render
    m = Mat()                                   # 32 x 32, empty
    m.paint(ROWS, x, y)                         # a grid in LEGEND letters
    m.fill(shapes.ellipse(16, 20, 6, 4), "body")   # or a mask
    s = render(m, {"skin": ("flesh", 3), "top": ("crimson", 3)})

render() does, in order:
  form light   form(): the volume light (volume.py). The key light is
               top left and a little in front; the whole figure is lit
               as one rounded mass and each material as a rounded part
               of it, blended, giving a highlight, a lit side, a half
               tone, a core shadow and the deepest shadow (+2 .. -2); on
               the figure's shadow-side outline the reflected light
               lifts it a step, a cell under another material is in its
               cast shadow, and FACETED slots (a cut stone) keep the
               facets drawn by hand. Then the hand step is added. With
               six to eight tones per ramp (palette.py's kit ramps, each
               with a warm highlight step) that is five tones a material,
               hue-shifted because the ramps are.
  surface      detail(): what a slot is made of adds its own steps --
               a specular glint and sheen streak on polished metal,
               creases in clothes, strands in hair, grain in wood and
               leather, a broken lit top edge on a creature's hide.
  rim light    a back light from the right: silhouette pixels with
               nothing to their right, in the upper `RIM` of the picture,
               take the slot's base level + 1 -- a thin light line beyond
               the core shadow.
  outline      the selective outline (sprite.outline): each outline
               pixel the darkest tone of what it touches, a step lighter
               on the lit top-left side.

Slots are named by the caller and given a (ramp, base level) in `mats`.
FIXED slots are not lit: "ink" (the void colour), "white" (a glint) and
"eye" (mats["eye"] if given, else ink).

Grid letters (LEGEND), three per slot -- base, lit (+1), shaded (-1):

    skin s S z   hair h H j   top t T y    bottom p P q   feet f F g
    metal m M n  accent a A c accent2 d D x wood w W u    cloth o O l
    glow r G i   leather b B v  eye e   ink k   white *   . and space empty

Size rules (NetHack size, monlist.SIZES, to the most a creature's still
picture may fill, outline and headgear included): BOX[size] = (width,
height). A tiny creature stays small but uses the cell's width when it is long
and low (fill()); a human stands about 30 px tall,
hat to boots, and 28 wide with what it holds; a large one is as tall and
wider; a huge or gigantic one reaches the cell's edges. With the feet on
the ground line nothing can be taller than FOOT + 2 rows, so above a
human the classes grow in width and bulk, not height. Action frames (a
swung weapon, a fallen body) may reach further across the cell, never
below FOOT + 1. stand() puts a picture's feet on the ground line: its
lowest outline row on FOOT + 1, so the client's drop shadow, drawn at
the picture's foot, sits on the cell's ground line.

Mat transforms keep the light right: compose and pose in material space
(shift, flip, rotate a fallen body), then render once.
"""

import volume
from palette import INK, WHITE, c, span
from sprite import TILE, Sprite, hashi, outline

FOOT = 29       # the cell's ground line: the row feet stand on
RIM = 0.62      # the part of a picture, from its top, the rim light reaches

# NetHack size -> (most width, most height) a creature fills, outline included.
BOX = {0: (24, 15), 1: (28, 22), 2: (28, 31), 3: (30, 31), 4: (32, 31), 5: (32, 31)}

# How much wider than tall a long, low body may grow when filling its box.
LONG = 1.35

LEGEND = {}
for _slot, _letters in (("skin", "sSz"), ("hair", "hHj"), ("top", "tTy"), ("bottom", "pPq"),
                        ("feet", "fFg"), ("metal", "mMn"), ("accent", "aAc"), ("accent2", "dDx"),
                        ("wood", "wWu"), ("cloth", "oOl"), ("glow", "rGi"), ("leather", "bBv")):
    LEGEND[_letters[0]] = (_slot, 0)
    LEGEND[_letters[1]] = (_slot, 1)
    LEGEND[_letters[2]] = (_slot, -1)
LEGEND["e"] = ("eye", 0)
LEGEND["k"] = ("ink", 0)
LEGEND["*"] = ("white", 0)

FIXED = ("ink", "white", "eye")


class Mat:
    """A material map: w x h cells, each None or (slot, hand step)."""

    __slots__ = ("w", "h", "cells")

    def __init__(self, w=TILE, h=TILE):
        self.w, self.h = w, h
        self.cells = [None] * (w * h)

    def get(self, x, y):
        return self.cells[y * self.w + x] if 0 <= x < self.w and 0 <= y < self.h else None

    def set(self, x, y, v):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.cells[y * self.w + x] = v

    def copy(self):
        m = Mat(self.w, self.h)
        m.cells = list(self.cells)
        return m

    def paint(self, rows, x=0, y=0, flip=False, legend=None):
        """Draw grid `rows` with its top left at (x, y); `flip` mirrors it."""
        legend = legend or LEGEND
        w = max(len(r) for r in rows) if rows else 0
        for gy, row in enumerate(rows):
            for gx, ch in enumerate(row):
                if ch in ". ":
                    continue
                if ch not in legend:
                    raise KeyError("grid letter %r is not in the legend" % ch)
                self.set(x + (w - 1 - gx if flip else gx), y + gy, legend[ch])
        return self

    def fill(self, mask, slot, step=0):
        for x, y in mask:
            self.set(x, y, (slot, step))
        return self

    def paste(self, other, dx=0, dy=0):
        for y in range(other.h):
            for x in range(other.w):
                v = other.cells[y * other.w + x]
                if v is not None:
                    self.set(x + dx, y + dy, v)
        return self

    def shifted(self, dx, dy, rows=None):
        """The map moved by (dx, dy). With `rows` (y0, y1) only those rows
        move, drawn over the rest, which stays: a body settling on its
        planted legs."""
        y0, y1 = rows if rows is not None else (0, self.h)
        m = Mat(self.w, self.h)
        for y in range(self.h):
            if y0 <= y < y1:
                continue
            m.cells[y * self.w:(y + 1) * self.w] = self.cells[y * self.w:(y + 1) * self.w]
        for y in range(y0, y1):
            for x in range(self.w):
                v = self.cells[y * self.w + x]
                if v is not None:
                    m.set(x + dx, y + dy, v)
        return m

    def flipped(self):
        m = Mat(self.w, self.h)
        for y in range(self.h):
            m.cells[y * self.w:(y + 1) * self.w] = self.cells[y * self.w:(y + 1) * self.w][::-1]
        return m

    def rotated(self, clockwise=True):
        """A quarter turn (square maps): a figure laid down."""
        m = Mat(self.h, self.w)
        for y in range(self.h):
            for x in range(self.w):
                v = self.cells[y * self.w + x]
                if clockwise:
                    m.set(self.h - 1 - y, x, v)
                else:
                    m.set(y, self.w - 1 - x, v)
        return m

    def replace(self, slot, to):
        """Every cell of `slot` becomes `to` (a (slot, step) or None)."""
        for i, v in enumerate(self.cells):
            if v is not None and v[0] == slot:
                self.cells[i] = to
        return self

    def bbox(self):
        """(x0, y0, x1, y1) of the filled cells, x1/y1 exclusive; None if empty."""
        pts = [(i % self.w, i // self.w) for i, v in enumerate(self.cells) if v is not None]
        if not pts:
            return None
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        return min(xs), min(ys), max(xs) + 1, max(ys) + 1


FIGURE_DEPTH = 5       # how far in from its outline a figure keeps rounding
PART_DEPTH = 3         # the same for each material: an arm, a hat, a belt
FIGURE_WEIGHT = 0.55   # the figure's share of the light; the rest is the part's
FACETED = ("gem", "crown")   # cut flat faces, shaded by hand: not rounded
PALE = 2           # a material this near its ramp's top is lit one step at most,
                   # so its light side keeps a tone between it and the outline


def form(m):
    """{(x, y): tone step} for every lit (non-FIXED) cell: the volume light
    (volume.py). The whole figure is lit as one rounded mass and each
    material as a rounded part of it, blended, so a body reads as solid
    and its arm, head and hat each as a form of their own; a cell under
    another material is in its cast shadow (a step down); on the shadow
    side of the figure's outline, the reflected light (a step back up)."""
    fig = [(i % m.w, i // m.w) for i, v in enumerate(m.cells) if v is not None]
    whole = volume.shades(fig, FIGURE_DEPTH)
    parts = {}
    for p in fig:
        v = m.get(*p)
        if v[0] not in FIXED:
            parts.setdefault(v[0], []).append(p)
    figset = set(fig)
    out = {}
    for slot, pts in parts.items():
        own = volume.shades(pts, PART_DEPTH)
        if slot in FACETED:
            for p in pts:
                out[p] = 0
            continue
        for x, y in pts:
            k = volume.band(FIGURE_WEIGHT * whole[(x, y)] + (1 - FIGURE_WEIGHT) * own[(x, y)])
            if k < 0 and ((x + 1, y) not in figset or (x, y + 1) not in figset):
                k += 1
            up = m.get(x, y - 1)
            if up is not None and up[0] != slot and up[0] not in FIXED:
                k -= 1
            out[(x, y)] = max(-2, min(2, k))
    return out


def light(m):
    """{(x, y): auto step} for every lit (non-FIXED) cell: the form light."""
    out = {}
    for y in range(m.h):
        x = 0
        while x < m.w:
            v = m.get(x, y)
            if v is None:
                x += 1
                continue
            slot = v[0]
            x0 = x
            while x < m.w and m.get(x, y) is not None and m.get(x, y)[0] == slot:
                x += 1
            x1 = x - 1
            if slot in FIXED:
                continue
            n = x1 - x0 + 1
            for px in range(x0, x1 + 1):
                d = 0
                if n >= 5:
                    if px - x0 < max(1, n // 4):
                        d += 1
                    elif x1 - px < max(1, n // 3):
                        d -= 1
                elif n >= 3:
                    d += 1 if px == x0 else (-1 if px == x1 else 0)
                up, down = m.get(px, y - 1), m.get(px, y + 1)
                if up is None:
                    d += 1
                elif up[0] != slot:
                    d -= 1
                if down is None:
                    d -= 1
                out[(px, y)] = max(-2, min(2, d))
    return out


# --- material detail -------------------------------------------------------------

# Which slots and ramps take which surface detail (detail()).
GLOSSY_RAMPS = ("steel", "brass", "gold")
GLOSSY_SLOTS = ("metal", "blade", "silver", "gold", "glass", "gem", "lock", "band")
FOLD_SLOTS = ("top", "bottom", "cloth")
STRAND_SLOTS = ("hair",)
GRAIN_SLOTS = ("wood", "leather", "haft", "grip")
FUR_SLOTS = ("body",)
SOFT_RAMPS = ("flesh",)


def _kind(slot, ramp):
    """The surface a slot is drawn as: glossy, fold, strand, grain, fur or
    plain."""
    if slot == "glow" or (slot in FUR_SLOTS and ramp == "brass"):
        return "plain"          # light, or a golden creature, is not polished metal
    if ramp in GLOSSY_RAMPS or slot in GLOSSY_SLOTS:
        return "glossy"
    if slot in FOLD_SLOTS:
        return "fold"
    if slot in STRAND_SLOTS:
        return "strand"
    if slot in GRAIN_SLOTS:
        return "grain"
    if slot in FUR_SLOTS and ramp not in SOFT_RAMPS:
        return "fur"
    return "plain"


def _boxes(m):
    """{slot: (x0, y0, x1, y1)} of each lit slot's cells, x1/y1 exclusive."""
    out = {}
    for i, v in enumerate(m.cells):
        if v is None or v[0] in FIXED:
            continue
        x, y = i % m.w, i // m.w
        b = out.get(v[0])
        out[v[0]] = (x, y, x + 1, y + 1) if b is None else (
            min(b[0], x), min(b[1], y), max(b[2], x + 1), max(b[3], y + 1))
    return out


def detail(m, mats, auto):
    """{(x, y): step} of surface detail added to the form light, by what a
    slot is made of (_kind()):
      glossy  metal and gems: a tone more at the highlight (a specular
              glint) and a diagonal sheen streak across a broad plate,
              so a polished thing reads hard next to cloth;
      fold    clothes: creases hanging from the shoulders, each a shaded
              line with a lit edge on its left, the light's side;
      strand  hair: every other column a tone darker under the crown;
      grain   wood and leather: short dark streaks along the run;
      fur     a creature's body: its lit top edge broken into bright
              tips, like hair or scales.
    Placement counts from the slot's own box, so a detail moves with the
    body that carries it."""
    out = {}
    boxes = _boxes(m)

    def same(x, y, slot):
        v = m.get(x, y)
        return v is not None and v[0] == slot

    for (x, y), d in auto.items():
        slot = m.get(x, y)[0]
        ramp = mats.get(slot, ("ink", 0))[0]
        kind = _kind(slot, ramp)
        bx0, by0, bx1, by1 = boxes[slot]
        u, v = x - bx0, y - by0
        inside = all(same(x + dx, y + dy, slot) for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)))
        step = 0
        if kind == "glossy":
            if d >= 2:
                step = 1
            elif inside and d >= 0 and (u - v) % 7 == 3 and bx1 - bx0 >= 5 and by1 - by0 >= 5:
                step = 1
        elif kind == "fold" and inside and bx1 - bx0 >= 7 and v >= (by1 - by0) // 3:
            w = bx1 - bx0
            creases = (w * 3 // 5,) if w < 12 else (w // 4, w * 3 // 5, w - 3)
            if u in creases:
                step = -1
            elif u + 1 in creases and d <= 0:
                step = 1
        elif kind == "strand" and inside and v >= 1 and (u + v // 3) % 2 == 1 and d <= 0:
            step = -1
        elif kind == "grain" and inside and hashi(u // 2, v, 211) % 7 == 0:
            step = -1
        elif kind == "fur" and not same(x, y - 1, slot) and d >= 1 and u % 3 != 2:
            step = 1                # the lit top edge, broken like hair or scales
        if step:
            out[(x, y)] = step
    return out


def render(m, mats, rim=True, lines=True, surface=True):
    """The material map lit, rim-lit and outlined, as a Sprite; with
    `surface`, its surface detail (detail()) added."""
    auto = form(m)
    more = detail(m, mats, auto) if surface else {}
    s = Sprite(m.w, m.h)
    box = m.bbox()
    rim_to = box[1] + int((box[3] - box[1]) * RIM) if box else 0
    for y in range(m.h):
        for x in range(m.w):
            v = m.get(x, y)
            if v is None:
                continue
            slot, step = v
            if slot == "ink":
                s.set(x, y, INK)
                continue
            if slot == "white":
                s.set(x, y, WHITE)
                continue
            if slot not in mats and slot != "eye":
                raise KeyError("material %r is not given" % slot)
            ramp, base = mats.get(slot, ("ink", 0))
            if slot == "eye":
                s.set(x, y, c(ramp, base + step))
                continue
            lift = auto[(x, y)]
            if base >= span(ramp) - PALE:
                lift = min(lift, 1)
            level = base + lift + step + more.get((x, y), 0)
            if (rim and y < rim_to and m.get(x + 1, y) is None and m.get(x, y - 1) is not None
                    and m.get(x - 1, y) is not None):
                level = max(level, base + (2 if _kind(slot, ramp) == "glossy" else 1))
            s.set(x, y, c(ramp, level))
    return outline(s, lit=True) if lines else s


# --- size and the ground -------------------------------------------------------

def extent(s):
    """(x0, y0, x1, y1) of a sprite's opaque pixels, x1/y1 exclusive."""
    pts = s.opaque()
    if not pts:
        return None
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs) + 1, max(ys) + 1


def fits(s, size):
    """Whether a sprite stays inside the box of NetHack size `size`."""
    e = extent(s)
    if e is None:
        return True
    w, h = BOX[size]
    return e[2] - e[0] <= w and e[3] - e[1] <= h


def fill(w, h, size, most=2.0):
    """(fx, fy): how many times wider and taller a drawing of `w` x `h`
    (outline included) is drawn to fill the box of a tiny or small
    creature: as large as the box allows, up to `most`; a long, low body
    grows further across, up to LONG times its height's factor, so it
    uses the cell's width, and a short, wide one (wings spread) grows a
    little further up, by as much. Never below 1: the box only grows
    these."""
    bw, bh = BOX[size]
    if w >= bw or h >= bh:
        return 1.0, 1.0
    f = min(most, bw / w, bh / h)
    fx = max(f, min(most * LONG, bw / w, f * LONG))
    fy = max(f, min(most, bh / h, f * LONG))
    return fx, fy


def stand(s, centre=False):
    """The sprite moved so its lowest row (the outline under its feet) is
    FOOT + 1; with `centre`, also centred across the cell."""
    e = extent(s)
    if e is None:
        return s
    dy = FOOT + 1 - (e[3] - 1)
    dx = (TILE - (e[2] - e[0])) // 2 - e[0] if centre else 0
    out = Sprite(s.w, s.h)
    return out.paste(s, dx, dy)
