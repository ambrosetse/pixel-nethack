"""Body plans for the Painted tileset's creatures: the monster and hero
pictures are built from these.

A creature is drawn in a 64 x 64 design space, standing on the ground at
y = 58 and centred on x = 32, at its full size; a Pen scales the drawing
about that foot point, so a tiny monster is the same drawing made smaller.
Creatures face left, as the map animator expects (it flips a creature that
walks right). Every part is painted with paint.draw: one top-left light, a
dark outline and soft shading, so monsters and heroes share the hand of
the terrain.
"""

import math

from canvas import (Canvas, Shape, box, circle, clamp, ellipse, polygon, polyline, ring,
                    segment, star)
from paint import draw, glow, ground_shadow, tone

# NetHack's colours, as the Painted set paints them.
COLORS = {
    "CLR_BLACK": (66, 62, 84), "CLR_RED": (184, 48, 40), "CLR_GREEN": (58, 136, 56),
    "CLR_BROWN": (138, 94, 52), "CLR_BLUE": (54, 86, 188), "CLR_MAGENTA": (156, 60, 150),
    "CLR_CYAN": (50, 158, 168), "CLR_GRAY": (148, 146, 142), "NO_COLOR": (148, 146, 142),
    "CLR_ORANGE": (230, 128, 40), "CLR_BRIGHT_GREEN": (108, 212, 78),
    "CLR_YELLOW": (232, 202, 64), "CLR_BRIGHT_BLUE": (92, 140, 250),
    "CLR_BRIGHT_MAGENTA": (226, 104, 216), "CLR_BRIGHT_CYAN": (112, 226, 228),
    "CLR_WHITE": (234, 232, 224),
}
ALIASES = {
    "HI_DOMESTIC": "CLR_WHITE", "HI_LORD": "CLR_MAGENTA", "HI_OVERLORD": "CLR_BRIGHT_MAGENTA",
    "HI_METAL": "CLR_CYAN", "HI_COPPER": "CLR_YELLOW", "HI_SILVER": "CLR_GRAY",
    "HI_GOLD": "CLR_YELLOW", "HI_LEATHER": "CLR_BROWN", "HI_CLOTH": "CLR_BROWN",
    "HI_ORGANIC": "CLR_BROWN", "HI_WOOD": "CLR_BROWN", "HI_PAPER": "CLR_WHITE",
    "HI_GLASS": "CLR_BRIGHT_CYAN", "HI_MINERAL": "CLR_GRAY", "DRAGON_SILVER": "CLR_BRIGHT_CYAN",
    "HI_ZAP": "CLR_BRIGHT_BLUE",
}

SKIN = (226, 178, 140)
SKIN_DARK = (150, 100, 66)
EYE = (24, 18, 22)
GOLD = (232, 190, 70)
STEEL = (176, 184, 196)
WOOD = (134, 92, 52)
LEATHER = (112, 74, 44)
BONE = (226, 218, 196)
WHITE = (240, 238, 232)

# The scale of a creature of each NetHack size (MZ_TINY ... MZ_GIGANTIC).
SIZE_SCALE = (0.74, 0.84, 0.88, 0.94, 0.98, 1.0)


def color(name):
    return COLORS[ALIASES.get(name, name)]


# --- the pen -----------------------------------------------------------------

def scaled(shape, s, ax=32.0, ay=58.0):
    """`shape` scaled by s about (ax, ay)."""
    if s == 1.0:
        return shape
    d = shape.d
    x0, y0, x1, y1 = shape.box
    return Shape(lambda x, y: d(ax + (x - ax) / s, ay + (y - ay) / s) * s,
                 (ax + (x0 - ax) * s, ay + (y0 - ay) * s, ax + (x1 - ax) * s, ay + (y1 - ay) * s))


class Pen:
    """Draws design-space shapes onto a canvas at a creature's scale."""

    def __init__(self, c, s=1.0, ax=32.0, ay=58.0):
        self.c, self.s, self.ax, self.ay = c, s, ax, ay

    def t(self, shape):
        return scaled(shape, self.s, self.ax, self.ay)

    def draw(self, shape, base, shadow=0.0, width=1.3, **kw):
        draw(self.c, self.t(shape), base, shadow=shadow, width=max(0.9, width * self.s), **kw)

    def fill(self, shape, col, **kw):
        self.c.fill(self.t(shape), col, **kw)

    def glow(self, x, y, r, col, strength=0.8, power=2.0):
        X, Y = self.pt(x, y)
        glow(self.c, X, Y, r * self.s, col, strength, power)

    def pt(self, x, y):
        return self.ax + (x - self.ax) * self.s, self.ay + (y - self.ay) * self.s

    def shadow(self, cx, rx, ry=4.0, strength=0.42):
        X, Y = self.pt(cx, 58)
        ground_shadow(self.c, X, Y - 0.5, rx * self.s, ry * self.s, strength)


# --- small parts -------------------------------------------------------------

def eye(p, x, y, r=1.8, iris=None, glow_col=None):
    """An eye looking left: dark, or an iris with a pupil, with a catch-light."""
    if glow_col is not None:
        p.glow(x, y, r * 3.2, glow_col, 0.6)
        p.fill(circle(x, y, r), glow_col)
        p.fill(circle(x - r * 0.25, y - r * 0.25, r * 0.45), (255, 252, 230))
        return
    if iris is not None:
        p.fill(circle(x, y, r * 1.25), (246, 240, 226))
        p.fill(circle(x - r * 0.3, y, r * 0.85), iris)
        p.fill(circle(x - r * 0.35, y, r * 0.4), EYE)
    else:
        p.fill(circle(x, y, r), EYE)
    p.fill(circle(x - r * 0.35, y - r * 0.4, max(0.5, r * 0.35)), (255, 250, 236, 0.9))


def eyes(p, x, y, gap, r=1.6, **kw):
    eye(p, x, y, r, **kw)
    eye(p, x + gap, y, r, **kw)


def horns(p, x, y, col, size=1.0, curl=False, gap=10.0):
    for side in (-1, 1):
        bx = x + side * gap / 2
        if curl:
            pts = [(bx, y), (bx + side * 6 * size, y - 3 * size), (bx + side * 7 * size, y + 3 * size)]
            p.draw(polygon(pts) | segment(bx, y, bx + side * 6 * size, y - 3 * size, 1.6 * size), col)
        else:
            p.draw(polygon([(bx - 2 * size, y + 1), (bx + side * 3 * size, y - 9 * size),
                            (bx + 2 * size, y + 1)]), col)


def wings(p, cx, cy, span, col, kind="bat", up=1.0):
    """A pair of wings behind a body centred at (cx, cy)."""
    membrane = tone(col, 0.85)
    for side in (-1, 1):
        tip = (cx + side * span, cy - 12 * up)
        if kind == "feather":
            pts = [(cx + side * 2, cy - 2), tip, (cx + side * span * 0.95, cy + 2),
                   (cx + side * span * 0.6, cy + 6), (cx + side * 4, cy + 6)]
            p.draw(polygon(pts), col, rim=0.6)
            for k in range(3):
                f = 0.45 + k * 0.18
                p.fill(segment(cx + side * 4, cy + 3, cx + side * span * f, cy - 3 * up + k * 2, 0.5),
                       tone(col, 0.7) + (0.7,))
        elif kind == "insect":
            p.fill(ellipse(cx + side * span * 0.5, cy - 6 * up, span * 0.55, 5), (226, 240, 250, 0.55))
            p.fill(ellipse(cx + side * span * 0.5, cy - 6 * up, span * 0.55, 5).grow(0.6),
                   (40, 50, 70, 0.25))
        else:
            pts = [(cx + side * 2, cy - 4), tip, (cx + side * span * 0.85, cy + 4),
                   (cx + side * span * 0.55, cy + 1), (cx + side * span * 0.35, cy + 6),
                   (cx + side * 3, cy + 4)]
            p.draw(polygon(pts), membrane, rim=0.5)
            p.fill(segment(cx + side * 2, cy - 3, tip[0], tip[1], 0.9), tone(col, 0.6))


def flame_mark(p, x, y, size=1.0):
    p.glow(x, y - 2, 7 * size, (255, 170, 70), 0.5)
    p.fill(polygon([(x - 3 * size, y), (x, y - 8 * size), (x + 3 * size, y)]) | circle(x, y - 0.5, 3 * size),
           (255, 150, 50))
    p.fill(circle(x, y - 1.2 * size, 1.4 * size), (255, 240, 180))


def frost_mark(p, x, y, size=1.0):
    p.glow(x, y, 6 * size, (190, 230, 255), 0.5)
    for a in range(3):
        ang = a * math.pi / 3
        dx, dy = math.cos(ang) * 4 * size, math.sin(ang) * 4 * size
        p.fill(segment(x - dx, y - dy, x + dx, y + dy, 0.7 * size), (226, 246, 255))


def spark_mark(p, x, y, size=1.0):
    p.glow(x, y, 7 * size, (200, 220, 255), 0.55)
    pts = [(x - 2 * size, y - 5 * size), (x + 1 * size, y - 1 * size), (x - 1 * size, y),
           (x + 2 * size, y + 5 * size), (x - 0.5 * size, y + 1 * size), (x + 1 * size, y)]
    p.fill(polygon(pts), (255, 250, 170))


def crown(p, x, y, w=10.0, col=GOLD, gem=(200, 40, 60)):
    pts = [(x - w / 2, y), (x - w / 2, y - 5), (x - w / 4, y - 2.5), (x, y - 6),
           (x + w / 4, y - 2.5), (x + w / 2, y - 5), (x + w / 2, y)]
    p.draw(polygon(pts), col, width=1.0, rim=0.7)
    p.fill(circle(x, y - 1.6, 1.1), gem)



def breathe(c, sx=1.03, sy=0.95, ax=32.0, ay=58.0):
    """The second frame of an idle creature: the picture squashed down
    and widened a little about its feet, resampled bilinearly."""
    out = Canvas(c.w, c.h)
    w, h = c.w, c.h
    for y in range(h):
        fy = ay + (y + 0.5 - ay) / sy - 0.5
        y0 = int(math.floor(fy))
        ty = fy - y0
        for x in range(w):
            fx = ax + (x + 0.5 - ax) / sx - 0.5
            x0 = int(math.floor(fx))
            tx = fx - x0
            acc_a = acc_r = acc_g = acc_b = 0.0
            for yy, wy in ((y0, 1 - ty), (y0 + 1, ty)):
                if wy <= 0 or yy < 0 or yy >= h:
                    continue
                for xx, wx in ((x0, 1 - tx), (x0 + 1, tx)):
                    if wx <= 0 or xx < 0 or xx >= w:
                        continue
                    i = yy * w + xx
                    a = c.a[i] * wx * wy
                    if a <= 0:
                        continue
                    acc_a += a
                    acc_r += c.r[i] * a
                    acc_g += c.g[i] * a
                    acc_b += c.b[i] * a
            if acc_a > 0.003:
                i = y * w + x
                out.r[i], out.g[i], out.b[i] = acc_r / acc_a, acc_g / acc_a, acc_b / acc_a
                out.a[i] = clamp(acc_a)
    return out


# --- humanoids ---------------------------------------------------------------

# The values each Look field accepts, besides a colour or None.
HAIR_STYLES = frozenset({"none", "short", "long", "braids", "wild", "bun", "topknot"})
HEADS = frozenset({"human", "orc", "kobold", "ape", "flayer", "skull", "bull", "cyclops", "ettin", "gnome",
                   "demon", "mummy", "hood", "insect", "dog", "bird", "rat"})
EARS = frozenset({"round", "point", "long", "none"})
HATS = frozenset({None, "cap", "pointed", "helmet", "horned", "winged", "crown", "hood", "mitre", "fedora",
                  "kabuto", "kop", "plume", "turban", "sunhat"})
BUILDS = frozenset({"thin", "normal", "stocky", "hulking"})
WEAPONS = frozenset({None, "sword", "axe", "staff", "spear", "club", "bow", "dagger", "mace", "katana", "pick",
                     "whip", "wand", "trident", "scythe", "lance"})
