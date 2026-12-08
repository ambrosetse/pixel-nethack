"""A small anti-aliased raster for the Painted tileset, in pure Python.

Shapes are signed distance functions (negative inside, in pixels), so an
edge is anti-aliased by its distance and a shape grows or shrinks by
adding to it. A Canvas holds straight RGBA as floats (colour 0-255, alpha
0-1) and composites with "source over". Everything is deterministic:
the same calls give the same pixels.
"""

import math


def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def mix(a, b, t):
    """Blend two colours (any length) by t in [0, 1]."""
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def scale(c, k):
    return tuple(v * k for v in c[:3]) + tuple(c[3:])


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


# --- shapes ------------------------------------------------------------------

class Shape:
    """A signed distance function `d(x, y)` and the box it can be inside,
    (x0, y0, x1, y1), which only limits where it is evaluated."""

    __slots__ = ("d", "box")

    def __init__(self, d, box):
        self.d = d
        self.box = box

    def grow(self, r):
        d = self.d
        x0, y0, x1, y1 = self.box
        return Shape(lambda x, y: d(x, y) - r, (x0 - r, y0 - r, x1 + r, y1 + r))

    def move(self, dx, dy):
        d = self.d
        x0, y0, x1, y1 = self.box
        return Shape(lambda x, y: d(x - dx, y - dy), (x0 + dx, y0 + dy, x1 + dx, y1 + dy))

    def __or__(self, other):
        a, b = self.d, other.d
        return Shape(lambda x, y: min(a(x, y), b(x, y)), _union_box(self.box, other.box))

    def __and__(self, other):
        a, b = self.d, other.d
        return Shape(lambda x, y: max(a(x, y), b(x, y)), _inter_box(self.box, other.box))

    def __sub__(self, other):
        a, b = self.d, other.d
        return Shape(lambda x, y: max(a(x, y), -b(x, y)), self.box)


def _union_box(a, b):
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))


def _inter_box(a, b):
    return (max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3]))


def union(*shapes):
    out = shapes[0]
    for s in shapes[1:]:
        out = out | s
    return out


def circle(cx, cy, r):
    return Shape(lambda x, y: math.hypot(x - cx, y - cy) - r, (cx - r, cy - r, cx + r, cy + r))


def ellipse(cx, cy, rx, ry):
    k = min(rx, ry)
    return Shape(lambda x, y: (math.hypot((x - cx) / rx, (y - cy) / ry) - 1.0) * k,
                 (cx - rx, cy - ry, cx + rx, cy + ry))


def box(x0, y0, x1, y1, r=0.0):
    """A rectangle from (x0, y0) to (x1, y1), corners rounded by r."""
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hx, hy = (x1 - x0) / 2.0 - r, (y1 - y0) / 2.0 - r

    def d(x, y):
        qx, qy = abs(x - cx) - hx, abs(y - cy) - hy
        ox, oy = max(qx, 0.0), max(qy, 0.0)
        return math.hypot(ox, oy) + min(max(qx, qy), 0.0) - r
    return Shape(d, (x0, y0, x1, y1))


def segment(ax, ay, bx, by, r):
    """A capsule: the line from a to b, r thick on each side."""
    dx, dy = bx - ax, by - ay
    ll = dx * dx + dy * dy or 1e-9

    def d(x, y):
        px, py = x - ax, y - ay
        h = clamp((px * dx + py * dy) / ll)
        return math.hypot(px - dx * h, py - dy * h) - r
    return Shape(d, (min(ax, bx) - r, min(ay, by) - r, max(ax, bx) + r, max(ay, by) + r))


def polyline(points, r):
    return union(*[segment(a[0], a[1], b[0], b[1], r) for a, b in zip(points, points[1:])])


