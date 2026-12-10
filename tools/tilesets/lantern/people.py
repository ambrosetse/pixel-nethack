"""The heroes, drawn to the v0.7.0 standard with the kit (kit.py): a posable
body per gender, built in material space, dressed in each role's gear and
lit once per frame, so every pose -- breathing, walking, striking, hit,
falling -- keeps the same light.

    hero_anim(role, gender)      # anim.Anim: idle (4), walk (4), attack (2),
                                 # hurt (1), death (3)
    hero_still(role, gender)     # its first frame

A pose (POSES) says where the body is: how far the upper body has sunk
(`drop`), how the head and body lean, the legs (stand, step left or right,
lunge, kneel, sit), where each hand is, which way the weapon points from
the right hand, and the face (eyes open, shut, hurt). Every role is drawn
in every pose from the same parts: the face and hair grids below, the
torso, arms and legs built in code, the role's clothes and headgear, and
its weapon drawn as segments along a direction so it can be held at rest,
raised or swung without being redrawn.

The figure faces the viewer, lit from the top left; its right hand (the
viewer's left) holds the weapon, its left hand a shield or a tool. Every
hero's still picture fits kit.BOX[2], with the feet on kit.FOOT; nothing
in any frame reaches below the ground line.
"""

from anim import Anim
from kit import FOOT, LEGEND, Mat, render, stand
from shapes import line

HX, HY = 11, 3            # the head grid's top left, standing
BUCKLE = 2                # the belt buckle's step on the metal ramp
CHIN_SHADOW = -2          # the neck under the chin
TOE, SOLE = 2, -1         # a boot's lit toe and its sole
CAPE_FOLD = 3             # pixels between the cape's fold lines

# --- faces and hair (10 x 10, at HX, HY) ---------------------------------------

# Face letters beyond kit.LEGEND: the mouth, two steps under the skin.
FACE = dict(LEGEND)
FACE["#"] = ("skin", -2)

MALE_HEAD = [
    "..hhhhhh..",
    ".hhhhhhhh.",
    "hhhhhhhhhh",
    "hhshhssshh",
    "hssjssjssh",
    "ss*esse*ss",
    "sSsessessz",
    ".SssSzssz.",
    ".sss##ssz.",
    "..ssssss..",
]

FEMALE_HEAD = [
    "..hhhhhh..",
    ".hhhhhhhh.",
    "hhhhhhhhhh",
    "hhhhhssshh",
    "hssjssjssh",
    "hs*esse*sh",
    "hSsessessh",
    "hSssSzszsh",
    "hsss#dsszh",
    "hhssssssh.",
]

# Faces in other states: rows 5 and 6 (the eyes) and 8 (the mouth) replaced.
FACE_SHUT = {5: "sssssssss", 6: "sszzsszzs"}
FACE_HURT = {5: "ssszsszss", 6: "sszsszss", 8: ".sssksss."}

# Hairstyles, (rows, x, y, behind) relative to the head grid.
HAIR = {
    "long": ([
        "hh........hh",
        "hh........hh",
        "hh........hh",
        "hh........hh",
        "hh........hh",
        "hh........hh",
        "jh........hj",
        "jj........jj",
        ".j........j.",
    ], -1, 3, True),
    "shoulder": ([
        "hh........hh",
        "hh........hh",
        "hh........hh",
        "jh........hj",
        ".j........j.",
    ], -1, 4, True),
    "wild": ([
        "..h.hhh.h...",
        ".hhhhhhhhhh.",
        "hhhhhhhhhhhh",
        "hh........hh",
        "hh........hh",
        "jh........hj",
        "jj........jj",
        ".j........j.",
    ], -1, -1, False),
    "braids": ([
        "hh........hh",
        "hh........hh",
        "jH........Hj",
        "Hj........jH",
        "jH........Hj",
        "Hj........jH",
        "jH........Hj",
        "jj........jj",
        "AA........Aa",
    ], -1, 4, False),
    "bun": ([
        "...hhhh...",
        "..hhhhhh..",
        "...jjjj...",
    ], 0, -2, False),
    "topknot": ([
        "....hh....",
        "...hhhh...",
        "....jj....",
        "...aaaa...",
    ], 0, -3, False),
    "bald": None,
}

BEARDS = {
    "beard": ([
        "..........",
        "h........h",
        "hhh.kk.hhh",
        ".hhhhhhhh.",
        "..hhhhhh..",
        "...hjjh...",
    ], 0, 5),
    "long": ([
        "..........",
        "h........h",
        "hhh.kk.hhh",
        ".Hhjhhjhh.",
        ".hHhjhHjh.",
        "..Hhjhhj..",
        "..hHjhHj..",
        "...Hhjj...",
        "...jhj....",
        "....j.....",
    ], 0, 5),
    "stubble": ([
        "..........",
        "..........",
        ".j.j..j.j.",
        "..j.jj.j..",
    ], 0, 5),
}

# --- headgear (relative to the head grid) --------------------------------------

