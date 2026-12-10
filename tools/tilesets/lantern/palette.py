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
    # The kit's material ramps (kit.py): longer, for the sprites drawn to
    # the higher standard. Six or seven tones each, shadows leaning to
    # purple or blue, highlights to yellow.
    ("flesh", ["3a1f2a", "6b3438", "a3574a", "d08a68", "eab48a", "fcdcb4", "fff2d6"]),
    ("umber", ["24141f", "45262c", "6e3e35", "985c42", "bc8258", "dcac7e", "f4d4a4"]),
    ("steel", ["171a2c", "2a2f47", "454f69", "6a7890", "98a7b8", "c9d4dc", "f2f6ee"]),
    ("brass", ["3a2216", "6e4220", "a8702c", "d8a43c", "f4d468", "fff4b0", "fffbe0"]),
    ("leather", ["24161f", "422620", "663c29", "8c5835", "b07c48", "d6aa6a", "f0d094"]),
    ("crimson", ["2a0e24", "501434", "822038", "b4383c", "dc6448", "f4a070", "ffd09a"]),
    ("azure", ["131838", "1e2c60", "2a488e", "3a6ab8", "5a98d4", "c8e2e0", "ecf8ec"]),
    ("forest", ["10201f", "193829", "285433", "40783a", "689c44", "a6c862", "d4e88a"]),
    ("violet", ["1c1236", "321e58", "50307e", "7248a4", "9c70c8", "cea6e6", "f4d6f0"]),
    ("saffron", ["3a1620", "6e2a22", "a84a22", "d8762a", "f4a440", "ffd67c", "fff0b4"]),
    ("linen", ["2c2838", "4a4658", "726c7a", "a09896", "ccc4b4", "f2ecd6"]),
    ("ash", ["0f0c18", "1e1828", "302838", "463a4a", "62525e", "86727a", "a89498"]),
])

# A ramp's span: its length before the highlight step added after it
# (HIGHLIGHT). Recolouring between ramps (sprite.recoloured) counts levels
# in spans, so a picture keeps its tones when it moves to a kit ramp, and
# only the volume light's highlights reach the added steps.
HIGHLIGHT = ("flesh", "umber", "brass", "leather", "crimson", "azure", "forest", "violet", "saffron", "ash")

# The ramps added for the kit (kit.py), after the first set.
KIT = ("flesh", "umber", "steel", "brass", "leather", "crimson", "azure", "forest", "violet",
       "saffron", "linen", "ash")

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


def span(name):
    """The number of levels of ramp `name` before its HIGHLIGHT step."""
    return len(_RAMP_INDICES[name]) - (1 if name in HIGHLIGHT else 0)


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
