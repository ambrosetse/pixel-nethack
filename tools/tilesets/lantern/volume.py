"""Volume light: the form light of a flat shape read as a rounded solid.

A shape (a set of pixels) is given a height that rises from its outline
like a dome -- each pixel's height a function of its distance to the
nearest pixel outside -- and each pixel's surface normal is read off that
height. The key light comes from the top left and a little in front, so
a pixel facing it is lit and one facing away is in shadow:

    steps(pts)       {(x, y): tone step}, -2 .. +2, for one shape
    shades(pts)      {(x, y): n . L}, -1 .. 1, the light before banding

The tone steps, by how squarely a pixel faces the light (BANDS):
  +2  the highlight          +1  the lit side          0  the half tone
  -1  the core shadow        -2  the deepest shadow
and on the shadow side, a pixel on the outline takes one step back: the
reflected light that comes back off the ground and the room, so a form's
darkest tone sits inside its edge (the core shadow), not on it.

Everything is integer-seeded float arithmetic on small grids, so the
result is the same on every machine.
"""

from math import sqrt

LIGHT = (-0.55, -0.72, 0.42)          # towards the light: left, up, out of the picture
_LN = sqrt(sum(a * a for a in LIGHT))
LIGHT = tuple(a / _LN for a in LIGHT)

# (least n . L, tone step), brightest first; a pixel takes the first band it reaches.
BANDS = ((0.74, 2), (0.53, 1), (0.27, 0), (-0.02, -1))
DEEPEST = -2

N8 = ((-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1))


DIAGONAL = 1.41      # a diagonal step's length in the distance transform


def depth(pts, most=5):
    """{(x, y): distance to the nearest pixel outside `pts`}, about 1 on
    the outline, near-Euclidean (a two-pass chamfer), capped at `most`."""
    pts = set(pts)
    if not pts:
        return {}
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs) - 1, max(xs) + 1, min(ys) - 1, max(ys) + 1
    big = float(most)
    d = {}
    forward = ((-1, -1, DIAGONAL), (0, -1, 1.0), (1, -1, DIAGONAL), (-1, 0, 1.0))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x, y) not in pts:
                continue
            best = big
            for dx, dy, w in forward:
                q = (x + dx, y + dy)
                best = min(best, (d[q] if q in pts else 0.0) + w)
            d[(x, y)] = best
    backward = ((1, 1, DIAGONAL), (0, 1, 1.0), (-1, 1, DIAGONAL), (1, 0, 1.0))
    for y in range(y1, y0 - 1, -1):
        for x in range(x1, x0 - 1, -1):
            if (x, y) not in pts:
                continue
            best = d[(x, y)]
            for dx, dy, w in backward:
                q = (x + dx, y + dy)
                best = min(best, (d[q] if q in pts else 0.0) + w)
            d[(x, y)] = min(best, big)
    return d


def _height(d, most):
    """A dome's height at distance `d` in from the edge of a shape `most` deep."""
    t = min(d, most) - 0.5
    return sqrt(max(0.0, t * (2 * most - t)))


def shades(pts, most=5, flat=1.6):
    """{(x, y): n . L} of each pixel of `pts` read as a dome; `flat` is the
    normal's depth (larger, a flatter, more evenly lit form)."""
    dist = depth(pts, most)
    raw = {p: _height(d, most) for p, d in dist.items()}
    h = {}
    for (x, y) in raw:          # smoothed once, so the normals turn evenly
        ring = [raw.get((x + dx, y + dy), 0.0) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
        h[(x, y)] = (sum(ring) + 2 * raw[(x, y)]) / 11.0
    lx, ly, lz = LIGHT
    out = {}
    for (x, y) in dist:
        gx = (h.get((x + 1, y), 0.0) - h.get((x - 1, y), 0.0)) / 2
        gy = (h.get((x, y + 1), 0.0) - h.get((x, y - 1), 0.0)) / 2
        nx, ny, nz = -gx, -gy, flat
        n = sqrt(nx * nx + ny * ny + nz * nz)
        out[(x, y)] = (nx * lx + ny * ly + nz * lz) / n
    return out


def band(s):
    """The tone step of a pixel whose n . L is `s`."""
    for least, step in BANDS:
        if s >= least:
            return step
    return DEEPEST


def steps(pts, most=5, flat=1.6, bounce=True):
    """{(x, y): tone step} for `pts` read as a lit dome, with the reflected
    light on its shadow-side outline (`bounce`)."""
    sh = shades(pts, most, flat)
    pts = set(sh)
    out = {}
    for p, s in sh.items():
        k = band(s)
        if bounce and k < 0 and any((p[0] + dx, p[1] + dy) not in pts for dx, dy in ((1, 0), (0, 1))):
            k += 1
        out[p] = k
    return out