PATTERNS = frozenset({None, "flowers", "fur", "plates", "stripes", "bandage", "bones"})
HELD = frozenset({None, "camera", "symbol", "orb", "pouch", "flame"})
MARKS = frozenset({None, "flame", "frost", "spark"})
WING_KINDS = frozenset({"bat", "feather", "insect"})


def _settle(obj, kw, choices):
    """Apply keyword fields to `obj`, refusing an unknown field or a value
    its `choices` set does not allow."""
    for k, v in kw.items():
        if not hasattr(obj, k):
            raise AttributeError(k)
        if k in choices and v not in choices[k]:
            raise ValueError("%s=%r is not one of %s" % (k, v, sorted(map(str, choices[k]))))
        setattr(obj, k, v)


class Look:
    """What a humanoid wears and carries. Every field has a plain default,
    so a design names only what makes it itself."""

    CHOICES = {"hair_style": HAIR_STYLES, "head": HEADS, "ears": EARS, "hat": HATS, "build": BUILDS,
               "weapon": WEAPONS, "pattern": PATTERNS, "held": HELD, "mark": MARKS}

    def __init__(self, **kw):
        self.skin = SKIN
        self.cloth = (120, 96, 70)        # tunic
        self.legs = None                  # trousers, default darker cloth
        self.boots = LEATHER
        self.hair = (88, 58, 36)
        self.hair_style = "short"
        self.beard = None                 # colour
        self.head = "human"
        self.ears = "round"
        self.hat = None
        self.hat_col = None
        self.build = "normal"
        self.robe = False
        self.robe_col = None
        self.cloak = None                 # colour
        self.belt = None
        self.weapon = None
        self.shield = None                # colour
        self.wings = None                 # (colour, one of WING_KINDS)
        self.tail = None                  # colour
        self.horns = None                 # colour
        self.eye_glow = None              # colour
        self.eye_iris = None
        self.trim = None                  # colour of a tunic hem/collar
        self.pattern = None
        self.pattern_col = None
        self.ghostly = 0.0                # 0 solid ... 1 faint, flowing lower body
        self.mark = None
        self.tusks = False
        self.bare_chest = False
        self.shoulders = None             # pauldron colour
        self.emblem = None                # colour of a chest emblem
        self.held = None                  # in the near hand
        self.fur = None                   # body covered in fur of this colour
        _settle(self, kw, self.CHOICES)
        if self.wings is not None and self.wings[1] not in WING_KINDS:
            raise ValueError("wings kind %r is not one of %s" % (self.wings[1], sorted(WING_KINDS)))


class Frame:
    """Where a humanoid's parts sit for its build: head centre (hx, hy) and
    radius hr, shoulder line sh, hip line hip, half the torso's width."""

    BY_BUILD = {"stocky": (20, 8.5, 30, 44, 11.5), "hulking": (15, 7.5, 24, 41, 13.0),
                "thin": (13, 7.0, 23, 39, 8.0), "normal": (14, 7.5, 24, 40, 9.5)}

    def __init__(self, build):
        self.stocky = build == "stocky"
        self.hulk = build == "hulking"
        self.thin = build == "thin"
        self.hy, self.hr, self.sh, self.hip, self.half = self.BY_BUILD[build]
        self.hx = 31.0 if not self.hulk else 29.0
        self.heavy = self.stocky or self.hulk


def humanoid(p, L):
    """A standing figure facing left, about 54 px tall at scale 1, painted
    back to front."""
    f = Frame(L.build)
    p.shadow(32, 15 if not f.hulk else 19)
    _behind_body(p, L, f)
    _lower_body(p, L, f)
    _torso(p, L, f)
    near_hand, far_hand = _arms(p, L, f)
    _head(p, f.hx, f.hy, f.hr, L)
    _carried(p, L, near_hand, far_hand)


def _alpha(L):
    return 1.0 - 0.45 * L.ghostly


def _behind_body(p, L, f):
    sh, hip, half = f.sh, f.hip, f.half
    if L.wings:
        wings(p, 32, sh + 4, 26 if not f.hulk else 30, L.wings[0], L.wings[1])
    if L.tail:
        p.draw(segment(38, hip, 50, hip + 6, 2.2) | segment(50, hip + 6, 56, hip - 2, 1.6), L.tail)
        p.draw(polygon([(54, hip - 1), (59, hip - 7), (58, hip)]), tone(L.tail, 0.8), width=1.0)
    if L.cloak:
        pts = [(32 - half - 1, sh - 1), (32 + half + 1, sh - 1), (32 + half + 7, 56), (32 - half - 7, 56)]
        p.draw(polygon(pts), L.cloak, rim=0.4)
    if L.weapon == "bow":
        _quiver(p, sh, hip)


def _quiver(p, sh, hip):
    p.draw(segment(44, sh + 2, 52, hip + 6, 2.0), LEATHER)
    p.draw(box(44, sh - 6, 50, sh + 8, 1.5), LEATHER)
    for k in range(3):
        p.fill(segment(45 + k * 2, sh - 6, 45 + k * 2, sh - 10, 0.6), (220, 210, 190))


def _lower_body(p, L, f):
    """Legs, or a robe, or a fading wisp for a ghostly figure."""
    sh, hip, half = f.sh, f.hip, f.half
    cloth = L.cloth
    if L.ghostly >= 0.5:
        pts = [(32 - half, sh + 2), (32 + half, sh + 2), (32 + half + 4, 50), (38, 46), (34, 56),
               (29, 47), (24, 54), (32 - half - 3, 48)]
        p.draw(polygon(pts), L.robe_col or cloth, alpha=_alpha(L), rim=0.4)
    elif L.robe:
        rc = L.robe_col or cloth
        p.draw(polygon([(32 - half, sh + 2), (32 + half, sh + 2), (32 + half + 5, 56), (32 - half - 5, 56)]),
               rc, rim=0.5)
        p.fill(segment(32, hip, 32, 55, 0.5), tone(rc, 0.75) + (0.7,))
        p.fill(box(32 - half - 5, 54, 32 + half + 5, 56.5), tone(rc, 0.7))
    else:
        legs = L.legs or tone(cloth, 0.7)
        lw = 3.2 if not f.heavy else 4.2
        for lx, fx in ((32 - half * 0.45, 32 - half * 0.55 - 1), (32 + half * 0.45, 32 + half * 0.5)):
            p.draw(segment(lx, hip, fx, 53, lw), legs)
            p.draw(ellipse(fx - 1.2, 55, lw + 1.6, 2.6), L.boots, width=1.0)


def _torso(p, L, f):
    sh, hip, half = f.sh, f.hip, f.half
    cloth = L.cloth
    tor = box(32 - half, sh, 32 + half, hip + 1, 4 if not f.hulk else 6)
    body = (L.fur or L.skin) if L.bare_chest else cloth
    if not L.robe or L.ghostly >= 0.5:
        p.draw(tor, body, alpha=_alpha(L), rim=0.6)
    else:
        p.draw(tor, L.robe_col or cloth, rim=0.6)
    if L.pattern:
        _pattern(p, tor, L)
    if L.trim:
        p.fill(box(32 - half, hip - 2, 32 + half, hip + 1, 1), L.trim)
        p.fill(segment(32 - 3, sh + 0.5, 32 + 3, sh + 0.5, 1.0), L.trim)
    if L.belt:
        p.fill(box(32 - half, hip - 4, 32 + half, hip - 1.5), L.belt)
        p.fill(box(30.5, hip - 4.3, 33.5, hip - 1.2, 0.5), GOLD)
    if L.emblem:
        p.draw(circle(32, sh + 7, 2.6), L.emblem, width=0.8)
    if L.shoulders:
        for sx in (32 - half, 32 + half):
            p.draw(ellipse(sx, sh + 1.5, 4.2, 3.2), L.shoulders, rim=0.8)


def _arms(p, L, f):
    """Both arms; gives (near hand, far hand). The far hand, on the image's
    right, holds the weapon so the blade reads against the background; the
    near one holds the shield or a carried thing."""
    sh, half = f.sh, f.half
    skin = L.fur or L.skin
    aw = 2.8 if not f.heavy else 3.8
    reach = 15 if not f.hulk else 20
    arm_col = skin if (L.bare_chest or L.fur) else L.cloth
    near_hand = (32 - half - 3, sh + reach)
    far_hand = (32 + half + 4, sh + reach - 1)
    for (sx, (hx2, hy2)) in ((32 - half + 1, near_hand), (32 + half - 1, far_hand)):
        p.draw(segment(sx, sh + 2, hx2, hy2, aw), arm_col, alpha=_alpha(L))
        p.draw(circle(hx2, hy2 + 0.5, aw * 0.85), skin if not L.fur else L.fur, alpha=_alpha(L), width=1.0)
    return near_hand, far_hand


def _carried(p, L, near_hand, far_hand):
    if L.weapon:
        _weapon(p, L.weapon, far_hand)
    if L.shield:
        sx, sy = near_hand
        sh_shape = polygon([(sx - 7, sy - 9), (sx + 5, sy - 9), (sx + 5, sy - 1), (sx - 1, sy + 6), (sx - 7, sy - 1)])
        p.draw(sh_shape, L.shield, rim=0.7)
        p.fill(segment(sx - 1, sy - 8, sx - 1, sy + 4, 0.9), tone(L.shield, 1.35))
    if L.held:
        _held(p, L.held, near_hand)
    if L.mark == "flame":
        flame_mark(p, far_hand[0] + 1, far_hand[1] - 2, 0.8)
    elif L.mark == "frost":
        frost_mark(p, far_hand[0], far_hand[1] - 4, 0.9)
    elif L.mark == "spark":
        spark_mark(p, far_hand[0] + 1, far_hand[1] - 5, 0.9)


def _pattern(p, tor, L):
    pc = L.pattern_col or tone(L.cloth, 0.7)
    x0, y0, x1, y1 = tor.box
    if L.pattern == "flowers":
        for k, (x, y) in enumerate(((x0 + 3, y0 + 4), (x1 - 4, y0 + 7), (x0 + 6, y1 - 5), (x1 - 3, y1 - 3))):
            p.fill(star(x, y, 2.6, 1.2, 5, k * 0.3) & tor, pc)
            p.fill(circle(x, y, 0.8) & tor, (250, 230, 90))
    elif L.pattern == "stripes":
        for k in range(4):
            y = y0 + 3 + k * (y1 - y0 - 4) / 4.0
            p.fill(box(x0, y, x1, y + 1.6) & tor, pc)
    elif L.pattern == "plates":
        for k in range(3):
            y = y0 + 3 + k * 5
            p.fill(box(x0 + 1, y, x1 - 1, y + 0.9) & tor, tone(L.cloth, 0.6))
        p.fill(box(x0 + 2, y0 + 1, x0 + 4, y1 - 2, 1) & tor, tone(L.cloth, 1.5) + (0.6,))
    elif L.pattern == "fur":
        for k in range(5):
            x = x0 + 2 + k * (x1 - x0 - 3) / 4.0
            p.fill(polygon([(x - 1.5, y1 - 1), (x, y1 + 2.5), (x + 1.5, y1 - 1)]), pc)
        p.fill(segment(x0, y0 + 2, x1, y1 - 4, 2.2) & tor, pc)
    elif L.pattern == "bandage":
        for k in range(5):
            y = y0 + 2 + k * 3.6
            p.fill(segment(x0, y, x1, y + 2.2, 0.7) & tor, tone(L.cloth, 0.72))
    elif L.pattern == "bones":
        p.fill(segment((x0 + x1) / 2, y0 + 1, (x0 + x1) / 2, y1 - 1, 1.0), BONE)
        for k in range(3):
            y = y0 + 4 + k * 4
            p.fill(segment(x0 + 2, y + 1, x1 - 2, y + 1, 0.8), BONE)


