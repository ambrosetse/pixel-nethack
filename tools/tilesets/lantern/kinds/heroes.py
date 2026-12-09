"""The heroes: every role, male and female, hand-drawn (outfits.py) with a
breathing second frame."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from outfits import hero  # noqa: E402


def sprites(tiles):
    out = {}
    for t in tiles:
        if t.kind != "hero":
            continue
        role, gender = t.name.rsplit(",", 1)
        out[t.key] = [hero(role, gender, 0), hero(role, gender, 1)]
    return out
