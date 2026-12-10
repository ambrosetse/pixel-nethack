"""Shared by the object sheets in kinds/: the character legend hand-drawn
objects are authored in, placing an object on the tile, and the named
colours and materials of NetHack's object appearances.

Objects are drawn from their appearance only -- the words NetHack shows
before an object is identified (`look(tile)`) -- never from what they
really are, so objects NetHack shows alike are one picture and an
unidentified object gives nothing away. `look()` is the only name an
object drawer is meant to read.

The legend (one character per pixel; `.` and ` ` are transparent):

    k  ink           W  white glint
    0-6  stone 0-6   (iron, steel, rock)
    a-f  earth 0-5   (wood, leather, bread)
    g-j  gold 0-3
    m-q  moss 0-4
    r-u  blood 0-3
    A-F  water 0-5
    G-L  fire 0-5
    M-Q  magic 0-4
    S-V  skin 0-3

An object is drawn without its outline; `place()` sets it on the tile --
grown toward the item box (`grown()`), centred, standing on the ground
line -- and adds the selective outline, so every object follows the house
style without drawing one.
"""

import importlib.util
import os
import zlib

import dawnlike
import volume
from kit import RIM
from palette import COLOURS as COLOURS_RGB, INK, KIT, WHITE, c, ramp_of, shift, span
from sprite import TILE, Sprite, outline

GROUND = 28        # the lowest row an object's body reaches (its outline: 29)

LEGEND = {"k": INK, "W": WHITE}
for _i in range(7):
    LEGEND[str(_i)] = ("stone", _i)
for _i, _ch in enumerate("abcdef"):
    LEGEND[_ch] = ("earth", _i)
for _i, _ch in enumerate("ghij"):
    LEGEND[_ch] = ("gold", _i)
for _i, _ch in enumerate("mnopq"):
    LEGEND[_ch] = ("moss", _i)
for _i, _ch in enumerate("rstu"):
    LEGEND[_ch] = ("blood", _i)
for _i, _ch in enumerate("ABCDEF"):
    LEGEND[_ch] = ("water", _i)
for _i, _ch in enumerate("GHIJKL"):
    LEGEND[_ch] = ("fire", _i)
for _i, _ch in enumerate("MNOPQ"):
    LEGEND[_ch] = ("magic", _i)
for _i, _ch in enumerate("STUV"):
    LEGEND[_ch] = ("skin", _i)


def look(tile):
    """What NetHack shows of an object before it is identified."""
    return dawnlike.appearance(tile.name)


def seed(text):
    """A steady number for a word, the same on every run and machine."""
    return zlib.crc32(text.encode("utf-8"))


def grid(rows, extra=None):
    """A sprite from rows in the legend above (plus `extra` characters)."""
    legend = LEGEND if not extra else dict(LEGEND, **extra)
    return Sprite.from_grid(rows, legend)


def bounds(s):
    pts = s.opaque()
    if not pts:
        return 0, 0, 0, 0
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs) + 1, max(ys) + 1


# The most a grid object's body grows to: items.ITEM_BOX less the outline
# place() adds, so a grown object still never crowds a creature on it.
GROW_BOX = (26, 26)
# The most it grows by: past this a grid's pixels read as blocks.
MOST_GROWTH = 1.5
# Less than this and it stays as drawn.
LEAST_GROWTH = 1.1


def _scale2x(s):
    """`s` at twice the size, each pixel four, its diagonal edges kept
    smooth (Scale2x on palette indices)."""
    w, h = s.w, s.h
    out = Sprite(2 * w, 2 * h)
    for y in range(h):
        for x in range(w):
            p = s.get(x, y)
            a = s.get(x, y - 1) if y > 0 else p
            b = s.get(x + 1, y) if x < w - 1 else p
            c_ = s.get(x - 1, y) if x > 0 else p
            d = s.get(x, y + 1) if y < h - 1 else p
            e0 = e1 = e2 = e3 = p
            if c_ != b and a != d:
                e0 = c_ if c_ == a else p
                e1 = b if a == b else p
                e2 = c_ if c_ == d else p
                e3 = b if d == b else p
            for (dx, dy), v in (((0, 0), e0), ((1, 0), e1), ((0, 1), e2), ((1, 1), e3)):
                if v is not None:
                    out.set(2 * x + dx, 2 * y + dy, v)
    return out


