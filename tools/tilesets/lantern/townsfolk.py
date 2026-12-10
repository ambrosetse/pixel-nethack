"""The people of the menagerie (menagerie.py): watch, soldiers,
shopkeepers, priests, the Oracle, nymphs and the were-creatures' human
forms, on the heroes' posable body (people.py), so they stand, breathe,
walk, strike, flinch and fall as the heroes do. A look is a people.py
role look -- materials, hair, beard, hat, weapon, shield, robe, overlays
-- plus "extra": kit grids drawn over the body, moving with it.

    MAKERS {name: (make(name, variant) -> Anim, count)}
"""

from anim import Anim
from kit import FOOT, render, stand
from people import DEATH, HURT, IDLE, IDLE_MS, WALK, _attack_pose, _body, _mats, pose, weapon

APRON = [
    "aAAAAa",
    "aAAAAa",
    "aAAAAa",
    "aAAAAc",
    "aAAAac",
    "caaacc",
]
BADGE = ["AG", "Gc"]
VEIL = [
    "..oOOOOOo..",
    ".oO.....Oo.",
    ".oO......o.",
    ".o.......o.",
    ".o.......o.",
    ".l.......l.",
]
LEAVES = ["d.D.d", ".DdD.", "d.d.d"]
PLUME = ["..dD", ".dD.", "dD.."]
SCAR = ["k.", ".k", "..k"]
RAGS = ["l.l.l.l.l"]
TUSKS = ["*....*", "*....*"]
EARS = ["s..........s", "ss........ss", ".s........s."]
WARPAINT = ["d......d", "d......d"]


def look(gender="male", mats=None, **kw):
    d = {"gender": gender, "mats": _mats(**(mats or {})), "extra": []}
    d.update(kw)
    return d


