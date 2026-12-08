"""Sprites: grids of palette indices, the one picture type of the Lantern
tileset, and the house style's helpers.

A Sprite is `w` x `h` pixels (TILE x TILE for a tile), each a palette
index (see palette.py) or None for transparent. Everything here is
integer arithmetic, so a build is bit-for-bit the same on every machine.

Hand-designed pictures are authored as character grids in source, one
character per pixel, and a legend from character to palette entry:

    KEY = Sprite.from_grid([
        "..##..",
        ".#oo#.",
        "..##..",
    ], {"#": ("gold", 1), "o": ("gold", 3)})

`.` and ` ` are transparent; a legend value is a palette index or a
(ramp, level) pair. Grids smaller than the tile are placed with
`paste(other, x, y)`.

The house style, as helpers:
  outline(s)          selective outline: each transparent pixel touching
                      the sprite takes the darkest colour of the ramp it
                      touches (not a uniform black); the top-left side
                      can be one level lighter (`lit=True`), as the light
                      comes from there.
  s.light(mask, d)    lift (d > 0) or drop the pixels of a mask along
                      their own ramps; bevel() in shapes.py builds the
                      top-left light from it.
  s.flipped_h() / flipped_v() / rotated()
  s.recoloured({"stone": "earth"})   recolour by ramp: each pixel moves to
                      the same relative level of another ramp.
  hash2(x, y, seed) / hashi(...)     stable noise for placing details.
"""

from palette import INK, c, darkest, ramp, ramp_of, rgba, shift

TILE = 32


def hashi(*args):
    """A stable 32-bit hash of integers."""
    h = 0x811C9DC5
    for a in args:
        a = int(a) & 0xFFFFFFFF
        for _ in range(4):
            h ^= a & 255
            h = (h * 0x01000193) & 0xFFFFFFFF
            a >>= 8
    h ^= h >> 15
    h = (h * 0x2C1B3C6D) & 0xFFFFFFFF
    h ^= h >> 12
    return h


def hash2(x, y, seed=0):
    """A stable number in [0, 1) for a cell and a seed."""
    return hashi(x, y, seed) / 4294967296.0


def colour(v):
    """A legend value -- an index, a (ramp, level) pair or None -- as an index."""
    if v is None or isinstance(v, int):
        return v
    return c(v[0], v[1])


