"""Shared helpers for the object sheets in kinds/: a turned frame for
drawing long things on the diagonal, the named colours and materials of
NetHack's object appearances, and a steady seed from a name.

The object modules draw from an object's appearance only, the words
NetHack shows before it is identified (dawnlike.appearance()), never its
identity, so two objects NetHack shows alike are drawn alike and an
unidentified one gives nothing away. `look(tile)` is the only name an
object drawer sees.
"""

import math
import zlib

import dawnlike
from canvas import Canvas, Shape, circle, clamp, ellipse, mix, segment
from paint import TILE, draw, ground_shadow, tone


def look(tile):
    """What NetHack shows of an object before it is identified."""
    return dawnlike.appearance(tile.name)


def seed(text):
    """A steady number for a name, the same on every run and machine."""
    return zlib.crc32(text.encode("utf-8"))


def new():
    return Canvas(TILE, TILE)


def turn(shape, angle, cx=32.0, cy=32.0):
    """`shape`, drawn upright about (cx, cy), turned clockwise by `angle`
    degrees: 45 lays a thing drawn point-up along the diagonal, its point
    to the top right."""
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    d = shape.d

    def dd(x, y):
        dx, dy = x - cx, y - cy
        return d(cx + dx * ca + dy * sa, cy - dx * sa + dy * ca)
    x0, y0, x1, y1 = shape.box
    xs, ys = [], []
    for px, py in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        dx, dy = px - cx, py - cy
        xs.append(cx + dx * ca - dy * sa)
        ys.append(cy + dx * sa + dy * ca)
    return Shape(dd, (min(xs), min(ys), max(xs), max(ys)))


class Turned:
    """Draw upright shapes turned by one angle: `t.draw(c, shape, colour)`."""

    def __init__(self, angle=45.0, cx=32.0, cy=32.0):
        self.angle, self.cx, self.cy = angle, cx, cy

    def __call__(self, shape):
        return turn(shape, self.angle, self.cx, self.cy)

    def draw(self, c, shape, base, **kw):
        draw(c, self(shape), base, **kw)

    def fill(self, c, shape, colour, **kw):
        c.fill(self(shape), colour, **kw)

    def point(self, x, y):
        a = math.radians(self.angle)
        dx, dy = x - self.cx, y - self.cy
        return (self.cx + dx * math.cos(a) - dy * math.sin(a),
                self.cy + dx * math.sin(a) + dy * math.cos(a))


def shadow(c, cx=33, cy=52, rx=18, ry=4, strength=0.38):
    ground_shadow(c, cx, cy, rx, ry, strength)


def sparkle(c, x, y, r=3.0, colour=(255, 252, 236), alpha=0.95):
    """A four-pointed glint where light catches a hard surface."""
    c.fill(segment(x - r, y, x + r, y, 0.45), colour + (alpha,))
    c.fill(segment(x, y - r, x, y + r, 0.45), colour + (alpha,))
    c.fill(circle(x, y, 0.9), colour + (alpha,))


def highlight(c, shape, alpha=0.55):
    """A soft white sheen on the lit side of a rounded thing."""
    x0, y0, x1, y1 = shape.box
    cx, cy = x0 + (x1 - x0) * 0.32, y0 + (y1 - y0) * 0.28
    r = max(1.5, min(x1 - x0, y1 - y0) * 0.16)
    c.fill(ellipse(cx, cy, r, r * 0.7) & shape, (255, 250, 236, alpha), soft=2.0)


# --- named colours -------------------------------------------------------------

