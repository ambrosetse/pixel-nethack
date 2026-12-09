"""The object previews, at 2x, on a lit room floor with the soft shadow the
client drops under an object:

  docs/images/lantern_objects.png       the objects drawn to the v0.7.0
                                        standard: the common kit, food,
                                        gold and gems, every appearance of
                                        the shuffled families, then some
                                        objects each followed by its variants
  docs/images/lantern_objects_anim.png  the rows of it that move, animated
                                        (APNG): gold, gems, wands, rings,
                                        amulets and potions glint and
                                        bubble, each in its own time
"""

import apng
import dawnlike
import pixelscale
from hero_preview import Room
from sprite import hashi

COLS = 14

# Rows of keys, each given as the start of a tile key.
ROWS = [
    ["long sword", "short sword", "dagger", "two-handed sword", "samurai sword", "axe", "double-headed axe",
     "mace", "club", "staff", "spear", "bow", "arrow", "bullwhip"],
    ["plate mail", "chain mail", "ring mail", "scale mail", "studded leather", "leather armor", "chest",
     "large box", "bag / sack", "key", "lamp / oil lamp", "brass lantern", "pick-axe", "expensive camera"],
    ["food ration", "cram ration", "lembas wafer", "tin", "apple", "orange", "pear", "melon", "banana",
     "carrot", "egg", "fortune cookie", "clove of garlic", "sprig of wolfsbane"],
    ["gold piece", "white / diamond", "red / ruby", "orange / jacinth", "yellow / citrine", "green / emerald",
     "blue / sapphire", "violet / amethyst", "black / black opal", "yellowish brown / topaz",
     "gray / luckstone", "rock", "boulder", "statue"],
    ["wooden shield", "blue and green shield", "polished silver shield", "plumed helmet", "fedora",
     "conical hat", "old gloves", "riding gloves", "hooded cloak", "robe", "opera cloak", "Hawaiian shirt",
     "leather jacket", "tinning kit"],
]

FAMILIES = ("potion", "ring", "wand", "amulet", "scroll", "spellbook")

# Objects shown with their variants, each followed by all of its own.
WITH_VARIANTS = ["long sword", "plate mail", "chest", "apple", "food ration", "egg", "gold piece",
                 "red / ruby", "ruby / gain ability", "wooden / adornment", "oak / nothing",
                 "circular / amulet of ESP", "ZELGO MER / enchant armor", "wooden shield", "fedora",
                 "old gloves", "hooded cloak", "bag / sack"]


def _find(tiles, start):
    for t in tiles:
        if t.key == start:
            return t.key
    for t in tiles:
        if t.key.startswith(start) and t.section == "objects":
            return t.key
    raise KeyError(start)


def layout(tiles, variants):
    """[[(key, variant), ...] per row]: variant 0 is the tile itself."""
    rows = [[(_find(tiles, k), 0) for k in r] for r in ROWS]
    for oclass in FAMILIES:
        seen, keys = set(), []
        for t in tiles:
            a = dawnlike.appearance(t.name)
            if t.section == "objects" and t.oclass == oclass and a not in seen and "generic" not in t.key:
                seen.add(a)
                keys.append((t.key, 0))
        rows += [keys[i:i + COLS] for i in range(0, len(keys), COLS)]
    row = []
    for k in WITH_VARIANTS:
        key = _find(tiles, k)
        group = [(key, v) for v in range(1 + len(variants.get(key, [])))]
        if len(row) + len(group) > COLS:
            rows.append(row)
            row = []
        row += group
    rows.append(row)
    return rows


def _pic(drawn, variants, key, v, frame=0):
    if v == 0:
        look = drawn[key]
        return look[min(frame, len(look) - 1)]
    pic = variants[key][v - 1]
    more = getattr(pic, "more", [])
    return list(pic) if frame == 0 or not more else more[min(frame, len(more)) - 1]


def write(path, tiles, drawn, variants):
    rows = layout(tiles, variants)
    room = Room(drawn, variants, COLS, len(rows))
    cells = {(x, y): _pic(drawn, variants, k, v) for y, r in enumerate(rows) for x, (k, v) in enumerate(r)}
    pixelscale.write_png(path, room.W, room.H, room.image(cells))


STEPS, STEP_MS = 20, 110


def write_anim(path, tiles, drawn, variants):
    """Each animated object holds its still and plays its three short
    frames once in the loop, at a step of its own."""
    rows = [r for r in layout(tiles, variants) if any(len(drawn[k]) > 1 for k, v in r)]
    room = Room(drawn, variants, COLS, len(rows))
    frames = []
    for step in range(STEPS):
        cells = {}
        for y, r in enumerate(rows):
            for x, (k, v) in enumerate(r):
                n = len(drawn[k])
                f = 0
                if n > 1:
                    at = (step - hashi(x, y, 7) % STEPS) % STEPS
                    f = at + 1 if at < n - 1 else 0
                cells[(x, y)] = _pic(drawn, variants, k, v, f)
        frames.append((room.image(cells), STEP_MS))
    apng.write(path, room.W, room.H, frames)