def _head(p, hx, hy, hr, L):
    skin = L.fur or L.skin
    head = L.head
    alpha = 1.0 - 0.45 * L.ghostly
    _hair_behind(p, hx, hy, hr, L)
    if L.ears == "long" and head not in ("hood",):
        for side in (-1, 1):
            p.draw(polygon([(hx + side * (hr - 1), hy - 1), (hx + side * (hr + 7), hy - 7),
                            (hx + side * (hr - 0.5), hy + 3)]), skin)
    if head == "ettin":
        for dx in (-5.5, 5.5):
            _face(p, hx + dx, hy + 1, hr * 0.8, L, "human")
        return
    if head == "hood":
        hc = L.hat_col or L.cloak or L.cloth
        p.draw(circle(hx, hy, hr + 1.6) | polygon([(hx - hr - 1, hy), (hx, hy - hr - 6), (hx + hr + 1, hy)]),
               hc, alpha=alpha)
        p.fill(ellipse(hx - 1, hy + 1, hr * 0.7, hr * 0.75), (14, 10, 16, alpha))
        eyes(p, hx - 3.5, hy + 0.5, 4.5, 1.1, glow_col=L.eye_glow or (240, 60, 40))
        return
    _face(p, hx, hy, hr, L, head)
    if L.ears == "point":
        for side in (-1, 1):
            p.draw(polygon([(hx + side * (hr - 1), hy - 1), (hx + side * (hr + 3.5), hy - 5),
                            (hx + side * (hr - 0.5), hy + 2.5)]), skin, width=1.0)
    elif L.ears == "round" and head in ("human", "orc", "ape") and L.hair_style != "long":
        p.draw(circle(hx + hr - 0.5, hy + 1, 1.8), skin, width=0.9)
    _hair_on_top(p, hx, hy, hr, L)
    if L.beard:
        p.draw(polygon([(hx - hr + 2, hy + 3.4), (hx - 4.5, hy + 5.4), (hx + 1.5, hy + 5.4), (hx + hr - 1, hy + 2.4),
                        (hx + hr - 2, hy + hr), (hx + 1, hy + hr + 6), (hx - 3.5, hy + hr + 5)]), L.beard, width=1.0)
    if L.horns:
        horns(p, hx, hy - hr + 2, L.horns, 0.9 * hr / 7.5, curl=head == "bull")
    _hat(p, hx, hy, hr, L)


# Hats that cover the hair: none shows from under them.
HAIR_HIDING_HATS = frozenset({"helmet", "kabuto", "hood", "kop", "mitre", "turban", "pointed"})


def _hair_behind(p, hx, hy, hr, L):
    """Long hair, braids and a wild mane fall behind the head, so they are
    painted before it."""
    hair = L.hair
    if L.hair_style not in ("long", "braids", "wild") or L.hat in ("helmet", "kabuto"):
        return
    if L.hair_style == "long":
        p.draw(box(hx - 1, hy - 3, hx + hr + 1.5, hy + hr + 6, 3.5), hair)
    elif L.hair_style == "braids":
        for bx in (hx - hr + 1, hx + hr - 1):
            p.draw(segment(bx, hy + 2, bx, hy + hr + 9, 2.0), hair)
            p.fill(circle(bx, hy + hr + 9.5, 1.4), (200, 60, 50))
    else:
        p.draw(star(hx, hy - 1, hr + 5, hr + 1.5, 9, 0.2), hair)


def _hair_on_top(p, hx, hy, hr, L):
    hair = L.hair
    if L.hat in HAIR_HIDING_HATS:
        return
    if L.hair_style in ("short", "long", "braids", "bun", "topknot"):
        p.draw(ellipse(hx + 0.5, hy - hr * 0.55, hr * 1.02, hr * 0.62)
               - ellipse(hx - 2, hy + 1.5, hr * 0.85, hr * 0.55), hair, width=1.0)
        if L.hair_style == "bun":
            p.draw(circle(hx + 3, hy - hr - 1.5, 3), hair, width=1.0)
        if L.hair_style == "topknot":
            p.draw(segment(hx + 1, hy - hr, hx + 2, hy - hr - 4, 1.6), hair, width=1.0)
    elif L.hair_style == "wild":
        p.draw(star(hx + 0.5, hy - hr * 0.5, hr * 1.05, hr * 0.6, 7, 0.4)
               - ellipse(hx - 2, hy + 1.5, hr * 0.85, hr * 0.55), hair, width=1.0)


def _face(p, hx, hy, hr, L, head):
    skin = L.fur or L.skin
    alpha = 1.0 - 0.45 * L.ghostly
    glow_col = L.eye_glow
    if head in ("human", "orc", "demon", "gnome", "mummy", "cyclops", "bull", "ape", "insect",
                "flayer", "skull", "dog", "bird", "rat", "kobold"):
        if head == "skull":
            p.draw(circle(hx, hy - 0.5, hr) | box(hx - hr * 0.6, hy + 2, hx + hr * 0.6, hy + hr + 1, 2),
                   BONE, alpha=alpha)
            p.fill(circle(hx - 3, hy, 2.1), (20, 14, 18))
            p.fill(circle(hx + 2.5, hy, 2.1), (20, 14, 18))
            p.fill(polygon([(hx - 0.8, hy + 2), (hx, hy + 4), (hx + 0.8, hy + 2)]), (30, 24, 26))
            for k in range(4):
                p.fill(segment(hx - 3 + k * 2, hy + hr - 1.5, hx - 3 + k * 2, hy + hr + 0.5, 0.35), (60, 50, 50))
            if glow_col:
                eyes(p, hx - 3, hy, 5.5, 0.9, glow_col=glow_col)
            return
        if head in ("dog", "rat", "kobold"):
            snout = 6 if head != "rat" else 7
            p.draw(circle(hx, hy, hr) | ellipse(hx - hr - snout * 0.4, hy + 2.5, snout, 3.3), skin, alpha=alpha)
            p.fill(circle(hx - hr - snout + 0.8, hy + 1.6, 1.5), (30, 22, 24))
            for side in (-1, 1):
                p.draw(polygon([(hx + side * 3 - 2, hy - hr + 2), (hx + side * 4.5, hy - hr - 5),
                                (hx + side * 3 + 3, hy - hr + 2)]), skin, width=1.0)
            eye(p, hx - 3.5, hy - 1, 1.3, glow_col=glow_col)
            if head == "kobold":
                horns(p, hx, hy - hr + 3, BONE, 0.45, gap=8)
            return
        if head == "bird":
            p.draw(circle(hx, hy, hr), skin, alpha=alpha)
            p.draw(polygon([(hx - hr + 1, hy - 1), (hx - hr - 7, hy + 3), (hx - hr + 1, hy + 4)]), (226, 176, 60))
            eye(p, hx - 3, hy - 1.5, 1.4, glow_col=glow_col)
            return
        face = circle(hx, hy, hr)
        if head == "ape":
            face = face | ellipse(hx - 1.5, hy + 3.5, hr * 0.75, hr * 0.55)
        if head == "bull":
            face = face | ellipse(hx - 3, hy + 3, hr * 0.8, hr * 0.6)
        p.draw(face, skin, alpha=alpha, rim=0.6)
        if head == "mummy":
            for k in range(4):
                y = hy - hr + 3 + k * 3.4
                p.fill(segment(hx - hr, y, hx + hr, y + 1.6, 0.6) & face, tone(skin, 0.72))
        if head == "ape":
            p.fill(ellipse(hx - 1.5, hy + 3.5, hr * 0.6, hr * 0.42), tone(skin, 1.25))
        if head == "bull":
            p.fill(circle(hx - 6, hy + 3.5, 0.8), EYE)
            p.fill(circle(hx - 3, hy + 4.2, 0.8), EYE)
        if head == "flayer":
            for k in range(4):
                tx = hx - 4.5 + k * 2.5
                p.draw(segment(tx, hy + 3, tx - 1 + (k % 2) * 2, hy + hr + 7, 1.2), tone(skin, 0.85), width=0.8)
        if head == "insect":
            for side in (-1, 1):
                p.draw(polygon([(hx + side * 2, hy + 4), (hx + side * 5, hy + hr + 4), (hx + side * 0.5, hy + hr + 1)]),
                       BONE, width=0.8)
            for k, (ex, ey) in enumerate(((hx - 4, hy - 1), (hx + 2.5, hy - 1), (hx - 1, hy - 4.5), (hx - 1, hy + 2))):
                eye(p, ex, ey, 1.4 if k < 2 else 1.0, glow_col=glow_col)
            return
        if head == "cyclops":
            eye(p, hx - 1.5, hy - 1, 2.6, iris=(140, 60, 40), glow_col=glow_col)
        else:
            if glow_col:
                eyes(p, hx - 4, hy - 0.5, 4.8, 1.1, glow_col=glow_col)
            else:
                eyes(p, hx - 4, hy - 0.5, 4.8, 1.1 if hr < 8 else 1.25, iris=L.eye_iris)
            if head not in ("ape", "bull", "mummy", "flayer"):
                p.fill(segment(hx - 2.5, hy + 4, hx + 0.5, hy + 4.3, 0.55), tone(skin, 0.55))
        if head in ("orc",) or L.tusks:
            for tx in (hx - 3.5, hx + 1.5):
                p.fill(polygon([(tx - 0.8, hy + 4), (tx, hy + 1.5), (tx + 0.8, hy + 4)]), BONE)
        if head == "gnome":
            p.draw(circle(hx - 3, hy + 1.5, 2.2), tone(skin, 1.1), width=0.8)
        return
    p.draw(circle(hx, hy, hr), skin, alpha=alpha)


def _hat(p, hx, hy, hr, L):
    hc = L.hat_col or L.cloth
    hat = L.hat
    if hat is None:
        return
    top = hy - hr
    if hat == "cap":
        p.draw(ellipse(hx, top + 3, hr + 1, hr * 0.55) - box(0, top + 4, 64, 64), hc, width=1.0)
    elif hat == "pointed":
        p.draw(polygon([(hx - hr - 4, top + 5), (hx + hr + 4, top + 5), (hx + 6, top - 8), (hx + 10, top - 12),
                        (hx + 2, top - 6)]), hc, rim=0.6)
        p.draw(ellipse(hx, top + 5, hr + 5, 2.2), hc, width=1.0)
        if L.pattern_col and L.pattern != "flowers":
            p.fill(star(hx + 1, top - 1, 2.4, 1.0, 5), L.pattern_col)
    elif hat in ("helmet", "horned", "winged", "plume", "kop"):
        col = hc if hat == "kop" else (L.hat_col or STEEL)
        dome = (ellipse(hx, top + hr * 0.62, hr + 1.4, hr * 0.85) - box(0, top + hr * 0.62, 64, 64))
        if hat == "kop":
            dome = ellipse(hx, top + 1, hr * 0.8, hr * 0.9) - box(0, top + 4, 64, 64)
            p.draw(dome, col, rim=0.6)
            p.draw(ellipse(hx, top + 4, hr + 3, 1.8), col, width=1.0)
            p.draw(star(hx, top - 2, 2.2, 1.0, 6), GOLD, width=0.8)
            return
        p.draw(dome, col, rim=0.8)
        p.fill(box(hx - hr - 1.4, top + hr * 0.42, hx + hr + 1.4, top + hr * 0.62), tone(col, 0.7))
        if hat == "horned":
            horns(p, hx, top + 4, BONE, 0.9, gap=hr * 2)
        elif hat == "winged":
            for side in (-1, 1):
                bx = hx + side * (hr + 0.5)
                p.draw(polygon([(bx, top + 4), (bx + side * 7, top - 4), (bx + side * 5, top + 1),
                                (bx + side * 7, top + 1), (bx + side * 1, top + 6)]), WHITE, width=0.9)
        elif hat == "plume":
            p.draw(segment(hx + 1, top - 1, hx + 6, top - 7, 2.0) | circle(hx + 7, top - 7, 2.4),
                   L.pattern_col or (200, 40, 40), width=0.9)
    elif hat == "kabuto":
        col = L.hat_col or (60, 50, 60)
        p.draw(ellipse(hx, top + 4, hr + 2, hr * 0.8) - box(0, top + 5, 64, 64), col, rim=0.8)
        p.draw(polygon([(hx - hr - 4, top + 5), (hx + hr + 4, top + 5), (hx + hr + 2, top + 8),
                        (hx - hr - 2, top + 8)]), col, width=0.9)
        p.draw(polygon([(hx - 5, top + 2), (hx - 8, top - 6), (hx, top + 1), (hx + 8, top - 6), (hx + 5, top + 2)]),
               GOLD, width=0.8)
    elif hat == "crown":
        crown(p, hx, top + 2.5, hr * 1.6)
    elif hat == "hood":
        p.draw(circle(hx, hy - 1, hr + 1.8) - ellipse(hx - 2, hy + 1.5, hr * 0.85, hr * 0.8)
               | polygon([(hx + hr - 2, hy - hr), (hx + hr + 6, hy + 2), (hx + hr, hy + 4)]), hc, rim=0.6)
    elif hat == "mitre":
        p.draw(polygon([(hx - hr + 1, top + 4), (hx - hr + 2, top - 6), (hx, top - 11), (hx + hr - 2, top - 6),
                        (hx + hr - 1, top + 4)]), hc, rim=0.6)
        p.fill(segment(hx, top - 9, hx, top + 3, 0.8), GOLD)
        p.fill(segment(hx - 3, top - 4, hx + 3, top - 4, 0.8), GOLD)
    elif hat == "fedora":
        p.draw(ellipse(hx, top + 4, hr + 6, 2.2), hc, width=1.0)
        p.draw(box(hx - hr + 1, top - 3, hx + hr - 1, top + 4, 3), hc, rim=0.6)
        p.fill(box(hx - hr + 1, top + 1.2, hx + hr - 1, top + 3), (60, 40, 30))
    elif hat == "sunhat":
        p.draw(ellipse(hx, top + 4, hr + 8, 3), hc, width=1.0)
        p.draw(ellipse(hx, top + 1, hr - 0.5, 4.5) - box(0, top + 3.5, 64, 64), hc, rim=0.6)
        p.fill(box(hx - hr + 0.5, top + 1.5, hx + hr - 0.5, top + 3.3), (210, 70, 60))
    elif hat == "turban":
        p.draw(ellipse(hx, top + 2, hr + 2, hr * 0.7), hc, rim=0.6)
        p.fill(circle(hx - 2, top + 2.5, 1.5), (60, 160, 120))


