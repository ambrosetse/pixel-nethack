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
centred, standing on the ground line -- and adds the selective outline,
so every object follows the house style without drawing one.
"""

import importlib.util
import os
import zlib

import dawnlike
from kit import RIM
from palette import COLOURS as COLOURS_RGB, INK, KIT, WHITE, c, ramp, shift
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


def place(s, cx=16, ground=GROUND, dx=0, lit=True):
    """`s` on a TILE x TILE tile, centred on column `cx`, its lowest pixel
    on `ground`, lifted to the kit's standard (lift()) and outlined. `dx`
    nudges it sideways."""
    x0, y0, x1, y1 = bounds(s)
    out = Sprite()
    ox = cx - (x0 + x1) // 2 + dx
    oy = ground - (y1 - 1)
    out.paste(s, ox, oy)
    return outline(lift(out), lit=lit)


# --- the kit's standard for objects drawn in the first ramps ------------------------

# A first ramp -> the kit ramp (palette.KIT) an object drawn in it is
# lifted to: the same relative level of a longer, hue-shifted ramp. Stone
# keeps its own seven greys, the colour of the dungeon's rock and iron.
KIT_OF = {"earth": "umber", "gold": "brass", "blood": "crimson", "water": "azure", "moss": "forest",
          "magic": "violet", "skin": "flesh", "fire": "saffron"}


def lift(s, rim=True):
    """An object drawn flat in the first ramps, lit the kit's way
    (kit.py): moved to the kit's longer ramps, its top-left edge a tone
    lighter and its bottom-right edge a tone darker (the form light at
    the silhouette), and a rim light -- a thin light line on the right
    edge of the upper part. Pixels already a glint (white) or a void
    (ink) are left. The outline is place()'s."""
    out = s.recoloured(KIT_OF)
    pts = out.opaque()
    if not pts:
        return out
    ys = [p[1] for p in pts]
    top, bottom = min(ys), max(ys)
    rim_to = top + int((bottom - top + 1) * RIM)
    for x, y in pts:
        v = out.get(x, y)
        if v in (INK, WHITE):
            continue
        up, left = (x, y - 1) in pts, (x - 1, y) in pts
        down, right = (x, y + 1) in pts, (x + 1, y) in pts
        d = 0
        if not up or not left:
            d += 1
        if not down:
            d -= 1
        if rim and y < rim_to and not right and up and left:
            d = 1
        if d:
            out.set(x, y, shift(v, d))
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
    n = len(ramp(name))
    return c(name, max(0, min(n - 1, level + d)))
