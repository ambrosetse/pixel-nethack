"""The terrain preview, docs/images/lantern_terrain.png: a small dungeon
laid out from the tiles as the map would show them -- a lit room with a
door, a dark room, a corridor, water and lava -- each cell showing the
variant a stable hash of its position picks, at 2x.

It shows the tiles alone: the client's drop shadows, torches and halos
are not drawn here.
"""

from sprite import TILE, hashi

import pixelscale

SCALE = 2

# The map. Walls (-) are joined to their neighbours automatically.
SCENE = [
    "                              ",
    " ----------                   ",
    " -........-     -------       ",
    " -..{.....-     -,,,,,-       ",
    " -........+#####',,>,,-       ",
    " -..._....-    #-,,,,,-       ",
    " -........-    #-,,,,,-       ",
    " ----o-----    #----h--       ",
    "     #         #    #}}}  LLLL",
    "     ######### #  }}}}}} LLLLL",
    "             ###  }}}}}}}LLLLL",
    "                 }}}}}}} LLLL ",
    "                  }}}}}   LL  ",
]

CELLS = {
    " ": "stone", ".": "floor of a room", ",": "dark part of a room", "#": "corridor",
    "{": "fountain", "_": "neutral altar", ">": "staircase down", "<": "staircase up",
    "}": "pool", "L": "molten lava",
}

FLOORISH = set(".,{_><")


def _wall_key(rows, x, y):
    def wall(xx, yy):
        return 0 <= yy < len(rows) and 0 <= xx < len(rows[yy]) and rows[yy][xx] in "-+'oh"
    n, s, e, w = wall(x, y - 1), wall(x, y + 1), wall(x + 1, y), wall(x - 1, y)
    joins = {(True, True, False, False): "vertical", (False, False, True, True): "horizontal",
             (False, True, True, False): "tlcorn", (False, True, False, True): "trcorn",
             (True, False, True, False): "blcorn", (True, False, False, True): "brcorn",
             (True, True, True, True): "cross wall", (True, False, True, True): "tuwall",
             (False, True, True, True): "tdwall", (True, True, False, True): "tlwall",
             (True, True, True, False): "trwall"}
    j = joins.get((n, s, e, w))
    if j is None:
        j = "vertical" if (n or s) else "horizontal"
    return "main walls " + j


def _door_key(rows, x, y, ch):
    vertical = rows[y][x - 1] not in "-+'" if x > 0 else True
    state = "closed" if ch == "+" else "open"
    return "%s %s door" % ("vertical" if vertical else "horizontal", state)


def _key(rows, x, y):
    ch = rows[y][x]
    if ch == "-":
        return _wall_key(rows, x, y)
    if ch == "o":
        return "no door"
    if ch == "h":
        return "horizontal closed door"
    if ch in "+'":
        return _door_key(rows, x, y, ch)
    return CELLS[ch]


def _under(rows, x, y):
    """The floor a feature drawn on a clear ground stands on."""
    ch = rows[y][x]
    return "dark part of a room" if ch == "," else "floor of a room"


def write(path, drawn, variants):
    rows = SCENE
    w, h = max(len(r) for r in rows), len(rows)
    W, H = w * TILE * SCALE, h * TILE * SCALE
    out = [0] * (W * H)
    for y in range(h):
        for x in range(w):
            key = _key(rows, x, y)
            pics = [drawn[key][0]] + variants.get(key, []) if key in drawn else None
            if pics is None:
                continue
            px = pics[hashi(x, y, 1) % len(pics)]
            layers = [px]
            if any((p & 255) == 0 for p in px):
                under = _under(rows, x, y)
                layers.insert(0, drawn[under][0])
            for layer in layers:
                for ty in range(TILE):
                    for tx in range(TILE):
                        p = layer[ty * TILE + tx]
                        if not p & 255:
                            continue
                        for sy in range(SCALE):
                            base = ((y * TILE + ty) * SCALE + sy) * W + (x * TILE + tx) * SCALE
                            for sx in range(SCALE):
                                out[base + sx] = p
    pixelscale.write_png(path, W, H, out)


# --- the objects preview -------------------------------------------------------------

