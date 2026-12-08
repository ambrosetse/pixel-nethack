"""The Lantern master palette: every pixel of every Lantern sprite is one of
these colours (or fully transparent). `lantern.py check` fails on any
other colour, and on any alpha other than 0 or 255.

The palette is a set of named ramps, each ordered dark to light, and each
hue-shifted: its shadows lean cool (towards blue or purple), its
highlights warm (towards yellow). A sprite never mixes in a colour of its
own; it picks a ramp and a level:

    from palette import c, ramp
    c("stone", 3)        # the palette index of stone level 3
    c("stone", 99)       # clamped: the lightest stone
    ramp("water")        # [index, ...] dark to light

Levels count from 0 (darkest). Shading moves along a ramp with
`shift(index, d)`; outlining uses `darkest(index)`, the darkest colour of
the pixel's own ramp, so a sprite's outline is coloured by what it
outlines (selective outline) rather than a uniform black. `ink` is the
one colour for true voids: unlit holes, the unexplored dark.

Pixels are stored as palette indices; `rgba(index)` packs one as the
PNG writer wants it (0xRRGGBBAA).

The ramps:
  ink    the void, and the outline of last resort
  stone  walls, floors, metal greys: purple darks to warm greige lights
  earth  dirt, wood, leather
  moss   grass, leaves, moss, slime
  water  water, ice, cold light
  fire   lava, flame, embers
  magic  portals, enchantment, the uncanny
  blood  blood, red cloth, rubies
  skin   faces and hands
  gold   gold, brass, candlelight
  white  one near-white for glints
"""

from collections import OrderedDict

RAMPS = OrderedDict([
    ("ink", ["0e0a14"]),
    ("stone", ["1c1925", "2c2837", "403a4a", "5a5260", "787068", "9a9082", "c2b6a0"]),
    ("earth", ["251813", "3e271c", "5c3a24", "82552f", "a8743d", "d1a45e"]),
    ("moss", ["18261f", "26432d", "3b6533", "638c3c", "9ab650"]),
    ("water", ["121a38", "1b3062", "23508e", "3278b0", "58a8cc", "a2dde0"]),
    ("fire", ["3c1114", "7a2018", "b8401c", "e8701f", "ffa838", "ffe27a"]),
    ("magic", ["23163a", "40276a", "664098", "9a6cc6", "cfa6ea"]),
    ("blood", ["470f1c", "7d1a2a", "b8333a", "e86a52"]),
    ("skin", ["5a3128", "98583f", "cf8e68", "f0c49a"]),
    ("gold", ["6a4614", "a87420", "e0b038", "fff09a"]),
    ("white", ["fdfaf0"]),
])

COLOURS = []      # index -> (r, g, b)
NAMES = []        # index -> "stone3"
_RAMP_INDICES = OrderedDict()
_OF = []          # index -> (ramp name, level)

for _name, _hexes in RAMPS.items():
    _RAMP_INDICES[_name] = []
    for _level, _hex in enumerate(_hexes):
        _RAMP_INDICES[_name].append(len(COLOURS))
        _OF.append((_name, _level))
        NAMES.append("%s%d" % (_name, _level))
        COLOURS.append((int(_hex[0:2], 16), int(_hex[2:4], 16), int(_hex[4:6], 16)))

INK = _RAMP_INDICES["ink"][0]
WHITE = _RAMP_INDICES["white"][0]


def ramp(name):
    """The indices of ramp `name`, dark to light."""
    return list(_RAMP_INDICES[name])


def c(name, level):
    """The index of `name` at `level`, clamped to the ramp."""
    r = _RAMP_INDICES[name]
    return r[max(0, min(len(r) - 1, level))]


def ramp_of(index):
    """(ramp name, level) of a palette index."""
    return _OF[index]


def shift(index, d):
    """The colour `d` levels lighter (d > 0) or darker in the same ramp,
    clamped to its ends."""
    name, level = _OF[index]
    return c(name, level + d)


def darkest(index):
    """The darkest colour of the index's own ramp: its selective outline."""
    return _RAMP_INDICES[_OF[index][0]][0]


def rgba(index):
    """Packed 0xRRGGBBAA of a palette index; None is transparent (0)."""
    if index is None:
        return 0
    r, g, b = COLOURS[index]
    return (r << 24) | (g << 16) | (b << 8) | 255


PACKED = {rgba(i) for i in range(len(COLOURS))}


def in_palette(packed):
    """Whether a packed pixel is transparent or a palette colour at full alpha."""
    return packed == 0 or packed in PACKED
