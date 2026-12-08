"""The early monsters, hand-drawn: the ones met in the first levels and
the Mines (cast.HAND), each its own drawing or dressing with a second
frame. Everything else is kinds/bestiary.py's, from the class plans."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cast  # noqa: E402
import early  # noqa: E402


def sprites(tiles):
    out = {}
    for t in tiles:
        if t.kind == "monster" and cast.owner(t) == "monsters":
            draw = early.DRAW[cast.base(t)]
            out[t.key] = [draw(0), draw(1)]
    return out
