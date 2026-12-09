"""Creature motion in material space, and the Body every monster
generator hands back: one still picture as a kit material map (kit.Mat)
that is posed for each frame -- breathing, blinking, a tail's flick, a
step, a lunge, a flinch, a fall -- and lit once per frame by kit.render,
so every frame keeps the kit's light, rim and outline.

    b = Body(mat, mats, hip=21, gait="legs")
    b.still()           # the first frame, a Sprite
    b.anim()            # anim.Anim: idle 4 with times, walk, attack, hurt, death

A gait picks how a body moves (GAITS):

    legs      four or more legs, side on: breath, a tail flick, a stride
    upright   two legs: breath, a glance, a step, a swing
    float     hovers: bobs, drifts, dives, drops to the ground and dies
    wings     flies: the wings beat between its picture and `alt`
    slime     no legs, soft: squashes and stretches, melts flat
    serpent   no legs, long: ripples, rears and strikes, rolls over
    rooted    grows in place: swells and settles, puffs, withers

`hip` is the row (absolute) above which the upper body breathes and
leans while the legs stay planted. A gait may be given a `tweak(name,
i, mat)` that adds the creature's own motion to frame i of `name`
("idle", "walk", ...), so a hand-drawn monster keeps the generic timing
and gains its own wing beat, tail swish or wobble.

The class generators of the pictures drawn before the kit (creatures.py,
figure.py) draw into a Mat through FIG, the old grid letters as kit
slots, and their old ramps are moved to the kit's longer ones (kitify),
so every monster shares the heroes' tones, light and outline.
"""

from anim import Anim
from figure import DEFAULTS, LETTERS
from kit import FOOT, Mat, render
from sprite import TILE

# --- the old grid letters as kit material cells ---------------------------------

FIG = {ch: v for ch, v in LETTERS.items()}
FIG["k"] = ("ink", 0)
FIG["*"] = ("white", 0)

# The ramps of the first palette and the kit ramp each moves to.
KIT_OF = {"stone": "linen", "earth": "leather", "moss": "forest", "water": "azure", "blood": "crimson",
          "skin": "flesh", "gold": "brass", "magic": "violet", "fire": "saffron"}


def kitify(spec):
    """(ramp, level) of the first palette as the matching kit ramp, at the
    same place along it."""
    import palette
    ramp, level = spec
    to = KIT_OF.get(ramp)
    if to is None:
        return spec
    n, m = len(palette.RAMPS[ramp]), len(palette.RAMPS[to])
    level = max(0, min(n - 1, level))
    return to, (level * (m - 1) * 2 + (n - 1)) // (2 * (n - 1))


def paint(m, rows, x=0, y=0, flip=False):
    """Grid `rows` in the old letters (figure.LETTERS) onto Mat `m`."""
    return m.paint(rows, x, y, flip, legend=FIG)


def kit_mats(mats, m=None, defaults=DEFAULTS):
    """`mats` for kit.render: each slot the matching kit ramp, slots the
    picture uses without naming them from `defaults`."""
    out = {k: kitify(v) for k, v in mats.items()}
    if m is not None:
        for v in m.cells:
            if v is not None and v[0] not in out and v[0] in defaults:
                out[v[0]] = kitify(defaults[v[0]])
    return out


# --- moves on a material map ---------------------------------------------------------

def bbox(m):
    return m.bbox() or (0, 0, 1, 1)


def moved(m, dx, dy):
    return m.shifted(dx, dy)


def breathe(m, hip, d=1):
    """The rows above `hip` sink `d`; the legs stay."""
    return m.shifted(0, d, rows=(0, hip)) if hip else m.copy()


def lean(m, hip, dx):
    """The rows above `hip` lean `dx` (left is forward: bodies face left)."""
    return m.shifted(dx, 0, rows=(0, hip)) if hip else m.shifted(dx, 0)


