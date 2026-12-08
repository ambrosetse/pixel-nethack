"""Per-class parametric bodies: the base the creature generators build on,
so a monster with no hand-designed sprite still looks like it belongs
beside one that has.

    body(plan, ramp, size=1.0, accent=None, seed=0, frame=0) -> Sprite

`plan` is one of PLANS -- a body plan, one per kind of anatomy, which a
NetHack monster class maps to (the class -> plan table belongs to the
monster module, not here). `ramp` is the body's palette ramp (see
palette.py); `size` scales it, 0.4 (a newt) to 1.0 (fills the tile);
`accent` is a second ramp for eyes, markings or a belly; `seed` varies
small proportions so two monsters of one plan differ; `frame` 1 is the
second animation frame (a breath: the body one pixel lower and wider at
the foot). Every body stands on the tile's ground line (FOOT) and is
centred, lit from the top left, and outlined with outline() from
sprite.py, so it follows the house style without further work.

A plan is a function (s, p) -> None drawing into a blank sprite, where
`p` is a Params; new plans are added to PLANS.
"""

from palette import c
from shapes import disc, ellipse, line, polygon, rect, shade_round
from sprite import Sprite, TILE, hash2, outline

FOOT = 29          # the ground line bodies stand on
CX = 16


class Params:
    __slots__ = ("ramp", "size", "accent", "seed", "frame")

    def __init__(self, ramp, size, accent, seed, frame):
        self.ramp, self.size, self.accent, self.seed, self.frame = ramp, size, accent, seed, frame

    def k(self, n):
        """A length `n` px at full size, scaled to this body."""
        return max(1, int(n * self.size + 0.5))

    def jitter(self, i, amount):
        """A stable offset in [-amount, amount] for proportion `i`."""
        return int(hash2(i, self.seed, 7) * (2 * amount + 1)) - amount


def _eyes(s, p, x, y, gap):
    eye = c(p.accent or "white", 3)
    s.set(x, y, eye)
    if gap:
        s.set(x + gap, y, eye)


def blob(s, p):
    """Jellies, puddings, lichens, molds: a dome on the ground."""
    rx = p.k(12) + p.jitter(1, 1)
    ry = p.k(9) + p.jitter(2, 1)
    breath = p.frame
    m = ellipse(CX, FOOT - ry + 1 + breath, rx + breath, ry)
    m = {(x, y) for x, y in m if y <= FOOT}
    shade_round(s, m, p.ramp, (1, 4))
    _eyes(s, p, CX - 2, FOOT - ry + 3 + breath, 4)


def biped(s, p):
    """Humanoids: kobolds, gnomes, dwarves, orcs, giants, the @s."""
    h = p.k(24)
    head = p.k(5)
    top = FOOT - h + p.frame
    body_w = p.k(6) + p.jitter(3, 1)
    torso = rect(CX - body_w, top + head * 2, CX + body_w, FOOT - p.k(7))
    shade_round(s, torso, p.ramp, (1, 4))
    legs = rect(CX - body_w + 1, FOOT - p.k(7), CX - 1, FOOT + 1) | rect(CX + 1, FOOT - p.k(7), CX + body_w - 1, FOOT + 1)
    shade_round(s, legs, p.ramp, (0, 2))
    arms = line(CX - body_w - 1, top + head * 2 + 1, CX - body_w - 1, FOOT - p.k(8), 2) | \
        line(CX + body_w, top + head * 2 + 1, CX + body_w, FOOT - p.k(8), 2)
    shade_round(s, arms, p.ramp, (1, 3))
    hm = disc(CX, top + head, head)
    shade_round(s, hm, p.accent or "skin", (1, 3))
    if head >= 3:
        _eyes(s, p, CX - 2, top + head, 3)


def quadruped(s, p):
    """Dogs, cats, horses, rodents, lizards: a long body on four legs."""
    length = p.k(22) + p.jitter(4, 2)
    height = p.k(9)
    leg = p.k(6)
    y = FOOT - leg - height // 2 + p.frame
    x0 = CX - length // 2
    torso = ellipse(CX, y, length / 2.0, height / 2.0)
    shade_round(s, torso, p.ramp, (1, 4))
    for lx in (x0 + 2, x0 + 5, CX + length // 2 - 6, CX + length // 2 - 3):
        s.fill(rect(lx, y + height // 2 - 1, lx + 2, FOOT + 1), c(p.ramp, 1))
    hr = max(2, p.k(4))
    head = disc(x0 - hr // 2, y - hr, hr)
    shade_round(s, head, p.ramp, (2, 4))
    _eyes(s, p, x0 - hr // 2 - 1, y - hr - 1, 0)
    s.fill(line(CX + length // 2, y - 1, CX + length // 2 + p.k(5), y - p.k(4)), c(p.ramp, 2))


def serpent(s, p):
    """Snakes, eels, worms: a coiled S on the ground."""
    t = max(2, p.k(4))
    pts = [(CX + 9, FOOT - 2), (CX + 3, FOOT - 1), (CX - 6, FOOT - 4), (CX - 7, FOOT - 9),
           (CX + 2, FOOT - 12 + p.frame), (CX + 5, FOOT - 17 + p.frame)]
    pts = [(CX + int((x - CX) * p.size), FOOT - int((FOOT - y) * p.size)) for x, y in pts]
    m = set()
    for a, b in zip(pts, pts[1:]):
        m |= line(a[0], a[1], b[0], b[1], t)
    shade_round(s, m, p.ramp, (1, 4))
    hx, hy = pts[-1]
    shade_round(s, disc(hx, hy, t), p.ramp, (2, 4))
    _eyes(s, p, hx, hy - 1, 0)


def flyer(s, p):
    """Bats, birds, flying insects: a small body between spread wings,
    off the ground."""
    by = FOOT - p.k(14) - (1 - p.frame) * 2
    bw = p.k(4)
    span = p.k(13)
    wing_up = 0 if p.frame else p.k(4)
    for side in (-1, 1):
        tip = (CX + side * span, by - wing_up)
        wing = polygon([(CX, by - 2), tip, (CX + side * (span - 2), by + 3), (CX, by + 3)])
        shade_round(s, wing, p.ramp, (0, 3))
    shade_round(s, ellipse(CX, by, bw, bw + 1), p.ramp, (1, 4))
    _eyes(s, p, CX - 1, by - 1, 2)


PLANS = {"blob": blob, "biped": biped, "quadruped": quadruped, "serpent": serpent, "flyer": flyer}


def body(plan, ramp, size=1.0, accent=None, seed=0, frame=0):
    """One creature body of `plan`, outlined, as a TILE x TILE sprite."""
    s = Sprite(TILE, TILE)
    PLANS[plan](s, Params(ramp, size, accent, seed, frame))
    return outline(s)
