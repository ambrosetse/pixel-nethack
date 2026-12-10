"""Objects drawn to the v0.7.0 standard: the kit (kit.py) for things that
lie on the floor rather than stand on it, the item box, the variants and
the sparkle.

An object is drawn flat as a material map, in slots named by the drawer
(Mat.fill(mask, "blade"), or a grid in a legend made by legend()), and
finished with

    lay(m, {"blade": ("steel", 4), "grip": ("leather", 3)})

which lights it the kit's one way (form light from the top left, cast
shadows, a rim light, the selective outline: kit.render) and sets it on
the tile: centred, its outline's lowest row on GROUND + 1, where the
client's contact shadow sits. lay() gives a Laid: the sprite, and the
offset its map was moved by, so the sparkle can find a slot's pixels.

Size (spec R3): an object fills more of its cell than v0.6.0's, and stays
inside ITEM_BOX -- smaller than a human's box (kit.BOX[2]), so a creature
standing on a pile is never crowded by it. fits() tests it.

Variants (spec R10) are other pictures of the same appearance: another
pose (a potion on its side, a ring on its edge, a helmet rolled over, a
shield lying flat: squashed(), turned in material space so the light
stays top left), another arrangement (two or three of a thing, a stack:
pair(), trio(), stacked(), heap()), or another state (a box with its lid
open, cloth or armour folded: folded()). Each reads apart from the still
and the other variants by READS_APART pixels (wares.picture_difference);
one that cannot is left out. They are built from the appearance alone,
so objects NetHack shows alike share them and nothing about an object's
identity is in them.

Sparkle (spec R9): glint(laid) and bubbles(laid, slot) make an anim.Anim
of the still and three short frames: a star of light that flares and
fades on the object's brightest point, or a two-pixel bubble that rises
through a potion and pops in a spray. SPARKLE_MS holds the still a long time and the glint a
blink, so a floor of loot is mostly still.
"""

import zlib

from anim import Anim
from kit import FIXED, Mat, render
from palette import COLOURS, WHITE, c, ramp_of, shift
from sprite import TILE, Sprite
from wares import GROUND, bounds, seed

# The most an object fills, outline included: (width, height).
ITEM_BOX = (28, 28)

# The still's hold, then the three sparkle frames.
SPARKLE_MS = (2600, 70, 110, 80)


def legend(**slots):
    """A grid legend: for each slot, its three letters -- base, lit (+1),
    shaded (-1) -- e.g. legend(blade="bBv", grip="gGh"); "*" is a white
    glint and "k" ink."""
    out = {"*": ("white", 0), "k": ("ink", 0)}
    for slot, letters in slots.items():
        for ch, step in zip(letters, (0, 1, -1)):
            out[ch] = (slot, step)
    return out


def grid(rows, leg, x=0, y=0, m=None):
    """A Mat with grid `rows` (in legend `leg`) painted at (x, y)."""
    m = m or Mat()
    return m.paint(rows, x, y, legend=leg)