LOOKS = {
    "watchman": look(mats=dict(hair=("leather", 2), top=("azure", 2), bottom=("ash", 3), feet=("leather", 1),
                               accent=("leather", 2), accent2=("azure", 3), metal=("steel", 4)),
                     hat="skull cap", weapon="spear", over=[("tabard",)], extra=[(BADGE, 17, 15)]),
    "watch captain": look(mats=dict(hair=("ash", 4), top=("forest", 2), bottom=("ash", 3), feet=("leather", 1),
                                    accent=("brass", 4), accent2=("forest", 3), cloth=("forest", 1),
                                    metal=("steel", 5)),
                          hat="great helm", weapon="sword", cape=True, beard="beard", over=[("chain",)],
                          extra=[(PLUME, 16, -1)]),
    "soldier": look(mats=dict(hair=("umber", 1), top=("leather", 3), bottom=("ash", 3), feet=("leather", 1),
                              accent=("leather", 1), metal=("steel", 4), accent2=("ash", 3)),
                    hat="skull cap", weapon="spear", shield="round", over=[("belts",)]),
    "sergeant": look(mats=dict(hair=("ash", 1), top=("crimson", 2), bottom=("ash", 2), feet=("leather", 1),
                               accent=("brass", 3), metal=("steel", 4)),
                     hat="skull cap", weapon="mace", shield="kite", beard="stubble", over=[("chain",)],
                     extra=[(BADGE, 11, 15)]),
    "shopkeeper": look(mats=dict(hair=("leather", 1), top=("crimson", 3), bottom=("umber", 2), feet=("leather", 1),
                                 accent=("linen", 4), accent2=("brass", 4)),
                       hair="bald", beard="beard", weapon=None, extra=[(APRON, 13, 17)]),
    "aligned cleric": look(mats=dict(hair=("ash", 3), top=("linen", 5), bottom=("linen", 4), feet=("leather", 1),
                                     accent=("brass", 4), accent2=("brass", 4), metal=("steel", 4)),
                           hat="mitre", weapon="mace", robe=True, over=[("holy",)]),
    "Oracle": look("female", mats=dict(hair=("linen", 5), top=("azure", 3), bottom=("azure", 2),
                                       feet=("leather", 1), accent=("brass", 4), cloth=("azure", 5),
                                       glow=("azure", 5)),
                   hair="long", weapon="staff", robe=True, extra=[(VEIL, 10, 2)]),
    "water nymph": look("female", mats=dict(hair=("azure", 4), top=("azure", 3), bottom=("azure", 2),
                                            feet=("azure", 2), accent=("linen", 5)),
                        hair="long", weapon=None, arms="skin", legs="skin", skirt="bottom"),
    "wood nymph": look("female", mats=dict(hair=("leather", 4), top=("forest", 3), bottom=("forest", 2),
                                           feet=("leather", 2), accent=("forest", 4), accent2=("crimson", 4),
                                           cloth=("forest", 2)),
                       hair="bun", weapon=None, arms="skin", cape=True, over=[("flowers",)],
                       extra=[(LEAVES, 13, 2)]),
    "mountain nymph": look("female", mats=dict(hair=("umber", 2), top=("leather", 3), bottom=("umber", 3),
                                               feet=("leather", 1), accent=("brass", 3), wood=("leather", 2),
                                               glow=("brass", 4)),
                           hair="braids", weapon="staff", arms="skin", legs="skin", shorts=True),
    "wererat#2": look(mats=dict(hair=("ash", 2), top=("umber", 2), bottom=("umber", 1), feet=("umber", 1),
                                accent=("leather", 1), metal=("steel", 4), eye=("crimson", 4), cloth=("umber", 3)),
                      hair="wild", beard="stubble", weapon="dagger", extra=[(RAGS, 12, 26)]),
    "werejackal#2": look(mats=dict(hair=("leather", 1), top=("crimson", 2), bottom=("leather", 2),
                                   feet=("leather", 1), accent=("leather", 1), wood=("leather", 3),
                                   eye=("crimson", 4), cloth=("crimson", 1)),
                         hat="hood", weapon="dagger", robe=True),
    "dwarf": look(mats=dict(hair=("umber", 2), top=("crimson", 3), bottom=("leather", 2), feet=("leather", 1),
                            accent=("brass", 3), metal=("steel", 4), wood=("leather", 3), skin=("flesh", 3)),
                  hat="skull cap", beard="long", weapon="pick", over=[("belts",)]),
    "hill orc": look(mats=dict(skin=("forest", 3), hair=("ash", 1), top=("brass", 2), bottom=("leather", 1),
                               feet=("leather", 0), accent=("leather", 2), metal=("steel", 3), eye=("crimson", 4)),
                     hair="wild", weapon="axe", over=[("belts",)], extra=[(TUSKS, 13, 10), (EARS, 9, 7)]),
    "Mordor orc": look(mats=dict(skin=("forest", 2), hair=("ash", 0), top=("azure", 1), bottom=("ash", 2),
                                 feet=("ash", 1), accent=("azure", 2), metal=("steel", 4), eye=("crimson", 4),
                                 cloth=("azure", 0)),
                       hat="skull cap", weapon="katana", skirt="cloth", extra=[(TUSKS, 13, 10), (EARS, 9, 7)]),
    "Uruk-hai": look(mats=dict(skin=("ash", 3), hair=("ash", 0), top=("ash", 2), bottom=("ash", 1), feet=("ash", 1),
                               accent=("crimson", 2), accent2=("ash", 3), metal=("steel", 3), eye=("crimson", 4),
                               cloth=("crimson", 1)),
                     hat="great helm", weapon="sword", shield="round", over=[("chain",)],
                     extra=[(TUSKS, 13, 10)]),
    "hobgoblin": look(mats=dict(skin=("umber", 3), hair=("crimson", 1), top=("leather", 2), bottom=("ash", 2),
                                feet=("leather", 0), accent=("ash", 3), wood=("leather", 3), eye=("brass", 4)),
                      hat="headband", weapon="club", extra=[(TUSKS, 13, 10)]),
}