# docs/images/lantern_objects.png: a lit room with objects laid out on its
# floor, each in a soft shadow like the one the client draws under it:
# OBJECT_ROWS, then every appearance of each family in SHUFFLED_ROWS.
OBJECT_ROWS = [
    ["long sword", "short sword", "dagger", "axe", "mace", "bow", "arrow", "crossbow bolt",
     "pick-axe", "key / skeleton key", "runed dagger / elven dagger", "crude short sword / orcish short sword"],
    ["plate mail", "chain mail", "ring mail", "scale mail", "leather armor", "studded leather armor",
     "plumed helmet / helmet", "hard hat / dwarvish iron helm", "leather hat / elven leather helm",
     "iron skull cap / orcish helm", "large shield", "jackboots / high boots"],
    ["food ration", "apple", "orange", "pear", "melon", "banana", "carrot", "egg", "tin",
     "cram ration", "lembas wafer", "corpse"],
    ["gold piece", "red / ruby", "blue / sapphire", "green / emerald", "white / diamond",
     "gray / luckstone", "rock", "chest", "large box", "bag / sack", "lamp / oil lamp", "brass lantern"],
    ["wooden / adornment", "ruby / gain ability", "circular / amulet of ESP", "ZELGO MER / enchant armor",
     "parchment / dig", "oak / nothing", "candle / wax candle", "glass orb / crystal ball",
     "boulder", "statue", "heavy iron ball", "iron chain"],
    ["splash of venom / splash of blinding venom", "red dragon scale mail", "faded pall / elven cloak",
     "brilliant blue / invisibility", "golden / polymorph", "VENZAR BORGAVVE / teleportation",
     "velvet / drain life", "jeweled", "black / jet", "weapon / generic weapon", "potion / generic potion",
     "strange object"],
]


# Families NetHack shuffles each game, shown whole: (class, appearances or
# None for every appearance of the class).
SHUFFLED_ROWS = [
    ("wand", None), ("ring", None), ("potion", None),
    ("armor", ("combat boots", "jungle boots", "hiking boots", "mud boots", "buckled boots",
               "riding boots", "snow boots", "old gloves", "padded gloves", "riding gloves",
               "fencing gloves")),
]
PER_ROW = 14


def object_rows(tiles):
    """OBJECT_ROWS, then the shuffled families PER_ROW to a row, one tile
    per appearance in NetHack's order."""
    import dawnlike
    rows = [list(r) for r in OBJECT_ROWS]
    for oclass, words in SHUFFLED_ROWS:
        seen, keys = set(), []
        for t in tiles:
            a = dawnlike.appearance(t.name)
            if t.section == "objects" and t.oclass == oclass and a not in seen and (words is None or a in words):
                seen.add(a)
                keys.append(t.key)
        rows += [keys[i:i + PER_ROW] for i in range(0, len(keys), PER_ROW)]
    return rows


def _floor_index():
    import palette
    return {palette.rgba(i): i for i in range(len(palette.COLOURS))}


def write_objects(path, drawn, variants, tiles):
    """The objects preview at 2x. Keys not drawn are left as bare floor."""
    import palette
    layout = object_rows(tiles)
    cols = max(len(r) for r in layout)
    rows = ["-" * (cols + 2)] + ["-" + "." * cols + "-" for _ in layout] + ["-" * (cols + 2)]
    w, h = len(rows[0]), len(rows)
    W, H = w * TILE * SCALE, h * TILE * SCALE
    out = [0] * (W * H)
    back = _floor_index()

    def blit(px, cx, cy):
        for ty in range(TILE):
            for tx in range(TILE):
                p = px[ty * TILE + tx]
                if not p & 255:
                    continue
                for sy in range(SCALE):
                    base = ((cy * TILE + ty) * SCALE + sy) * W + (cx * TILE + tx) * SCALE
                    for sx in range(SCALE):
                        out[base + sx] = p

    for y in range(h):
        for x in range(w):
            key = _key(rows, x, y)
            pics = [drawn[key][0]] + variants.get(key, [])
            floor = list(pics[hashi(x, y, 1) % len(pics)])
            if 0 < y < h - 1 and 0 < x < w - 1:
                obj = layout[y - 1][x - 1] if x - 1 < len(layout[y - 1]) else None
                if obj in drawn:
                    # the client's contact shadow: the floor a level darker
                    # in an ellipse at the object's foot
                    for ty in range(TILE):
                        for tx in range(TILE):
                            dx, dy = (tx + 0.5 - 16) / 10.0, (ty + 0.5 - 27.5) / 3.2
                            if dx * dx + dy * dy <= 1.0 and floor[ty * TILE + tx] in back:
                                i = back[floor[ty * TILE + tx]]
                                floor[ty * TILE + tx] = palette.rgba(palette.shift(i, -1))
                    blit(floor, x, y)
                    blit(drawn[obj][0], x, y)
                    continue
            blit(floor, x, y)
    pixelscale.write_png(path, W, H, out)