class Laid:
    """An object's finished picture (`sprite`) and where its material map
    went on the tile: map cell (x, y) is sprite pixel (x + dx, y + dy)."""

    __slots__ = ("sprite", "mat", "dx", "dy")

    def __init__(self, sprite, mat, dx, dy):
        self.sprite, self.mat, self.dx, self.dy = sprite, mat, dx, dy

    def cells(self, slot):
        """The tile pixels of a slot's material."""
        m = self.mat
        return [(i % m.w + self.dx, i // m.w + self.dy) for i, v in enumerate(m.cells)
                if v is not None and v[0] == slot]


SHINY = ("steel", "brass", "azure")   # ramps a long thing's metal is polished in
GRAINY = ("umber", "leather")          # ramps its wood shows a grain in
EDGE, SPINE = 1, -1                    # the lit edge and the far edge, in hand steps
STAR_AT = 3                            # the glint sits a third of the way down the lit edge
STAR_FROM = 6                          # lit edges shorter than this take no glint


def _grained(x, y):
    return zlib.crc32(b"%d:%d" % (x, y)) % 4 == 0


def polished(m, mats, every=False):
    """A long thing's material map (a blade, a haft, a wand) with its light
    drawn in, so it reads at 32 px: polished metal (every material, with
    `every`) a step up on the edge facing the light and a step down on the
    far one, with one star glint on the lit edge; wood grained in dark
    flecks; feathers barred."""
    out = m.copy()
    lit = []
    for y in range(m.h):
        for x in range(m.w):
            v = m.get(x, y)
            if v is None or v[0] in FIXED:
                continue
            slot, step = v
            ramp = mats.get(slot, ("ink", 0))[0]
            if every or ramp in SHINY:
                if m.get(x, y - 1) is None or m.get(x - 1, y) is None:
                    out.set(x, y, (slot, max(step, 0) + EDGE))
                    lit.append((y, -x, slot))
                elif m.get(x + 1, y) is None or m.get(x, y + 1) is None:
                    out.set(x, y, (slot, min(step, 0) + SPINE))
            elif slot == "fletch" and (x - y) % 3 == 0:
                out.set(x, y, (slot, step - 1))
            elif ramp in GRAINY and _grained(x, y):
                out.set(x, y, (slot, step - 1))
    if len(lit) >= STAR_FROM:
        y, nx, slot = sorted(lit)[len(lit) // STAR_AT]
        x = -nx
        out.set(x, y, ("white", 0))
        for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            v = out.get(*q)
            if v is not None and v[0] == slot:
                out.set(q[0], q[1], (slot, v[1] + 1))
    return out


def lay(m, mats, ground=GROUND, cx=16, rim=True):
    """Material map `m` lit with `mats` (kit.render) and set on the tile:
    centred on column `cx`, its outline's lowest row on `ground` + 1."""
    s = render(m, mats, rim=rim)
    x0, y0, x1, y1 = bounds(s)
    dx = cx - (x0 + x1) // 2
    dy = ground + 1 - (y1 - 1)
    out = Sprite()
    out.paste(s, dx, dy)
    return Laid(out, m, dx, dy)


def fits(s, box=ITEM_BOX):
    x0, y0, x1, y1 = bounds(s)
    return x1 - x0 <= box[0] and y1 - y0 <= box[1]


# --- poses for variants, in material space ----------------------------------------------

def squashed(m, k=0.6):
    """The map seen from lower down: its rows sampled to `k` of their
    height, so a thing propped up lies flat."""
    box = m.bbox()
    if box is None:
        return m.copy()
    x0, y0, x1, y1 = box
    h = max(1, int(round((y1 - y0) * k)))
    out = Mat(m.w, m.h)
    for y in range(h):
        sy = y0 + min(y1 - y0 - 1, int((y + 0.5) / k))
        for x in range(x0, x1):
            out.set(x, y1 - h + y, m.get(x, sy))
    return out


def folded(m, x0=None, x1=None, at=0.5):
    """Cloth folded: the part below `at` of the drawing's height turned up
    over the part above, the fold a dark line; with columns `x0`..`x1`
    the sleeves are turned in, so only those columns stay."""
    box = m.bbox()
    if box is None:
        return m.copy()
    bx0, by0, bx1, by1 = box
    x0 = bx0 if x0 is None else x0
    x1 = bx1 if x1 is None else x1
    cut = by0 + int((by1 - by0) * at)
    out = Mat(m.w, m.h)
    for y in range(by0, cut):
        for x in range(x0, x1):
            out.set(x, y, m.get(x, y))
    for y in range(cut, by1):
        for x in range(x0, x1):
            v = m.get(x, y)
            if v is not None and 2 * cut - 1 - y >= by0:
                out.set(x, 2 * cut - 1 - y, v)
    for x in range(x0, x1):
        v = out.get(x, cut - 1)
        if v is not None:
            out.set(x, cut - 1, (v[0], -2))
    return out


def kit_colour(ramp_name, level):
    """A colour of the first ramps (ramp, level) as the kit's (ramp,
    level): the same place on the longer ramp wares.lift() moves it to."""
    from palette import KIT, span
    from wares import KIT_OF
    if ramp_name in KIT or ramp_name not in KIT_OF:
        return ramp_name, level
    k = KIT_OF[ramp_name]
    n0, n1 = span(ramp_name), span(k)
    level = max(0, min(n0 - 1, level))
    return k, int(round(level * (n1 - 1) / float(n0 - 1)))


# --- arrangements: more than one of a thing, for variants -------------------------------

def heap(parts, ground=GROUND, cx=16):
    """Several finished pictures (Laid or Sprite) as one pile on the tile:
    `parts` is [(picture, dx, dy)], back first. Each keeps its own outline,
    so the one in front reads against the one behind. The pile is centred
    on `cx`, its lowest row on `ground` + 1. A Laid comes back, whose map
    is the front part's, so the sparkle finds that part's slots."""
    big = 3 * TILE
    canvas = Sprite(big, big)
    front = None
    for pic, dx, dy in parts:
        s = pic.sprite if isinstance(pic, Laid) else pic
        canvas.paste(s, TILE + dx, TILE + dy)
        front = (pic, dx, dy)
    x0, y0, x1, y1 = bounds(canvas)
    ox = cx - (x0 + x1) // 2
    oy = ground + 1 - (y1 - 1)
    out = Sprite()
    out.paste(canvas, ox, oy)
    pic, dx, dy = front
    if isinstance(pic, Laid):
        return Laid(out, pic.mat, pic.dx + TILE + dx + ox, pic.dy + TILE + dy + oy)
    return Laid(out, Mat(), 0, 0)


# How many pixels two pictures of one tile differ in, at the least, by
# wares.picture_difference: less, and a variant reads as the same picture.
READS_APART = 24


def distinct(still, variants):
    """Of `variants` (pictures or None), those that read apart from the
    still and from every one kept before them."""
    from wares import picture_difference
    kept, out = [still], []
    for v in variants:
        if v is not None and all(picture_difference(v, k) >= READS_APART for k in kept):
            kept.append(v)
            out.append(v)
    return out


def _size(pic):
    x0, y0, x1, y1 = bounds(pic.sprite if isinstance(pic, Laid) else pic)
    return x1 - x0, y1 - y0


def _fitting(arrangements):
    """The first arrangement whose heap fits ITEM_BOX, or None."""
    for parts in arrangements:
        h = heap(parts)
        if fits(h.sprite):
            return h
    return None


def pair(pic, back=None):
    """Two of a thing, one behind and up to the left of the other (`back`
    is the one behind; the same picture by default). None if no spacing
    of two fits the item box."""
    w, h = _size(pic)
    back = back or pic
    return _fitting([[(back, -d, -e), (pic, d, 0)]
                     for e in sorted({max(2, h // 4), 2, 1}, reverse=True)
                     for d in range(max(3, w * 2 // 5), 2, -1)])


def trio(pic):
    """Three of a thing: two behind, one in front between them."""
    w, h = _size(pic)
    return _fitting([[(pic, -d, -max(2, h // 3)), (pic, d, -max(2, h // 3)), (pic, 0, 0)]
                     for d in range(max(3, w * 3 // 5), 2, -1)])


def stacked(pic, n=2):
    """`n` of a flat thing stacked: each one up a little over half its
    height and a pixel aside from the one under it."""
    w, h = _size(pic)
    for k in range(max(3, h * 3 // 5), 1, -1):
        out = _fitting([[(pic, (i % 2) * 2 - 1, -i * k) for i in range(n)]])
        if out:
            return out
    return None


# --- sparkle ----------------------------------------------------------------------------

def _luma(i):
    r, g, b = COLOURS[i]
    return 3 * r + 6 * g + b


def bright_spot(s, only=None):
    """The picture's glint point: its lightest pixel in the upper part,
    nearest the top left (or the lightest of `only`, when given)."""
    pts = only if only is not None else s.opaque()
    if not pts:
        return 16, 16
    if only is None:
        ys = sorted(p[1] for p in pts)
        cut = ys[0] + (ys[-1] - ys[0]) * 2 // 3
        pts = [p for p in pts if p[1] <= cut]
    return max(sorted(pts), key=lambda p: (_luma(s.get(*p)), -(p[0] + p[1])))


def _star(s, x, y, arm, core=WHITE):
    out = s.copy()
    out.set(x, y, core)
    for d in range(1, arm + 1):
        for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d)):
            v = s.get(x + dx, y + dy)
            if d == 1:
                lit = shift(v, 2) if v is not None else c("linen", 5)
                out.set(x + dx, y + dy, WHITE if arm > 1 or lit == v else lit)
            else:
                out.set(x + dx, y + dy, c("linen", 5) if v is None else shift(v, 2))
    return out


def glint(laid_or_sprite, spot=None, ms=None):
    """The still, then a glint at its brightest point: a spark, a star,
    and a spark a pixel up and left as it fades."""
    s = laid_or_sprite.sprite if isinstance(laid_or_sprite, Laid) else laid_or_sprite
    x, y = spot or bright_spot(s)
    frames = [s, _star(s, x, y, 1), _star(s, x, y, 2), _star(s, x - 1, y - 1, 1)]
    return Anim(frames, ms=list(ms or SPARKLE_MS))


def _lighter(v, k):
    """`v` lit `k` steps, or white when its ramp has no lighter step."""
    u = shift(v, k)
    return u if u != v else WHITE


def _bubble(f, s, x, y, inside):
    """A two-pixel-wide bubble at (x, y): a white highlight at its top left,
    the rest of it a lit liquid."""
    for (dx, dy), k in (((0, 0), None), ((1, 0), 3), ((0, 1), 3), ((1, 1), 2)):
        p = (x + dx, y + dy)
        if p not in inside:
            continue
        v = s.get(*p)
        f.set(p[0], p[1], WHITE if k is None else _lighter(v, k))


def bubbles(laid, slot, ms=None):
    """The still, then a bubble rising through `slot` (a potion's liquid)
    with a small one after it, and popping at the surface in a spray."""
    s = laid.sprite
    pts = [p for p in laid.cells(slot) if s.get(*p) is not None]
    if not pts:
        return glint(laid, ms=ms)
    inside = set(pts)
    xs = sorted({p[0] for p in pts})
    x = xs[len(xs) // 2 - (1 if len(xs) > 4 else 0)]
    col = sorted(p[1] for p in pts if p[0] == x)
    top, bot = col[0], col[-1]
    frames = [s]
    mid = (top + bot) // 2
    for i, y in enumerate((bot - 2, mid, top)):
        f = s.copy()
        if y > top:
            _bubble(f, s, x, y, inside)
            if i == 1 and (x + 1, bot - 1) in inside:
                f.set(x + 1, bot - 1, _lighter(s.get(x + 1, bot - 1), 3))
        else:
            # the pop: a spray of light just over the surface
            for px, py in ((x, top - 1), (x + 1, top - 1), (x - 1, top - 2), (x + 2, top - 2), (x, top - 3)):
                f.set(px, py, WHITE)
            if (x + 1, mid) in inside:
                f.set(x + 1, mid, _lighter(s.get(x + 1, mid), 3))
        frames.append(f)
    return Anim(frames, ms=list(ms or SPARKLE_MS))


def same_light(a):
    """`a` (a Sprite or Anim) as an Anim of the still only."""
    return a if isinstance(a, Anim) else Anim([a])


def hold_for(word):
    """SPARKLE_MS with the still's hold varied by the appearance, so a
    shelf of rings does not glint as one."""
    return (SPARKLE_MS[0] + seed(word) % 9 * 150,) + SPARKLE_MS[1:]


def ramp_name(i):
    return ramp_of(i)[0]
