"""Material canvases: a 16 x 16 picture whose pixels name a material and a
shading step rather than a colour, so one drawing is dressed in any
colours and moved, squashed or laid down before it is coloured and
outlined in the pack's style (style.py).

A pixel is None (empty), INK (the outline colour, for a seam inside a
figure) or (material, step). A material is a key of the `mats` the picture
is rendered with, mapped to a ramp name of style.RAMPS, or a ramp name
itself; step -2 .. +1 is its tone.

Hand-drawn grids use letters:

    B b v V  body    +1 0 -1 -2     A a c  accent   +1 0 -1
    D d x    accent2 +1 0 -1        M m n  metal    +1 0 -1
    S s z    skin    +1 0 -1        H h j  hair     +1 0 -1
    T t y    top     +1 0 -1        W w u  wood     +1 0 -1
    e  pale eye     E  red eye      o  white (teeth, claws)
    *  glint        r  blood red    k  ink (outline colour)
    . and space are empty.
"""

from . import style

INK = ("ink", 0)

LETTERS = {
    "B": ("body", 1), "b": ("body", 0), "v": ("body", -1), "V": ("body", -2),
    "A": ("accent", 1), "a": ("accent", 0), "c": ("accent", -1),
    "D": ("accent2", 1), "d": ("accent2", 0), "x": ("accent2", -1),
    "M": ("metal", 1), "m": ("metal", 0), "n": ("metal", -1),
    "S": ("skin", 1), "s": ("skin", 0), "z": ("skin", -1),
    "H": ("hair", 1), "h": ("hair", 0), "j": ("hair", -1),
    "T": ("top", 1), "t": ("top", 0), "y": ("top", -1),
    "W": ("wood", 1), "w": ("wood", 0), "u": ("wood", -1),
    "e": ("#eye", 0), "E": ("#redeye", 0), "o": ("#white", 0), "*": ("#glint", 0),
    "r": ("red", 0), "k": INK,
}
FIXED = {"#eye": style.EYE, "#redeye": style.EYE_RED, "#white": style.WHITE,
         "#glint": style.GLINT, "ink": style.OUTLINE}
DEFAULT_MATS = {"metal": "steel", "wood": "wood", "skin": "skin", "accent": "bone",
                "accent2": "red", "eye": "#eye"}

W = H = style.CELL