def _weapon(p, weapon, hand):
    x, y = hand
    if weapon in ("sword", "katana"):
        tip = (x + 4, y - 26) if weapon == "sword" else (x + 8, y - 25)
        p.draw(segment(x + 0.5, y - 2, tip[0], tip[1], 1.4), STEEL, rim=0.8, width=1.0)
        p.fill(segment(x + 0.5, y - 3, tip[0] - 0.4, tip[1] + 1, 0.4), (245, 248, 255))
        guard = (x - 3.5, y - 2.5, x + 4.5, y - 1) if weapon == "sword" else (x - 1.5, y - 3, x + 2.5, y - 1)
        p.draw(box(*guard, r=0.6), GOLD if weapon == "sword" else (40, 36, 40), width=0.8)
    elif weapon == "dagger":
        p.draw(polygon([(x - 0.8, y - 2), (x + 0.8, y - 2), (x + 2.5, y - 12)]), STEEL, width=0.9)
        p.draw(box(x - 2.5, y - 2.5, x + 2.5, y - 1, 0.5), GOLD, width=0.7)
    elif weapon == "axe":
        p.draw(segment(x - 1, y + 5, x + 3, y - 22, 1.3), WOOD, width=1.0)
        p.draw(polygon([(x + 2.5, y - 20), (x + 11, y - 25), (x + 12, y - 13), (x + 2, y - 15)]), STEEL, rim=0.8)
    elif weapon in ("staff", "wand"):
        top = y - 26 if weapon == "staff" else y - 10
        p.draw(segment(x, y + (8 if weapon == "staff" else 1), x + 2, top, 1.3 if weapon == "staff" else 0.9),
               WOOD if weapon == "staff" else (60, 50, 70), width=1.0)
        p.glow(x + 2, top - 1, 6, (150, 200, 255), 0.65)
        p.fill(circle(x + 2, top - 1, 1.8), (220, 240, 255))
    elif weapon in ("spear", "trident", "lance", "scythe"):
        p.draw(segment(x - 1, y + 7, x + 3, y - 26, 1.0), WOOD, width=1.0)
        if weapon == "spear":
            p.draw(polygon([(x + 1.5, y - 25), (x + 3.5, y - 33), (x + 5, y - 25)]), STEEL, width=0.9)
        elif weapon == "trident":
            for dx in (-2.5, 0.5, 3.5):
                p.draw(segment(x + 3 + dx, y - 25, x + 3 + dx, y - 31, 0.7), GOLD, width=0.7)
            p.draw(segment(x + 0.5, y - 25, x + 6.5, y - 25, 0.8), GOLD, width=0.7)
        elif weapon == "lance":
            p.draw(polygon([(x - 2, y - 4), (x + 6, y - 4), (x + 3.5, y - 34)]), STEEL, rim=0.8)
        else:
            p.draw(polygon([(x + 3, y - 26), (x - 12, y - 24), (x - 14, y - 20), (x + 1, y - 23)]), STEEL)
    elif weapon == "club":
        p.draw(segment(x, y + 2, x + 4, y - 16, 1.6) | circle(x + 4.5, y - 17, 3.6), WOOD, rim=0.6)
    elif weapon == "mace":
        p.draw(segment(x, y + 3, x + 2, y - 13, 1.1), WOOD, width=1.0)
        p.draw(star(x + 2.5, y - 15, 4.6, 3.0, 8), STEEL, rim=0.8, width=1.0)
    elif weapon == "pick":
        p.draw(segment(x - 1, y + 5, x + 3, y - 18, 1.2), WOOD, width=1.0)
        p.draw(polygon([(x - 7, y - 15), (x + 3, y - 20), (x + 12, y - 15), (x + 3, y - 18)]), STEEL, width=1.0)
    elif weapon == "whip":
        p.draw(segment(x, y + 2, x + 2, y - 6, 1.1), LEATHER, width=0.8)
        p.fill(segment(x + 2, y - 6, x + 9, y - 2, 0.6) | segment(x + 9, y - 2, x + 10, y + 8, 0.5), LEATHER)
    elif weapon == "bow":
        p.draw(ring(x - 10, y - 6, 12, 0.9) & box(x - 1, y - 20, x + 3, y + 8), WOOD, width=0.8)
        p.fill(segment(x - 0.5, y - 17, x - 0.5, y + 5, 0.3), (230, 226, 210))


def _held(p, what, hand):
    x, y = hand
    if what == "camera":
        p.draw(box(x - 6, y - 4, x + 2, y + 2, 1), (40, 40, 44), width=1.0)
        p.fill(circle(x - 2, y - 1, 2.0), (120, 150, 190))
        p.fill(circle(x - 2.6, y - 1.6, 0.7), (230, 240, 255))
    elif what == "symbol":
        p.draw(segment(x - 1, y - 7, x - 1, y + 1, 0.9) | segment(x - 4, y - 4, x + 2, y - 4, 0.9), GOLD, width=0.8)
    elif what == "orb":
        p.glow(x - 1, y - 3, 7, (180, 220, 255), 0.6)
        p.fill(circle(x - 1, y - 3, 2.8), (170, 210, 250))
    elif what == "pouch":
        p.draw(ellipse(x - 1, y + 3, 3.4, 3.8), LEATHER, width=0.9)
    elif what == "flame":
        flame_mark(p, x - 1, y - 2, 0.8)


# --- four-legged animals -----------------------------------------------------

BEAST_EARS = frozenset({"point", "round", "long", "none", "tufts"})
TAILS = frozenset({"thin", "bushy", "long", "stub", "tuft", "none", "plume"})
BEAST_HORNS = frozenset({None, "one", "two", "curl", "antlers", "nose"})
COAT_MARKS = frozenset({None, "spots", "stripes", "rosettes"})


class Beast:
    """A four-legged animal's body and features, facing left."""

    CHOICES = {"ears": BEAST_EARS, "tail": TAILS, "horns": BEAST_HORNS, "marks": COAT_MARKS,
               "mark": MARKS | {"foam"}}

    def __init__(self, **kw):
        self.col = (138, 94, 52)
        self.belly = None
        self.length = 19.0       # half body length
        self.height = 9.0        # half body height
        self.body_y = 38.0
        self.leg = 13.0          # leg length below the body centre line
        self.leg_w = 2.4
        self.head_r = 7.0
        self.snout = 6.0
        self.snout_w = 3.6
        self.neck = 0.0          # how far the head rises above the body
        self.ears = "point"
        self.tail = "thin"
        self.horns = None
        self.horn_col = BONE
        self.tusks = False
        self.trunk = False
        self.mane = None
        self.marks = None        # pattern on the coat
        self.mark_col = None
        self.hooves = None
        self.eye_glow = None
        self.mark = None         # attack mark at the muzzle
        self.tentacles = None    # colour of two tentacles from the back
        self.extra_eyes = 0
        self.teeth = False
        self.wings = None
        _settle(self, kw, self.CHOICES)


class _Stance:
    """Where a beast's body, legs and head sit."""

    def __init__(self, B):
        self.cx, self.cy = 34.0, B.body_y
        self.L, self.H = B.length, B.height
        self.body = ellipse(self.cx, self.cy, self.L, self.H)
        self.feet_y = min(57.0, self.cy + B.leg + 4)
        self.legs = [(self.cx - self.L * 0.6, self.cx - self.L * 0.7 - 1),
                     (self.cx + self.L * 0.55, self.cx + self.L * 0.6 + 1)]
        self.hr = B.head_r
        self.hx = self.cx - self.L - B.head_r * 0.25
        self.hy = self.cy - self.H * 0.6 - B.neck
        self.nose_x = self.hx - self.hr * 0.8 - B.snout * 1.3


def beast(p, B):
    """A four-legged animal facing left, painted back to front: the far
    legs darker behind the body, the near legs over it."""
    s = _Stance(B)
    p.shadow(s.cx, s.L + 4)
    for lx, fx in s.legs:
        p.draw(segment(lx + 3, s.cy, fx + 3, s.feet_y - 1, B.leg_w), tone(B.col, 0.72))
    if B.wings:
        wings(p, s.cx + 2, s.cy - s.H, 22, B.wings[0], B.wings[1])
    _beast_tail(p, B, s)
    _beast_body(p, B, s)
    _beast_near_legs(p, B, s)
    _beast_head(p, B, s)
    _beast_ears(p, B, s)
    _beast_horns(p, B, s)
    if B.tentacles:
        _beast_tentacles(p, B, s)
    eye(p, s.hx - s.hr * 0.35, s.hy - s.hr * 0.2, 1.35 + s.hr * 0.04, glow_col=B.eye_glow)
    for k in range(B.extra_eyes):
        eye(p, s.hx + 2.2 + k * 2.4, s.hy - s.hr * 0.25 - (k % 2) * 1.5, 1.0, glow_col=B.eye_glow)
    _beast_mark(p, B, s)


def _beast_tail(p, B, s):
    col = B.col
    tx, ty = s.cx + s.L - 1, s.cy - s.H * 0.3
    if B.tail == "thin":
        p.draw(segment(tx, ty, tx + 8, ty - 7, 1.1) | segment(tx + 8, ty - 7, tx + 11, ty - 10, 0.9), col, width=1.0)
    elif B.tail == "long":
        p.draw(segment(tx, ty + 2, tx + 9, ty + 7, 1.6) | segment(tx + 9, ty + 7, tx + 14, ty + 2, 1.1), col, width=1.0)
    elif B.tail == "bushy":
        p.draw(ellipse(tx + 7, ty - 3, 7, 3.6), col, rim=0.5)
        p.fill(ellipse(tx + 11.5, ty - 4.5, 2.6, 2.0), tone(B.belly or WHITE, 1.0))
    elif B.tail == "tuft":
        p.draw(segment(tx, ty, tx + 7, ty + 9, 0.9), col, width=0.9)
        p.draw(ellipse(tx + 7.5, ty + 11, 2.0, 3.0), tone(col, 0.6), width=0.9)
    elif B.tail == "plume":
        p.draw(polygon([(tx - 1, ty - 2), (tx + 9, ty - 1), (tx + 12, ty + 14), (tx + 4, ty + 8)]),
               B.mane or tone(col, 0.7), rim=0.4)
    elif B.tail == "stub":
        p.draw(circle(tx + 1.5, ty - 1, 2.5), col, width=1.0)