def grown(s):
    """A grid object grown toward GROW_BOX, by up to MOST_GROWTH: drawn at
    twice its size (Scale2x) and sampled back down to the size it grows
    to, so no pixel of the drawing is lost and its edges stay clean."""
    x0, y0, x1, y1 = bounds(s)
    w, h = x1 - x0, y1 - y0
    if not w:
        return s
    f = min(MOST_GROWTH, GROW_BOX[0] / float(w), GROW_BOX[1] / float(h))
    if f < LEAST_GROWTH:
        return s
    crop = Sprite(w, h)
    crop.paste(s, -x0, -y0)
    big = _scale2x(crop)
    nw, nh = int(w * f), int(h * f)
    out = Sprite(nw, nh)
    for y in range(nh):
        sy = min(2 * h - 1, int((y + 0.5) * 2 / f))
        for x in range(nw):
            v = big.get(min(2 * w - 1, int((x + 0.5) * 2 / f)), sy)
            if v is not None:
                out.set(x, y, v)
    return out


def place(s, cx=16, ground=GROUND, dx=0, lit=True, grow=True, edges=False):
    """`s` on a TILE x TILE tile, centred on column `cx`, its lowest pixel
    on `ground`, grown toward the item box (grown(); not with `grow`
    False), lifted to the kit's standard (lift()) and outlined. `dx`
    nudges it sideways; `edges` draws a long thing's edges (lift())."""
    if grow:
        s = grown(s)
    x0, y0, x1, y1 = bounds(s)
    out = Sprite()
    ox = cx - (x0 + x1) // 2 + dx
    oy = ground - (y1 - 1)
    out.paste(s, ox, oy)
    return outline(lift(out, edges=edges), lit=lit)


# --- the kit's standard for objects drawn in the first ramps ------------------------

# A first ramp -> the kit ramp (palette.KIT) an object drawn in it is
# lifted to: the same relative level of a longer, hue-shifted ramp. Stone
# keeps its own seven greys, the colour of the dungeon's rock and iron.
KIT_OF = {"earth": "umber", "gold": "brass", "blood": "crimson", "water": "azure", "moss": "forest",
          "magic": "violet", "skin": "flesh", "fire": "saffron"}


# Ramps a lifted object shines in: its highlight a tone brighter and its
# rim two, and a sheen streak across a broad face.
GLOSSY = ("steel", "brass")
# Ramps a lifted object shows a grain in: short dark streaks inside it.
GRAINED = ("umber", "leather")
OBJECT_DEPTH = 3        # how far in from its outline an object keeps rounding
GRAIN_DASH = 4          # a weapon's lit wood edge is broken into grain every this many pixels
STAR_AT = 3             # a weapon's glint sits a third of the way down its lit metal edge
STAR_FROM = 6           # lit edges shorter than this take no glint


def _sheen(x, y):
    return (x - y) % 7 == 3