class Canvas:
    __slots__ = ("w", "h", "px")

    def __init__(self, w=W, h=H, px=None):
        self.w, self.h = w, h
        self.px = list(px) if px is not None else [None] * (w * h)

    def copy(self):
        return Canvas(self.w, self.h, self.px)

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y * self.w + x]
        return None

    def set(self, x, y, v):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y * self.w + x] = v

    def put(self, x, y, mat, step=0):
        self.set(x, y, (mat, step))

    def ink(self, x, y):
        self.set(x, y, INK)

    def clear(self, x, y):
        self.set(x, y, None)

    def filled(self, x, y):
        return self.get(x, y) is not None

    # --- drawing -----------------------------------------------------------

    def grid(self, rows, x=0, y=0, flip=False, mats=None):
        """Draw letter grid `rows` with its top left at (x, y). `mats`
        renames the grid's materials ({"body": "hair"}: its body letters
        draw hair)."""
        w = max((len(r) for r in rows), default=0)
        for gy, row in enumerate(rows):
            for gx, ch in enumerate(row):
                if ch in ". ":
                    continue
                if ch not in LETTERS:
                    raise KeyError("grid letter %r is not a material" % ch)
                mat, step = LETTERS[ch]
                if mats and mat in mats:
                    mat = mats[mat]
                self.set(x + (w - 1 - gx if flip else gx), y + gy, (mat, step))
        return self

    def rect(self, x0, y0, x1, y1, mat, lit=True, step=0):
        """Fill x0..x1, y0..y1 (inclusive) with `mat`; lit, its top and
        left edges a step lighter and its bottom and right a step darker,
        as the pack shades a part."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                s = step
                if lit:
                    if (x == x0 and x1 > x0) or (y == y0 and y1 > y0):
                        s = step + 1
                    if (x == x1 and x1 > x0 + 1) or (y == y1 and y1 > y0 + 1):
                        s = step - 1
                self.set(x, y, (mat, s))
        return self

    def line(self, x0, y0, x1, y1, mat, step=0):
        """A one-pixel line (Bresenham)."""
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        while True:
            self.set(x0, y0, INK if mat == "ink" else (mat, step))
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy
        return self

    def over(self, top, dx=0, dy=0):
        """`top`'s filled pixels drawn on this canvas at (dx, dy)."""
        for y in range(top.h):
            for x in range(top.w):
                v = top.px[y * top.w + x]
                if v is not None:
                    self.set(x + dx, y + dy, v)
        return self

    def recolour(self, old, new):
        """Every pixel of material `old` drawn in `new`."""
        self.px = [(new, v[1]) if v is not None and v[0] == old else v for v in self.px]
        return self

    def steps(self, fn):
        """Every material pixel's step changed by fn(x, y, step)."""
        for i, v in enumerate(self.px):
            if v is not None and v is not INK and v[0] != "ink":
                self.px[i] = (v[0], fn(i % self.w, i // self.w, v[1]))
        return self

    # --- moving ------------------------------------------------------------

    def shifted(self, dx, dy):
        return Canvas(self.w, self.h).over(self, dx, dy)

    def mirrored(self):
        return Canvas(self.w, self.h, [self.px[y * self.w + self.w - 1 - x]
                                       for y in range(self.h) for x in range(self.w)])

    def band(self, y0, y1, dx=0, dy=0):
        """Rows y0..y1 moved by (dx, dy); the rest kept (the moved rows
        drawn over them)."""
        out = self.copy()
        top = Canvas(self.w, self.h)
        for y in range(y0, y1 + 1):
            for x in range(self.w):
                v = self.get(x, y)
                if v is not None:
                    out.clear(x, y)
                    top.set(x + dx, y + dy, v)
        return out.over(top)

    def columns(self, fn):
        """Every column x moved down by fn(x) (a ripple)."""
        out = Canvas(self.w, self.h)
        for x in range(self.w):
            d = fn(x)
            for y in range(self.h):
                v = self.get(x, y)
                if v is not None:
                    out.set(x, y + d, v)
        return out

    def bbox(self):
        xs = [i % self.w for i, v in enumerate(self.px) if v is not None]
        ys = [i // self.w for i, v in enumerate(self.px) if v is not None]
        if not xs:
            return 0, 0, 0, 0
        return min(xs), min(ys), max(xs), max(ys)

    def resized(self, fx, fy, anchor="bottom"):
        """Scaled by fx across and fy down about its bounding box's
        bottom centre (nearest neighbour)."""
        x0, y0, x1, y1 = self.bbox()
        cx, by = (x0 + x1 + 1) / 2.0, y1 + 1
        out = Canvas(self.w, self.h)
        for y in range(self.h):
            for x in range(self.w):
                sx = cx + (x + 0.5 - cx) / fx
                sy = by + (y + 0.5 - by) / fy if anchor == "bottom" else y + 0.5
                v = self.get(int(sx // 1), int(sy // 1))
                if v is not None:
                    out.set(x, y, v)
        return out

    def laid(self):
        """Turned a quarter anticlockwise and set down on the floor: a
        figure facing right falls on its back, head to the left."""
        x0, y0, x1, y1 = self.bbox()
        out = Canvas(self.w, self.h)
        h = y1 - y0 + 1
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                v = self.get(x, y)
                if v is None:
                    continue
                nx = (y - y0) + (self.w - h) // 2
                ny = style.FEET - (x1 - x)
                out.set(nx, ny, v)
        return out

    def dimmed(self, n=1):
        return self.copy().steps(lambda x, y, s: s - n)

    def lit_up(self, n=1):
        return self.copy().steps(lambda x, y, s: s + n)

    # --- colour ------------------------------------------------------------

    def render(self, mats, flash=False, outline=True):
        """Packed 0xRRGGBBAA pixels: each material in its ramp, then the
        outline round the figure. `flash` draws it in its lightest tones,
        as a creature looks in the instant it is hit."""
        m = dict(DEFAULT_MATS)
        m.update(mats)
        out = [0] * (self.w * self.h)
        for i, v in enumerate(self.px):
            if v is None:
                continue
            mat, step = v
            ramp = m.get(mat, mat)
            while ramp in m and m[ramp] != ramp:
                ramp = m[ramp]
            if ramp in FIXED:
                c = FIXED[ramp]
            elif mat in FIXED:
                c = FIXED[mat]
            else:
                if ramp not in style.RAMPS:
                    raise KeyError("no ramp for material %r (%r)" % (mat, ramp))
                c = style.tone(ramp, min(1, step + 2) if flash else step)
            if flash and c == style.OUTLINE and mat == "ink":
                c = style.tone("white", -1)
            out[i] = (c << 8) | 255
        if outline:
            o = (style.OUTLINE << 8) | 255
            edge = []
            for y in range(self.h):
                for x in range(self.w):
                    if out[y * self.w + x]:
                        continue
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and self.px[ny * self.w + nx] is not None:
                            edge.append(y * self.w + x)
                            break
            for i in edge:
                out[i] = o
        return out
