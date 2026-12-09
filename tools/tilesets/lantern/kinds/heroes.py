"""The heroes: every role, male and female, drawn with the kit
(people.py): a 4-frame idle with its times, and walk, attack, hurt and
death frames. Heroes have no variants."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from people import hero_anim  # noqa: E402


def sprites(tiles):
    out = {}
    for t in tiles:
        if t.kind != "hero":
            continue
        role, gender = t.name.rsplit(",", 1)
        out[t.key] = hero_anim(role, gender)
    return out
