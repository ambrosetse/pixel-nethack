"""Every monster without a hand-drawn sprite, animated from its class plan
(classes.py), shared out over the bestiary sheets (kinds/bestiary*.py) so
no sheet grows past MAX_ROWS rows of cells -- a texture every device
loads.

No two monsters may share pixels (lantern.py check), so a monster whose
still matches one already drawn -- here, on the hero sheet or by the
menagerie -- is drawn again with markings (classes.markings) until it is
its own.
"""

from collections import OrderedDict

import cast
import classes
import monlist

SHEETS = 3          # kinds/bestiary.py, bestiary2.py, bestiary3.py
_cache = {}


def _taken(tiles):
    """The stills already drawn by the hero and menagerie sheets."""
    import menagerie
    from people import hero_still
    seen = set()
    for t in tiles:
        if t.kind == "hero":
            role, gender = t.name.rsplit(",", 1)
            seen.add(tuple(hero_still(role, gender).px))
    for name in menagerie.HAND:
        a, vs = menagerie.build(name)
        seen.add(tuple(a.frames[0].px))
        for v in vs:
            seen.add(tuple(v.frames[0].px))
    return seen


def all_anims(tiles):
    """OrderedDict {tile key: Anim} for every bestiary monster tile, in
    tile order (both genders of a monster share one Anim)."""
    key = tuple(t.key for t in tiles)
    if key in _cache:
        return _cache[key]
    mons = monlist.by_tile_key(tiles)
    taken = _taken(tiles)
    done, out = {}, OrderedDict()
    for t in tiles:
        if t.kind != "monster" or cast.owner(t) != "bestiary":
            continue
        who = cast.base(t)
        if who not in done:
            mon = mons.get(t.key)
            if mon is None:
                done[who] = classes.invisible_body().anim()
            else:
                bump = 0
                while True:
                    b = classes.body_of(mon, bump)
                    first = b.still()
                    if tuple(first.px) not in taken:
                        break
                    bump += 1
                taken.add(tuple(first.px))
                done[who] = b.anim()
        out[t.key] = done[who]
    _cache.clear()
    _cache[key] = out
    return out


def share(tiles, n):
    """Sheet n's (0-based) share: the monsters split in tile order into
    SHEETS runs of near equal count, genders kept together."""
    every = all_anims(tiles)
    bases = list(OrderedDict.fromkeys(k.rsplit(",", 1)[0] for k in every))
    per = (len(bases) + SHEETS - 1) // SHEETS
    mine = set(bases[n * per:(n + 1) * per])
    return OrderedDict((k, v) for k, v in every.items() if k.rsplit(",", 1)[0] in mine)