def _beast_body(p, B, s):
    cx, cy, L, H = s.cx, s.cy, s.L, s.H
    p.draw(s.body, B.col, rim=0.6)
    if B.belly:
        p.fill(ellipse(cx - 1, cy + H * 0.55, L * 0.75, H * 0.38) & s.body, B.belly)
    if B.marks:
        _beast_marks(p, s.body, cx, cy, L, H, B)
    if B.mane:
        p.draw(polygon([(cx - L + 2, cy - H + 1), (cx - L * 0.2, cy - H - 1), (cx - L * 0.1, cy - H + 4),
                        (cx - L + 4, cy + 3)]), B.mane, width=1.0)


def _beast_near_legs(p, B, s):
    for lx, fx in s.legs:
        p.draw(segment(lx, s.cy + 1, fx, s.feet_y, B.leg_w + 0.3), B.col)
        if B.hooves:
            p.draw(box(fx - B.leg_w - 0.4, s.feet_y - 1, fx + B.leg_w + 0.4, s.feet_y + 1.6, 0.6), B.hooves, width=0.8)
        else:
            p.draw(ellipse(fx - 1, s.feet_y + 0.5, B.leg_w + 1.0, 1.6), tone(B.col, 0.85), width=0.8)


def _beast_head(p, B, s):
    """Neck, head and muzzle at the front (left), with teeth and tusks."""
    hx, hy, hr, col = s.hx, s.hy, s.hr, B.col
    if B.neck:
        p.draw(segment(s.cx - s.L * 0.65, s.cy - 2, hx + 2, hy + 2, B.head_r * 0.6), col)
    head = circle(hx, hy, hr) | ellipse(hx - hr * 0.8 - B.snout * 0.35, hy + hr * 0.3, B.snout, B.snout_w)
    if B.trunk:
        head = head | segment(hx - hr - 2, hy + 3, hx - hr - 4, hy + hr + 9, 2.0)
    p.draw(head, col, rim=0.6)
    if B.mane:
        p.fill(ellipse(hx + hr * 0.6, hy - 1, hr * 0.6, hr * 1.0) & circle(hx, hy, hr + 0.5), B.mane)
    nose_x = s.nose_x
    p.fill(circle(nose_x + 1.2, hy + hr * 0.15, 1.3 + B.snout_w * 0.12), (34, 24, 26))
    if B.teeth:
        for k in range(3):
            tx2 = nose_x + 3 + k * 2.2
            p.fill(polygon([(tx2 - 0.7, hy + hr * 0.3 + 2), (tx2, hy + hr * 0.3 + 4.2), (tx2 + 0.7, hy + hr * 0.3 + 2)]),
                   BONE)
    if B.tusks:
        p.draw(polygon([(hx - hr, hy + 3), (hx - hr - 7, hy + 1), (hx - hr - 1, hy + 5)]), BONE, width=0.8)


def _beast_ears(p, B, s):
    hx, hy, hr, col = s.hx, s.hy, s.hr, B.col
    if B.ears == "point":
        p.draw(polygon([(hx - 1, hy - hr + 2), (hx + 1.5, hy - hr - 5), (hx + 4.5, hy - hr + 3)]), col, width=1.0)
    elif B.ears == "round":
        p.draw(circle(hx + 2.5, hy - hr + 1, 2.6), col, width=1.0)
    elif B.ears == "long":
        p.draw(ellipse(hx + 4, hy - 1, 2.2, 5.5), tone(col, 0.9), width=1.0)
    elif B.ears == "tufts":
        p.draw(polygon([(hx - 1, hy - hr + 2), (hx + 1.5, hy - hr - 7), (hx + 4.5, hy - hr + 3)]), col, width=1.0)
        p.fill(segment(hx + 1.5, hy - hr - 7, hx + 1.5, hy - hr - 10, 0.6), (30, 24, 24))


def _beast_horns(p, B, s):
    hx, hy, hr = s.hx, s.hy, s.hr
    if B.horns == "one":
        p.draw(polygon([(hx - 2.5, hy - hr + 2), (hx - 7, hy - hr - 12), (hx + 0.5, hy - hr + 1.5)]), B.horn_col, rim=0.8)
        for k in range(3):
            yy = hy - hr - 1 - k * 3.2
            p.fill(segment(hx - 2.8 - k * 1.2, yy, hx - 0.8 - k * 1.2, yy - 0.8, 0.35), tone(B.horn_col, 0.7))
    elif B.horns == "two":
        for dx in (-2.5, 2.5):
            p.draw(polygon([(hx + dx - 1.4, hy - hr + 2), (hx + dx - 3, hy - hr - 6), (hx + dx + 1.4, hy - hr + 2)]),
                   B.horn_col, width=1.0)
    elif B.horns == "curl":
        p.draw(ring(hx + 2, hy - 2, 4.5, 1.6) & box(hx - 4, hy - 9, hx + 8, hy + 2), B.horn_col, width=1.0)
    elif B.horns == "antlers":
        p.draw(polyline([(hx, hy - hr + 1), (hx + 2, hy - hr - 6), (hx + 6, hy - hr - 9)], 0.9)
               | segment(hx + 2, hy - hr - 6, hx - 2, hy - hr - 9, 0.8), B.horn_col, width=0.8)
    elif B.horns == "nose":
        nose_x = s.nose_x
        p.draw(polygon([(nose_x + 2, hy - 1), (nose_x - 1, hy - 9), (nose_x + 5.5, hy - 2)]), B.horn_col, width=0.9)


def _beast_tentacles(p, B, s):
    cx, cy, H = s.cx, s.cy, s.H
    for side in (-1, 1):
        p.draw(polyline([(cx - 4, cy - H + 1), (cx - 2 + side * 4, cy - H - 10), (cx + 6 + side * 6, cy - H - 13)], 1.1),
               B.tentacles, width=0.8)
        p.fill(circle(cx + 6 + side * 6, cy - H - 13, 2.0), B.tentacles)


def _beast_mark(p, B, s):
    if B.mark == "flame":
        flame_mark(p, s.nose_x - 1, s.hy + 4, 0.8)
    elif B.mark == "frost":
        frost_mark(p, s.nose_x - 1, s.hy + 4, 0.8)
    elif B.mark == "spark":
        spark_mark(p, s.nose_x - 1, s.hy + 2, 0.8)
    elif B.mark == "foam":
        for k, (dx, dy, r) in enumerate(((0.5, 3.5, 1.6), (2.6, 4.6, 1.3), (-1.0, 5.4, 1.1), (1.4, 6.6, 0.9))):
            p.fill(circle(s.nose_x + dx, s.hy + dy, r), (250, 250, 244, 0.95))


def _beast_marks(p, body, cx, cy, L, H, B):
    mc = B.mark_col or tone(B.col, 0.55)
    if B.marks == "stripes":
        for k in range(5):
            x = cx - L * 0.6 + k * L * 0.32
            p.fill(polygon([(x - 1, cy - H), (x + 1.5, cy - H), (x + 0.5, cy + 2), (x - 1.5, cy + 1)]) & body, mc)
    elif B.marks in ("spots", "rosettes"):
        for k, (dx, dy) in enumerate(((-0.55, -0.3), (-0.15, 0.1), (0.25, -0.35), (0.55, 0.15), (0.0, -0.55),
                                      (0.4, 0.45), (-0.4, 0.4))):
            x, y = cx + dx * L, cy + dy * H
            if B.marks == "spots":
                p.fill(circle(x, y, 1.6) & body, mc)
            else:
                p.fill(ring(x, y, 1.6, 0.55) & body, mc)


# --- other body plans ----------------------------------------------------------