HATS = {
    "fedora": ([
        "....aaaaaa....",
        "...aAAAAaaa...",
        "...aaaaaaac...",
        "...ddddddddd..",
        "aaaaaaaaaaaaac",
        ".cccccccccccc.",
    ], -2, -3),
    "winged helm": ([
        "O..............O",
        "lO...........Ol.",
        ".lO..MMmmmm..Ol.",
        "..lOMmmmmmmmOl..",
        "...lMmmmmmmmml..",
        "...mMMMmmmmmmn..",
        "...nnaaaaaaann..",
        "...m........m...",
        "...m........m...",
    ], -3, -3),
    "great helm": ([
        ".....DD....",
        "....dDDd...",
        "...dDDdxx..",
        "..mmMMmmm..",
        ".mmmMmmmmn.",
        "mMmmMmmmmmn",
        "mMMMMMMMmmn",
        "mkkkkkkkkmm",
        "mmmmmkmmmmm",
        "mmmmmkmmmmm",
        "mmmmmmmmmmm",
        ".nmmmmmmmn.",
    ], -1, -4),
    "wizard hat": ([
        "...........a..",
        "..........aa..",
        ".........aaa..",
        "........aaaa..",
        ".......aaaac..",
        "......aaaaac..",
        ".....aaa*aac..",
        "....aaaaaaac..",
        "...ddddddddd..",
        ".aaaaaaaaaaaac",
        "..cccccccccc..",
    ], -2, -8),
    "mitre": ([
        "....dd....",
        "...dood...",
        "..dooood..",
        "..oodooo..",
        "..oddddo..",
        "..oodooo..",
        ".ooodoooo.",
        ".dddddddd.",
    ], 0, -6),
    "hood": ([
        "...oooooo...",
        "..oooooooo..",
        ".oooooooooo.",
        ".oo......oo.",
        "oo........oo",
        "oo........oo",
        "oo........oo",
        "oo........oo",
        "ol........lo",
        "ool......loo",
        ".oooolloooo.",
    ], -1, -1),
    "straw hat": ([
        "....aaaaaa....",
        "...aAAAAAaa...",
        "...addddddd...",
        "aaaaaaaaaaaaaa",
        ".cacacacacacc.",
    ], -2, -2),
    "headband": ([
        "dddddddddd.",
        ".........dd",
        "..........d",
    ], 0, 3),
    "skull cap": ([
        "..aaaaaa..",
        ".aaaaaaaa.",
        "aaaaaaaaaa",
        "dddddddddd",
    ], 0, 0),
    "mask": ([
        "kkkkkkkkkk",
        "kkekkkekkk",
    ], 0, 5),
    "sunglasses": ([
        ".kkkkkkk..",
        ".kk*kk*k..",
    ], 0, 5),
}

# --- held things that are grids ------------------------------------------------

KITE_SHIELD = [
    "mmmmmmmm",
    "maaaddam",
    "maaaddam",
    "mddddddm",
    "maaaddam",
    "nmaaddmn",
    ".nmaddn.",
    "..nmmn..",
    "...nn...",
]
ROUND_SHIELD = [
    "..bbbb..",
    ".bbaabbv",
    "bbaaaabv",
    "bbaMMabv",
    "bbaMmabv",
    "bbaaaabv",
    ".vbaabv.",
    "..vvvv..",
]
HOLY_SYMBOL = [
    ".a.",
    "aaa",
    ".a.",
    ".a.",
]
STETHOSCOPE = [
    "m......m",
    ".m....m.",
    "..m..m..",
    "...mm...",
    "...m....",
    "..MMm...",
]
SATCHEL = [
    "dddd",
    "dDDd",
    "dddx",
]
QUIVER = [
    "*.*",
    "dDd",
    "wbw",
    "bbb",
    "bbb",
    "bbv",
    "bbv",
    "vvv",
]
CAMERA = [
    ".kk..",
    "mmmmm",
    "mkrkm",
    "mmmmn",
]
FLOWERS = [
    "*.....D.",
    "..D.....",
    ".....*..",
    ".D......",
    "....D..*",
]
CROSSED_COLLAR = [
    "dd....dd",
    ".dd..dd.",
    "..dddd..",
    "...dd...",
]
TABARD = [
    "aaaaaa",
    "aadaaa",
    "adddda",
    "aadaaa",
    "aadaaa",
    "aaaaaa",
    "aaaaaa",
    ".aaaa.",
]
FUR = [
    ".o.o.o.o.o.",
    "ooooooooooo",
    "olololololo",
]
SASH = [
    "......dd",
    ".....dd.",
    "....dd..",
    "...dd...",
    "..dd....",
    ".dd.....",
    "dd......",
]
CHAIN = [
    "M.M.M.M.M.",
    ".n.n.n.n.n",
    "M.M.M.M.M.",
    ".n.n.n.n.n",
    "M.M.M.M.M.",
]
SODE = [
    "dddd",
    "xxxx",
    "dddd",
    "xxxx",
]
SPOTS = [
    "..k.....k.",
    ".....k....",
    "k.......k.",
    "....k.....",
]

# --- weapons: segments along a direction ----------------------------------------
# A weapon is a list of (from, to, slot, width) along its direction from the
# hand (step 0), negative steps behind the hand; and heads: (step, side
# reach) pieces drawn across it. Width 2 lies to the right of the line.

