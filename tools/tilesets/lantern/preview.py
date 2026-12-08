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
