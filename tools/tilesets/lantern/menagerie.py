"""The common monsters drawn one by one to the v0.7.0 standard (spec R1):
the early and mid game, the Mines, the shopkeepers, priests and watch,
and the pets. Each is its own drawing -- critters.py (small creatures as
kit grids), beasts4.py (dogs, cats, horses, unicorns, centaurs, the
beetle, on a four-legged rig), folk.py (the small folk with what they
carry) and townsfolk.py (people on the heroes' posable body) -- with its
own motion and 2-3 variants: markings, coat shade, scars or gear.

    HAND                      the monsters drawn here, in order
    build(name) -> (Anim, [Anim, ...])   the monster and its variants

Variants keep the monster's silhouette and what NetHack shows; each has
its own idle frames and actions. lantern.py check holds them apart from
every other monster (silhouette_problems, picture_problems).
"""

import anim
import critters
import kit
import monlist
from figure import stretched
from kit import FOOT, Mat
from motion import Body
from sprite import TILE

_built = {}
_sizes = {}


def _size(name):
    """NetHack size of hand-drawn `name` ("wererat#2" is the wererat's human form)."""
    if not _sizes:
        for m in monlist.read():
            _sizes.setdefault(m.name, m.size)
    return 2 if "#" in name else _sizes[name]


def _scale(spec, size, over=()):
    """(fx, fy) a tiny or small critter's grid is drawn at to fill its box
    (kit.fill), every variant's overlays measured too so all share one
    scale; 1 for the rest, whose grids are drawn at
    their size."""
    if size not in (0, 1):
        return 1.0, 1.0
    x0, y0, x1, y1 = _grid_mat(spec, spec.rows, over, lift=0)[0].bbox()
    return kit.fill(x1 - x0 + 2, y1 - y0 + 2, size)


def _grid_mat(spec, rows, over=(), lift=None, f=(1.0, 1.0)):
    """`rows` (CRIT letters) and overlays, drawn `f` (fx, fy) times wider
    and taller, centred and standing on the ground line (`lift` above it)."""
    fx, fy = f
    rows = stretched(rows, fx, fy)
    w = max(len(r) for r in rows)
    ox = (TILE - w) // 2
    oy = FOOT + 1 - len(rows) - (spec.lift if lift is None else lift)
    m = Mat()
    m.paint(rows, ox, oy, legend=critters.CRIT)
    for g, x, y in list(spec.over) + list(over):
        m.paint(stretched(g, fx, fy), ox + int(x * fx + 0.5), oy + int(y * fy + 0.5), legend=critters.CRIT)
    return m, ox, oy


def critter_body(name, v=0):
    spec = critters.spec(name)
    vary = spec.vary[v - 1] if v else {}
    mats = dict(spec.mats)
    mats.update(vary.get("mats", {}))
    f = _scale(spec, _size(name), [o for v in spec.vary for o in v.get("over", ())])
    m, ox, oy = _grid_mat(spec, spec.rows, vary.get("over", ()), f=f)
    alt = _grid_mat(spec, spec.alt, vary.get("over", ()), f=f)[0] if spec.alt else None
    hip = oy + int(spec.hip * f[1] + 0.5) if spec.hip is not None else None
    tweak = (lambda k, i, f: spec.tweak(k, i, f, spec)) if spec.tweak else None
    return Body(m, mats, hip=hip, alt=alt, gait=spec.gait, tweak=tweak, ms=spec.ms, defaults={})


def _makers():
    import beasts4
    import folk  # noqa: F401  registers the small folk with critters.S
    import townsfolk
    out = {}
    for n in critters.S:
        out[n] = (critter_body, 1 + len(critters.S[n].vary))
    for mod in (beasts4, townsfolk):
        for n, (fn, count) in mod.MAKERS.items():
            out[n] = (fn, count)
    return out


MAKERS = None
HAND = (
    # the first levels
    "newt", "gecko", "sewer rat", "giant rat", "grid bug", "jackal", "coyote", "werejackal",
    "wererat", "giant ant", "soldier ant", "fire ant", "killer bee", "bat", "giant bat", "garter snake", "snake",
    "lichen", "brown mold", "yellow mold", "green mold", "red mold", "floating eye", "acid blob", "yellow light",
    "imp", "homunculus", "leprechaun", "giant beetle",
    # pets and steeds
    "little dog", "dog", "kitten", "housecat", "pony", "horse",
    "white unicorn", "gray unicorn", "black unicorn", "forest centaur", "plains centaur",
    # the small folk and the Mines
    "kobold", "large kobold", "kobold leader", "kobold shaman", "gnome", "gnome leader", "gnome ruler", "dwarf",
    "hobbit", "goblin", "hobgoblin", "hill orc", "Mordor orc", "Uruk-hai",
    # people
    "watchman", "watch captain", "soldier", "sergeant", "shopkeeper", "aligned cleric", "Oracle",
    "water nymph", "wood nymph", "mountain nymph", "wererat#2", "werejackal#2",
)


def share(name):
    """Which of the two hand-drawn sheets draws `name` (0 or 1)."""
    return 0 if HAND.index(name) < len(HAND) // 2 else 1


def makers():
    global MAKERS
    if MAKERS is None:
        MAKERS = _makers()
    return MAKERS


def build(name):
    """(Anim, [variant Anim, ...]) of hand-drawn monster `name`."""
    if name not in _built:
        fn, count = makers()[name]
        out = []
        for v in range(count):
            b = fn(name, v)
            out.append(b if isinstance(b, anim.Anim) else b.anim())
        _built[name] = (out[0], out[1:])
    return _built[name]
