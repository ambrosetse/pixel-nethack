"""The paperdoll: the heroes taken apart, so the client can dress a hero in
what it wears (spec R5 to R9).

    bodies()             {hero key: [14 Sprites]}  each role and gender in
                         plain underclothes, in the heroes' poses
    layers()             {slot: {family: [14 Sprites]}}  the gear, each frame
                         a full cell that lines up with the body frame of
                         the same index; "cloak_back" is the part of a
                         cloak behind the body
    FAMILIES             {slot: {object tile key: family}}
    NO_LAYER             {object tile key: why it draws nothing}
    TWO_HANDED           the weapon families that hide the shield
    ORDER                the drawing order, back to front; "base" is the body
    KITS                 each role's starting kit, {slot: object tile key}
    compose(bodies, layers, hero key, outfit)   [14 Sprites]: the
                         Python compositor the previews and tests use,
                         the same rules the client follows
    problems(doc, pixels, tiles)   what is wrong with map.json's
                         "paperdoll" section (lantern.py check)

The 14 frames are idle (4), walk (4), attack (2), hurt (1) and death (3),
in that order: FRAMES. Every body and every layer is drawn in the same
poses, from the same geometry: the bodies are people.py's heroes with
their outfit taken off, and the layers are painted on the cells a probe
body of each gender fills in that pose (its torso, sleeves, forearms,
hands, legs and feet), the two genders' cells together, so one drawing
fits every body. The hands are in the same place for both genders. A
weapon layer leaves the hand's 2 x 2 pixels clear, so the body's hand
holds it; a shield is painted on the left hand, as people.py does.

Gear is drawn once per shape and lit with the kit; a family is a shape
with its materials (mats), so one drawing covers many items: the plate
of plate mail and of bronze plate mail, the scales of every colour of
dragon. FAMILIES is by object tile, and an object's tile is its
appearance, so a family shows nothing that is not already on screen:
the two conical hats are one family, and the shuffled gloves, boots,
helmets and cloaks are mapped by their appearance.
"""

import people
from kit import FOOT, Mat, extent, render
from palette import in_palette
from sprite import TILE, Sprite

ACTIONS = (("idle", 4), ("walk", 4), ("attack", 2), ("hurt", 1), ("death", 3))
FRAMES = [(name, i) for name, n in ACTIONS for i in range(n)]
BASE = "base"      # where in ORDER the base body is drawn
ORDER = ["cloak_back", BASE, "shirt", "boots", "body", "gloves", "cloak", "shield", "helmet", "weapon"]
SLOTS = ["shirt", "body", "cloak", "helmet", "shield", "gloves", "boots", "weapon"]

LYING = people.pose(face="shut", arm="slack", larm="slack", aim=None)
POSES = people.IDLE + people.WALK + people.ATTACK + people.HURT + people.DEATH[:2] + [LYING]
HELD = 12          # frames before this hold the weapon in the hand; after it, it is on the ground


# --- the geometry of a pose ------------------------------------------------------

class Geo:
    """The cells a probe body fills in one pose, both genders together."""

    def __init__(self, p):
        self.p = p
        self.drop, self.lean = p["drop"], p["lean"]
        self.top_y = 14 + self.drop
        self.belt_y = 21 + self.drop
        self.sit = p["legs"] in ("kneel", "sit")
        if self.sit:
            self.belt_y = min(self.belt_y, FOOT - 3)
        self.head = (people.HX + self.lean, people.HY + self.drop)
        self.torso, self.legs, self.feet, self.hands = set(), set(), set(), set()
        self.sleeve, self.forearm = {"r": set(), "l": set()}, {"r": set(), "l": set()}
        self.belt = set()
        for gender in ("male", "female"):
            look = probe_look(gender)
            m = people._body(look, p)
            self.hand = {"r": look["_rhand"], "l": look["_lhand"]}
            for i, v in enumerate(m.cells):
                if v is None:
                    continue
                x, y = i % m.w, i // m.w
                side = "r" if x < 16 else "l"
                slot = v[0]
                if slot == "top":
                    self.torso.add((x, y))
                elif slot == "accent":
                    self.belt.add((x, y))
                    self.torso.add((x, y))
                elif slot == "sleeve":
                    self.sleeve[side].add((x, y))
                elif slot == "skin" and y >= self.top_y:
                    self.forearm[side].add((x, y))
                elif slot == "hand":
                    self.hands.add((x, y))
                elif slot == "leg":
                    self.legs.add((x, y))
                elif slot == "feet":
                    self.feet.add((x, y))
        for s in ("r", "l"):
            self.forearm[s] -= self.hands
            self.sleeve[s] -= self.hands

    def arms(self):
        return self.sleeve["r"] | self.sleeve["l"] | self.forearm["r"] | self.forearm["l"]


def probe_look(gender):
    """A bald body with every part in its own slot, to read the cells from."""
    return {"gender": gender, "hair": "bald", "arms": "sleeve", "hands": "hand", "legs": "leg",
            "doll": True, "mats": {}}


_GEOS = None


def geos():
    global _GEOS
    if _GEOS is None:
        _GEOS = [Geo(p) for p in POSES]
    return _GEOS


_LIE = None


