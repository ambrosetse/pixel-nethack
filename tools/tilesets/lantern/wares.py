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
from palette import INK, WHITE, c, ramp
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
    on `ground`, outlined. `dx` nudges it sideways."""
    x0, y0, x1, y1 = bounds(s)
    out = Sprite()
    ox = cx - (x0 + x1) // 2 + dx
    oy = ground - (y1 - 1)
    out.paste(s, ox, oy)
    return outline(out, lit=lit)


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
    return s.recoloured({r: "stone" for r in ("earth", "moss", "water", "fire", "magic", "blood", "skin", "gold")})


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

# A material word -> (ramp, base level): rings and wands are named by what
# they are made of.
MATERIALS = {
    "wooden": ("earth", 3), "granite": ("stone", 3), "opal": ("skin", 3), "clay": ("fire", 2),
    "coral": ("blood", 3), "black onyx": ("stone", 0), "moonstone": ("water", 4),
    "tiger eye": ("gold", 1), "jade": ("moss", 2), "bronze": ("earth", 3), "agate": ("fire", 2),
    "topaz": ("gold", 2), "sapphire": ("water", 2), "ruby": ("blood", 2), "diamond": ("white", 0),
    "pearl": ("stone", 6), "iron": ("stone", 3), "brass": ("gold", 1), "copper": ("fire", 2),
    "twisted": ("stone", 4), "steel": ("water", 2), "silver": ("stone", 5), "gold": ("gold", 2),
    "ivory": ("skin", 3), "emerald": ("moss", 3), "wire": ("stone", 4), "engagement": ("gold", 3),
    "shiny": ("water", 4),
    # wands
    "glass": ("water", 5), "balsa": ("earth", 5), "crystal": ("water", 4), "maple": ("earth", 4),
    "pine": ("gold", 1), "redwood": ("blood", 1), "oak": ("earth", 3), "ebony": ("stone", 0),
    "marble": ("stone", 6), "tin": ("stone", 4), "platinum": ("stone", 6), "iridium": ("magic", 4),
    "zinc": ("water", 4), "aluminum": ("water", 5), "uranium": ("moss", 4),
}


def ramp_level(word, table=COLOURS, default=("stone", 4)):
    return table.get(word, default)


def tone(name, level, d):
    """(ramp, level + d), clamped to the ramp."""
    n = len(ramp(name))
    return c(name, max(0, min(n - 1, level + d)))
