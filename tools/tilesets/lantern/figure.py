"""Material grids: hand-drawn character grids whose letters name a material
and a shade instead of a colour, so one drawing can be dressed and
recoloured -- a hero's body in each role's clothes, a rat in brown or in
grey -- and stays in the house style.

    s = paint(Sprite(), ROWS, mats, x, y)      # draw a grid at (x, y)
    s = figure([(ROWS, x, y), (HAT, x, y)], mats, hip=17, frame=1)

A grid letter is a material and a shade step along that material's ramp:

    letter   material    step     letter   material   step
    B b v V  body        +1 0 -1 -2   S s z    skin       +1 0 -1
    H h j    hair        +1 0 -1      T t y    top        +1 0 -1
    P p q    bottom      +1 0 -1      F f g    feet       +1 0 -1
    M m n    metal       +1 0 -1      A a c    accent     +1 0 -1
    D d x    accent2     +1 0 -1      W w u    wood       +1 0 -1
    G r i    glow        +1 0 -1      e        eye         0
    k        ink (fixed)              *        white glint (fixed)
    . and space are transparent.

`mats` maps a material to (ramp, level): the level its step 0 takes; steps
move along the same ramp, clamped to its ends (palette.c). So the light,
which comes from the top left, is drawn into the grid as + steps on the
upper-left of each form and - steps on the lower right.

`scaled(rows, f)` draws a grid larger for a bigger monster.

`figure` composes layers in order (later on top), then:
  frame 1   the breath: every pixel above the `hip` row moves down one,
            so the body settles while the feet stay planted;
  outline   the selective outline of sprite.py.
"""

from palette import INK, WHITE, c
from sprite import Sprite, TILE, outline

LETTERS = {
    "B": ("body", 1), "b": ("body", 0), "v": ("body", -1), "V": ("body", -2),
    "S": ("skin", 1), "s": ("skin", 0), "z": ("skin", -1),
    "H": ("hair", 1), "h": ("hair", 0), "j": ("hair", -1),
    "T": ("top", 1), "t": ("top", 0), "y": ("top", -1),
    "P": ("bottom", 1), "p": ("bottom", 0), "q": ("bottom", -1),
    "F": ("feet", 1), "f": ("feet", 0), "g": ("feet", -1),
    "M": ("metal", 1), "m": ("metal", 0), "n": ("metal", -1),
    "A": ("accent", 1), "a": ("accent", 0), "c": ("accent", -1),
    "D": ("accent2", 1), "d": ("accent2", 0), "x": ("accent2", -1),
    "W": ("wood", 1), "w": ("wood", 0), "u": ("wood", -1),
    "G": ("glow", 1), "r": ("glow", 0), "i": ("glow", -1),
    "e": ("eye", 0),
}
FIXED = {"k": INK, "*": WHITE}

# Materials a grid may use without the caller naming them.
DEFAULTS = {
    "eye": ("ink", 0),
    "metal": ("stone", 4),
    "wood": ("earth", 3),
    "skin": ("skin", 2),
    "accent": ("gold", 2),
    "accent2": ("blood", 2),
    "glow": ("water", 4),
}


def colour_of(ch, mats):
    if ch in FIXED:
        return FIXED[ch]
    if ch not in LETTERS:
        raise KeyError("grid letter %r is not a material" % ch)
    mat, step = LETTERS[ch]
    spec = mats.get(mat) or DEFAULTS.get(mat)
    if spec is None:
        raise KeyError("grid uses material %r, which is not given" % mat)
    ramp, level = spec
    return c(ramp, level + step)


def paint(s, rows, mats, x=0, y=0, flip=False):
    """Draw grid `rows` into sprite `s` with its top left at (x, y);
    `flip` mirrors it left to right."""
    w = max(len(r) for r in rows) if rows else 0
    for gy, row in enumerate(rows):
        for gx, ch in enumerate(row):
            if ch in ". ":
                continue
            px = x + (w - 1 - gx if flip else gx)
            s.set(px, y + gy, colour_of(ch, mats))
    return s


def scaled(rows, f):
    """Grid `rows` drawn `f` times larger (f >= 1), each new cell taking
    the letter under its centre: a larger body of the same drawing, its
    shading steps kept, for a monster of a larger size."""
    if f == 1:
        return rows
    h = len(rows)
    w = max(len(r) for r in rows)
    rows = [r.ljust(w, ".") for r in rows]
    nw, nh = int(w * f + 0.5), int(h * f + 0.5)
    return ["".join(rows[min(h - 1, int((y + 0.5) / f))][min(w - 1, int((x + 0.5) / f))]
                    for x in range(nw)) for y in range(nh)]


def stretched(rows, fx, fy):
    """Grid `rows` drawn `fx` times wider and `fy` times taller (each new
    cell the letter under its centre): a bulkier body of the same
    drawing."""
    if fx == 1 and fy == 1:
        return rows
    h = len(rows)
    w = max(len(r) for r in rows)
    rows = [r.ljust(w, ".") for r in rows]
    nw, nh = int(w * fx + 0.5), int(h * fy + 0.5)
    return ["".join(rows[min(h - 1, int((y + 0.5) / fy))][min(w - 1, int((x + 0.5) / fx))]
                    for x in range(nw)) for y in range(nh)]


def breathe(s, hip):
    """The breath frame: every pixel above row `hip` one row lower."""
    out = Sprite(s.w, s.h)
    for y in range(s.h):
        for x in range(s.w):
            v = s.get(x, y)
            if v is None:
                continue
            if y < hip:
                out.set(x, y + 1, v)
            elif out.get(x, y) is None:
                out.set(x, y, v)
    return out


def figure(layers, mats, hip=None, frame=0, lit=True):
    """Compose `layers` -- (rows, x, y) or (rows, x, y, flip) -- with
    materials `mats`, breathe if `frame` is 1, and outline."""
    s = Sprite(TILE, TILE)
    for layer in layers:
        rows, x, y = layer[:3]
        paint(s, rows, mats, x, y, layer[3] if len(layer) > 3 else False)
    if frame and hip is not None:
        s = breathe(s, hip)
    return outline(s, lit=lit)


def body(layers, mats, hip=None, gait="upright"):
    """`layers` as figure() takes them, drawn as a kit material map and
    handed back as a motion.Body: lit by the kit, posed for every frame."""
    from kit import Mat
    from motion import Body, paint as mpaint
    m = Mat()
    for layer in layers:
        rows, x, y = layer[:3]
        mpaint(m, rows, x, y, layer[3] if len(layer) > 3 else False)
    return Body(m, mats, hip=hip, gait=gait)
