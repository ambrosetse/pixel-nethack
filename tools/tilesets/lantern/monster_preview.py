"""The monster previews, at 2x, each monster on a lit room floor (each cell
the variant its position picks) inside a wall, with the soft shadow the
client drops at its feet:

  docs/images/lantern_monsters.png       a hero beside the biggest monsters
                                         (SIZE_ROW), then every monster drawn
                                         one by one followed by its variants,
                                         then one monster of each class the
                                         class plans draw
  docs/images/lantern_monsters_anim.png  animated (APNG): two rows of monsters
                                         (ANIM_ROWS) in step through idle,
                                         walk, attack, hurt and death
"""

from palette import ramp_of, rgba, shift
from sprite import TILE

import apng
import cast
import monlist
import pixelscale

COLS = 15
SIZE_ROW = ["valkyrie,female", "giant,male", "mastodon,male", "red dragon,male", "umber hulk,male",
            "kraken,male", "titan,male", "horse,male", "dog,male", "gnome,male", "newt,male"]
ANIM_ROWS = [
    ["newt,male", "jackal,male", "giant ant,male", "killer bee,male", "floating eye,male", "acid blob,male",
     "red mold,male", "gnome,male", "dwarf,male", "hill orc,male", "horse,male", "white unicorn,male",
     "watchman,male", "Oracle,female"],
    ["kobold shaman,male", "snake,male", "bat,male", "yellow light,male", "housecat,male", "forest centaur,male",
     "soldier,male", "wood nymph,female", "owlbear,male", "red dragon,male", "lich,male", "xorn,male",
     "purple worm,male", "titan,male"],
]

# The animated preview's script: (what, frame index, ms); idle frames take
# their tile's own times when ms is None.
SCRIPT = ([("idle", i, None) for i in range(4)] * 2
          + [("walk", i, 140) for i in range(8)]
          + [("idle", 0, 240), ("attack", 0, 260), ("attack", 1, 320), ("idle", 0, 260),
             ("hurt", 0, 360), ("idle", 0, 300),
             ("death", 0, 280), ("death", 1, 280), ("death", 2, 1100), ("idle", 0, 400)])


def _rows(tiles, drawn, variants):
    """[[packed picture, ...] per row] in preview order."""
    hand, classes, seen = [], [], set()
    mons = monlist.by_tile_key(tiles)
    for t in tiles:
        if t.kind != "monster" or ",female" in t.key:
            continue
        if cast.owner(t) == "monsters":
            hand.append([drawn[t.key][0]] + [list(v) for v in variants.get(t.key, [])])
            continue
        mon = mons.get(t.key)
        if mon is not None and mon.cls not in seen:
            seen.add(mon.cls)
            classes.append(drawn[t.key][0])
    rows = [[drawn[k][0] for k in SIZE_ROW if k in drawn]]
    row = []
    for group in hand:
        if len(row) + len(group) > COLS:
            rows.append(row)
            row = []
        row += group
    if row:
        rows.append(row)
    for i in range(0, len(classes), COLS):
        rows.append(classes[i:i + COLS])
    return rows


def write(path, tiles, drawn, variants):
    import hero_preview
    rows = _rows(tiles, drawn, variants)
    room = hero_preview.Room(drawn, variants, COLS, len(rows))
    cells = {(x, y): px for y, r in enumerate(rows) for x, px in enumerate(r)}
    pixelscale.write_png(path, room.W, room.H, room.image(cells))


def picture(look, what, n):
    """Frame n of `what` ("idle" or an action) of a drawn Look; actions loop,
    a missing one shows the still."""
    if what == "idle":
        return look[n % len(look)]
    frames = look.actions.get(what) or [look[0]]
    return frames[n % len(frames)] if what == "walk" else frames[min(n, len(frames) - 1)]


def write_anim(path, tiles, drawn, variants):
    import hero_preview
    rows = [[k for k in r if k in drawn] for r in ANIM_ROWS]
    room = hero_preview.Room(drawn, variants, max(len(r) for r in rows), len(rows))
    frames = []
    first = drawn[rows[0][0]]
    for what, n, ms in SCRIPT:
        cells = {(x, y): picture(drawn[k], what, n) for y, r in enumerate(rows) for x, k in enumerate(r)}
        if ms is None:
            ms = first.ms[n] if first.ms else 400
        frames.append((room.image(cells), ms))
    apng.write(path, room.W, room.H, frames)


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