def region(m, keep):
    """Two maps: the cells where keep(x, y) holds, and the rest."""
    a, b = Mat(m.w, m.h), Mat(m.w, m.h)
    for i, v in enumerate(m.cells):
        if v is not None:
            (a if keep(i % m.w, i // m.w) else b).cells[i] = v
    return a, b


def move_part(m, keep, dx, dy, under=False):
    """The cells where keep(x, y) holds moved by (dx, dy), drawn over the
    rest (or under it)."""
    part, rest = region(m, keep)
    if under:
        return part.shifted(dx, dy).paste(rest)
    return rest.paste(part.shifted(dx, dy))


def eyes(m):
    """The eye cells: "eye" material, or ink with material on four sides."""
    out = []
    for i, v in enumerate(m.cells):
        if v is None:
            continue
        x, y = i % m.w, i // m.w
        if v[0] == "eye" or (v[0] == "ink" and all(m.get(x + a, y + b) not in (None,) and
                                                    m.get(x + a, y + b)[0] != "ink"
                                                    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))):
            out.append((x, y))
    return out


def blink(m):
    """Eyes shut: each eye cell takes the material above it, a shade down."""
    out = m.copy()
    for x, y in eyes(m):
        lid = m.get(x, y - 1)
        if lid is None or lid[0] in ("eye", "ink", "white"):
            lid = m.get(x - 1, y) or m.get(x + 1, y)
        if lid is None or lid[0] in ("eye", "ink", "white"):
            continue
        out.set(x, y, (lid[0], lid[1] - 1))
    return out


def stride(m, hip, d):
    """The legs under `hip` spread: the front half (left) forward by `d`,
    the back half back by `d` (d < 0 gathers them)."""
    if not hip:
        return m.copy()
    x0, _, x1, _ = bbox(m)
    cx = (x0 + x1) // 2
    front = move_part(m, lambda x, y: y >= hip and x < cx, -d, 0)
    return move_part(front, lambda x, y: y >= hip and x >= cx - d and x >= cx, d, 0)


def step(m, hip, side):
    """One foot lifted (side -1: the viewer's left one, +1: the right)."""
    if not hip:
        return m.copy()
    x0, _, x1, y1 = bbox(m)
    cx = (x0 + x1) // 2
    return move_part(m, lambda x, y: y >= hip + (y1 - hip) // 2 and (x < cx if side < 0 else x >= cx), 0, -1)


def tail(m, hip, d=-1, w=4):
    """The hindmost `w` columns above `hip` raised `d` rows (negative is up)."""
    x0, y0, x1, _ = bbox(m)
    lim = hip if hip else bbox(m)[3]
    return move_part(m, lambda x, y: x >= x1 - w and y < lim, 0, d)


def glance(m, rows=0.3, dx=-1):
    """The top of the body (a head) turned: shifted `dx`."""
    _, y0, _, y1 = bbox(m)
    lim = y0 + max(2, int((y1 - y0) * rows))
    return move_part(m, lambda x, y: y < lim, dx, 0)


def squash(m, keep):
    """Pressed toward the ground: each row's height above the bottom
    times `keep` (< 1), rows that meet merging."""
    _, y0, _, y1 = bbox(m)
    g = y1 - 1
    out = Mat(m.w, m.h)
    for y in range(y0, y1):
        ny = g - int((g - y) * keep + 0.5)
        for x in range(m.w):
            v = m.get(x, y)
            if v is not None:
                out.set(x, ny, v)
    return out


def widen(m, d=1, below=None):
    """Each row's run carried `d` further out on both sides (rows at or
    under `below` only, when given)."""
    out = m.copy()
    for y in range(m.h):
        if below is not None and y < below:
            continue
        xs = [x for x in range(m.w) if m.get(x, y) is not None]
        if not xs:
            continue
        a, b = min(xs), max(xs)
        for i in range(1, d + 1):
            out.set(a - i, y, m.get(a, y))
            out.set(b + i, y, m.get(b, y))
    return out


def grow(m, at):
    """Stretched up one row from row `at`: the rows above it rise, that row
    doubles."""
    out = m.shifted(0, -1, rows=(0, at + 1))
    for x in range(m.w):
        v = m.get(x, at)
        if v is not None:
            out.set(x, at, v)
    return out


def wave(m, phase, amp=1, start=None):
    """A ripple along the body: each column from `start` rises and falls."""
    x0, _, x1, _ = bbox(m)
    start = x0 + (x1 - x0) // 4 if start is None else start
    out = Mat(m.w, m.h)
    for x in range(m.w):
        k = (x - start + phase) % 8
        dy = 0 if x < start else (-amp if k < 2 else (amp if 4 <= k < 6 else 0))
        for y in range(m.h):
            v = m.get(x, y)
            if v is not None:
                out.set(x, y + dy, v)
    return out


def vflip(m):
    out = Mat(m.w, m.h)
    for y in range(m.h):
        out.cells[(m.h - 1 - y) * m.w:(m.h - y) * m.w] = m.cells[y * m.w:(y + 1) * m.w]
    return out


def ground(m, centre=True):
    """Moved so its lowest row is FOOT (the outline goes under it), and
    centred across the cell when `centre`."""
    x0, _, x1, y1 = bbox(m)
    dx = (TILE - (x1 - x0)) // 2 - x0 if centre else 0
    return m.shifted(dx, FOOT - (y1 - 1))


def lie(m):
    """Laid on the ground: a tall body on its side, head to the left; a
    long one rolled over, feet up."""
    x0, y0, x1, y1 = bbox(m)
    if (y1 - y0) > (x1 - x0):
        return ground(m.rotated(clockwise=False))
    return ground(squash(vflip(m), 0.8))


def tint(m, slot, d):
    """Every cell of `slot` `d` steps lighter: a glow that pulses."""
    out = m.copy()
    for i, v in enumerate(out.cells):
        if v is not None and v[0] == slot:
            out.cells[i] = (slot, v[1] + d)
    return out


def above_ground(m):
    """Nothing below the ground line: its outline is FOOT + 1."""
    out = m.copy()
    for y in range(FOOT + 1, m.h):
        out.cells[y * m.w:(y + 1) * m.w] = [None] * m.w
    return out


def drop_slot(m, slots):
    out = m.copy()
    for i, v in enumerate(out.cells):
        if v is not None and v[0] in slots:
            out.cells[i] = None
    return out


# --- gaits -------------------------------------------------------------------------

IDLE_MS = {"legs": [760, 520, 130, 420], "upright": [780, 520, 130, 500], "float": [420, 420, 420, 420],
           "wings": [150, 150, 150, 150], "slime": [520, 380, 520, 380], "serpent": [480, 360, 480, 360],
           "rooted": [900, 620, 900, 620]}


def _legs(b):
    m, hip = b.mat, b.hip
    idle = [m, breathe(m, hip), blink(breathe(m, hip)), tail(m, hip)]
    walk = [stride(breathe(m, hip), hip, 1), stride(m, hip, -1)]
    attack = [lean(m, hip, 1), lean(stride(m, hip, 1), hip, -2)]
    hurt = [blink(lean(m, hip, 2))]
    death = [blink(breathe(m, hip, 2)), blink(squash(m, 0.6)), lie(blink(m))]
    return idle, walk, attack, hurt, death


def _upright(b):
    m, hip = b.mat, b.hip
    idle = [m, breathe(m, hip), blink(breathe(m, hip)), glance(m)]
    walk = [step(breathe(m, hip), hip, -1), m.copy() if False else step(m, hip, 1)]
    attack = [lean(m, hip, 1), lean(stride(m, hip, 1), hip, -2)]
    hurt = [blink(lean(m, hip, 2))]
    death = [blink(breathe(m, hip, 3)), blink(squash(m, 0.55)), lie(blink(m))]
    return idle, walk, attack, hurt, death


def _float(b):
    m = b.mat
    down = ground(m, centre=False)
    idle = [m, moved(m, 0, -1), blink(moved(m, 0, -2)), moved(m, 1, -1)]
    walk = [moved(m, -1, -1), moved(m, 0, -2)]
    attack = [moved(m, 1, -2), moved(m, -2, 0)]
    hurt = [blink(moved(m, 2, -1))]
    death = [blink(moved(m, 0, (bbox(down)[1] - bbox(m)[1]) // 2)), blink(down), squash(blink(down), 0.5)]
    return idle, walk, attack, hurt, death


def _wings(b):
    m, alt = b.mat, (b.alt if b.alt is not None else b.mat)
    down = ground(m, centre=False)
    idle = [m, alt, blink(m), moved(alt, 0, -1)]
    walk = [moved(alt, -1, -1), moved(m, -1, 0)]
    attack = [moved(alt, 1, -1), moved(m, -2, 1)]
    hurt = [blink(moved(alt, 2, 0))]
    death = [blink(moved(m, 0, (bbox(down)[1] - bbox(m)[1]) // 2)), blink(down), squash(blink(down), 0.5)]
    return idle, walk, attack, hurt, death


def _slime(b):
    m = b.mat
    _, y0, _, y1 = bbox(m)
    mid = (y0 + y1) // 2
    flat = widen(squash(m, 0.8), 1, below=mid)
    tall = grow(m, mid)
    idle = [m, flat, m if False else blink(tall), widen(m, 1, below=y1 - 2)]
    walk = [flat, moved(tall, -1, 0)]
    attack = [moved(tall, 1, 0), moved(widen(squash(m, 0.75), 1), -2, 0)]
    hurt = [blink(moved(squash(m, 0.85), 1, 0))]
    death = [widen(squash(m, 0.6), 1), widen(squash(m, 0.35), 2), widen(squash(m, 0.2), 3)]
    return idle, walk, attack, hurt, death


def _serpent(b):
    m, hip = b.mat, b.hip
    x0, y0, x1, y1 = bbox(m)
    head = x0 + (x1 - x0) // 3
    rear = move_part(m, lambda x, y: x < head, 0, -1)
    idle = [m, wave(m, 2), blink(wave(m, 4)), wave(m, 6)]
    walk = [wave(m, 1), wave(m, 5)]
    attack = [move_part(m, lambda x, y: x < head, 1, -1), moved(move_part(m, lambda x, y: x < head, -2, -1), -1, 0)]
    hurt = [blink(moved(m, 2, 0))]
    death = [blink(rear.shifted(0, 1)), blink(squash(m, 0.6)), lie(blink(m))]
    del hip
    return idle, walk, attack, hurt, death


def _rooted(b):
    m = b.mat
    _, y0, _, y1 = bbox(m)
    mid = (y0 + y1) // 2
    swell = widen(m, 1, below=mid)
    puff = grow(m, mid)
    idle = [m, swell, m if False else tint(swell, "glow", 1), puff]
    walk = [swell, puff]
    attack = [puff, widen(puff, 1)]
    hurt = [squash(m, 0.85)]
    death = [squash(m, 0.6), widen(squash(m, 0.3), 1)]
    return idle, walk, attack, hurt, death


GAITS = {"legs": _legs, "upright": _upright, "float": _float, "wings": _wings, "slime": _slime,
         "serpent": _serpent, "rooted": _rooted}


class Body:
    """One creature's still picture as a material map, and how it moves.

    mat     its kit.Mat, standing where it stands in the cell
    mats    {slot: (ramp, level)} in the first palette's or the kit's ramps
    hip     the row above which it breathes and leans (absolute), or None
    alt     a second map: the wings' other beat
    gait    a key of GAITS
    tweak   tweak(name, i, mat) -> mat: the creature's own motion
    ms      its idle times (else the gait's)
    """

    def __init__(self, mat, mats, hip=None, alt=None, gait="legs", tweak=None, ms=None, defaults=DEFAULTS):
        if hip is None and gait in ("legs", "upright") and mat.bbox():
            _, y0, _, y1 = mat.bbox()
            hip = y1 - max(2, (y1 - y0) // 3)
        self.mat, self.mats, self.hip, self.alt = mat, dict(mats), hip, alt
        self.gait, self.tweak, self.ms, self.defaults = gait, tweak, ms, defaults

    def render(self, m, rim=True):
        return render(m, kit_mats(self.mats, m, self.defaults), rim=rim)

    def still(self):
        return self.render(self.mat)

    def poses(self):
        """{"idle": [Mat x 4], "walk": [...], ...}."""
        idle, walk, attack, hurt, death = GAITS[self.gait](self)
        out = {"idle": idle, "walk": walk, "attack": attack, "hurt": hurt, "death": death}
        if self.tweak:
            out = {k: [self.tweak(k, i, f) for i, f in enumerate(v)] for k, v in out.items()}
        return {k: [above_ground(f) for f in v] for k, v in out.items()}

    def anim(self):
        p = self.poses()
        frames = [self.render(f) for f in p["idle"]]
        acts = {k: [self.render(f, rim=k != "death") for f in p[k]] for k in ("walk", "attack", "hurt", "death")}
        return Anim(frames, self.ms or IDLE_MS[self.gait], acts)

    def frame(self, n):
        """Frame n of the idle (0 the still)."""
        return self.still() if n == 0 else self.render(self.poses()["idle"][n])
