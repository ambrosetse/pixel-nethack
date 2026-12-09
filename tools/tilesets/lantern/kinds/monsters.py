"""The common monsters, drawn one by one (menagerie.py, cast.HAND), half on this sheet and half on
monsters2.py's so neither outgrows a texture: each
with its own idle, walk, attack, hurt and death, and 2-3 variants with
frames and actions of their own. Everything else is the bestiary sheets'
(herd.py), from the class plans."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cast  # noqa: E402
import menagerie  # noqa: E402

SHARE = 0       # kinds/monsters.py draws the first half of menagerie.HAND, monsters2.py the rest


def sprites(tiles):
    out = {}
    for t in tiles:
        if t.kind == "monster" and cast.owner(t) == "monsters" and menagerie.share(cast.base(t)) == SHARE:
            out[t.key] = menagerie.build(cast.base(t))[0]
    return out


def variants(tiles):
    out = {}
    for t in tiles:
        if t.kind == "monster" and cast.owner(t) == "monsters" and menagerie.share(cast.base(t)) == SHARE:
            vs = menagerie.build(cast.base(t))[1]
            if vs:
                out[t.key] = list(vs)
    return out
