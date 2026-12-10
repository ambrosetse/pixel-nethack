"""Crypt's paperdoll: a pack-style body for every role and gender, and a
gear layer for every family the paperdoll draws, in the 14 poses of the
paperdoll contract (rig.FRAMES: idle 4, walk 4, attack 2, hurt 1,
death 3; docs/GAME_UI.md, "Paperdoll").

A body is the role's hero (heroes.body_look) in its underclothes. A layer
is what one piece of gear adds to a probe body in each pose: the rig
draws the probe with and without it, and the layer is every pixel that
differs, outline included. The rig draws every normal-sized body from
the same geometry, so one layer fits every role, and the weapon falls to
the ground with the body in the last two death frames as the contract
expects.

    bodies()   {hero key: [14 (Canvas-rendered) frames]}
    layers()   {layer: {family: [14 frames]}}
"""

from . import rig
from .heroes import ROLES, body_look

PROBE = rig.Look(top="khaki", bottom="leather", hair="rust", feet="cloth")

FAMILIES = {
    "body": ["plate", "bronze plate", "crystal plate", "mail", "crude mail", "mithril", "leather"]
            + ["%s dragon scales" % h for h in ("gray", "gold", "silver", "shimmering", "red",
                                                 "white", "orange", "black", "blue", "green",
                                                 "yellow")],
    "shirt": ["Hawaiian shirt", "T-shirt"],
    "cloak": list(rig.CLOAKS) + ["robe", "apron", "mummy wrapping"],
    "helmet": list(rig.HELMETS),
    "shield": list(rig.SHIELDS),
    "gloves": ["gloves", "gauntlets"],
    "boots": ["low shoes", "iron shoes", "high boots"],
    "weapon": ["dagger", "short sword", "long sword", "two-handed sword", "curved sword", "axe",
               "two-handed axe", "mace", "club", "hammer", "spear", "staff", "crossbow", "whip",
               "pick-axe", "unicorn horn", "lance", "bow"],
    "cloak_back": list(rig.CLOAKS),
}


def _frames(look, only=None):
    out = []
    for name in rig.FRAMES:
        p = rig.POSES[name]
        out.append(rig.draw(look, p, only=only).render(look.mats(), flash=p["flash"]))
    return out


def bodies():
    out = {}
    for role in ROLES:
        for gender in ("male", "female"):
            out["%s,%s" % (role, gender)] = _frames(body_look(role, gender))
    return out


def _diff(gear, bare):
    return [[g if g != b else 0 for g, b in zip(gf, bf)] for gf, bf in zip(gear, bare)]


def layers():
    bare = _frames(PROBE)
    out = {}
    for layer, fams in FAMILIES.items():
        out[layer] = {}
        for fam in fams:
            slot = "cloak" if layer == "cloak_back" else layer
            look = PROBE.but(outfit={slot: fam})
            out[layer][fam] = _diff(_frames(look, only=layer), bare)
    return out