WEAPONS = {
    "sword": {"shaft": [(-2, -2, "accent", 1), (-1, 1, "leather", 1), (3, 9, "metal", 2), (10, 10, "metal", 1)],
              "cross": [(2, 2, "accent")]},
    "katana": {"shaft": [(-3, 1, "accent2", 1), (3, 11, "metal", 1), (12, 12, "metal", 1)],
               "cross": [(2, 1, "accent")]},
    "dagger": {"shaft": [(-1, 0, "leather", 1), (2, 5, "metal", 1)], "cross": [(1, 1, "accent")]},
    "axe": {"shaft": [(-3, 11, "wood", 1)], "blade": [(6, 10, "metal", 4)]},
    "club": {"shaft": [(-2, 3, "wood", 1), (4, 9, "wood", 3)]},
    "pick": {"shaft": [(-3, 9, "wood", 1)], "head": [(10, 4, "metal")]},
    "staff": {"shaft": [(-8, 9, "wood", 1)], "orb": [(11, 2, "glow")]},
    "snake staff": {"shaft": [(-8, 10, "wood", 1)], "snake": [(1, 10, "accent2")]},
    "mace": {"shaft": [(-2, 5, "wood", 1), (6, 8, "metal", 3)], "cross": [(7, 2, "metal")]},
    "spear": {"shaft": [(-6, 10, "wood", 1), (11, 14, "metal", 2), (15, 15, "metal", 1)],
              "cross": [(11, 1, "metal")]},
    "lance": {"shaft": [(-5, 0, "wood", 2), (3, 13, "metal", 2), (14, 16, "metal", 1)],
              "cross": [(1, 2, "metal"), (2, 2, "metal")]},
}


def _perp(d):
    """The side a width grows to, and the across direction for heads."""
    dx, dy = d
    if dx == 0:
        return (1, 0)
    if dy == 0:
        return (0, 1)
    return (1, 0) if dx * dy < 0 else (-1, 0)


