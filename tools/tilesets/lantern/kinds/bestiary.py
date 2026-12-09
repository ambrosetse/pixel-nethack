"""Every monster without a hand-drawn sprite, from its class plan
(classes.py), with a second frame; and the invisible-monster marker.

No two monsters may share pixels (lantern.py check), so a monster whose
picture matches one already drawn -- here or on the hand-drawn sheets --
is drawn again with markings (classes.markings) until it is its own.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cast  # noqa: E402
import classes  # noqa: E402
import early  # noqa: E402
import monlist  # noqa: E402
from people import hero_still  # noqa: E402


def _taken(tiles):
    """The first frames already drawn by the hero and early-monster sheets."""
    seen = set()
    for t in tiles:
        if t.kind == "hero":
            role, gender = t.name.rsplit(",", 1)
            seen.add(tuple(hero_still(role, gender).px))
        elif t.kind == "monster" and cast.owner(t) == "monsters":
            seen.add(tuple(early.DRAW[cast.base(t)](0).px))
    return seen


def sprites(tiles):
    mons = monlist.by_tile_key(tiles)
    taken = _taken(tiles)
    done = {}
    out = {}
    for t in tiles:
        if t.kind != "monster" or cast.owner(t) != "bestiary":
            continue
        who = cast.base(t)
        if who not in done:
            mon = mons.get(t.key)
            if mon is None:
                done[who] = [classes.draw_invisible(0), classes.draw_invisible(1)]
            else:
                bump = 0
                while True:
                    first = classes.draw_monster(mon, 0, bump)
                    if tuple(first.px) not in taken:
                        break
                    bump += 1
                taken.add(tuple(first.px))
                done[who] = [first, classes.draw_monster(mon, 1, bump)]
        out[t.key] = done[who]
    return out
