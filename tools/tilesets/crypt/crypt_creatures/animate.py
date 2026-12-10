"""Frames for a creature, the pack's way: an idle loop (style.IDLE_MS) and
walk, attack, hurt and death frames for the map's action contract
(rig.FRAMES; docs/GAME_UI.md).

A humanoid is posed by the rig (rig.FRAMES). Any other body plan is moved
by its gait (plans.py): every frame is a Canvas, coloured and outlined
afterwards, so a squashed or turned body keeps a clean outline.

    frames = plan_frames(canvas, "walk", legs=12)
    frames["idle"] -> [(Canvas, flash), ...] x 4
"""

from . import rig, style
from .paint import Canvas

F = style.FEET


def _special(v):
    return v is not None and (v[0].startswith("#") or v[0] == "ink")


def resized(c, f):
    """`c` scaled by `f` about its bottom centre, keeping every eye, tooth
    and seam pixel however small it gets."""
    if f == 1:
        return c
    out = c.resized(f, f)
    x0, y0, x1, y1 = c.bbox()
    cx, by = (x0 + x1 + 1) / 2.0, y1 + 1
    for y in range(c.h):
        for x in range(c.w):
            v = c.get(x, y)
            if v is not None and v[0].startswith("#"):
                nx = int(cx + (x + 0.5 - cx) * f)
                ny = int(by + (y + 0.5 - by) * f)
                out.set(nx, ny, v)
    return out


def blink(c):
    """Eyes shut: each eye pixel takes the colour of the pixel above it."""
    out = c.copy()
    for y in range(c.h):
        for x in range(c.w):
            v = c.get(x, y)
            if v is not None and v[0] in ("#eye", "#redeye"):
                above = c.get(x, y - 1)
                out.set(x, y, (above[0], -1) if above is not None and not _special(above)
                        else None)
    return out


def flap(c):
    """Wings (accent2) folded down about their lowest row."""
    out = c.copy()
    wing = [(x, y, c.get(x, y)) for y in range(c.h) for x in range(c.w)
            if c.get(x, y) is not None and c.get(x, y)[0] == "accent2"]
    if not wing:
        return c.shifted(0, -1)
    low = max(y for _x, y, _v in wing)
    for x, y, _v in wing:
        out.clear(x, y)
    for x, y, v in wing:
        ny = low + (low - y) // 2
        if out.get(x, ny) is None:
            out.set(x, ny, (v[0], v[1] - 1))
    return out


def stride(c, legs, sign):
    """The rows from `legs` down with each run of pixels moved a pixel
    back or forward in turn: the legs swing."""
    out = c.copy()
    for y in range(legs, c.h):
        runs, run = [], []
        for x in range(c.w):
            if c.get(x, y) is not None:
                run.append(x)
            elif run:
                runs.append(run)
                run = []
        if run:
            runs.append(run)
        for x in range(c.w):
            out.clear(x, y)
        for i, r in enumerate(runs):
            d = sign if i % 2 == 0 else -sign
            for x in r:
                out.set(x + d, y, c.get(x, y))
    return out


def ripple(c, phase):
    x0, _y0, x1, _y1 = c.bbox()
    return c.columns(lambda x: 1 if ((x - x0) // 2 + phase) % 4 == 0 else 0)


def vflip(c):
    """Upside down, standing on the same floor row: on its back."""
    x0, y0, x1, y1 = c.bbox()
    out = Canvas(c.w, c.h)
    for y in range(y0, y1 + 1):
        for x in range(c.w):
            v = c.get(x, y)
            if v is not None:
                out.set(x, y1 - (y - y0) + (F - y1), v)
    return out


def _pulsed(c):
    out = c.copy()
    for i, v in enumerate(c.px):
        if v is not None and v[0] == "accent":
            out.px[i] = (v[0], v[1] + 1)
    return out


def _hip(c, legs):
    if legs is not None:
        return legs
    _x0, y0, _x1, y1 = c.bbox()
    return y0 + (y1 - y0) * 2 // 3


def plan_frames(c, gait, legs=None):
    """{"idle": [...4], "walk": [...4], "attack": [...2], "hurt": [...1],
    "death": [...3]}, each a (Canvas, flash) pair."""
    hip = _hip(c, legs)
    breathe = c.band(0, hip - 1, 0, 1)
    _x0, y0, _x1, y1 = c.bbox()
    room_up = y0 >= 2
    if gait == "walk":
        idle = [c, blink(c), breathe, breathe]
        walk = [stride(c, hip, 1), c.band(0, hip - 1, 0, 1), stride(c, hip, -1), c]
    elif gait == "hover":
        up = c.shifted(0, -1) if room_up else c.shifted(0, 1)
        idle = [c, up, blink(up), c]
        walk = [up, c, up, c]
    elif gait == "flap":
        f = flap(c)
        idle = [c, f, blink(c), f]
        walk = [f, c, f.shifted(0, -1) if room_up else f, c]
    elif gait == "slither":
        idle = [c, ripple(c, 0), blink(ripple(c, 1)), ripple(c, 2)]
        walk = [ripple(c, 0), ripple(c, 1), ripple(c, 2), ripple(c, 3)]
    elif gait == "blob":
        wide, tall = c.resized(1.12, 0.88), c.resized(0.9, 1.1)
        idle = [c, wide, blink(c), tall]
        walk = [wide, c, tall, c]
    elif gait == "rooted":
        lit = _pulsed(c)
        idle = [c, lit, blink(lit), lit]
        walk = [c, lit, c, lit]
    elif gait == "swirl":
        m = c.mirrored()
        idle = [c, _pulsed(c), m, _pulsed(m)]
        walk = [c, m, c, m]
    else:
        raise ValueError("no gait %r" % gait)
    lunge = 1 if gait in ("rooted",) else 2
    attack = [c.shifted(1, 0), _pulsed(c.shifted(lunge, 0))]
    hurt = [c.shifted(-1, 0)]
    if gait == "walk":
        down = vflip(c)
        death = [c.band(0, hip - 1, 0, 2).resized(1, 0.85), down, down.dimmed(1)]
    else:
        death = [c.resized(1.05, 0.7).dimmed(0), c.resized(1.15, 0.4).dimmed(1),
                 c.resized(1.2, 0.2).dimmed(2)]
    out = {"idle": [(f, False) for f in idle], "walk": [(f, False) for f in walk],
           "attack": [(f, False) for f in attack], "hurt": [(f, True) for f in hurt],
           "death": [(f, False) for f in death]}
    return out


def rig_frames(look):
    """A humanoid's frames, posed by the rig."""
    out, i = {}, 0
    for action, n in rig.ACTIONS:
        out[action] = []
        for name in rig.FRAMES[i:i + n]:
            p = rig.POSES[name]
            out[action].append((rig.draw(look, p), p["flash"]))
        i += n
    return out