def insect(p, col, legs=6, wing=False, stripes=None, shell=False, crown_on=False, sting=False, mark=None):
    p.shadow(32, 20)
    head = (14.0, 40.0)
    thorax = (26.0, 41.0)
    abd = (42.0, 41.0)
    lc = tone(col, 0.55)
    for k in range(legs // 2):
        x = 22 + k * 6
        p.draw(polyline([(x, 42), (x - 5 + k * 1.5, 48), (x - 7 + k * 3, 56)], 0.9), lc, width=0.7)
        p.draw(polyline([(x + 2, 42), (x + 4 + k * 1.5, 49), (x + 6 + k * 3, 55)], 0.9), lc, width=0.7)
    if wing:
        wings(p, 30, 34, 14, col, "insect")
    if shell:
        p.draw(ellipse(36, 40, 19, 12), col, rim=0.8)
        p.fill(segment(36, 29, 36, 51, 0.6), tone(col, 0.55))
        p.fill(ellipse(30, 35, 6, 3), (255, 255, 255, 0.25))
        p.draw(circle(16, 42, 6), tone(col, 0.85))
        for side in (-1, 1):
            p.draw(polyline([(12, 40 + side * 2), (6, 39 + side * 4), (5, 36 + side * 6)], 0.8), lc, width=0.7)
        eye(p, 13, 41, 1.3)
        return
    a = ellipse(abd[0], abd[1], 12, 8)
    p.draw(a, col, rim=0.6)
    if stripes:
        for k in range(3):
            x = 37 + k * 5
            p.fill(box(x, 30, x + 2.2, 52) & a, stripes)
    if sting:
        p.draw(polygon([(53, 40), (60, 42), (53, 44)]), (40, 30, 30), width=0.7)
    p.draw(ellipse(thorax[0], thorax[1], 6.5, 5.5), col, rim=0.6)
    p.draw(circle(head[0], head[1] - 1, 6), col, rim=0.6)
    for side in (-1, 1):
        p.draw(polyline([(12, 35), (8, 30 + side), (4 + side * 2, 28)], 0.7), lc, width=0.6)
    p.fill(polygon([(9, 43), (6, 46), (10, 45.5)]) | polygon([(12, 44), (11, 48), (14, 45)]), lc)
    eye(p, 11.5, 39, 1.7)
    if crown_on:
        crown(p, 14, 34, 8)
    if mark == "flame":
        flame_mark(p, 42, 34, 0.8)


def spider(p, col, legs=8, segmented=False, scorpion=False, crown_on=False):
    p.shadow(32, 22)
    lc = tone(col, 0.6)
    if segmented:
        segs = [(10 + k * 6.5, 44 + math.sin(k * 0.9) * 3) for k in range(8)]
        for k, (x, y) in enumerate(segs):
            p.draw(polyline([(x, y), (x - 2, y + 6), (x - 3, y + 11)], 0.7), lc, width=0.6)
        for k, (x, y) in reversed(list(enumerate(segs))):
            p.draw(circle(x, y, 4.6 if k else 5.2), col if k % 2 else tone(col, 0.85), rim=0.6, width=1.0)
        eye(p, 8, 42.5, 1.1)
        for side in (-1, 1):
            p.draw(segment(7, 41, 2, 37 + side * 3, 0.6), lc, width=0.5)
        return
    if scorpion:
        p.draw(polyline([(44, 42), (54, 36), (56, 26), (50, 20)], 2.4), col, rim=0.6)
        p.draw(polygon([(50, 17), (44, 21), (50, 23)]), (60, 30, 30), width=0.8)
        for side in (-1, 1):
            p.draw(segment(22, 42 + side * 2, 12, 38 + side * 6, 1.5), col, width=0.9)
            p.draw(polygon([(13, 36 + side * 6), (5, 33 + side * 7), (8, 37 + side * 6), (5, 40 + side * 7)]),
                   col, width=0.9)
    for k in range(legs // 2):
        x = 26 + k * 3
        sp = (k - 1.5) * 6
        p.draw(polyline([(x, 40), (x - 6 + sp, 30 - abs(sp) * 0.3), (x - 10 + sp * 1.4, 56)], 1.0), lc, width=0.7)
    body = ellipse(36, 40, 11, 9) if not scorpion else ellipse(32, 42, 13, 6)
    p.draw(body, col, rim=0.6)
    if not scorpion:
        p.fill(polygon([(36, 33), (39, 38), (36, 46), (33, 38)]) & body, tone(col, 0.6))
    p.draw(circle(22 if not scorpion else 18, 42, 5.5), tone(col, 0.9), rim=0.6)
    for k in range(4 if not scorpion else 2):
        eye(p, (19 if not scorpion else 16) + (k % 2) * 3, 40 + (k // 2) * 2.5, 0.9, glow_col=(220, 40, 40) if not scorpion else None)
    if crown_on:
        crown(p, 30, 32, 9)


def blob(p, col, kind="blob", alpha=0.85, eyes_n=2, spots_col=None):
    p.shadow(32, 22)
    if kind == "cube":
        p.fill(box(10, 16, 54, 57, 3), col + (0.55,))
        p.fill(box(10, 16, 54, 57, 3) - box(12, 18, 52, 55, 2), tone(col, 1.3) + (0.8,))
        p.fill(polygon([(14, 20), (26, 20), (14, 32)]), (255, 255, 255, 0.35))
        p.draw(circle(40, 46, 3.5), BONE, width=0.7)
        p.draw(segment(22, 48, 30, 44, 1.1), BONE, width=0.6)
        eyes(p, 22, 30, 8, 1.4)
        return
    if kind == "puddle":
        shape = ellipse(32, 50, 25, 8) | ellipse(26, 44, 12, 7) | ellipse(40, 46, 10, 6)
        p.draw(shape, col, rim=0.8, light=0.4)
        p.fill(ellipse(24, 41, 5, 2.2), (255, 255, 255, 0.35))
        eyes(p, 22, 44, 7, 1.3)
        return
    if kind == "jelly":
        shape = ellipse(32, 42, 22, 15) | ellipse(32, 52, 26, 6)
        p.fill(shape.grow(1.2), tone(col, 0.5) + (0.9,))
        p.fill(shape, lambda x, y, d: tone(col, 1.2 - (y - 27) / 40.0) + (alpha,))
        p.fill(ellipse(24, 34, 7, 3.5), (255, 255, 255, 0.45))
        if spots_col:
            for x, y in ((22, 46), (34, 38), (42, 47), (29, 52), (40, 32)):
                p.fill(circle(x, y, 2.4), spots_col)
        return
    shape = ellipse(32, 44, 18, 13) | ellipse(32, 54, 21, 4)
    p.fill(shape.grow(1.2), tone(col, 0.45))
    p.fill(shape, lambda x, y, d: tone(col, 1.25 - (y - 31) / 30.0) + (alpha,))
    p.fill(ellipse(25, 37, 5, 2.5), (255, 255, 255, 0.5))
    for x, y, r in ((40, 48, 2.2), (28, 51, 1.6), (36, 40, 1.3)):
        p.fill(circle(x, y, r), tone(col, 1.5) + (0.6,))
    if eyes_n:
        eyes(p, 24, 42, 7, 1.6)


def sphere(p, col, kind="eye"):
    cy = 34
    p.shadow(32, 12, 3, 0.3)
    if kind == "eye":
        p.draw(circle(32, cy, 15), WHITE, rim=0.6)
        p.fill(circle(28, cy, 9), col)
        p.fill(circle(27, cy, 4.5), EYE)
        p.fill(circle(25, cy - 3, 2.2), (255, 255, 255, 0.9))
        for k in range(5):
            a = 0.6 + k * 0.55
            p.fill(segment(32 + math.cos(a) * 14, cy + math.sin(a) * 14, 32 + math.cos(a) * 10, cy + math.sin(a) * 10, 0.35),
                   (200, 60, 60, 0.7))
        return
    if kind == "spore":
        p.draw(circle(32, cy, 14), col, rim=0.6)
        for k in range(10):
            a = k * math.pi / 5
            p.draw(circle(32 + math.cos(a) * 14, cy + math.sin(a) * 14, 2.2), tone(col, 0.8), width=0.8)
        eye(p, 28, cy - 2, 2.2)
        return
    if kind == "beholder":
        for k in range(5):
            a = -math.pi * 0.85 + k * 0.42
            ex, ey = 32 + math.cos(a) * 21, cy + 2 + math.sin(a) * 19
            p.draw(segment(32 + math.cos(a) * 12, cy + 2 + math.sin(a) * 12, ex, ey, 1.1), col, width=0.8)
            p.draw(circle(ex, ey, 2.4), col, width=0.8)
            eye(p, ex - 0.3, ey, 1.2)
        p.draw(circle(32, cy + 4, 14), col, rim=0.6)
        eye(p, 28, cy + 2, 4.5, iris=(220, 160, 40))
        p.fill(ellipse(30, cy + 12, 7, 2.2), (60, 20, 24))
        for k in range(5):
            p.fill(polygon([(25 + k * 2.8, cy + 10.5), (26.4 + k * 2.8, cy + 13), (27.8 + k * 2.8, cy + 10.5)]), BONE)
        return
    glow_col = {"fire": (255, 140, 50), "cold": (180, 230, 255), "shock": (190, 200, 255)}[kind]
    p.glow(32, cy, 22, glow_col, 0.5)
    p.draw(circle(32, cy, 12), col, rim=0.8, light=0.5)
    if kind == "fire":
        for k in range(6):
            a = k * math.pi / 3
            flame_mark(p, 32 + math.cos(a) * 12, cy + math.sin(a) * 12 + 2, 0.55)
    elif kind == "cold":
        frost_mark(p, 32, cy, 1.4)
    else:
        spark_mark(p, 24, cy - 8, 0.9)
        spark_mark(p, 41, cy + 6, 0.9)
    eyes(p, 27, cy, 7, 1.5)


def fungus(p, col, kind="mold"):
    p.shadow(32, 20)
    if kind == "lichen":
        for k, (x, y, r) in enumerate(((22, 48, 9), (36, 46, 10), (30, 38, 8), (44, 52, 6), (17, 54, 5))):
            p.draw(circle(x, y, r), tone(col, 0.85 + k * 0.06), rim=0.5)
            p.fill(ring(x, y, r * 0.55, 0.6), tone(col, 0.6))
        return
    if kind in ("shrieker", "violet"):
        p.draw(box(27, 34, 37, 57, 3), (230, 220, 200), rim=0.5)
        cap = ellipse(32, 32, 17, 10) - box(0, 34, 64, 64)
        p.draw(cap | ellipse(32, 33, 17, 2.5), col, rim=0.7)
        for x, y in ((24, 27), (34, 25), (40, 30), (28, 31)):
            p.fill(circle(x, y, 1.6), tone(col, 1.5))
        if kind == "shrieker":
            p.fill(ellipse(31, 46, 3, 4.5), (40, 20, 30))
            for k in range(3):
                p.fill(ring(20, 46, 4 + k * 3.5, 0.6) & box(0, 30, 18, 60), (255, 255, 255, 0.6))
        else:
            for side in (-1, 1):
                p.draw(polyline([(32 + side * 5, 44), (32 + side * 13, 40), (32 + side * 16, 48)], 1.2), col, width=0.8)
        eyes(p, 28.5, 42, 5, 1.0)
        return
    for k, (x, y, r) in enumerate(((22, 48, 9), (38, 47, 10), (30, 39, 9), (44, 54, 6), (17, 55, 5))):
        p.draw(circle(x, y, r), tone(col, 0.85 + k * 0.05), rim=0.6, width=1.0)
    for k in range(14):
        a = k * 2.4
        x, y = 30 + math.cos(a) * (6 + k), 46 + math.sin(a) * (4 + k * 0.5)
        p.fill(circle(x, y, 1.1), tone(col, 1.45))


def snake(p, col, hood=False, belly=None, marks=None):
    p.shadow(32, 20)
    coil = [(44, 50, 12, 6), (38, 45, 10, 5.5), (32, 41, 8, 5)]
    for x, y, rx, ry in coil:
        p.draw(ellipse(x, y, rx, ry) - ellipse(x, y - 1, rx - 5, ry - 3), col, rim=0.6)
        if marks:
            for k in range(4):
                a = k * 1.6
                p.fill(circle(x + math.cos(a) * (rx - 2.5), y + math.sin(a) * (ry - 1.5), 1.4), marks)
    p.draw(segment(30, 41, 22, 28, 3.0), col, rim=0.6)
    if belly:
        p.fill(segment(28.5, 39, 21.5, 30, 1.2), belly)
    if hood:
        p.draw(ellipse(21, 27, 7, 8), tone(col, 0.9), rim=0.6)
        p.fill(ellipse(21, 28, 3.5, 5), tone(col, 1.35))
    p.draw(ellipse(18, 23, 6, 4.2), col, rim=0.6)
    eye(p, 17, 21.5, 1.2, iris=(230, 200, 60))
    p.fill(polyline([(12, 24), (8, 25), (6, 23)], 0.45) | segment(8, 25, 6, 27, 0.45), (200, 40, 50))


def naga(p, col, face_skin, crown_on=False, hatchling=False):
    p.shadow(32, 22)
    for x, y, rx, ry in ((42, 52, 15, 5.5), (36, 47, 11, 5)):
        p.draw(ellipse(x, y, rx, ry), col, rim=0.6)
    p.draw(segment(32, 46, 27, 30, 5.0), col, rim=0.6)
    p.fill(segment(29, 44, 25, 32, 1.8), tone(col, 1.4))
    if hatchling:
        p.draw(ellipse(24, 23, 6.5, 6), face_skin, rim=0.6)
        eyes(p, 21, 22.5, 4, 1.0)
        return
    p.draw(ellipse(25, 18, 7, 8.5), face_skin, rim=0.6)
    p.draw(polygon([(17, 14), (25, 6), (33, 14), (33, 26), (30, 20), (20, 20), (17, 26)]), tone(col, 0.8), width=1.0)
    eyes(p, 21.5, 18, 4.5, 1.1)
    if crown_on:
        crown(p, 25, 10, 10)


def dragon(p, col, baby=False, belly=None, horn_col=BONE, mark=None, crown_on=False, heads=1):
    belly = belly or tone(col, 1.35)
    p.shadow(34, 24 if not baby else 16)
    if not baby:
        wings(p, 38, 26, 24, tone(col, 0.9), "bat", up=1.3)
    p.draw(polyline([(46, 44), (56, 48), (60, 40), (58, 32)], 3.0 if not baby else 2.2), col, rim=0.6)
    p.draw(polygon([(57, 33), (61, 26), (60, 34)]), tone(col, 0.7), width=0.8)
    for lx, fx in ((26, 22), (42, 44)):
        p.draw(segment(lx + 3, 44, fx + 3, 55, 2.8), tone(col, 0.72))
    body = ellipse(36, 42, 14, 10) if not baby else ellipse(36, 44, 12, 8)
    p.draw(body, col, rim=0.6)
    p.fill(ellipse(33, 47, 10, 4) & body, belly)
    for k in range(4):
        x = 30 + k * 5
        p.draw(polygon([(x - 2, 33 + k * 0.5), (x + 0.5, 28 + k * 0.5), (x + 2, 33 + k * 0.5)]), tone(col, 0.7), width=0.7)
    for lx, fx in ((26, 22), (42, 44)):
        p.draw(segment(lx, 45, fx, 56, 3.0), col)
        for k in range(3):
            p.fill(polygon([(fx - 3 + k * 2, 56.5), (fx - 4 + k * 2, 58.5), (fx - 2 + k * 2, 57)]), BONE)
    heads_at = [(14, 24)] if heads == 1 else [(10, 30), (16, 21), (24, 15)]
    for hx, hy in heads_at:
        neck_w = 4.0 if not baby else 3.4
        p.draw(segment(26, 38, hx + 4, hy + 4, neck_w), col, rim=0.6)
        if not baby:
            p.draw(polygon([(hx + 4, hy - 4), (hx + 9, hy - 12), (hx + 8, hy - 2)]), horn_col, width=0.8)
        p.draw(circle(hx + 4, hy, 6) | ellipse(hx - 2, hy + 2, 7, 3.6), col, rim=0.6)
        p.fill(segment(hx - 7, hy + 4.2, hx + 1, hy + 4.4, 0.45), (40, 20, 20))
        p.fill(circle(hx - 6.5, hy + 0.8, 0.8), (30, 20, 20))
        eye(p, hx + 2, hy - 1.5, 1.3, iris=(240, 200, 50))
    if mark == "flame":
        flame_mark(p, 4, 30, 0.9)
    elif mark == "frost":
        frost_mark(p, 4, 28, 0.9)
    elif mark == "spark":
        spark_mark(p, 5, 27, 0.9)
    elif mark == "acid":
        for k in range(3):
            p.fill(circle(5 + k * 1.5, 29 + k * 3, 1.5 - k * 0.2), (150, 230, 60))
    elif mark == "gas":
        for k in range(3):
            p.fill(circle(4 + k * 2, 26 + k * 2.5, 2.5 - k * 0.4), (180, 220, 120, 0.7))
    elif mark == "sleep":
        p.fill(circle(5, 28, 2.2), (220, 200, 255, 0.8))
        p.fill(circle(3, 24, 1.4), (220, 200, 255, 0.7))
    elif mark == "shimmer":
        p.glow(36, 40, 20, (200, 240, 255), 0.35)
    if crown_on:
        for hx, hy in heads_at:
            crown(p, hx + 4, hy - 5, 7)


def bat(p, col, kind="bat", eye_glow=None, size=1.0):
    p.shadow(32, 12, 3, 0.25)
    cy = 30
    if kind == "bird":
        wings(p, 34, cy, 22, col, "feather", up=0.8)
        p.draw(ellipse(34, cy + 4, 9, 7), col, rim=0.6)
        p.draw(polygon([(40, cy + 6), (52, cy + 10), (42, cy + 11)]), tone(col, 0.85), width=0.9)
        p.draw(circle(25, cy - 1, 5.5), col, rim=0.6)
        p.draw(polygon([(21, cy - 2), (14, cy + 1), (21, cy + 2)]), (60, 56, 60), width=0.8)
        eye(p, 23.5, cy - 2.5, 1.1, iris=(220, 200, 80))
        return
    wings(p, 32, cy, 24, col, "bat")
    p.draw(ellipse(32, cy + 4, 6.5, 8), col, rim=0.6)
    p.draw(circle(30, cy - 3, 5), col, rim=0.6)
    for side in (-1, 1):
        p.draw(polygon([(30 + side * 3 - 1.5, cy - 6), (30 + side * 4, cy - 12), (30 + side * 3 + 2, cy - 6)]), col, width=0.8)
    eyes(p, 27.5, cy - 3.5, 4, 1.0, glow_col=eye_glow)
    p.fill(polygon([(27.5, cy - 0.5), (28.3, cy + 1.5), (29, cy - 0.5)]) | polygon([(31, cy - 0.5), (31.8, cy + 1.5), (32.5, cy - 0.5)]), BONE)


def vortex(p, col, kind="dust"):
    cy = 34
    p.glow(32, cy, 26, tone(col, 1.3), 0.35)
    for k in range(5):
        r = 22 - k * 4
        a0 = k * 0.9
        arc = ring(32 + k * 0.6, cy + k * 1.2, r, 1.6 - k * 0.15)
        cut = polygon([(32, cy), (32 + math.cos(a0) * 40, cy + math.sin(a0) * 40),
                       (32 + math.cos(a0 + 2.2) * 40, cy + math.sin(a0 + 2.2) * 40)])
        p.fill(arc - cut, tone(col, 0.8 + k * 0.12) + (0.85,))
    if kind == "fire":
        flame_mark(p, 32, cy + 6, 1.2)
    elif kind == "ice":
        frost_mark(p, 32, cy, 1.3)
    elif kind == "energy":
        spark_mark(p, 32, cy, 1.4)
    elif kind == "steam":
        for k in range(4):
            p.fill(circle(24 + k * 5, cy - 6 + (k % 2) * 6, 3.5), (240, 240, 250, 0.55))
    elif kind == "fog":
        for k in range(5):
            p.fill(circle(18 + k * 7, cy + (k % 2) * 5, 6), (220, 222, 228, 0.45))
    else:
        for k in range(8):
            p.fill(circle(18 + (k * 37) % 28, cy - 10 + (k * 23) % 22, 1.0), tone(col, 0.6))


def worm(p, col, baby=False, tail_only=False, mouth_teeth=True):
    p.shadow(32, 24)
    n = 7 if not baby else 5
    r0 = 7.5 if not baby else 5.5
    segs = []
    for k in range(n):
        t = k / (n - 1)
        x = 12 + t * 42
        y = 46 - math.sin(t * math.pi) * (10 if not baby else 6)
        segs.append((x, y, r0 * (1 - t * 0.35)))
    if tail_only:
        segs = [(14 + k * 9, 48 - math.sin(k * 0.9) * 4, 7 - k * 0.6) for k in range(5)]
    for x, y, r in reversed(segs):
        p.draw(circle(x, y, r), col, rim=0.6, width=1.0)
        p.fill(ring(x, y, r * 0.75, 0.4) & box(x - r, y - r, x + r, y), tone(col, 0.75))
    if tail_only:
        return
    x, y, r = segs[0]
    p.fill(ellipse(x - r * 0.45, y + 1, r * 0.55, r * 0.7), (60, 20, 30))
    if mouth_teeth:
        for k in range(5):
            a = k * math.pi / 4 - math.pi / 2
            p.fill(circle(x - r * 0.45 + math.cos(a) * r * 0.45, y + 1 + math.sin(a) * r * 0.6, 0.7), BONE)


def ghost(p, col, dark=False):
    alpha = 0.78
    shape = circle(32, 22, 12) | box(20, 22, 44, 46) | polygon([(20, 44), (24, 54), (28, 46), (32, 56), (36, 46),
                                                                (40, 54), (44, 44)])
    p.glow(32, 34, 26, tone(col, 1.3), 0.25)
    p.fill(shape.grow(1.2), tone(col, 0.5) + (0.6,))
    p.fill(shape, lambda x, y, d: tone(col, 1.25 - (y - 10) / 60.0) + (alpha,))
    p.fill(segment(22, 30, 12, 38, 2.8) | segment(42, 30, 50, 36, 2.8), tone(col, 1.05) + (0.7,))
    eyes(p, 26.5, 21, 7, 2.0, glow_col=(240, 60, 60) if dark else None)
    p.fill(ellipse(30, 30, 2.4, 3.2), (24, 20, 30, 0.8))


def light(p, col, dark=False):
    cy = 32
    if dark:
        p.fill(circle(32, cy, 20), (40, 10, 70, 0.45))
    else:
        p.glow(32, cy, 26, col, 0.7)
    for k in range(8):
        a = k * math.pi / 4
        p.fill(segment(32 + math.cos(a) * 9, cy + math.sin(a) * 9, 32 + math.cos(a) * 19, cy + math.sin(a) * 19, 1.1),
               tone(col, 1.3) + (0.8,))
    p.draw(circle(32, cy, 9), col, rim=0.7, light=0.5)
    eyes(p, 28, cy - 1, 7, 1.3)


def elemental(p, col, kind):
    if kind == "air":
        vortex(p, col, "fog")
        p.fill(ellipse(32, 24, 9, 7), tone(col, 1.3) + (0.6,))
        eyes(p, 28, 23, 7, 1.5)
        return
    if kind == "fire":
        p.glow(32, 36, 28, (255, 150, 60), 0.6)
        shape = polygon([(16, 56), (20, 36), (14, 24), (24, 30), (28, 10), (34, 26), (40, 14), (42, 30), (50, 22), (48, 40), (50, 56)])
        p.draw(shape, (240, 120, 40), light=0.6, rim=0.4, outline=(120, 30, 10))
        p.fill(polygon([(22, 56), (26, 40), (32, 46), (38, 34), (42, 56)]), (255, 220, 120))
        eyes(p, 27, 33, 8, 1.6, glow_col=(255, 255, 220))
        return
    if kind == "water":
        shape = ellipse(32, 30, 14, 16) | ellipse(32, 52, 20, 6)
        p.fill(shape.grow(1), (20, 50, 120, 0.8))
        p.fill(shape, lambda x, y, d: tone(col, 1.2 - (y - 14) / 50.0) + (0.8,))
        for k in range(3):
            p.fill(ring(32, 32, 6 + k * 4, 0.5) & box(16, 18, 48, 40), (220, 240, 255, 0.45))
        eyes(p, 26, 26, 8, 1.6)
        return
    if kind == "earth":
        for k, (x, y, r) in enumerate(((32, 40, 13), (21, 30, 7), (43, 30, 7), (32, 20, 8), (24, 52, 6), (40, 52, 6),
                                       (15, 42, 5), (49, 42, 5))):
            p.draw(polygon([(x - r, y), (x - r * 0.4, y - r), (x + r * 0.7, y - r * 0.8), (x + r, y + r * 0.2),
                            (x + r * 0.3, y + r), (x - r * 0.7, y + r * 0.7)]), tone(col, 0.85 + (k % 3) * 0.12), rim=0.7)
        eyes(p, 28, 19, 7, 1.4, glow_col=(255, 200, 80))
        return
    # Unseen: only the outline shimmers.
    shape = circle(31, 16, 7.5) | box(22, 24, 41, 42, 4) | segment(26, 42, 25, 56, 3.2) | segment(37, 42, 38, 56, 3.2) \
        | segment(23, 26, 18, 41, 2.6) | segment(40, 26, 45, 40, 2.6)
    p.fill(shape.grow(1.3) - shape, tone(col, 0.6) + (0.75,))
    p.fill(shape, col + (0.18,))
    eyes(p, 27, 15.5, 5, 1.1, glow_col=(200, 220, 255))


def piercer(p, col):
    p.shadow(32, 12)
    cone = polygon([(20, 10), (44, 10), (33, 56), (31, 56)])
    p.draw(cone, col, rim=0.7)
    for k in range(4):
        y = 16 + k * 9
        p.fill(segment(22 + k * 2.6, y, 42 - k * 2.6, y + 1.5, 0.5) & cone, tone(col, 0.65))
    eye(p, 29, 22, 2.2, iris=(200, 60, 40))


def trapper(p, col):
    p.shadow(32, 26, 5)
    shape = ellipse(32, 48, 27, 9) | polygon([(6, 50), (12, 38), (20, 44), (28, 36), (36, 44), (44, 36), (52, 44), (58, 50)])
    p.draw(shape, col, rim=0.6)
    for k in range(6):
        p.fill(circle(12 + k * 8, 50 + (k % 2) * 2, 1.4), tone(col, 0.6))
    eyes(p, 24, 44, 14, 1.4, glow_col=(240, 220, 120))


def mimic(p, col, size=1.0, teeth=True):
    p.shadow(32, 22)
    chest = box(12, 30, 52, 56, 3)
    p.draw(chest, (140, 96, 56), rim=0.6)
    lid = box(10, 20, 54, 32, 5)
    p.draw(lid, (150, 104, 60), rim=0.6)
    for x in (16, 47):
        p.fill(box(x, 21, x + 2.5, 55), (70, 60, 56))
    p.fill(box(13, 31, 51, 36), (60, 14, 20))
    if teeth:
        for k in range(8):
            x = 15 + k * 4.6
            p.fill(polygon([(x, 31), (x + 1.8, 35.5), (x + 3.6, 31)]), BONE)
    p.draw(polyline([(28, 34), (22, 42), (14, 44)], 2.0), col, width=0.9)
    eyes(p, 22, 25.5, 16, 1.6, glow_col=(250, 220, 90))


def xan(p, col, grid=False):
    p.shadow(32, 14)
    if grid:
        body = box(18, 30, 46, 48, 3)
        for x in (22, 32, 42):
            p.draw(polyline([(x, 47), (x, 54), (x - 4, 54)], 1.0), tone(col, 0.6), width=0.7)
        p.draw(body, col, rim=0.6)
        for k in range(3):
            p.fill(segment(18, 34 + k * 5, 46, 34 + k * 5, 0.5) & body, tone(col, 0.6))
            p.fill(segment(24 + k * 8, 30, 24 + k * 8, 48, 0.5) & body, tone(col, 0.6))
        eyes(p, 21, 35, 5, 1.3, glow_col=(255, 230, 120))
        return
    wings(p, 34, 30, 16, col, "insect")
    p.draw(polyline([(30, 40), (22, 54), (16, 52)], 1.6), col, width=0.8)
    p.draw(ellipse(38, 36, 10, 6), col, rim=0.6)
    p.draw(circle(24, 32, 5), col, rim=0.6)
    p.fill(segment(19, 33, 10, 37, 0.7), (30, 24, 26))
    eye(p, 22, 31, 1.3, glow_col=(255, 90, 60))


def xorn(p, col):
    p.shadow(32, 18)
    for k, a in enumerate((-0.6, 0.0, 0.6)):
        x = 32 + math.sin(a) * 18
        p.draw(segment(32, 30, x, 18 - abs(a) * 4, 2.6), tone(col, 0.85))
        p.draw(polygon([(x - 2.5, 18 - abs(a) * 4), (x, 12 - abs(a) * 4), (x + 2.5, 18 - abs(a) * 4)]), BONE, width=0.8)
    for x in (24, 32, 40):
        p.draw(segment(x, 46, x, 56, 3.0), tone(col, 0.85))
    p.draw(box(18, 24, 46, 50, 7), col, rim=0.6)
    for k in range(3):
        p.fill(box(18, 30 + k * 7, 46, 31.2 + k * 7) & box(18, 24, 46, 50, 7), tone(col, 0.6))
    eyes(p, 23, 29, 6, 1.3)
    eye(p, 38, 29, 1.3)
    p.fill(ellipse(30, 40, 6, 3.2), (40, 20, 20))
    for k in range(4):
        p.fill(polygon([(25.5 + k * 3, 37.5), (27 + k * 3, 40), (28.5 + k * 3, 37.5)]), BONE)


def fish(p, col, kind="fish"):
    p.fill(ellipse(32, 54, 28, 5), (70, 120, 170, 0.35))
    p.fill(segment(6, 52, 58, 52, 0.6), (200, 230, 255, 0.5))
    if kind == "jellyfish":
        p.fill(ellipse(32, 28, 13, 10) - box(0, 30, 64, 64), col + (0.8,))
        p.fill(ellipse(32, 30, 13, 2.5), tone(col, 0.8) + (0.8,))
        for k in range(5):
            x = 22 + k * 5
            p.fill(polyline([(x, 31), (x - 2, 40), (x + 1, 48)], 0.8), tone(col, 1.2) + (0.7,))
        p.fill(ellipse(28, 23, 4, 2), (255, 255, 255, 0.45))
        return
    if kind == "eel":
        p.draw(polyline([(14, 30), (24, 40), (36, 34), (48, 44), (58, 40)], 3.4), col, rim=0.6)
        p.fill(polyline([(15, 32.5), (24, 42.5), (36, 36.5), (48, 46.5)], 0.9), tone(col, 1.35))
        p.draw(ellipse(12, 29, 6, 4.2), col, rim=0.6)
        eye(p, 10, 27.5, 1.1, iris=(240, 200, 60))
        p.fill(segment(6, 31, 12, 31.5, 0.5), (40, 20, 20))
        return
    if kind == "kraken":
        for k in range(6):
            x = 12 + k * 8
            p.draw(polyline([(30 + k * 1.5, 34), (x, 46), (x + (4 if k % 2 else -4), 56)], 2.2 - k * 0.1), tone(col, 0.9), width=0.9)
        p.draw(ellipse(34, 24, 13, 15), col, rim=0.6)
        eyes(p, 27, 28, 9, 2.0, iris=(240, 200, 60))
        return
    big = kind == "shark"
    body = ellipse(32, 38, 22 if big else 16, 9 if big else 8)
    p.draw(polygon([(50 if big else 44, 38), (60, 28), (58, 38), (60, 48)]), tone(col, 0.85))
    p.draw(polygon([(28, 30), (36, 18 if big else 26), (40, 31)]), tone(col, 0.85), width=0.9)
    p.draw(body, col, rim=0.6)
    p.fill(ellipse(30, 43, 17 if big else 12, 3.5) & body, tone(col, 1.45))
    eye(p, 16 if big else 21, 35, 1.4, iris=(240, 220, 120) if not big else None)
    for k in range(5 if big else 3):
        p.fill(polygon([(12 + k * 2.2, 40), (13 + k * 2.2, 42.5), (14 + k * 2.2, 40)]), BONE)
    if big:
        for k in range(3):
            p.fill(segment(22 + k * 2.5, 34, 21 + k * 2.5, 40, 0.4), tone(col, 0.6))


def lizard(p, col, length=1.0, belly=None, croc=False, mark=None, crest=None, spots=None):
    p.shadow(32, 24)
    L = 16 * length
    cy = 46
    p.draw(polyline([(32 + L * 0.8, cy), (32 + L * 1.4, cy + 4), (60, cy + 6)], 2.6), col, rim=0.6)
    for lx, fx in ((32 - L * 0.55, 32 - L * 0.75), (32 + L * 0.5, 32 + L * 0.65)):
        p.draw(polyline([(lx + 2, cy), (fx + 4, cy + 4), (fx + 3, cy + 9)], 1.8), tone(col, 0.7))
    body = ellipse(32, cy, L, 6 if not croc else 7)
    p.draw(body, col, rim=0.6)
    if belly:
        p.fill(ellipse(31, cy + 4, L * 0.8, 2.4) & body, belly)
    if croc:
        for k in range(6):
            x = 32 - L * 0.6 + k * L * 0.25
            p.fill(polygon([(x - 1.4, cy - 6), (x, cy - 9), (x + 1.4, cy - 6)]), tone(col, 0.7))
    if crest:
        for k in range(5):
            x = 32 - L * 0.6 + k * L * 0.3
            p.fill(polygon([(x - 1.6, cy - 5.5), (x, cy - 10), (x + 1.6, cy - 5.5)]), crest)
    if spots:
        for k in range(5):
            x = 32 - L * 0.7 + k * L * 0.35
            p.fill(circle(x, cy - 1.5 + (k % 2) * 2.5, 1.5) & body, spots)
    for lx, fx in ((32 - L * 0.55, 32 - L * 0.75), (32 + L * 0.5, 32 + L * 0.65)):
        p.draw(polyline([(lx, cy + 1), (fx, cy + 5), (fx - 1, cy + 10)], 2.0), col)
    hx = 32 - L - 3
    snout = 9 if croc else 5
    head = ellipse(hx, cy - 2, 6, 4.5) | ellipse(hx - snout * 0.6, cy - 1, snout, 3)
    p.draw(head, col, rim=0.6)
    if croc:
        for k in range(4):
            x = hx - snout * 1.3 + 2 + k * 2.4
            p.fill(polygon([(x - 0.6, cy), (x, cy + 2), (x + 0.6, cy)]), BONE)
    eye(p, hx + 1, cy - 4, 1.2, iris=(230, 200, 60))
    if mark == "flame":
        flame_mark(p, hx - snout * 1.4 - 2, cy - 2, 0.7)


def cockatrice(p, col, comb=(210, 40, 40), mark=None):
    p.shadow(32, 18)
    p.draw(polyline([(40, 42), (52, 44), (58, 34), (54, 28)], 2.2), tone(col, 0.85), rim=0.6)
    for lx in (28, 36):
        p.draw(polyline([(lx, 46), (lx - 1, 52), (lx - 4, 56)], 1.0), (220, 170, 60), width=0.8)
        p.fill(polyline([(lx - 4, 56), (lx - 7, 57)], 0.6), (220, 170, 60))
    p.draw(ellipse(33, 40, 11, 9), col, rim=0.6)
    p.draw(polygon([(30, 34), (46, 32), (42, 44)]), tone(col, 0.8), width=0.9)
    p.draw(circle(21, 26, 6), col, rim=0.6)
    p.draw(segment(24, 34, 22, 28, 3.5), col, width=1.0)
    p.draw(polygon([(16, 25), (9, 28), (16, 29)]), (230, 180, 60), width=0.8)
    p.draw(polygon([(18, 21), (20, 16), (22, 19), (24, 15), (25, 21)]), comb, width=0.8)
    p.fill(ellipse(16, 31, 1.8, 2.4), comb)
    eye(p, 19, 25, 1.2, iris=(240, 60, 40) if mark == "flame" else (230, 200, 60))
    if mark == "flame":
        flame_mark(p, 7, 27, 0.7)


def centaur(p, col, coat, skin=SKIN, hair=(80, 52, 30), weapon="bow"):
    B = Beast(col=coat, length=14, height=7.5, body_y=42, leg=12, head_r=0.1, snout=0.1, snout_w=0.1,
              ears="none", tail="plume", mane=tone(coat, 0.6), hooves=(50, 40, 36))
    p.shadow(34, 18)
    # The horse half, without its head: draw a beast and cover the head with the man.
    beast(p, B)
    L = Look(skin=skin, cloth=col, hair=hair, hair_style="long", weapon=weapon, build="thin")
    sub = Pen(p.c, p.s, p.ax, p.ay)
    sub.draw(box(16, 22, 30, 38, 4), skin, rim=0.6)
    sub.draw(box(16, 30, 30, 38, 3), col, rim=0.5)
    for sx, hx, hy in ((17, 12, 36), (29, 34, 34)):
        sub.draw(segment(sx, 24, hx, hy, 2.4), skin)
    _head(sub, 23, 14, 6.5, L)
    _weapon(sub, weapon, (34, 34))


def jabberwock(p, col, crown_on=False):
    p.shadow(34, 22)
    wings(p, 40, 26, 20, tone(col, 0.85), "bat", up=1.2)
    p.draw(polyline([(44, 44), (56, 46), (60, 36)], 2.4), col, rim=0.6)
    for lx, fx in ((30, 26), (44, 46)):
        p.draw(polyline([(lx, 42), (fx - 2, 50), (fx, 57)], 2.4), col)
        p.fill(polyline([(fx, 57), (fx - 4, 58)], 0.8), BONE)
    p.draw(ellipse(38, 40, 11, 8), col, rim=0.6)
    p.draw(polyline([(30, 36), (24, 24), (22, 16)], 3.0), col, rim=0.6)
    p.draw(circle(20, 14, 5.5) | ellipse(13, 17, 7, 3), col, rim=0.6)
    for side in (-1, 1):
        p.draw(polyline([(21, 10), (22 + side * 3, 4), (25 + side * 3, 2)], 0.9), tone(col, 0.7), width=0.7)
    for k in range(4):
        x = 8 + k * 2.6
        p.fill(polygon([(x - 0.7, 18), (x, 21), (x + 0.7, 18)]), BONE)
    eye(p, 19, 12.5, 1.6, glow_col=(255, 210, 80))
    if crown_on:
        crown(p, 20, 8, 7)


def golem(p, col, kind):
    """A heavy humanoid made of `kind`: straw, paper, rope, gold, leather, wood,
    flesh, clay, stone, glass, iron."""
    pattern = {"straw": "stripes", "rope": "stripes", "iron": "plates", "flesh": "bandage", "leather": "plates",
               "wood": "stripes", "paper": None, "gold": "plates", "stone": None, "glass": None, "clay": None}[kind]
    L = Look(skin=col, cloth=col, legs=tone(col, 0.85), boots=tone(col, 0.7), hair_style="none", ears="none",
             build="hulking", pattern=pattern, pattern_col=tone(col, 0.65), bare_chest=True,
             eye_glow=(255, 200, 90) if kind in ("clay", "stone", "iron", "gold", "leather") else None)
    humanoid(p, L)
    if kind == "paper":
        for k in range(4):
            p.fill(segment(22, 27 + k * 4, 41, 27 + k * 4, 0.35), (120, 120, 140, 0.6))
    if kind == "glass":
        p.fill(polygon([(22, 26), (28, 26), (22, 34)]), (255, 255, 255, 0.5))
    if kind == "straw":
        for k in range(6):
            x = 20 + k * 4.5
            p.fill(segment(x, 40, x - 1 + (k % 2) * 2, 46, 0.5), tone(col, 0.7))
    if kind == "clay":
        p.fill(polygon([(28, 30), (32, 26), (36, 30), (32, 34)]), tone(col, 0.6))
