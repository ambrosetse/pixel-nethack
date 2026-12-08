"""Masks -- sets of (x, y) pixels -- and the top-left light applied to them.

Shapes are rasterized hard-edged (no anti-aliasing: pixel art), with only
+ - * / and sqrt, which IEEE makes exact everywhere, so a build is the
same on every machine. No sin/cos from the maths library: `wave()` is a
polynomial stand-in that is.

    rect(x0, y0, x1, y1)        [x0, x1) x [y0, y1)
    ellipse(cx, cy, rx, ry)     centre and radii in pixels (halves allowed)
    disc(cx, cy, r)
    line(x0, y0, x1, y1, t=1)   Bresenham, t pixels thick
    polygon([(x, y), ...])      filled, even-odd
    edge(mask, side)            the pixels of a mask on one side: "top",
                                "left", "bottom", "right", "tl", "br"

The house light comes from the top left:
    bevel(s, mask, up=1, down=-1)      lift the top-left rim, drop the
                                       bottom-right rim, along each pixel's ramp
    shade_round(s, mask, ramp, levels) fill a mask as a lit rounded body:
                                       banded levels of one ramp (no gradients,
                                       no dither), lightest at the top left
"""

from palette import c, ramp as ramp_indices
from sprite import TILE


def rect(x0, y0, x1, y1):
    return {(x, y) for y in range(y0, y1) for x in range(x0, x1)}


def ellipse(cx, cy, rx, ry):
    out = set()
    if rx <= 0 or ry <= 0:
        return out
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            dx = (x + 0.5 - cx) / rx
            dy = (y + 0.5 - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                out.add((x, y))
    return out


def disc(cx, cy, r):
    return ellipse(cx, cy, r, r)


def line(x0, y0, x1, y1, t=1):
    pts = set()
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    x, y = x0, y0
    while True:
        pts.add((x, y))
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy
    if t <= 1:
        return pts
    out = set()
    lo = -(t // 2)
    for x, y in pts:
        for oy in range(lo, lo + t):
            for ox in range(lo, lo + t):
                out.add((x + ox, y + oy))
    return out


def polyline(points, t=1):
    out = set()
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        out |= line(x0, y0, x1, y1, t)
    return out


def polygon(points):
    out = set()
    ys = [p[1] for p in points]
    n = len(points)
    for y in range(int(min(ys)) - 1, int(max(ys)) + 2):
        yc = y + 0.5
        xs = []
        for i in range(n):
            (x0, y0), (x1, y1) = points[i], points[(i + 1) % n]
            if (y0 <= yc < y1) or (y1 <= yc < y0):
                xs.append(x0 + (yc - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for a, b in zip(xs[0::2], xs[1::2]):
            for x in range(int(a + 0.5), int(b + 0.5)):
                out.add((x, y))
    return out


def translate(mask, dx, dy):
    return {(x + dx, y + dy) for x, y in mask}


def clip(mask, w=TILE, h=TILE):
    return {(x, y) for x, y in mask if 0 <= x < w and 0 <= y < h}


def edge(mask, side):
    """The pixels of `mask` whose neighbour on `side` is outside it."""
    dirs = {"top": [(0, -1)], "left": [(-1, 0)], "bottom": [(0, 1)], "right": [(1, 0)],
            "tl": [(0, -1), (-1, 0)], "br": [(0, 1), (1, 0)]}[side]
    return {(x, y) for x, y in mask if any((x + dx, y + dy) not in mask for dx, dy in dirs)}


def bevel(s, mask, up=1, down=-1):
    """The house light on a flat shape: its top-left rim `up` levels
    lighter, its bottom-right rim `down` levels darker (each pixel along
    its own ramp). A pixel on both rims (a thin part) keeps the top-left."""
    tl = edge(mask, "tl")
    br = edge(mask, "br") - tl
    if up:
        s.light(tl, up)
    if down:
        s.light(br, down)


# The light, as a direction: from the top left and in front. Normalized.
_L = (-0.48, -0.6, 0.64)


def shade_round(s, mask, ramp, levels, cx=None, cy=None, rx=None, ry=None):
    """Fill `mask` as a rounded body lit from the top left, in bands of
    `ramp` -- `levels` is (darkest, lightest) level used. The body is
    treated as an ellipsoid with centre (cx, cy) and radii (rx, ry),
    by default the mask's bounding box."""
    if not mask:
        return
    xs = [p[0] for p in mask]
    ys = [p[1] for p in mask]
    if cx is None:
        cx = (min(xs) + max(xs) + 1) / 2.0
        rx = (max(xs) - min(xs) + 1) / 2.0
    if cy is None:
        cy = (min(ys) + max(ys) + 1) / 2.0
        ry = (max(ys) - min(ys) + 1) / 2.0
    lo, hi = levels
    n = len(ramp_indices(ramp))
    for x, y in mask:
        nx = (x + 0.5 - cx) / rx
        ny = (y + 0.5 - cy) / ry
        d = nx * nx + ny * ny
        nz = (1.0 - d) ** 0.5 if d < 1.0 else 0.0
        k = nx * _L[0] + ny * _L[1] + nz * _L[2]       # -1 .. 1
        k = (k + 0.35) / 1.25                          # mostly 0 .. 1
        k = 0.0 if k < 0 else (1.0 if k > 1 else k)
        lv = lo + int(k * (hi - lo) + 0.5)
        s.set(x, y, c(ramp, min(n - 1, lv)))


def wave(t):
    """A sine-like wave of t in turns (period 1), from -1 to 1, with only
    exact arithmetic (Bhaskara's approximation)."""
    t = t - int(t)
    if t < 0:
        t += 1.0
    sign = 1.0
    if t >= 0.5:
        t -= 0.5
        sign = -1.0
    x = t * 360.0
    return sign * 4.0 * x * (180.0 - x) / (40500.0 - x * (180.0 - x))