def lie_shift():
    """How far the laid-down body moves down, the same for every body and
    layer: the probe's own, so its lowest outline row is FOOT + 1."""
    global _LIE
    if _LIE is None:
        m = people._body(probe_look("male"), LYING).rotated(clockwise=False)
        box = m.bbox()
        dy = FOOT - (box[3] - 1)
        mats = {k: ("linen", 3) for k in ("top", "accent", "sleeve", "skin", "hand", "leg", "feet")}
        e = extent(render(m.shifted(0, dy), mats, rim=False))
        _LIE = dy + FOOT + 1 - (e[3] - 1)
    return _LIE


def laid(m):
    return m.rotated(clockwise=False).shifted(0, lie_shift())


_PROBES = None


def probe_silhouettes():
    """[set of (x, y)] per frame: the cells the probe body fills, both
    genders, head included -- what the worn layers are painted on."""
    global _PROBES
    if _PROBES is None:
        _PROBES = []
        for n, p in enumerate(POSES):
            cells = set()
            for gender in ("male", "female"):
                m = people._body(probe_look(gender), p)
                if n == len(POSES) - 1:
                    m = laid(m)
                cells |= {(i % m.w, i // m.w) for i, v in enumerate(m.cells) if v is not None}
            _PROBES.append(cells)
    return _PROBES


# --- the bodies --------------------------------------------------------------------

def doll_look(role, gender):
    """The role's look with its outfit off: plain underclothes, bare feet,
    the role's own face, hair, beard and skin."""
    look = people.role_look(role, gender)
    for k in ("hat", "mask", "glasses", "robe", "cape", "skirt", "shorts", "weapon", "shield", "camera"):
        look[k] = None
    look["over"] = []
    look["arms"], look["hands"], look["legs"] = "top", "skin", "bottom"
    look["doll"] = True
    mats = dict(look["mats"])
    mats.update(top=("linen", 4), bottom=("linen", 3), accent=("leather", 2), feet=mats["skin"])
    look["mats"] = mats
    return look


def body_frames(role, gender):
    out = []
    for n, p in enumerate(POSES):
        look = doll_look(role, gender)
        m = people._body(look, p)
        if n == len(POSES) - 1:
            out.append(render(laid(m), look["mats"], rim=False))
        else:
            out.append(render(m, look["mats"]))
    return out


def bodies(tiles=None):
    """{hero key: [14 Sprites]} for every role and gender."""
    keys = [t.key for t in tiles if t.kind == "hero"] if tiles is not None else [
        "%s,%s" % (r, g) for r in people.ROLES for g in ("male", "female")]
    out = {}
    for key in keys:
        role, gender = key.rsplit(",", 1)
        out[key] = body_frames(role, gender)
    return out


# --- painters: one per shape, (Mat, Geo, frame index) ---------------------------------

def _within(cells, y0, y1):
    return {(x, y) for x, y in cells if y0 <= y <= y1}


def _put(m, cells, slot, step=lambda x, y: 0):
    for x, y in cells:
        m.set(x, y, (slot, step(x, y)))


def _skirt(g, rows):
    """The leg cells from the belt down `rows` rows, the gap between the legs filled."""
    cells = _within(g.legs, g.belt_y + 1, g.belt_y + rows)
    for y in range(g.belt_y + 1, g.belt_y + rows + 1):
        xs = [x for x, yy in cells if yy == y]
        if xs:
            cells |= {(x, y) for x in range(min(xs), max(xs) + 1)}
    return cells


def plate(m, g, n):
    _put(m, g.torso - g.belt, "metal", lambda x, y: 1 if x == 16 + g.lean else 0)
    _put(m, g.belt, "accent")
    _put(m, g.sleeve["r"] | g.sleeve["l"], "metal")
    _put(m, _skirt(g, 3), "metal", lambda x, y: -1 if y == g.belt_y + 2 else 0)


def mail(m, g, n):
    _put(m, g.torso - g.belt, "metal", lambda x, y: -1 if (x + 2 * y) % 3 == 0 else 0)
    _put(m, g.belt, "accent")
    _put(m, g.sleeve["r"] | g.sleeve["l"], "metal", lambda x, y: -1 if (x + 2 * y) % 3 == 0 else 0)
    _put(m, _skirt(g, 4), "metal", lambda x, y: -1 if (x + 2 * y) % 3 == 0 else 0)


def mithril(m, g, n):
    _put(m, g.torso - g.belt, "metal", lambda x, y: -1 if (x + y) % 4 == 0 else 0)
    _put(m, g.belt, "accent")
    _put(m, _within(g.sleeve["r"] | g.sleeve["l"], 0, g.top_y + 2), "metal")
    _put(m, _skirt(g, 2), "metal")


def leather(m, g, n):
    _put(m, g.torso - g.belt, "leather", lambda x, y: -1 if x == 16 + g.lean and y > g.top_y + 1 else 0)
    _put(m, g.belt, "accent")
    _put(m, g.sleeve["r"] | g.sleeve["l"], "leather")
    _put(m, _skirt(g, 2), "leather")


def scales(m, g, n):
    def step(x, y):
        return -1 if (x + (y // 2) % 2) % 2 == 0 and y % 2 == 0 else 0
    _put(m, g.torso - g.belt, "metal", step)
    _put(m, g.belt, "accent")
    _put(m, g.sleeve["r"] | g.sleeve["l"], "metal", step)
    _put(m, _skirt(g, 4), "metal", step)


def crystal(m, g, n):
    plate(m, g, n)
    x, y = 13 + g.lean, g.top_y + 2
    m.set(x, y, ("white", 0))
    m.set(x + 1, y + 1, ("white", 0))


def shirt(m, g, n):
    _put(m, g.torso - g.belt, "cloth", lambda x, y: -1 if (3 * x + 5 * y) % 7 == 0 else 0)
    _put(m, _within(g.sleeve["r"] | g.sleeve["l"], 0, g.top_y + 2), "cloth")


def flowered(m, g, n):
    _put(m, g.torso - g.belt, "cloth")
    _put(m, _within(g.sleeve["r"] | g.sleeve["l"], 0, g.top_y + 2), "cloth")
    for x, y in g.torso - g.belt:
        if (3 * x + 5 * y) % 7 == 0:
            m.set(x, y, ("accent2", 0))


def cloak_front(m, g, n):
    """The mantle on the shoulders and the cloak's edges down each side."""
    mantle = _within(g.torso, g.top_y, g.top_y + 1) | _within(g.sleeve["r"] | g.sleeve["l"], 0, g.top_y + 2)
    _put(m, mantle, "cloth")
    for y in range(g.top_y, min(g.belt_y + 5, FOOT - 1)):
        row = [x for x, yy in g.torso | g.legs if yy == y]
        if row:
            m.set(min(row) - 1, y, ("cloth", 0))
            m.set(max(row) + 1, y, ("cloth", -1))
    m.set(16 + g.lean, g.top_y, ("accent", 1))


def cloak_back(m, g, n):
    """The cape behind the body, as the ranger's."""
    sway = g.p["sway"]
    for y in range(g.top_y, (FOOT - 1) if not g.sit else FOOT + 1):
        half = 7 + (y - g.top_y) // 5
        s = sway * (y > 24)
        for x in range(16 - half + g.lean + s, 16 + half + g.lean + s):
            m.set(x, y, ("cloth", 0))


def robe(m, g, n):
    _put(m, g.torso - g.belt, "cloth")
    _put(m, g.belt, "accent")
    _put(m, g.arms(), "cloth")
    bottom = FOOT if g.sit else FOOT - 1
    for i, y in enumerate(range(g.belt_y + 1, bottom + 1)):
        half = 4 + (i + 1) // 2 + (2 if g.sit else 0)
        shift = g.p["sway"] if y > bottom - 2 else 0
        for x in range(16 - half + shift, 16 + half + shift):
            m.set(x, y, ("cloth", 0))


def apron(m, g, n):
    x0, x1 = 13 + g.lean, 19 + g.lean
    y1 = min(g.belt_y + 5, FOOT - 1)
    for y in range(g.top_y + 2, y1 + 1):
        for x in range(x0, x1 + 1):
            m.set(x, y, ("cloth", -1 if y == g.belt_y else 0))
    for y in (g.top_y, g.top_y + 1):
        m.set(x0, y, ("cloth", 0))
        m.set(x1, y, ("cloth", 0))


def wrapping(m, g, n):
    cells = (g.torso | g.arms() | g.legs)
    _put(m, cells, "cloth", lambda x, y: -1 if (y + x // 3) % 3 == 0 else 0)


OPEN_HELM = [
    "..mmmmmm..",
    ".mMMmmmmm.",
    "mmmmmmmmmm",
    "nnnnnnnnnn",
    "....mn....",
    "....mn....",
]
HORNS = [
    "o..........o",
    "oo........oo",
    ".o........o.",
]
CAP = [
    "..aaaaaa..",
    ".aAAaaaaa.",
    "aaaaaaaaaa",
    "cccccccccc",
]


def _helm(grid, ox, oy, eyes=None):
    def paint(m, g, n):
        hx, hy = g.head
        rows = grid
        if eyes and g.p["face"] != "open":
            rows = [r.replace("k", "m") if i == eyes else r for i, r in enumerate(rows)]
        m.paint(rows, hx + ox, hy + oy)
    return paint


def horned(m, g, n):
    hx, hy = g.head
    m.paint(OPEN_HELM, hx, hy - 1)
    m.paint(HORNS, hx - 1, hy - 3)


SMALL_ROUND = people.ROUND_SHIELD
KITE = people.KITE_SHIELD
ELVEN = [
    "...dd...",
    "..dbbd..",
    ".dbbbbd.",
    "dbbaabbd",
    "dbbaabbd",
    ".dbbbbd.",
    "..dbbd..",
    "...dd...",
]
URUK = [
    "mmmmmmmm",
    "mbbbbbbm",
    "mbboobbm",
    "mbboobbm",
    "mbbbobbm",
    "nmbbbbmn",
    ".nmbbmn.",
    "..nmmn..",
]
ORCISH = [
    "..bbbb..",
    ".bbbbbbv",
    "bbbddbbv",
    "bbdkkdbv",
    "bbbddbbv",
    "bbbbbbbv",
    ".vbbbbv.",
    "..vvvv..",
]
DWARVISH = [
    "...mmmm...",
    ".mmbbbbmm.",
    ".mbbbbbbm.",
    "mbbbaabbbm",
    "mbbaMMabbm",
    "mbbbaabbbn",
    ".mbbbbbbn.",
    ".nmbbbbnn.",
    "...nnnn...",
]
MIRROR = [
    "..mmmm..",
    ".mMM*mmn",
    "mM*MMmmn",
    "mMMMMmmn",
    "mMMmmmmn",
    "mmmmmmmn",
    ".nmmmmn.",
    "..nnnn..",
]


def _shield(grid):
    def paint(m, g, n):
        if g.p["larm"] not in ("down", "guard") or n >= HELD:
            return
        lx, ly = g.hand["l"]
        m.paint(grid, lx - 2, ly - 5)
    return paint


def shield_shown(n):
    return POSES[n] != LYING and POSES[n]["larm"] in ("down", "guard") and n < HELD


def gloves(metal):
    def paint(m, g, n):
        slot = "metal" if metal else "leather"
        _put(m, g.hands, slot)
        for s in ("r", "l"):
            hx, hy = g.hand[s]
            cuff = sorted(g.forearm[s], key=lambda q: abs(q[0] - hx) + abs(q[1] - hy))[:2 if metal else 1]
            _put(m, cuff, "accent" if metal else "leather", lambda x, y: 1 if metal else -1)
    return paint


def shoes(m, g, n):
    _put(m, g.feet, "leather")


def boots(m, g, n):
    _put(m, g.feet, "leather")
    top = FOOT - 1 if g.sit else FOOT - 5
    _put(m, _within(g.legs, top, FOOT), "leather", lambda x, y: 1 if y == top else 0)


# --- weapons ------------------------------------------------------------------------

W = people.WEAPONS
SPECS = {
    "dagger": W["dagger"],
    "short sword": {"shaft": [(-1, 0, "leather", 1), (2, 7, "metal", 2), (8, 8, "metal", 1)],
                    "cross": [(1, 1, "accent")]},
    "long sword": W["sword"],
    "two-handed sword": {"shaft": [(-3, -3, "accent", 1), (-2, 1, "leather", 1), (3, 12, "metal", 2),
                                   (13, 13, "metal", 1)], "cross": [(2, 2, "accent")]},
    "curved sword": W["katana"],
    "axe": W["axe"],
    "two-handed axe": {"shaft": [(-4, 12, "wood", 1)], "blade": [(6, 11, "metal", 4)],
                       "head": [(9, 2, "metal")]},
    "mace": W["mace"],
    "club": W["club"],
    "hammer": {"shaft": [(-2, 7, "wood", 1)], "head": [(8, 2, "metal"), (9, 2, "metal")]},
    "spear": W["spear"],
    "staff": {"shaft": [(-8, 10, "wood", 1)], "cross": [(11, 0, "wood")]},
    "crossbow": {"shaft": [(-3, 6, "wood", 2)], "head": [(5, 4, "wood")], "cross": [(6, 0, "metal")]},
    "whip": {"shaft": [(-1, 2, "leather", 1)], "snake": [(3, 10, "leather")]},
    "pick-axe": W["pick"],
    "unicorn horn": {"shaft": [(-1, 0, "cloth", 1), (1, 9, "cloth", 2), (10, 12, "cloth", 1)]},
    "lance": W["lance"],
}
ON_GROUND = {"shaft": [(0, 11, "wood", 1)], "cross": [(0, 1, "wood"), (11, 1, "wood")]}
# a whip is braided pale, so it reads against a leather jacket
WEAPON_TINT = {"whip": {"leather": ("brass", 4), "eye": ("brass", 2)}}
WEAPON_MATS = {"metal": ("steel", 4), "wood": ("leather", 3), "leather": ("leather", 2),
               "accent": ("brass", 3), "accent2": ("crimson", 3), "cloth": ("linen", 5),
               "eye": ("leather", 1), "string": ("linen", 4), "glow": ("water", 4)}


def _weapon(kind):
    def paint(m, g, n):
        p = g.p
        rx, ry = g.hand["r"]
        if n >= HELD:
            if n == HELD:
                spec = ON_GROUND if kind == "bow" else SPECS[kind]
                people.weapon(m, kind, (5, FOOT), (1, 0), spec)
            return
        if kind == "bow":
            if p["arm"] in ("raised", "struck"):
                people.bow(m, (rx - 1, ry), drawn=p["arm"] == "raised", loosed=p["arm"] == "struck")
            else:
                people.bow(m, (rx - 1, ry))
        else:
            people.weapon(m, kind, (rx, ry), p["aim"], SPECS[kind])
    return paint


def _weapon_lying(kind):
    def post(m):
        spec = ON_GROUND if kind == "bow" else SPECS[kind]
        people.weapon(m, kind, (26, FOOT - 1), (-1, 0), spec)
    return post


# --- the families -------------------------------------------------------------------
# family -> (painter, mats); mats are the kit's (ramp, base level) per slot.

def _m(**kw):
    out = {"metal": ("steel", 4), "accent": ("brass", 3), "accent2": ("crimson", 3),
           "leather": ("leather", 3), "cloth": ("crimson", 3), "wood": ("leather", 3)}
    out.update(kw)
    return out


DRAGONS = {"gray": ("steel", 3), "gold": ("brass", 3), "silver": ("steel", 5), "shimmering": ("violet", 4),
           "red": ("crimson", 3), "white": ("linen", 4), "orange": ("saffron", 3), "black": ("ash", 3),
           "blue": ("azure", 3), "green": ("forest", 3), "yellow": ("brass", 4)}

GEAR = {
    "body": {
        "plate": (plate, _m()),
        "bronze plate": (plate, _m(metal=("brass", 3), accent=("leather", 2))),
        "crystal plate": (crystal, _m(metal=("azure", 4), accent=("steel", 5))),
        "mail": (mail, _m(accent=("leather", 2))),
        "crude mail": (mail, _m(metal=("steel", 2), accent=("leather", 1))),
        "mithril": (mithril, _m(metal=("steel", 5))),
        "leather": (leather, _m(leather=("leather", 3), accent=("leather", 1))),
    },
    "shirt": {
        "Hawaiian shirt": (flowered, _m(cloth=("saffron", 4), accent2=("forest", 4))),
        "T-shirt": (shirt, _m(cloth=("linen", 5))),
    },
    "cloak": {
        "cloak": (cloak_front, _m()),
        "green cloak": (cloak_front, _m(cloth=("forest", 3))),
        "brown cloak": (cloak_front, _m(cloth=("leather", 3))),
        "dark cloak": (cloak_front, _m(cloth=("ash", 3))),
        "blue cloak": (cloak_front, _m(cloth=("azure", 3))),
        "violet cloak": (cloak_front, _m(cloth=("violet", 3))),
        "grey cloak": (cloak_front, _m(cloth=("linen", 3))),
        "robe": (robe, _m(cloth=("crimson", 3), accent=("brass", 3))),
        "apron": (apron, _m(cloth=("linen", 5))),
        "mummy wrapping": (wrapping, _m(cloth=("linen", 3))),
    },
    "helmet": {
        "open helm": (_helm(OPEN_HELM, 0, -1), _m()),
        "iron cap": (_helm(OPEN_HELM, 0, -1), _m(metal=("steel", 2))),
        "hard hat": (_helm(OPEN_HELM, 0, -1), _m(metal=("brass", 3))),
        "closed helm": (_helm(people.HATS["great helm"][0], -1, -4, eyes=7), _m(accent2=("brass", 4))),
        "horned helm": (horned, _m(cloth=("linen", 4))),
        "hat": (_helm(CAP, 0, 0), _m(accent=("leather", 3))),
        "fedora": (_helm(people.HATS["fedora"][0], -2, -3), _m(accent=("leather", 3), accent2=("leather", 1))),
        "cornuthaum": (_helm(people.HATS["wizard hat"][0], -2, -8), _m(accent=("violet", 3),
                                                                        accent2=("brass", 4))),
    },
    "shield": {
        "small round": (_shield(SMALL_ROUND), _m(metal=("steel", 4), accent=("leather", 2))),
        "large kite": (_shield(KITE), _m(accent=("azure", 3), accent2=("brass", 4))),
        "elven": (_shield(ELVEN), _m(leather=("forest", 3), accent=("azure", 4), accent2=("forest", 4))),
        "Uruk-hai": (_shield(URUK), _m(leather=("ash", 3), cloth=("linen", 5), metal=("steel", 3))),
        "orcish": (_shield(ORCISH), _m(leather=("crimson", 2), accent2=("crimson", 4))),
        "dwarvish": (_shield(DWARVISH), _m(leather=("leather", 3), metal=("steel", 3))),
        "mirror": (_shield(MIRROR), _m(metal=("steel", 5))),
    },
    "gloves": {
        "gloves": (gloves(False), _m(leather=("leather", 3))),
        "gauntlets": (gloves(True), _m(metal=("steel", 4), accent=("steel", 3))),
    },
    "boots": {
        "low shoes": (shoes, _m(leather=("leather", 2))),
        "iron shoes": (shoes, _m(leather=("steel", 3))),
        "high boots": (boots, _m(leather=("leather", 2))),
    },
    "weapon": {k: (_weapon(k), dict(WEAPON_MATS, **WEAPON_TINT.get(k, {}))) for k in list(SPECS) + ["bow"]},
}
for _c, _ramp in DRAGONS.items():
    GEAR["body"]["%s dragon scales" % _c] = (scales, _m(metal=_ramp, accent=("ash", 2)))
GEAR["cloak_back"] = {f: (cloak_back, mats) for f, (paint, mats) in GEAR["cloak"].items()
                      if paint is cloak_front}

TWO_HANDED = ["two-handed sword", "two-handed axe", "staff", "unicorn horn"]


def _families():
    f = {s: {} for s in SLOTS}
    helms = {"leather hat / elven leather helm": "hat", "iron skull cap / orcish helm": "iron cap",
             "hard hat / dwarvish iron helm": "hard hat", "fedora": "fedora",
             "conical hat / cornuthaum": "cornuthaum", "conical hat / dunce cap": "cornuthaum",
             "dented pot": "iron cap", "crystal helmet / helm of brilliance": "closed helm",
             "plumed helmet / helmet": "open helm", "etched helmet / helm of caution": "closed helm",
             "crested helmet / helm of opposite alignment": "horned helm",
             "visored helmet / helm of telepathy": "closed helm"}
    f["helmet"].update(helms)
    for c in DRAGONS:
        f["body"]["%s dragon scale mail" % c] = "%s dragon scales" % c
        f["body"]["%s dragon scales" % c] = "%s dragon scales" % c
    f["body"].update({
        "plate mail": "plate", "crystal plate mail": "crystal plate", "bronze plate mail": "bronze plate",
        "splint mail": "mail", "banded mail": "mail", "dwarvish mithril-coat": "mithril",
        "elven mithril-coat": "mithril", "chain mail": "mail", "crude chain mail / orcish chain mail": "crude mail",
        "scale mail": "mail", "studded leather armor": "leather", "ring mail": "mail",
        "crude ring mail / orcish ring mail": "crude mail", "leather armor": "leather",
        "leather jacket": "leather"})
    f["shirt"].update({"Hawaiian shirt": "Hawaiian shirt", "T-shirt": "T-shirt"})
    f["cloak"].update({
        "mummy wrapping": "mummy wrapping", "faded pall / elven cloak": "green cloak",
        "coarse mantelet / orcish cloak": "dark cloak", "hooded cloak / dwarvish cloak": "brown cloak",
        "slippery cloak / oilskin cloak": "blue cloak", "robe": "robe", "apron / alchemy smock": "apron",
        "leather cloak": "brown cloak", "tattered cape / cloak of protection": "grey cloak",
        "opera cloak / cloak of invisibility": "cloak", "ornamental cope / cloak of magic resistance": "violet cloak",
        "piece of cloth / cloak of displacement": "green cloak"})
    f["shield"].update({
        "wooden shield / small shield": "small round", "wooden shield / shield of drain resistance": "small round",
        "wooden shield / shield of shock resistance": "small round", "blue and green shield / elven shield": "elven",
        "white-handed shield / Uruk-hai shield": "Uruk-hai", "red-eyed shield / orcish shield": "orcish",
        "large shield": "large kite", "large round shield / dwarvish roundshield": "dwarvish",
        "polished silver shield / shield of reflection": "mirror"})
    f["gloves"].update({
        "old gloves / leather gloves": "gloves", "padded gloves / gauntlets of fumbling": "gauntlets",
        "riding gloves / gauntlets of power": "gloves", "fencing gloves / gauntlets of dexterity": "gloves"})
    f["boots"].update({
        "walking shoes / low boots": "low shoes", "hard shoes / iron shoes": "iron shoes"})
    for k in ("jackboots / high boots", "combat boots / speed boots", "jungle boots / water walking boots",
              "hiking boots / jumping boots", "mud boots / elven boots", "buckled boots / kicking boots",
              "riding boots / fumble boots", "snow boots / levitation boots"):
        f["boots"][k] = "high boots"
    weapons = {
        "dagger": ["dagger", "runed dagger / elven dagger", "crude dagger / orcish dagger", "silver dagger",
                   "athame", "scalpel", "knife", "stiletto", "worm tooth", "crysknife"],
        "short sword": ["short sword", "runed short sword / elven short sword",
                        "crude short sword / orcish short sword", "broad short sword / dwarvish short sword"],
        "long sword": ["broadsword", "runed broadsword / elven broadsword", "long sword",
                       "runed broadsword / runesword"],
        "two-handed sword": ["two-handed sword", "long samurai sword / tsurugi"],
        "curved sword": ["curved sword / scimitar", "silver saber", "samurai sword / katana"],
        "axe": ["axe"],
        "two-handed axe": ["double-headed axe / battle-axe", "broad pick / dwarvish mattock"],
        "mace": ["mace", "silver mace", "morning star", "flail"],
        "club": ["club", "thonged club / aklys"],
        "hammer": ["war hammer"],
        "spear": ["spear", "runed spear / elven spear", "crude spear / orcish spear", "stout spear / dwarvish spear",
                  "silver spear", "throwing spear / javelin", "trident", "vulgar polearm / partisan",
                  "hilted polearm / ranseur", "forked polearm / spetum", "single-edged polearm / glaive",
                  "angled poleaxe / halberd", "long poleaxe / bardiche", "pole cleaver / voulge",
                  "pole sickle / fauchard", "pruning hook / guisarme", "hooked polearm / bill-guisarme",
                  "pronged polearm / lucern hammer", "beaked polearm / bec de corbin"],
        "staff": ["staff / quarterstaff"],
        "bow": ["bow", "runed bow / elven bow", "crude bow / orcish bow", "long bow / yumi"],
        "crossbow": ["crossbow"],
        "whip": ["bullwhip", "rubber hose"],
        "pick-axe": ["pick-axe"],
        "unicorn horn": ["unicorn horn"],
        "lance": ["lance"],
    }
    for fam, keys in weapons.items():
        for k in keys:
            f["weapon"][k] = fam
    return f


FAMILIES = _families()

_MISSILE = "a missile or ammunition, thrown or fired rather than held; too small to read in the hand"
NO_LAYER = {k: _MISSILE for k in ("arrow", "runed arrow / elven arrow", "crude arrow / orcish arrow",
                                  "silver arrow", "bamboo arrow / ya", "crossbow bolt", "dart",
                                  "throwing star / shuriken", "boomerang")}
NO_LAYER["sling"] = "a cord with a pouch: nothing that reads at 32 px in the hand"

# each role's starting kit (NetHack's u_init.c), the visible slots
KITS = {
    "archeologist": {"weapon": "bullwhip", "body": "leather jacket", "helmet": "fedora"},
    "barbarian": {"weapon": "two-handed sword", "body": "ring mail"},
    "cave dweller": {"weapon": "club", "body": "leather armor"},
    "healer": {"weapon": "scalpel", "gloves": "old gloves / leather gloves"},
    "knight": {"weapon": "long sword", "body": "ring mail", "helmet": "plumed helmet / helmet",
               "shield": "wooden shield / small shield", "gloves": "old gloves / leather gloves"},
    "monk": {"gloves": "old gloves / leather gloves", "cloak": "robe"},
    "cleric": {"weapon": "mace", "cloak": "robe", "shield": "wooden shield / small shield"},
    "ranger": {"weapon": "dagger", "cloak": "piece of cloth / cloak of displacement"},
    "rogue": {"weapon": "short sword", "body": "leather armor"},
    "samurai": {"weapon": "samurai sword / katana", "body": "splint mail"},
    "tourist": {"shirt": "Hawaiian shirt"},
    "valkyrie": {"weapon": "spear", "shield": "wooden shield / small shield"},
    "wizard": {"weapon": "staff / quarterstaff", "cloak": "ornamental cope / cloak of magic resistance"},
}

# three more outfits for the preview
OUTFITS = [
    {"body": "plate mail", "helmet": "visored helmet / helm of telepathy", "shield": "large shield",
     "weapon": "long sword", "gloves": "padded gloves / gauntlets of fumbling", "boots": "hard shoes / iron shoes"},
    {"cloak": "robe", "helmet": "conical hat / cornuthaum", "weapon": "staff / quarterstaff",
     "boots": "walking shoes / low boots"},
    {"body": "leather armor", "helmet": "fedora", "weapon": "bullwhip", "boots": "jackboots / high boots",
     "gloves": "old gloves / leather gloves"},
]


# --- drawing the layers --------------------------------------------------------------

def layer_frames(slot, family):
    paint, mats = GEAR[slot][family]
    out = []
    last = len(POSES) - 1
    for n, g in enumerate(geos()):
        m = Mat()
        paint(m, g, n)
        if n == last:
            m = laid(m)
            if slot == "weapon":
                _weapon_lying(family)(m)
        s = render(m, mats, rim=n != last) if m.bbox() else Sprite()
        if slot == "weapon" and n < HELD:
            for x, y in _hand_square(g.hand["r"]):
                s.set(x, y, None)
        out.append(s)
    return out


def _hand_square(h):
    x, y = h
    return {(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)}


def layers():
    """{slot: {family: [14 Sprites]}}, "cloak_back" among the slots."""
    return {slot: {fam: layer_frames(slot, fam) for fam in fams} for slot, fams in GEAR.items()}


# --- the compositor -----------------------------------------------------------------

def outfit_layers(fams, outfit):
    """[(slot, family)] drawn for `outfit` ({slot: object tile key}), back to
    front: a slot whose item has no family draws nothing; a two-handed
    weapon hides the shield; a shirt shows only with no body armour or
    cloak; "cloak_back" is the cloak's own family."""
    weapon = fams.get("weapon", {}).get(outfit.get("weapon"))
    out = []
    for slot in ORDER:
        if slot == BASE:
            continue
        src = "cloak" if slot == "cloak_back" else slot
        fam = fams.get(src, {}).get(outfit.get(src))
        if fam is None:
            continue
        if slot == "shield" and weapon in TWO_HANDED:
            continue
        if slot == "shirt" and (fams.get("body", {}).get(outfit.get("body"))
                                or fams.get("cloak", {}).get(outfit.get("cloak"))):
            continue
        out.append((slot, fam))
    return out


def compose(body, lay, outfit, fams=None, order=None):
    """[14 Sprites]: `body` and the layers of `outfit`, back to front in
    `order` (ORDER): the body where "base" is, or first without it."""
    order = order or ORDER
    if BASE not in order:
        order = [BASE] + list(order)
    by_slot = dict(outfit_layers(fams or FAMILIES, outfit))
    out = [Sprite() for _ in body]
    for slot in order:
        if slot == BASE:
            frames = body
        else:
            frames = lay.get(slot, {}).get(by_slot.get(slot))
        if frames is None:
            continue
        for n, f in enumerate(frames):
            out[n].paste(f)
    return out


def kit_outfit(hero_key):
    return KITS[hero_key.rsplit(",", 1)[0]]


# --- map.json and its check ---------------------------------------------------------

def pictures(tiles=None):
    """[(kind, key, slot, family, [14 Sprites])] in sheet order: bodies, then layers."""
    out = [("body", key, None, None, frames) for key, frames in bodies(tiles).items()]
    for slot, fams in layers().items():
        for fam, frames in fams.items():
            out.append(("layer", None, slot, fam, frames))
    return out


def section(pics, cell_of):
    """The "paperdoll" object of map.json; `cell_of(sprite)` gives its [sheet, col, row]."""
    def as_set(frames, ms=None):
        cells = [cell_of(f) for f in frames]
        out, i = {}, 0
        for name, n in ACTIONS:
            out[name] = cells[i:i + n]
            i += n
        if ms:
            out["frame_ms"] = list(ms)
        return out
    doc = {"order": list(ORDER), "bodies": {}, "layers": {}, "families": FAMILIES,
           "two_handed": list(TWO_HANDED)}
    for kind, key, slot, fam, frames in pics:
        if kind == "body":
            doc["bodies"][key] = as_set(frames, people.IDLE_MS)
        else:
            doc["layers"].setdefault(slot, {})[fam] = as_set(frames)
    return doc


# The most of a worn layer's pixels that may lie off the probe body (its
# outline included), per slot: a frame drawn for another pose, or moved a
# few pixels, goes over. Set a little above what the drawn families reach.
OFF_BODY = {"body": 0.08, "shirt": 0.05, "gloves": 0.05, "boots": 0.05, "cloak": 0.15, "cloak_back": 0.32,
            "helmet": 0.55}
REACH = {"weapon": 2, "shield": 3}


def _dilate(cells, r):
    out = set()
    for x, y in cells:
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                out.add((x + dx, y + dy))
    return out


def _anchored(slot, pts, g, n):
    """Gloves on both hands; a helmet on the crown of the head, not below the chin."""
    if slot == "gloves" and n < HELD:
        return _hand_square(g.hand["r"]) | _hand_square(g.hand["l"]) <= pts
    if slot == "helmet" and n != len(POSES) - 1:
        hx, hy = g.head
        crown = {(x, hy) for x in range(hx + 2, hx + 8)}
        return bool(crown & pts) and max(y for x, y in pts) <= hy + 10
    return True


def problems(doc, pixels, tiles):
    """What is wrong with a "paperdoll" section `doc`; `pixels(cell)` gives a
    cell's packed pixels, TILE x TILE 0xRRGGBBAA (None when off its sheet). A body for every hero, every
    set with every frame, each layer frame lined up with the bodies (worn
    gear on the body, a held weapon or shield at its hand, a dropped weapon
    on the ground), the families naming known layers and covering every
    armour and weapon tile (or NO_LAYER), and every colour in the palette."""
    out = []
    if not isinstance(doc, dict):
        return ["paperdoll is not an object"]
    for k in ("order", "bodies", "layers", "families", "two_handed"):
        if k not in doc:
            out.append("paperdoll has no %r" % k)
    if out:
        return out
    seen = {}

    def frames_of(where, st):
        got = []
        if not isinstance(st, dict):
            out.append("%s is not a set of frames" % where)
            return None
        for name, n in ACTIONS:
            cells = st.get(name)
            if not isinstance(cells, list) or len(cells) != n:
                out.append("%s: %s has %s frames, not %d" % (where, name, len(cells) if isinstance(cells, list)
                                                              else "no", n))
                return None
            for c in cells:
                px = pixels(c) if isinstance(c, list) and len(c) == 3 else None
                if px is None:
                    out.append("%s: %s frame %r is not a cell of a sheet" % (where, name, c))
                    return None
                key = tuple(c)
                if key not in seen:
                    seen[key] = {(i % TILE, i // TILE) for i, v in enumerate(px) if v & 0xff}
                    if any(not in_palette(v) for v in px):
                        out.append("%s: %s frame %r has a colour outside the palette" % (where, name, c))
                got.append(seen[key])
        return got
    heroes = [t.key for t in tiles if t.kind == "hero"]
    for key in heroes:
        if key not in doc["bodies"]:
            out.append("paperdoll has no body for %s" % key)
            continue
        frames_of("body %s" % key, doc["bodies"][key])
    for key in doc["bodies"]:
        if key not in heroes:
            out.append("paperdoll body %r is not a hero" % key)
    near = [_dilate(r, 1) for r in probe_silhouettes()]
    g = geos()
    for slot, fams in doc["layers"].items():
        if slot not in ORDER:
            out.append("paperdoll layers slot %r is not in the order" % slot)
        for fam, st in fams.items():
            where = "layer %s %s" % (slot, fam)
            f = frames_of(where, st)
            if f is None:
                continue
            for n, pts in enumerate(f):
                name, i = FRAMES[n]
                at = "%s: %s frame %d" % (where, name, i)
                if slot == "shield":
                    if not shield_shown(n):
                        if pts:
                            out.append("%s should be empty: the shield arm is away" % at)
                        continue
                    if not pts or min(abs(x - g[n].hand["l"][0]) + abs(y - g[n].hand["l"][1])
                                      for x, y in pts) > REACH["shield"]:
                        out.append("%s is not at the left hand" % at)
                    continue
                if not pts:
                    out.append("%s is blank" % at)
                    continue
                if slot == "weapon":
                    if n < HELD:
                        hx, hy = g[n].hand["r"]
                        if min(max(abs(x - hx), abs(y - hy)) for x, y in pts) > REACH["weapon"]:
                            out.append("%s is not in the right hand" % at)
                    elif max(y for x, y in pts) < FOOT - 1:
                        out.append("%s is not on the ground" % at)
                    continue
                if len(pts - near[n]) > OFF_BODY.get(slot, 0.1) * len(pts) or not _anchored(slot, pts, g[n], n):
                    out.append("%s does not line up with the body" % at)
    known = doc["layers"]
    objects = {t.key: t for t in tiles if t.section == "objects"}
    mapped = set()
    for slot, m in doc["families"].items():
        for key, fam in m.items():
            mapped.add(key)
            if key not in objects:
                out.append("paperdoll families %s: %r is not an object tile" % (slot, key))
            if fam not in known.get(slot, {}):
                out.append("paperdoll families %s: %r maps to %r, which is not a %s layer" % (slot, key, fam, slot))
    for t in objects.values():
        if t.oclass in ("armor", "weapon") and t.key not in mapped and t.key not in NO_LAYER:
            out.append("%s has no paperdoll family and is not on the no-layer list" % t.key)
    for key in NO_LAYER:
        if key in mapped:
            out.append("%s is both mapped and on the no-layer list" % key)
    for fam in doc["two_handed"]:
        if fam not in known.get("weapon", {}):
            out.append("two_handed %r is not a weapon family" % fam)
    if BASE not in doc["order"]:
        out.append("paperdoll order has no %r: where the body is drawn" % BASE)
    for slot in doc["order"]:
        if slot != BASE and slot not in known:
            out.append("paperdoll order slot %r has no layers" % slot)
    return out