def weapon(m, kind, hand, d, spec=None):
    """Draw weapon `kind` held at `hand`, pointing along `d`; `spec`, if
    given, is the weapon's own segments instead of WEAPONS[kind]."""
    spec = spec or WEAPONS[kind]
    hx, hy = hand
    dx, dy = d
    px, py = _perp(d)
    for a, b, slot, width in spec.get("shaft", ()):
        for i in range(a, b + 1):
            x, y = hx + dx * i, hy + dy * i
            if width == 3:
                for k in (-1, 0, 1):
                    m.set(x + px * k, y + py * k, (slot, 1 if k < 0 else (-1 if k > 0 else 0)))
            else:
                m.set(x, y, (slot, 0))
                if width == 2:
                    m.set(x + px, y + py, (slot, -1))
    for step, reach, slot in spec.get("cross", ()):
        x, y = hx + dx * step, hy + dy * step
        for k in range(-reach, reach + 1):
            m.set(x + px * k, y + py * k, (slot, 0))
    for a, b, slot, reach in spec.get("blade", ()):
        for i in range(a, b + 1):
            r = reach if a < i < b else reach - 2
            for k in range(1, r + 1):
                x, y = hx + dx * i - px * k, hy + dy * i - py * k
                m.set(x, y, (slot, 1 if k == r else 0))
    for step, reach, slot in spec.get("head", ()):
        x, y = hx + dx * step, hy + dy * step
        for k in range(-reach, reach + 1):
            m.set(x + px * k, y + py * k, (slot, 0))
        for k in (-reach, reach):
            m.set(x + px * k - dx, y + py * k - dy, (slot, -1))
    for step, r, slot in spec.get("orb", ()):
        x, y = hx + dx * step, hy + dy * step
        for oy in range(-r + 1, r):
            for ox in range(-r + 1, r):
                if abs(ox) + abs(oy) <= r:
                    m.set(x + ox, y + oy, (slot, 1 if ox + oy < 0 else 0))
    for a, b, slot in spec.get("snake", ()):
        for i in range(a, b + 1):
            side = 1 if (i // 2) % 2 else -1
            m.set(hx + dx * i + px * side, hy + dy * i + py * side, (slot, 0))
        m.set(hx + dx * (b + 1), hy + dy * (b + 1), (slot, 1))
        m.set(hx + dx * (b + 1) + px, hy + dy * (b + 1) + py, ("eye", 0))


def bow(m, hand, drawn=False, loosed=False):
    """A bow held upright in the right hand; drawn, the string pulled back
    to the shoulder with an arrow nocked; loosed, the arrow flies."""
    hx, hy = hand
    arc = [(-6, 0), (-5, 1), (-4, 1), (-3, 2), (-2, 2), (-1, 2), (0, 2), (1, 2), (2, 2), (3, 2),
           (4, 1), (5, 1), (6, 0)]
    for i, (dy, dx) in enumerate(arc):
        m.set(hx - dx, hy + dy, ("wood", 1 if i < 6 else 0))
    pull = 4 if drawn else 0
    top, bot = (hx, hy - 6), (hx, hy + 6)
    mid = (hx + pull, hy)
    for x, y in line(top[0], top[1], mid[0], mid[1]) | line(mid[0], mid[1], bot[0], bot[1]):
        if m.get(x, y) is None or m.get(x, y)[0] not in ("wood",):
            m.set(x, y, ("string", 0))
    if drawn:
        for x in range(hx - 4, hx + pull):
            m.set(x, hy, ("wood", 0))
        m.set(hx - 5, hy, ("metal", 1))
        m.set(hx - 5, hy - 1, ("metal", 0))
        m.set(hx - 5, hy + 1, ("metal", 0))
    if loosed:
        for x in range(0, 6):
            m.set(x, hy, ("wood", 0))
        m.set(0, hy - 1, ("metal", 1))


# --- the roles -------------------------------------------------------------------
# skin, hair, top, bottom, feet, accent, accent2, cloth, metal, wood, leather, glow:
# (ramp, base level). "arms" is what the sleeves are (a slot), "hands" the
# hands' slot, "legs" what shows of the legs ("bottom" or "skin").

def _mats(**kw):
    m = {"skin": ("flesh", 3), "metal": ("steel", 4), "wood": ("leather", 3), "leather": ("leather", 2),
         "accent": ("brass", 3), "accent2": ("crimson", 3), "cloth": ("crimson", 2), "glow": ("water", 4),
         "eye": ("ash", 0), "string": ("linen", 4)}
    m.update(kw)
    return m


ROLES = {
    "archeologist": {
        "mats": _mats(hair=("leather", 2), top=("brass", 4), bottom=("leather", 3), feet=("leather", 1),
                      accent=("leather", 3), accent2=("leather", 2)),
        "hat": "fedora", "weapon": "pick", "over": [("satchel",)],
        "female": {"hair": "shoulder", "mats": {"hair": ("crimson", 2)}},
    },
    "barbarian": {
        "mats": _mats(hair=("ash", 2), top=("flesh", 3), bottom=("ash", 4), feet=("leather", 2),
                      accent=("leather", 2), cloth=("ash", 4)),
        "arms": "skin", "hair": "wild", "weapon": "axe", "skirt": "cloth",
        "over": [("fur",)],
        "female": {"hair": "wild", "beard": None, "mats": {"top": ("leather", 2), "hair": ("crimson", 3)},
                   "arms": "skin"},
    },
    "cave dweller": {
        "mats": _mats(skin=("umber", 3), hair=("ash", 1), top=("leather", 4), bottom=("umber", 3),
                      feet=("umber", 2), accent=("leather", 2), cloth=("leather", 4)),
        "arms": "skin", "hair": "wild", "beard": "beard", "weapon": "club", "skirt": "cloth",
        "over": [("spots",)], "legs": "skin",
        "female": {"beard": None, "hair": "long"},
    },
    "healer": {
        "mats": _mats(hair=("leather", 4), top=("linen", 4), bottom=("linen", 4), feet=("leather", 2),
                      accent=("forest", 3), accent2=("forest", 3), metal=("steel", 3)),
        "weapon": "snake staff", "robe": True, "over": [("stethoscope",), ("trim",)],
        "female": {"hair": "bun"},
    },
    "knight": {
        "mats": _mats(hair=("brass", 4), top=("steel", 4), bottom=("steel", 3), feet=("steel", 2),
                      accent=("azure", 3), accent2=("brass", 4), metal=("steel", 4)),
        "arms": "top", "hands": "metal", "hat": "great helm", "weapon": "lance", "shield": "kite",
        "over": [("tabard",)],
        "female": {"hair": "long"},
    },
    "monk": {
        "mats": _mats(skin=("umber", 3), hair=("ash", 1), top=("saffron", 3), bottom=("saffron", 3),
                      feet=("leather", 2), accent=("crimson", 3), accent2=("crimson", 3)),
        "arms": "skin", "hair": "bald", "robe": True, "weapon": None, "over": [("sash",)],
        "female": {"hair": "bun"},
    },
    "cleric": {
        "mats": _mats(hair=("ash", 3), top=("violet", 3), bottom=("violet", 2), feet=("leather", 1),
                      accent=("brass", 3), accent2=("brass", 4), cloth=("linen", 4)),
        "hat": "mitre", "weapon": "mace", "robe": True, "over": [("holy",)],
        "female": {"hair": "long"},
    },
    "ranger": {
        "mats": _mats(hair=("leather", 4), top=("leather", 3), bottom=("leather", 2), feet=("leather", 1),
                      accent=("leather", 1), accent2=("forest", 4), cloth=("forest", 3), wood=("leather", 3)),
        "hat": "hood", "weapon": "bow", "cape": True, "over": [("quiver",)],
        "female": {},
    },
    "rogue": {
        "mats": _mats(hair=("crimson", 2), top=("ash", 4), bottom=("ash", 3), feet=("leather", 1),
                      accent=("leather", 2), accent2=("crimson", 3), cloth=("ash", 3), metal=("steel", 5),
                      eye=("brass", 4)),
        "hat": "hood", "mask": True, "weapon": "dagger", "over": [("belts",)],
        "female": {},
    },
    "samurai": {
        "mats": _mats(hair=("ash", 0), top=("ash", 3), bottom=("ash", 2), feet=("linen", 4),
                      accent=("brass", 4), accent2=("crimson", 3), metal=("steel", 5)),
        "hair": "topknot", "weapon": "katana", "over": [("sode",), ("collar",)],
        "female": {"hair": "long"},
    },
    "tourist": {
        "mats": _mats(hair=("brass", 3), top=("saffron", 4), bottom=("azure", 3), feet=("leather", 3),
                      accent=("brass", 4), accent2=("forest", 4), metal=("ash", 3), glow=("water", 5)),
        "arms": "skin", "hat": "straw hat", "glasses": True, "weapon": None, "camera": True,
        "legs": "skin", "shorts": True, "over": [("flowers",)],
        "female": {"hair": "shoulder"},
    },
    "valkyrie": {
        "mats": _mats(hair=("brass", 4), top=("steel", 3), bottom=("azure", 3), feet=("leather", 2),
                      accent=("brass", 4), metal=("steel", 4), cloth=("linen", 5), leather=("leather", 2)),
        "hat": "winged helm", "hair": "braids", "weapon": "sword", "shield": "round", "skirt": "bottom",
        "over": [("chain",)], "legs": "skin",
        "female": {},
    },
    "wizard": {
        "mats": _mats(hair=("linen", 5), top=("azure", 2), bottom=("azure", 2), feet=("leather", 1),
                      accent=("azure", 3), accent2=("brass", 4), glow=("water", 4)),
        "hat": "wizard hat", "beard": "long", "weapon": "staff", "robe": True,
        "female": {"beard": None, "hair": "long", "mats": {"hair": ("crimson", 3)}},
    },
}


def role_look(role, gender):
    """The role's look for a gender: its settings with the female overrides."""
    r = dict(ROLES[role])
    mats = dict(r["mats"])
    if gender == "female":
        f = r.get("female") or {}
        mats.update(f.get("mats", {}))
        for k, v in f.items():
            if k != "mats":
                r[k] = v
        r.setdefault("hair", "long")
        if r.get("hair") == "short":
            r["hair"] = "shoulder"
    r["mats"] = mats
    r["gender"] = gender
    return r


# --- poses -----------------------------------------------------------------------
# drop: how far the upper body sinks; lean: the upper body's sideways shift;
# legs; rhand / lhand: offsets of each hand from its rest; aim: the weapon's
# direction; face; sway: the hem and cape.

REST = {"drop": 0, "lean": 0, "legs": "stand", "rhand": (0, 0), "lhand": (0, 0), "aim": (0, -1),
        "face": "open", "sway": 0, "arm": "down", "larm": "down"}


def pose(**kw):
    p = dict(REST)
    p.update(kw)
    return p


IDLE = [pose(), pose(drop=1), pose(drop=1, face="shut"), pose(sway=1, face="glance")]
IDLE_MS = [800, 520, 130, 520]
WALK = [pose(drop=1, legs="step left", rhand=(0, -1), lhand=(0, 1), sway=1),
        pose(legs="stand"),
        pose(drop=1, legs="step right", rhand=(0, 1), lhand=(0, -1), sway=-1),
        pose(legs="stand")]
ATTACK = [pose(lean=1, legs="wide", arm="raised", aim=(0, -1)),
          pose(drop=1, lean=-1, legs="lunge", arm="struck", aim=(-1, 1))]
HURT = [pose(lean=1, face="hurt", arm="guard", larm="flung", aim=(1, -1))]
DEATH = [pose(drop=4, legs="kneel", face="shut", arm="slack", larm="slack", aim=(-1, 1)),
         pose(drop=8, legs="sit", face="shut", arm="slack", larm="slack", aim=None, sway=1),
         "lying"]


def _rows(n, w, cx2):
    """Row spans: [(x0, x1)] for half-widths in `w`, centred on cx2 / 2."""
    return [((cx2 + 1) // 2 - hw, cx2 // 2 + hw) for hw in w[:n]]


def _body(look, p):
    """The material map of one pose."""
    female = look["gender"] == "female"
    m = Mat()
    drop, lean = p["drop"], p["lean"]
    hy = HY + drop
    top_y = 14 + drop                 # shoulders
    belt_y = 21 + drop
    sit = p["legs"] in ("kneel", "sit")
    if sit:
        belt_y = min(belt_y, FOOT - 3)
    robe = look.get("robe")
    arms_slot = look.get("arms", "top")
    hands = look.get("hands", "skin")

    # behind: the cape
    if look.get("cape"):
        for y in range(top_y, (FOOT - 1) if not sit else FOOT + 1):
            half = 7 + (y - top_y) // 5
            for x in range(16 - half + lean + p["sway"] * (y > 24), 16 + half + lean + p["sway"] * (y > 24)):
                m.set(x, y, ("cloth", 0))
    # long hair behind
    hair = look.get("hair")
    if hair in HAIR and HAIR[hair] and HAIR[hair][3]:
        rows, ox, oy, _ = HAIR[hair]
        m.paint(rows, HX + ox + lean, hy + oy)

    # legs and feet
    _legs(m, look, p, belt_y)
    # torso
    half = [4, 5, 5, 4, 4, 3, 4] if female else [5, 6, 6, 5, 5, 4, 4]
    for i, hw in enumerate(half):
        y = top_y + i
        if y >= belt_y:
            break
        for x in range(16 - hw + lean - (1 if hw > 4 and not female else 0) + (1 if female else 0) - 1,
                       16 + hw + lean):
            m.set(x, y, ("top", 0))
    for y in range(top_y + len(half), belt_y):
        for x in range(12 + lean, 20 + lean):
            m.set(x, y, ("top", 0))
    # belt
    for x in range(12 + lean, 20 + lean):
        m.set(x, belt_y, ("accent", 0))
    if "metal" in look.get("mats", {}) and not look.get("doll"):
        for x in (15 + lean, 16 + lean):
            m.set(x, belt_y, ("metal", BUCKLE))
    # robe or skirt over the legs
    if robe:
        _robe(m, look, p, belt_y)
    elif look.get("skirt"):
        slot = look["skirt"]
        for i, y in enumerate(range(belt_y + 1, belt_y + 4)):
            for x in range(11 - (i > 1) + lean, 21 + (i > 1) + lean):
                m.set(x, y, (slot, 0))
    neck = [(x, top_y - 1) for x in range(14 + lean, 18 + lean)]
    m.fill(neck, "skin", CHIN_SHADOW)
    # overlays on the body
    for item in look.get("over", ()):
        _over(m, look, item[0], p)
    # arms
    _arms(m, look, p, arms_slot, hands)
    # head
    _head(m, look, p, hy)
    if look.get("cape"):
        _cape_folds(m, top_y, p)
    # right hand's weapon (and its hand on top)
    _held(m, look, p)
    for y in range(FOOT + 1, m.h):
        for x in range(m.w):
            m.set(x, y, None)
    return m


def _legs(m, look, p, belt_y):
    legs = look.get("legs", "bottom")
    female = look["gender"] == "female"
    kind = p["legs"]
    if kind in ("kneel", "sit"):
        # thighs forward, shins on the ground
        for y in range(belt_y + 1, FOOT + 1):
            for x in range(11, 21):
                if kind == "sit" or not (14 < x < 17):
                    m.set(x, y, (legs, 0))
        for x in range(10, 15):
            m.set(x, FOOT, ("feet", 0))
        for x in range(17, 22):
            m.set(x, FOOT, ("feet", 0))
        return
    # hips
    for x in range(12 - female, 20 + female):
        m.set(x, belt_y + 1, (legs, 0))
    left, right = (12, 17)
    lift_l = 2 if kind == "step left" else 0
    lift_r = 2 if kind == "step right" else 0
    if kind == "wide":
        left, right = 11, 18
    if kind == "lunge":
        left, right = 10, 18
        lift_l = 1
    for (x0, lift) in ((left, lift_l), (right, lift_r)):
        for y in range(belt_y + 2, FOOT - 1 - lift):
            for x in range(x0, x0 + 3):
                m.set(x, y, (legs, 0))
        # boots: two rows, toes turned out
        out = -1 if x0 < 16 else 0
        for y in (FOOT - 1 - lift, FOOT - lift):
            for x in range(x0 + out, x0 + out + 4):
                m.set(x, y, ("feet", 0 if y < FOOT - lift else SOLE))
        toe = x0 + out if x0 < 16 else x0 + out + 3
        m.set(toe, FOOT - 1 - lift, ("feet", TOE))
    if look.get("shorts"):
        for y in range(belt_y + 1, belt_y + 4):
            for x in range(11, 21):
                if m.get(x, y) is not None or y == belt_y + 1:
                    m.set(x, y, ("bottom", 0))


def _robe(m, look, p, belt_y):
    sway = p["sway"]
    sit = p["legs"] in ("kneel", "sit")
    bottom = FOOT if sit else FOOT - 1
    for i, y in enumerate(range(belt_y + 1, bottom + 1)):
        half = 4 + (i + 1) // 2
        if sit:
            half += 2
        shift = sway if y > bottom - 2 else 0
        for x in range(16 - half + shift, 16 + half + shift):
            m.set(x, y, ("bottom", 0))
    if not sit:
        # the feet below the hem: the stepping foot shows less
        kind = p["legs"]
        for x in range(11, 15):
            if kind != "step left":
                m.set(x, FOOT, ("feet", TOE if x == 11 else 0))
        for x in range(17, 21):
            if kind != "step right":
                m.set(x, FOOT, ("feet", TOE if x == 20 else 0))
        _robe_folds(m, belt_y, bottom, sway)


def _robe_folds(m, belt_y, bottom, sway):
    """Two folds falling from the belt and spreading to the hem, each a
    shaded crease with a lit ridge on its light side."""
    for i, y in enumerate(range(belt_y + 2, bottom + 1)):
        shift = sway if y > bottom - 2 else 0
        for x in (14 - i // 2 + shift, 17 + i // 2 + shift):
            if m.get(x, y) and m.get(x, y)[0] == "bottom":
                m.set(x, y, ("bottom", -1))
            if m.get(x - 1, y) and m.get(x - 1, y)[0] == "bottom":
                m.set(x - 1, y, ("bottom", 1))


def _cape_folds(m, top_y, p):
    """Fold lines down the cape where it shows beside the body."""
    for y in range(top_y + 3, FOOT):
        for x in range(m.w):
            c = m.get(x, y)
            if c and c[0] == "cloth" and (x - 16 - p["lean"]) % CAPE_FOLD == 0:
                m.set(x, y, ("cloth", -1))
                if m.get(x - 1, y) and m.get(x - 1, y)[0] == "cloth":
                    m.set(x - 1, y, ("cloth", 1))


def _shade_under(m, cells, ring=False):
    """The shadow a brim or hood casts on the face: the skin just below
    `cells` (and beside them too when `ring`) a step darker."""
    near = ((0, 1),) + (((-1, 0), (1, 0)) if ring else ())
    for x, y in sorted(cells):
        for dx, dy in near:
            q = (x + dx, y + dy)
            c = m.get(*q)
            if q not in cells and c and c[0] == "skin" and c[1] > -1:
                m.set(q[0], q[1], ("skin", -1))


def _arm_points(sx, sy, hx, hy):
    pts = line(sx, sy, hx, hy)
    vertical = abs(hy - sy) >= abs(hx - sx)
    out = set()
    for x, y in pts:
        out.add((x, y))
        out.add((x + 1, y) if vertical else (x, y + 1))
    return out, pts


ARM_ENDS = {
    # right arm (viewer's left): hand position relative to standing shoulders
    "down": (6, 21), "raised": (8, 9), "struck": (11, 19), "guard": (11, 16), "slack": (9, 22),
    "flung": (8, 13), "aim": (4, 16), "chest": (12, 17), "punch": (3, 16), "camera": (11, 10),
}


def _arms(m, look, p, arm_slot, hands):
    female = look["gender"] == "female"
    drop, lean = p["drop"], p["lean"]
    sh_y = 15 + drop
    sx_r = (9 if female else 8) + lean
    sx_l = (22 if female else 23) + lean - 1
    for side in ("r", "l"):
        kind = p["arm"] if side == "r" else p["larm"]
        ex, ey = ARM_ENDS[kind]
        if side == "l":
            ex = 31 - ex - 1
        dx, dy = p["rhand"] if side == "r" else p["lhand"]
        if kind in ("down", "slack") and not look.get("doll"):
            ex += (1 if female else 0) * (1 if side == "r" else -1)
        ex, ey = ex + dx + lean, ey + dy + drop
        if kind == "struck" and side == "r":
            ey -= drop
        sx = sx_r if side == "r" else sx_l
        pts, centre = _arm_points(sx, sh_y, ex, ey)
        n = max(1, len(centre))
        order = sorted(centre, key=lambda q: abs(q[0] - sx) + abs(q[1] - sh_y))
        sleeve = set(order[:max(1, n * 11 // 20)])
        for x, y in pts:
            base = (x, y) if (x, y) in centre else ((x - 1, y) if (x - 1, y) in centre else (x, y - 1))
            m.set(x, y, (arm_slot if base in sleeve else "skin", 0))
        for x, y in ((ex, ey), (ex + 1, ey), (ex, ey + 1), (ex + 1, ey + 1)):
            m.set(x, y, (hands, 0))
        if side == "r":
            look["_rhand"] = (ex, ey)
        else:
            look["_lhand"] = (ex, ey)


def _head(m, look, p, hy):
    female = look["gender"] == "female"
    lean = p["lean"]
    hx = HX + lean
    rows = list(FEMALE_HEAD if female else MALE_HEAD)
    face = {"shut": FACE_SHUT, "hurt": FACE_HURT}.get(p["face"], {})
    for i, r in face.items():
        rows[i] = rows[i][0] + r + rows[i][len(r) + 1:]
    hair = look.get("hair")
    if p["face"] == "glance":
        # the eyes look aside: each pupil one pixel to the viewer's right
        for i in (5, 6):
            r = list(rows[i])
            for x in range(len(r) - 2, -1, -1):
                if r[x] == "e" and r[x + 1] != "e":
                    r[x], r[x + 1] = r[x + 1], "e"
            rows[i] = "".join(r)
    if hair == "bald":
        rows = [r.replace("h", "s").replace("j", "s") for r in rows]
        rows[0] = "..ssssss.."
    m.paint(rows, hx, hy, legend=FACE)
    if hair in HAIR and HAIR[hair] and not HAIR[hair][3]:
        g, ox, oy, _ = HAIR[hair]
        m.paint(g, hx + ox, hy + oy)
    beard = look.get("beard")
    if beard:
        g, ox, oy = BEARDS[beard]
        m.paint(g, hx + ox, hy + oy)
    if look.get("mask"):
        g, ox, oy = HATS["mask"]
        if p["face"] in ("shut", "hurt"):
            g = [r.replace("e", "k") for r in g]
        elif p["face"] == "glance":
            g = [r.replace("ek", "ke") if "e" in r else r for r in g]
        m.paint(g, hx + ox, hy + oy)
    if look.get("glasses"):
        g, ox, oy = HATS["sunglasses"]
        if p["face"] in ("shut", "hurt"):
            g = [r.replace("*", "k") for r in g]
        elif p["face"] == "glance":
            g = [r.replace("*k", "k*") for r in g]
        m.paint(g, hx + ox, hy + oy)
    hat = look.get("hat")
    if hat:
        g, ox, oy = HATS[hat]
        if hat == "great helm" and p["face"] != "open":
            g = [r.replace("k", "m") if i == 7 else r for i, r in enumerate(g)]
        m.paint(g, hx + ox, hy + oy)
        cells = {(hx + ox + gx, hy + oy + gy) for gy, r in enumerate(g) for gx, ch in enumerate(r) if ch not in ". "}
        _shade_under(m, cells, ring=hat == "hood")


def _over(m, look, item, p):
    drop, lean = p["drop"], p["lean"]
    top_y = 14 + drop
    if item == "satchel":
        for i in range(8):
            m.set(19 - i + lean, top_y + i, ("accent2", 0))
        m.paint(SATCHEL, 19 + lean, top_y + 7 if p["legs"] not in ("sit",) else top_y + 5)
    elif item == "fur":
        m.paint(FUR, 10 + lean, top_y - 1 if look["gender"] == "male" else top_y + 5)
    elif item == "spots":
        m.paint(SPOTS, 11 + lean, top_y + 1)
    elif item == "stethoscope":
        m.paint(STETHOSCOPE, 12 + lean, top_y)
    elif item == "trim":
        for y in range(top_y, 21 + drop):
            m.set(16 + lean, y, ("accent", 0))
    elif item == "tabard":
        m.paint(TABARD, 13 + lean, top_y + 1)
    elif item == "sash":
        m.paint(SASH, 12 + lean, top_y)
    elif item == "holy":
        m.paint(HOLY_SYMBOL, 15 + lean, top_y + 2)
    elif item == "quiver":
        for i in range(7):
            m.set(19 - i + lean, top_y + i, ("accent", 0))
        m.set(15 + lean, top_y + 4, ("metal", BUCKLE))
        m.paint(QUIVER, 20 + lean, top_y - 4)
    elif item == "belts":
        for i in range(6):
            m.set(12 + i + lean, top_y + 1 + i, ("accent", 0))
        m.set(13 + lean, top_y + 2, ("metal", 1))
    elif item == "sode":
        m.paint(SODE, 7 + lean, top_y)
        m.paint(SODE, 21 + lean, top_y)
    elif item == "collar":
        m.paint(CROSSED_COLLAR, 12 + lean, top_y)
    elif item == "chain":
        m.paint(CHAIN, 11 + lean, top_y + 1)
    elif item == "flowers":
        m.paint(FLOWERS, 12 + lean, top_y)


def _held(m, look, p):
    rx, ry = look["_rhand"]
    lx, ly = look["_lhand"]
    kind = look.get("weapon")
    arm = p["arm"]
    hands = look.get("hands", "skin")
    if look.get("shield"):
        g = KITE_SHIELD if look["shield"] == "kite" else ROUND_SHIELD
        if p["larm"] in ("down", "guard"):
            m.paint(g, lx - 2, ly - 5)
    if look.get("camera"):
        cx, cy = (lx - 2, ly - 1) if arm != "raised" else (rx + 1, ry)
        m.paint(CAMERA, cx, cy)
    if kind == "bow":
        if arm in ("raised", "struck"):
            bow(m, (rx - 1, ry), drawn=arm == "raised", loosed=arm == "struck")
        elif p["aim"] is not None:
            bow(m, (rx - 1, ry))
    elif kind and p["aim"] is not None:
        weapon(m, kind, (rx, ry), p["aim"])
    if kind and p["aim"] is None and p["legs"] in ("sit", "kneel"):
        weapon(m, kind if kind != "bow" else "dagger", (5, FOOT), (1, 0))
    for x, y in ((rx, ry), (rx + 1, ry), (rx, ry + 1), (rx + 1, ry + 1)):
        m.set(x, y, (hands, 0))


# --- frames -------------------------------------------------------------------------

def _attack_pose(look, i):
    kind = look.get("weapon")
    p = dict(ATTACK[i])
    if kind is None and look.get("camera"):
        p["arm"] = "camera"
        p["larm"] = "down"
        p["aim"] = None
    elif kind is None:
        p["arm"] = "chest" if i == 0 else "punch"
        p["aim"] = None
    return p


def frame(role, gender, p):
    """One frame of a hero in pose `p`, as a Sprite."""
    look = role_look(role, gender)
    if p == "lying":
        return _lying(look)
    mats = look["mats"]
    if p.get("glow"):
        ramp, level = mats["glow"]
        mats = dict(mats, glow=(ramp, level + p["glow"]))
    return render(_body(look, p), mats)


def _flash(s, x, y):
    """A camera flash or a strike's glint: white rays, drawn over the outline."""
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2),
                   (1, 1), (-1, -1), (1, -1), (-1, 1)):
        s.set(x + dx, y + dy, ("white", 0) if abs(dx) + abs(dy) < 2 or dx == 0 or dy == 0 else ("brass", 5))
    return s


def _lying(look):
    """The last death frame: the body laid on the ground, head to the left."""
    p = pose(face="shut", arm="slack", larm="slack", aim=None)
    weapon_kind = look.get("weapon")
    look = dict(look)
    look["weapon"] = None
    look["shield"] = None
    look["camera"] = None
    look["cape"] = None
    m = _body(look, p)
    m = m.rotated(clockwise=False)
    box = m.bbox()
    # squash: keep the body's middle rows, so it lies low
    m = m.shifted(0, FOOT - (box[3] - 1))
    if weapon_kind and weapon_kind != "bow":
        weapon(m, weapon_kind, (26, FOOT - 1), (-1, 0))
    s = stand(render(m, look["mats"], rim=False))
    return s


def _bow_frames(role, gender):
    look = role_look(role, gender)
    out = []
    for i in range(2):
        p = pose(lean=1 if i == 0 else 0, legs="wide", arm="aim", larm="down", aim=None)
        m = _body(look, p)
        rx, ry = look["_rhand"]
        bow(m, (rx, ry), drawn=i == 0, loosed=i == 1)
        out.append(render(m, look["mats"]))
    return out


def hero_anim(role, gender):
    look = role_look(role, gender)
    idle = [frame(role, gender, p) for p in IDLE]
    if look.get("weapon") == "staff":
        # the orb pulses: a tone brighter on the last idle frame
        idle[3] = frame(role, gender, pose(sway=1, face="glance", glow=1))
    walk = [frame(role, gender, p) for p in WALK]
    if look.get("weapon") == "bow":
        attack = _bow_frames(role, gender)
    else:
        attack = [frame(role, gender, _attack_pose(look, i)) for i in range(2)]
        if look.get("camera"):
            attack[1] = _flash(attack[1].copy(), 13, 9)
    hurt = [frame(role, gender, p) for p in HURT]
    death = [frame(role, gender, p) for p in DEATH]
    return Anim(idle, IDLE_MS, {"walk": walk, "attack": attack, "hurt": hurt, "death": death})


def hero_still(role, gender):
    return frame(role, gender, IDLE[0])