def _grain(x, y):
    return zlib.crc32(b"%d,%d" % (x // 2, y)) % 7 == 0


def lift(s, rim=True, edges=False):
    """An object drawn flat in the first ramps, lit the kit's way
    (kit.py): moved to the kit's longer ramps and lit as a rounded solid
    (volume.py) over its own drawn shading, at half strength -- a tone up
    on its lit side, a tone down in its core shadow; polished metal takes
    its highlight a tone further, a sheen streak and a brighter rim
    light; leather and wood a grain. The rim light is a thin light line
    on the right edge of the upper part. Pixels already a glint (white)
    or a void (ink) are left. With `edges` (a weapon), its iron is moved
    from the stone greys to steel, as the kit's weapons are drawn, and
    polished metal is
    a step up along its edge facing the light and a step down along the
    far one with a glint on the lit edge, and wood is lit and shaded the
    same way, its lit edge broken into grain. The outline is place()'s."""
    out = s.recoloured(dict(KIT_OF, stone="steel") if edges else KIT_OF)
    pts = out.opaque()
    if not pts:
        return out
    ys = [p[1] for p in pts]
    top, bottom = min(ys), max(ys)
    rim_to = top + int((bottom - top + 1) * RIM)
    form = volume.steps(pts, OBJECT_DEPTH, flat=1.3)
    lit = []
    for x, y in pts:
        v = out.get(x, y)
        if v in (INK, WHITE):
            continue
        inside = all(q in pts for q in ((x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1)))
        name = ramp_of(v)[0]
        glossy = name in GLOSSY
        bright = glossy
        wood = edges and name in GRAINED
        k = form[(x, y)]
        d = max(-1, min(1, k)) + (1 if glossy and k == 2 else 0)
        if rim and y < rim_to and (x + 1, y) not in pts and (x, y - 1) in pts and (x - 1, y) in pts:
            d = 2 if glossy else 1
        elif inside and d == 0 and glossy and _sheen(x, y):
            d = 1
        elif inside and d == 0 and name in GRAINED and _grain(x, y):
            d = -1
        elif (edges and bright or wood) and ((x, y - 1) not in pts or (x - 1, y) not in pts):
            d = -1 if wood and x % GRAIN_DASH == 0 else max(d, 1)
            if bright:
                lit.append((y, -x))
        elif (edges and bright or wood) and ((x + 1, y) not in pts or (x, y + 1) not in pts):
            d = min(d, -1)
        if d:
            out.set(x, y, shift(v, d))
    if len(lit) >= STAR_FROM:
        y, nx = sorted(lit)[len(lit) // STAR_AT]
        out.set(-nx, y, WHITE)
    return out


def centred(s, cy=16, cx=16):
    """`s` centred on the tile both ways (for things that hang in the air,
    like effects), not outlined."""
    x0, y0, x1, y1 = bounds(s)
    out = Sprite()
    out.paste(s, cx - (x0 + x1) // 2, cy - (y0 + y1) // 2)
    return out


def blank():
    return Sprite(TILE, TILE)


_SIBLINGS = {}


def sibling(name):
    """Another object sheet's module (kinds/<name>.py), for a sheet that
    draws with its pictures: the class-only tiles are grey copies of a
    member of their class."""
    if name not in _SIBLINGS:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kinds", name + ".py")
        spec = importlib.util.spec_from_file_location("lantern_wares_" + name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _SIBLINGS[name] = mod
    return _SIBLINGS[name]


def greyed(s):
    """`s` in stone only, each pixel at its own relative level: how an
    object looks when only its class is known."""
    return s.recoloured({r: "stone" for r in ("earth", "moss", "water", "fire", "magic", "blood", "skin", "gold")
                         + KIT})


SEEN = 48          # the colour distance two pixels must clear to read apart at 1x


def visible_difference(a, b):
    """How many pixels of two same-size sprites a player can tell apart at
    1x: one is empty and the other not, or their colours are further apart
    than SEEN. A shade step on a dark ramp does not count."""
    n = 0
    for p, q in zip(a.px, b.px):
        if p == q:
            continue
        if p is None or q is None:
            n += 1
            continue
        d = sum((x - y) ** 2 for x, y in zip(COLOURS_RGB[p], COLOURS_RGB[q]))
        n += d > SEEN * SEEN
    return n


def _near(s):
    """{(x, y): colours of `s` within a pixel of (x, y)}."""
    out = {}
    for x, y in s.opaque():
        v = s.get(x, y)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                out.setdefault((x + dx, y + dy), set()).add(v)
    return out


def _alike(p, q):
    return sum((x - y) ** 2 for x, y in zip(COLOURS_RGB[p], COLOURS_RGB[q])) <= SEEN * SEEN


def picture_difference(a, b, slide=3):
    """How differently two pictures of one thing read at 1x: the pixels of
    either that find no pixel of a like colour (closer than SEEN) within a
    pixel of them in the other, with the two slid to where they match
    best (up to `slide` pixels). A lean of a pixel every few rows, a
    mirror of a symmetric thing, or a move across the tile scores near
    nothing; another pose, another arrangement or another detail scores
    its pixels. visible_difference() counts pixel for pixel instead, so a
    lean scores high there."""
    pa = [(x, y, a.get(x, y)) for x, y in a.opaque()]
    pb = [(x, y, b.get(x, y)) for x, y in b.opaque()]
    na, nb = _near(a), _near(b)
    alike = {}

    def unmatched(pts, near, dx, dy):
        n = 0
        for x, y, v in pts:
            cols = near.get((x + dx, y + dy))
            if not cols or not any(alike.setdefault((v, u), _alike(v, u)) for u in cols):
                n += 1
        return n
    best = None
    for dy in range(-slide, slide + 1):
        for dx in range(-slide, slide + 1):
            n = unmatched(pa, nb, -dx, -dy)
            if best is not None and n >= best:
                continue
            n += unmatched(pb, na, dx, dy)
            best = n if best is None else min(best, n)
    return best


def leaning(s, k, right=True):
    """`s` (drawn flat, before place()) leaning: each row shifted sideways
    a pixel for every `k` rows above its lowest. The light stays top left,
    so a lean is a variant of a picture that a mirror would relight."""
    x0, y0, x1, y1 = bounds(s)
    out = Sprite(s.w + (y1 - y0) // k + 1, s.h)
    for y in range(s.h):
        d = (y1 - 1 - y) // k
        for x in range(s.w):
            v = s.px[y * s.w + x]
            if v is not None:
                out.set(x + (d if right else (y1 - y0) // k - d), y, v)
    return out


def stack(*sprites):
    """Paste sprites over one another into a new one."""
    out = Sprite(sprites[0].w, sprites[0].h)
    for s in sprites:
        out.paste(s)
    return out


# --- the words of appearances ---------------------------------------------------

# A colour word -> (ramp, base level). The base is the body colour; a
# drawer lights and shades along the ramp from there.
COLOURS = {
    "ruby": ("blood", 2), "red": ("blood", 2), "pink": ("skin", 3), "orange": ("fire", 3),
    "yellow": ("gold", 2), "emerald": ("moss", 3), "green": ("moss", 3),
    "dark green": ("moss", 1), "light green": ("moss", 4), "cyan": ("water", 4),
    "turquoise": ("water", 4), "sky blue": ("water", 4), "light blue": ("water", 4),
    "brilliant blue": ("water", 3), "blue": ("water", 3), "dark blue": ("water", 1),
    "indigo": ("magic", 1), "magenta": ("magic", 3), "purple": ("magic", 2),
    "violet": ("magic", 3), "purple-red": ("blood", 1), "puce": ("skin", 1),
    "milky": ("stone", 6), "white": ("stone", 6), "black": ("stone", 0), "dark": ("stone", 1),
    "golden": ("gold", 3), "gold": ("gold", 2), "brown": ("earth", 2),
    "light brown": ("earth", 4), "dark brown": ("earth", 1), "tan": ("earth", 5),
    "gray": ("stone", 4), "yellowish brown": ("earth", 4), "silver": ("stone", 5),
    "bronze": ("earth", 3), "copper": ("fire", 2), "murky": ("moss", 1), "clear": ("water", 5),
}

def ramp_level(word, table=COLOURS, default=("stone", 4)):
    return table.get(word, default)


def tone(name, level, d):
    """(ramp, level + d), clamped to the ramp."""
    n = span(name)
    return c(name, max(0, min(n - 1, level + d)))