def polygon(points):
    """A closed polygon, either winding."""
    pts = list(points)
    n = len(pts)

    def d(x, y):
        best = (x - pts[0][0]) ** 2 + (y - pts[0][1]) ** 2
        s = 1.0
        j = n - 1
        for i in range(n):
            xi, yi = pts[i]
            xj, yj = pts[j]
            ex, ey = xj - xi, yj - yi
            wx, wy = x - xi, y - yi
            h = clamp((wx * ex + wy * ey) / ((ex * ex + ey * ey) or 1e-9))
            bx, by = wx - ex * h, wy - ey * h
            dd = bx * bx + by * by
            if dd < best:
                best = dd
            c1, c2, c3 = y >= yi, y < yj, ex * wy > ey * wx
            if (c1 and c2 and c3) or (not c1 and not c2 and not c3):
                s = -s
            j = i
        return s * math.sqrt(best)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return Shape(d, (min(xs), min(ys), max(xs), max(ys)))


def star(cx, cy, r_out, r_in, points, turn=0.0):
    pts = []
    for i in range(points * 2):
        a = turn + math.pi * i / points - math.pi / 2
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return polygon(pts)


def ring(cx, cy, r, w):
    return Shape(lambda x, y: abs(math.hypot(x - cx, y - cy) - r) - w,
                 (cx - r - w, cy - r - w, cx + r + w, cy + r + w))


# --- noise -------------------------------------------------------------------

