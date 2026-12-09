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

Variants (spec R10) are other pictures of the same appearance -- turned,
leaning, mirrored in material space so the light stays top left, or
another pile of the same coins -- built from the appearance alone, so
objects NetHack shows alike share them and nothing about an object's
identity is in them.

Sparkle (spec R9): glint(laid) and bubbles(laid, slot) make an anim.Anim
of the still and three short frames: a star of light that flares and
fades on the object's brightest point, or a bubble that rises through a
potion and pops. SPARKLE_MS holds the still a long time and the glint a
blink, so a floor of loot is mostly still.
"""

from anim import Anim
from kit import Mat, render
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

def mirrored(m):
    return m.flipped()


def lean(m, k, right=True):
    """The map leaning: each row shifted sideways by one pixel for every
    `k` rows above the bottom of its drawing, so an upright thing tilts."""
    box = m.bbox()
    if box is None:
        return m.copy()
    out = Mat(m.w, m.h)
    for y in range(m.h):
        d = (box[3] - 1 - y) // k
        d = d if right else -d
        for x in range(m.w):
            v = m.cells[y * m.w + x]
            if v is not None:
                out.set(x + d, y, v)
    return out


def turned(m):
    """A quarter turn: a long thing lying the other way."""
    return m.rotated(True)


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


def bubbles(laid, slot, ms=None):
    """The still, then a bubble rising through `slot` (a potion's liquid)
    and popping at its surface."""
    s = laid.sprite
    pts = [p for p in laid.cells(slot) if s.get(*p) is not None]
    if not pts:
        return glint(laid, ms=ms)
    xs = sorted({p[0] for p in pts})
    x = xs[len(xs) // 2 - (1 if len(xs) > 4 else 0)]
    col = sorted(p[1] for p in pts if p[0] == x)
    top, bot = col[0], col[-1]
    frames = [s]
    for y in (bot - 1, (top + bot) // 2, top):
        f = s.copy()
        v = s.get(x, y)
        if v is not None and y > top:
            # a bubble a step lighter than its liquid -- darker, in a liquid
            # already at its lightest -- with a bright top
            f.set(x, y, shift(v, 2) if shift(v, 2) != v else shift(v, -2))
            u = s.get(x, y - 1)
            f.set(x, y - 1, shift(u, 3) if u is not None and shift(u, 3) != u else WHITE)
        else:
            f.set(x, y - 1, WHITE)
            f.set(x - 1, y - 2, WHITE)
            f.set(x + 1, y - 2, WHITE)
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