# Colours as NetHack's appearances name them (potions, spellbooks, gems).
COLOURS = {
    "ruby": (176, 20, 40), "pink": (236, 130, 170), "orange": (232, 120, 30),
    "yellow": (236, 206, 40), "emerald": (24, 150, 80), "dark green": (24, 90, 40),
    "cyan": (40, 196, 210), "sky blue": (110, 176, 236), "brilliant blue": (30, 80, 240),
    "magenta": (200, 40, 170), "purple-red": (150, 30, 80), "puce": (160, 90, 110),
    "milky": (236, 232, 222), "swirly": (150, 90, 200), "bubbly": (110, 200, 140),
    "smoky": (120, 116, 120), "cloudy": (196, 200, 210), "effervescent": (160, 230, 220),
    "black": (30, 28, 34), "golden": (226, 176, 40), "brown": (120, 74, 36),
    "fizzy": (200, 220, 90), "dark": (48, 36, 60), "white": (236, 236, 232),
    "murky": (90, 96, 60), "clear": (200, 226, 240),
    "red": (196, 34, 34), "light green": (120, 210, 110), "turquoise": (40, 190, 170),
    "light blue": (130, 180, 236), "dark blue": (30, 40, 130), "indigo": (70, 40, 150),
    "purple": (120, 50, 160), "violet": (150, 90, 210), "tan": (200, 166, 120),
    "light brown": (176, 130, 80), "dark brown": (84, 52, 30), "gray": (130, 130, 136),
    "blue": (40, 80, 210), "green": (40, 160, 60), "yellowish brown": (196, 140, 50),
}

# Metals, woods and stones that rings, wands and books are made of.
MATERIALS = {
    "iron": (118, 118, 126), "steel": (160, 168, 180), "silver": (206, 210, 220),
    "gold": (226, 180, 60), "copper": (190, 104, 60), "brass": (200, 166, 70),
    "bronze": (176, 120, 60), "tin": (170, 172, 168), "platinum": (220, 222, 230),
    "iridium": (176, 180, 200), "zinc": (150, 160, 166), "aluminum": (196, 200, 206),
    "uranium": (120, 150, 90), "mithril": (210, 220, 236),
    "wooden": (150, 104, 60), "balsa": (214, 190, 140), "maple": (196, 140, 80),
    "pine": (206, 166, 100), "redwood": (150, 64, 44), "oak": (140, 96, 52),
    "ebony": (44, 34, 32), "bamboo": (190, 180, 100),
    "granite": (140, 132, 130), "marble": (226, 222, 216), "clay": (176, 100, 70),
    "coral": (236, 120, 110), "ivory": (236, 226, 196), "glass": (200, 230, 240),
    "crystal": (220, 236, 250),
    "opal": (220, 226, 236), "black onyx": (30, 30, 36), "moonstone": (200, 214, 236),
    "tiger eye": (186, 120, 40), "jade": (70, 160, 100), "agate": (190, 110, 80),
    "topaz": (226, 160, 60), "sapphire": (40, 70, 200), "diamond": (236, 244, 255),
    "pearl": (240, 236, 226), "emerald": (30, 160, 80),
}

METALS = {"iron", "steel", "silver", "gold", "copper", "brass", "bronze", "tin", "platinum",
          "iridium", "zinc", "aluminum", "uranium", "mithril"}


def colour(name, default=(128, 128, 128)):
    return COLOURS.get(name, MATERIALS.get(name, default))


def shiny(base):
    """A colour function for a polished metal: a bright band across it."""
    def f(x, y, depth):
        t = ((x + y) % 64) / 64.0
        k = 1.0 + 0.45 * math.exp(-((t - 0.38) ** 2) / 0.01) - 0.18 * t
        return tone(base, k)
    return f


def rough(base, seed_value, amp=0.18):
    """A colour function: `base` with a blotchy grain."""
    def f(x, y, depth):
        from canvas import hash2
        n = hash2(int(x) // 2, int(y) // 2, seed_value)
        return tone(base, 1.0 + (n - 0.5) * amp * 2)
    return f


def grey(c):
    """The picture NetHack shows for an object known only by its class:
    the class's shape, drained of colour."""
    def f(r, g, b, a, x, y):
        v = (0.3 * r + 0.59 * g + 0.11 * b) * 0.95
        return (v + 8, v + 6, v + 4, a)
    c.map(f)
    return c


def fade(c, alpha):
    """Make what is painted more transparent."""
    for i in range(len(c.a)):
        c.a[i] *= alpha


__all__ = ["look", "seed", "new", "turn", "Turned", "shadow", "sparkle", "highlight",
           "COLOURS", "MATERIALS", "METALS", "colour", "shiny", "rough", "grey", "fade",
           "clamp", "mix", "tone", "draw"]