# Variants: changes to the look (coat shade, hair, beard, a scar, gear).
VARY = {
    "watchman": [dict(mats={"hair": ("ash", 1)}, beard="stubble"),
                 dict(mats={"top": ("azure", 1)}, extra=[(SCAR, 13, 8)])],
    "watch captain": [dict(mats={"hair": ("leather", 2)}, beard="long"), dict(mats={"cloth": ("forest", 4)})],
    "soldier": [dict(mats={"top": ("umber", 3)}, beard="stubble"),
                dict(extra=[(SCAR, 17, 7)], mats={"hair": ("brass", 3)})],
    "sergeant": [dict(mats={"top": ("crimson", 3)}, beard="beard"), dict(extra=[(SCAR, 13, 7)])],
    "shopkeeper": [dict(mats={"top": ("forest", 3)}, beard="long"),
                   dict(mats={"top": ("violet", 3), "hair": ("ash", 4)})],
    "aligned cleric": [dict(mats={"top": ("linen", 4), "bottom": ("brass", 4)}),
                       dict(mats={"top": ("saffron", 4), "bottom": ("saffron", 3)})],
    "Oracle": [dict(mats={"top": ("azure", 4), "bottom": ("azure", 1)}), dict(mats={"cloth": ("brass", 5)})],
    "water nymph": [dict(mats={"hair": ("linen", 5)}), dict(mats={"top": ("forest", 4), "bottom": ("azure", 3)})],
    "wood nymph": [dict(mats={"hair": ("crimson", 3)}), dict(mats={"cloth": ("saffron", 2)})],
    "mountain nymph": [dict(mats={"hair": ("ash", 1)}), dict(mats={"top": ("linen", 4)})],
    "wererat#2": [dict(mats={"hair": ("umber", 1)}), dict(extra=[(RAGS, 12, 26), (SCAR, 13, 7)])],
    "werejackal#2": [dict(mats={"cloth": ("ash", 2), "top": ("ash", 3)}), dict(mats={"hair": ("ash", 2)})],
    "dwarf": [dict(mats={"hair": ("ash", 4)}, beard="beard"), dict(mats={"top": ("leather", 3), "hair": ("crimson", 2)})],
    "hill orc": [dict(mats={"skin": ("forest", 4)}), dict(extra=[(TUSKS, 13, 10), (EARS, 9, 7), (SCAR, 17, 7)])],
    "Mordor orc": [dict(mats={"skin": ("forest", 1)}), dict(extra=[(TUSKS, 13, 10), (EARS, 9, 7), (WARPAINT, 12, 8)])],
    "Uruk-hai": [dict(mats={"accent": ("linen", 4)}), dict(mats={"skin": ("forest", 2)})],
    "hobgoblin": [dict(mats={"skin": ("leather", 4)}), dict(mats={"top": ("umber", 2), "accent": ("crimson", 2)})],
}


def look_of(name, v):
    d = dict(LOOKS[name])
    d["mats"] = dict(d["mats"])
    d["extra"] = list(d["extra"])
    if v:
        for k, val in VARY[name][v - 1].items():
            if k == "mats":
                d["mats"].update(val)
            elif k == "extra":
                d["extra"] = d["extra"] + list(val)
            else:
                d[k] = val
    return d


def _mat(lk, p):
    lk = dict(lk)
    m = _body(lk, p)
    for g, x, y in lk.get("extra", ()):
        m.paint(g, x + p["lean"], y + p["drop"])
    for y in range(FOOT + 1, m.h):
        for x in range(m.w):
            m.set(x, y, None)
    return m


def frame(lk, p, glow=0):
    mats = lk["mats"]
    if glow:
        mats = dict(mats, glow=(mats["glow"][0], mats["glow"][1] + glow))
    return render(_mat(lk, p), mats)


def lying(lk):
    w = lk.get("weapon")
    lk = dict(lk, weapon=None, shield=None, cape=None, extra=[])
    m = _mat(lk, pose(face="shut", arm="slack", larm="slack", aim=None)).rotated(clockwise=False)
    box = m.bbox()
    m = m.shifted(0, FOOT - (box[3] - 1))
    if w and w != "bow":
        weapon(m, w, (26, FOOT - 1), (-1, 0))
    return stand(render(m, lk["mats"], rim=False))


def anim_of(lk):
    idle = [frame(lk, p) for p in IDLE]
    if lk.get("weapon") == "staff":
        idle[3] = frame(lk, pose(sway=1, face="glance"), glow=1)
    walk = [frame(lk, p) for p in WALK]
    attack = [frame(lk, _attack_pose(lk, i)) for i in range(2)]
    hurt = [frame(lk, p) for p in HURT]
    death = [frame(lk, p) for p in DEATH[:2]] + [lying(lk)]
    return Anim(idle, IDLE_MS, {"walk": walk, "attack": attack, "hurt": hurt, "death": death})


def make(name, v=0):
    return anim_of(look_of(name, v))


MAKERS = {n: (make, 1 + len(VARY[n])) for n in LOOKS}
