"""The Painted tileset's house style: how a shape is painted.

Every tile is lit from the top left. A painted shape gets a soft drop
shadow down and to the right, a dark warm outline, a fill that warms
towards the light and cools away from it, a brighter rim on the edges
that face the light and a darker one on the others, and a brush texture.
Kind modules build their pictures from these calls, so the whole set
shares one light and one hand.
"""

import math

from canvas import Canvas, clamp, mix, noise, smooth  # noqa: F401 (re-exported)

TILE = 64
# Towards the light: up and to the left.
LIGHT = (-0.6, -0.8)
OUTLINE = (34, 24, 20)
WARM = (255, 236, 196)
COOL = (28, 30, 58)


def tone(base, k):
    """`base` lit by k: 1 is itself, above 1 warmer and lighter, below 1
    cooler and darker."""
    if k >= 1.0:
        return mix(base[:3], WARM, clamp((k - 1.0) * 0.9))
    return mix(base[:3], COOL, clamp((1.0 - k) * 1.1))


def lit(base, shape, light=0.32, rim=0.5, rim_w=3.0, tex=None, tex_amp=0.10, alpha=1.0):
    """A colour function for Canvas.fill: `base` shaded over `shape`."""
    x0, y0, x1, y1 = shape.box
    bw, bh = max(1.0, x1 - x0), max(1.0, y1 - y0)
    d = shape.d
    lx, ly = LIGHT

    def color(x, y, depth):
        t = ((x - x0) / bw + (y - y0) / bh) * 0.5
        k = 1.0 + light * (0.5 - t) * 2.0
        if rim and depth < rim_w:
            gx = d(x + 0.5, y) - d(x - 0.5, y)
            gy = d(x, y + 0.5) - d(x, y - 0.5)
            ln = math.hypot(gx, gy)
            if ln > 1e-6:
                k += rim * (gx * lx + gy * ly) / ln * (1.0 - depth / rim_w)
        if tex is not None:
            k *= 1.0 + tex_amp * (tex[(int(y) % TILE) * TILE + int(x) % TILE] - 0.5) * 2.0
        c = tone(base, k)
        return (c[0], c[1], c[2], alpha)
    return color


def draw(c, shape, base, outline=OUTLINE, shadow=0.35, width=1.4, **kw):
    """Paint `shape` in `base`: drop shadow, outline, shaded fill."""
    if shadow:
        c.fill(shape.move(2, 3), (10, 8, 12, shadow), soft=3.0)
    if outline:
        c.fill(shape.grow(width), outline)
    c.fill(shape, lit(base, shape, **kw))


def glow(c, cx, cy, r, color, strength=0.8, power=2.0):
    """A soft round light: strongest at the centre, gone at r."""
    from canvas import circle
    s = circle(cx, cy, r)

    def col(x, y, depth):
        k = clamp(depth / r)
        return (color[0], color[1], color[2], strength * (k ** power))
    c.fill(s, col)


def ground_shadow(c, cx, cy, rx, ry, strength=0.4):
    """The soft shadow a thing standing on the floor casts under itself."""
    from canvas import ellipse
    s = ellipse(cx, cy, rx, ry)
    c.fill(s, lambda x, y, d: (12, 10, 14, strength * smooth(d / (ry * 0.9))))


def texture(c, tex, amp, box=None, tint=None):
    """Brush texture over what is painted already, keeping its alpha."""
    x0, y0, x1, y1 = (0, 0, c.w, c.h) if box is None else box
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            i = y * c.w + x
            if c.a[i] <= 0:
                continue
            k = 1.0 + amp * (tex[(y % TILE) * TILE + x % TILE] - 0.5) * 2.0
            c.r[i] *= k
            c.g[i] *= k
            c.b[i] *= k


def new():
    return Canvas(TILE, TILE)