def hash2(ix, iy, seed=0):
    """A steady number in [0, 1) for an integer lattice point."""
    h = (ix * 374761393 + iy * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h ^= h >> 16
    return (h & 0xFFFFFF) / 16777216.0


_noise_cache = {}


def noise(seed, cell, size=64, octaves=3):
    """Tileable value noise over a size x size square, as a flat list in
    [0, 1): `cell` is the lattice spacing of the first octave, and the
    pattern repeats every `size` pixels so neighbouring tiles join."""
    key = (seed, cell, size, octaves)
    if key in _noise_cache:
        return _noise_cache[key]
    out = [0.0] * (size * size)
    amp, total = 1.0, 0.0
    c = cell
    for o in range(octaves):
        period = max(1, size // c)
        lattice = [[hash2(i, j, seed * 31 + o) for i in range(period)] for j in range(period)]
        for y in range(size):
            fy = (y + 0.5) / c
            j0 = int(fy)
            ty = smooth(fy - j0)
            r0, r1 = lattice[j0 % period], lattice[(j0 + 1) % period]
            row = y * size
            for x in range(size):
                fx = (x + 0.5) / c
                i0 = int(fx)
                tx = smooth(fx - i0)
                i0p, i1p = i0 % period, (i0 + 1) % period
                a = r0[i0p] + (r0[i1p] - r0[i0p]) * tx
                b = r1[i0p] + (r1[i1p] - r1[i0p]) * tx
                out[row + x] += (a + (b - a) * ty) * amp
        total += amp
        amp *= 0.5
        c = max(1, c // 2)
    out = [v / total for v in out]
    _noise_cache[key] = out
    return out


# --- canvas ------------------------------------------------------------------

class Canvas:
    def __init__(self, w=64, h=64):
        self.w, self.h = w, h
        n = w * h
        self.r = [0.0] * n
        self.g = [0.0] * n
        self.b = [0.0] * n
        self.a = [0.0] * n

    def copy(self):
        c = Canvas(self.w, self.h)
        c.r, c.g, c.b, c.a = self.r[:], self.g[:], self.b[:], self.a[:]
        return c

    def put(self, i, r, g, b, a):
        """Composite one pixel, straight colour, alpha in [0, 1]."""
        if a <= 0.0:
            return
        if a >= 1.0:
            self.r[i], self.g[i], self.b[i], self.a[i] = r, g, b, 1.0
            return
        da = self.a[i]
        keep = da * (1.0 - a)
        oa = a + keep
        self.r[i] = (r * a + self.r[i] * keep) / oa
        self.g[i] = (g * a + self.g[i] * keep) / oa
        self.b[i] = (b * a + self.b[i] * keep) / oa
        self.a[i] = oa

    def _range(self, box, pad=1.5):
        x0 = max(0, int(math.floor(box[0] - pad)))
        y0 = max(0, int(math.floor(box[1] - pad)))
        x1 = min(self.w, int(math.ceil(box[2] + pad)) + 1)
        y1 = min(self.h, int(math.ceil(box[3] + pad)) + 1)
        return x0, y0, x1, y1

    def fill(self, shape, color, alpha=1.0, soft=1.0):
        """Fill `shape` with `color`: a colour tuple, (r, g, b) or (r, g, b, a),
        or a function (x, y, depth) -> such a tuple, where depth is how far
        inside the shape the pixel is. `soft` widens the anti-aliased edge."""
        d = shape.d
        x0, y0, x1, y1 = self._range(shape.box, soft + 0.5)
        call = callable(color)
        if not call:
            cr, cg, cb = color[:3]
            ca = color[3] if len(color) > 3 else 1.0
        w = self.w
        half = soft * 0.5
        for y in range(y0, y1):
            py = y + 0.5
            for x in range(x0, x1):
                px = x + 0.5
                dist = d(px, py)
                if dist >= half:
                    continue
                cov = 1.0 if dist <= -half else (half - dist) / soft
                if call:
                    col = color(px, py, -dist)
                    if col is None:
                        continue
                    cr, cg, cb = col[:3]
                    ca = col[3] if len(col) > 3 else 1.0
                self.put(y * w + x, cr, cg, cb, cov * ca * alpha)

    def shade(self, fn, box=None):
        """Paint every pixel in box (default: all) with fn(x, y) -> colour
        tuple with alpha, or None to leave it."""
        x0, y0, x1, y1 = (0, 0, self.w, self.h) if box is None else self._range(box, 0)
        w = self.w
        for y in range(y0, y1):
            for x in range(x0, x1):
                col = fn(x + 0.5, y + 0.5)
                if col is None:
                    continue
                self.put(y * w + x, col[0], col[1], col[2], col[3] if len(col) > 3 else 1.0)

    def paste(self, other, dx=0, dy=0, alpha=1.0):
        for y in range(other.h):
            ty = y + dy
            if ty < 0 or ty >= self.h:
                continue
            for x in range(other.w):
                tx = x + dx
                if tx < 0 or tx >= self.w:
                    continue
                i = y * other.w + x
                a = other.a[i] * alpha
                if a > 0:
                    self.put(ty * self.w + tx, other.r[i], other.g[i], other.b[i], a)

    def crop(self, x0, y0, w, h):
        c = Canvas(w, h)
        for y in range(h):
            src = (y + y0) * self.w + x0
            dst = y * w
            c.r[dst:dst + w] = self.r[src:src + w]
            c.g[dst:dst + w] = self.g[src:src + w]
            c.b[dst:dst + w] = self.b[src:src + w]
            c.a[dst:dst + w] = self.a[src:src + w]
        return c

    def map(self, fn):
        """Replace every pixel's colour by fn(r, g, b, a, x, y) -> (r, g, b, a)."""
        w = self.w
        for i in range(w * self.h):
            if self.a[i] > 0:
                self.r[i], self.g[i], self.b[i], self.a[i] = fn(
                    self.r[i], self.g[i], self.b[i], self.a[i], i % w, i // w)

    def packed(self):
        """Pixels as 0xRRGGBBAA ints, fully transparent ones as 0 (the
        format of tools/tilesets/pixelscale.py)."""
        out = []
        for r, g, b, a in zip(self.r, self.g, self.b, self.a):
            al = int(clamp(a) * 255 + 0.5)
            if al == 0:
                out.append(0)
                continue
            out.append((_byte(r) << 24) | (_byte(g) << 16) | (_byte(b) << 8) | al)
        return out


def _byte(v):
    v = int(v + 0.5)
    return 0 if v < 0 else 255 if v > 255 else v