class Sprite:
    __slots__ = ("w", "h", "px")

    def __init__(self, w=TILE, h=TILE, fill=None):
        self.w, self.h = w, h
        self.px = [colour(fill)] * (w * h)

    # --- access -------------------------------------------------------------

    def inside(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x, y):
        return self.px[y * self.w + x] if self.inside(x, y) else None

    def set(self, x, y, v):
        if self.inside(x, y):
            self.px[y * self.w + x] = colour(v)

    def set_wrap(self, x, y, v):
        """Set a pixel, wrapping round the edges: for details on a tile
        that must join its neighbours seamlessly."""
        self.px[(y % self.h) * self.w + x % self.w] = colour(v)

    def get_wrap(self, x, y):
        return self.px[(y % self.h) * self.w + x % self.w]

    def copy(self):
        s = Sprite(self.w, self.h)
        s.px = list(self.px)
        return s

    def opaque(self):
        """The set of (x, y) that are not transparent."""
        w = self.w
        return {(i % w, i // w) for i, v in enumerate(self.px) if v is not None}

    # --- drawing -------------------------------------------------------------

    def fill(self, mask, v):
        v = colour(v)
        for x, y in mask:
            if self.inside(x, y):
                self.px[y * self.w + x] = v

    def fill_rect(self, x0, y0, x1, y1, v):
        """Fill [x0, x1) x [y0, y1)."""
        v = colour(v)
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                self.px[y * self.w + x] = v

    def paste(self, other, dx=0, dy=0):
        """Draw `other`'s opaque pixels over this one, offset by (dx, dy)."""
        for y in range(other.h):
            for x in range(other.w):
                v = other.px[y * other.w + x]
                if v is not None:
                    self.set(x + dx, y + dy, v)
        return self

    def light(self, mask, d):
        """Move each opaque pixel of `mask` `d` levels along its own ramp."""
        for x, y in mask:
            v = self.get(x, y)
            if v is not None:
                self.px[y * self.w + x] = shift(v, d)

    def map(self, fn, mask=None):
        """Replace each opaque pixel v (of `mask`, or all) with fn(x, y, v)."""
        pts = mask if mask is not None else self.opaque()
        for x, y in pts:
            v = self.get(x, y)
            if v is not None:
                self.px[y * self.w + x] = colour(fn(x, y, v))

    # --- transforms ----------------------------------------------------------

    def flipped_h(self):
        s = Sprite(self.w, self.h)
        for y in range(self.h):
            row = self.px[y * self.w:(y + 1) * self.w]
            s.px[y * self.w:(y + 1) * self.w] = row[::-1]
        return s

    def flipped_v(self):
        s = Sprite(self.w, self.h)
        for y in range(self.h):
            s.px[y * self.w:(y + 1) * self.w] = self.px[(self.h - 1 - y) * self.w:(self.h - y) * self.w]
        return s

    def rotated(self):
        """A quarter turn clockwise (square sprites)."""
        s = Sprite(self.h, self.w)
        for y in range(self.h):
            for x in range(self.w):
                s.px[x * s.w + (self.h - 1 - y)] = self.px[y * self.w + x]
        return s

    def recoloured(self, mapping):
        """Each pixel of a ramp named in `mapping` ({"stone": "earth"}, or
        {"stone": ("earth", d)} to shift by d levels too) moves to the same
        relative level of the other ramp."""
        s = self.copy()
        cache = {}
        for i, v in enumerate(s.px):
            if v is None:
                continue
            if v not in cache:
                name, level = ramp_of(v)
                if name in mapping:
                    to = mapping[name]
                    to, d = (to, 0) if isinstance(to, str) else to
                    n_from, n_to = len(ramp(name)), len(ramp(to))
                    lv = level if n_from == 1 else (level * (n_to - 1) + (n_from - 1) // 2) // (n_from - 1)
                    cache[v] = c(to, lv + d)
                else:
                    cache[v] = v
            s.px[i] = cache[v]
        return s

    # --- output --------------------------------------------------------------

    def packed(self):
        return [rgba(v) for v in self.px]

    @staticmethod
    def from_grid(rows, legend, w=None, h=None):
        """A sprite from character rows: each character a pixel, looked up
        in `legend`; `.` and ` ` are transparent. The sprite is the grid's
        size unless `w`/`h` are given (then the grid sits at the top left)."""
        gh = len(rows)
        gw = max(len(r) for r in rows) if rows else 0
        s = Sprite(w or gw, h or gh)
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch in ". ":
                    continue
                if ch not in legend:
                    raise KeyError("grid character %r has no legend entry" % ch)
                s.set(x, y, legend[ch])
        return s


N4 = ((0, -1), (-1, 0), (1, 0), (0, 1))


def outline(s, lit=True, inner=False):
    """The selective outline of `s`, as a new sprite.

    Every transparent pixel next to (4-neighbour) the sprite becomes the
    darkest colour of the ramp it touches -- preferring the neighbour
    below or right, the shadow side -- so a green slime is outlined in
    dark green and a stone in dark stone. With `lit`, outline pixels on
    the top-left (touching the sprite only from below or the right) are
    one level lighter, as the light comes from there. With `inner`, the
    outline is drawn on the sprite's own edge pixels instead of round
    them (for sprites that must keep their size)."""
    out = s.copy()
    w, h = s.w, s.h
    if inner:
        for y in range(h):
            for x in range(w):
                v = s.px[y * w + x]
                if v is None:
                    continue
                if any(s.get(x + dx, y + dy) is None for dx, dy in N4):
                    out.px[y * w + x] = darkest(v)
        return out
    for y in range(h):
        for x in range(w):
            if s.px[y * w + x] is not None:
                continue
            touch = {}
            for dx, dy in N4:
                v = s.get(x + dx, y + dy)
                if v is not None:
                    touch[(dx, dy)] = v
            if not touch:
                continue
            for pref in ((0, 1), (1, 0), (-1, 0), (0, -1)):
                if pref in touch:
                    v = touch[pref]
                    break
            o = darkest(v)
            if lit and set(touch) <= {(0, 1), (1, 0)}:
                o = shift(o, 1)
            out.px[y * w + x] = o
    return out


def ink_outline(s):
    """An outline in `ink` round every edge: for things that must stand out
    whatever they stand on (markers, the cursor)."""
    out = s.copy()
    for y in range(s.h):
        for x in range(s.w):
            if s.px[y * s.w + x] is None and any(s.get(x + dx, y + dy) is not None for dx, dy in N4):
                out.px[y * s.w + x] = INK
    return out
