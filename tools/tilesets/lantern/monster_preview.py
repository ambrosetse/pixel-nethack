"""The creature preview, docs/images/lantern_monsters.png, at 2x: every
hero role (male above, female below), then a hero beside the biggest
monsters (SIZE_ROW) to show size reads, then the hand-drawn early monsters, then one monster of each class the class plans draw, each
standing on a lit room floor (each cell the variant its position picks)
inside a wall, with a soft shadow at its feet as the client drops one.
"""

from palette import COLOURS, ramp_of, rgba, shift
from sprite import TILE, hashi

import cast
import monlist
import pixelscale

SCALE = 2
COLS = 13
SIZE_ROW = ["valkyrie,female", "giant,male", "mastodon,male", "red dragon,male", "umber hulk,male",
            "kraken,male", "giant eel,male", "titan,male", "newt,male"]


def _pick(tiles, drawn):
    """[[key, ...] per row] in preview order."""
    heroes = [t for t in tiles if t.kind == "hero"]
    male = [t.key for t in heroes if t.name.endswith(",male")]
    female = [t.key for t in heroes if t.name.endswith(",female")]
    early = [t.key for t in tiles if t.kind == "monster" and t.name.endswith(",male")
             and cast.owner(t) == "monsters"]
    mons = monlist.by_tile_key(tiles)
    classes, seen = [], set()
    for t in tiles:
        mon = mons.get(t.key)
        if mon is None or t.kind != "monster" or not t.name.endswith(",male") or cast.owner(t) != "bestiary":
            continue
        if mon.cls not in seen:
            seen.add(mon.cls)
            classes.append(t.key)
    rows = [male[:COLS], female[:COLS], SIZE_ROW]
    for group in (early, classes):
        for i in range(0, len(group), COLS):
            rows.append(group[i:i + COLS])
    return [[k for k in r if k in drawn] for r in rows]


def write(path, tiles, drawn, variants):
    rows = _pick(tiles, drawn)
    w, h = COLS + 2, len(rows) + 2
    floor_key = "floor of a room"
    floors = [drawn[floor_key][0]] + variants.get(floor_key, [])
    wall = drawn["main walls horizontal"][0]
    side = drawn["main walls vertical"][0]
    W, H = w * TILE * SCALE, h * TILE * SCALE
    out = [0] * (W * H)

    def put(cx, cy, px):
        for ty in range(TILE):
            for tx in range(TILE):
                p = px[ty * TILE + tx]
                if not p & 255:
                    continue
                for sy in range(SCALE):
                    base = ((cy * TILE + ty) * SCALE + sy) * W + (cx * TILE + tx) * SCALE
                    for sx in range(SCALE):
                        out[base + sx] = p
    by_packed = {rgba(i): i for i in range(len(COLOURS))}

    for cy in range(h):
        for cx in range(w):
            if cy in (0, h - 1):
                put(cx, cy, wall)
            elif cx in (0, w - 1):
                put(cx, cy, side)
            else:
                px = list(floors[hashi(cx, cy, 1) % len(floors)])
                y = cy - 1
                if y < len(rows) and cx - 1 < len(rows[y]):
                    sprite = drawn[rows[y][cx - 1]][0]
                    px = _shadow(px, sprite, by_packed)
                    px = [s if s & 255 else f for s, f in zip(sprite, px)]
                put(cx, cy, px)
    pixelscale.write_png(path, W, H, out)


def _shadow(floor, sprite, by_packed):
    """The floor darkened two steps in an ellipse under the sprite's feet."""
    xs = [i % TILE for i, p in enumerate(sprite) if p & 255]
    ys = [i // TILE for i, p in enumerate(sprite) if p & 255]
    if not xs:
        return floor
    foot = max(ys)
    cx = (min(xs) + max(xs) + 1) / 2.0
    rx = max(4.0, (max(xs) - min(xs) + 1) / 2.0 - 1)
    out = list(floor)
    for y in range(foot - 2, min(TILE, foot + 2)):
        for x in range(TILE):
            dx = (x + 0.5 - cx) / rx
            dy = (y + 0.5 - foot) / 2.0
            if dx * dx + dy * dy <= 1.0:
                i = y * TILE + x
                v = by_packed.get(out[i])
                if v is not None and ramp_of(v)[1] > 0:
                    out[i] = rgba(shift(v, -2))
    return out

