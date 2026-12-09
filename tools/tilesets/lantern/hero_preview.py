"""The hero previews, at 2x, each hero on a lit room floor with the soft
shadow the client drops at its feet:

  docs/images/lantern_heroes.png        every role, male above, female below
  docs/images/lantern_heroes_anim.png   the same room animated (APNG): every
                                        hero in step through idle, walk,
                                        attack, hurt and death
  docs/images/lantern_heroes_frames.png one row per hero: its idle, walk,
                                        attack, hurt and death frames
"""

from palette import COLOURS, rgba
from sprite import TILE, hashi

import apng
import monster_preview
import pixelscale

SCALE = 2

# The animated preview's script: (what, frame index, ms); "idle" frames take
# the tile's own times when ms is None.
SCRIPT = ([("idle", i, None) for i in range(4)] * 2
          + [("walk", i % 4, 140) for i in range(8)]
          + [("idle", 0, 240), ("attack", 0, 260), ("attack", 1, 320), ("idle", 0, 260),
             ("hurt", 0, 360), ("idle", 0, 300),
             ("death", 0, 280), ("death", 1, 280), ("death", 2, 1100), ("idle", 0, 400)])


def hero_rows(tiles):
    heroes = [t for t in tiles if t.kind == "hero"]
    return [[t.key for t in heroes if t.name.endswith(",male")],
            [t.key for t in heroes if t.name.endswith(",female")]]


def _picture(look, what, n):
    if what == "idle":
        return look[n % len(look)]
    frames = look.actions.get(what) or [look[0]]
    return frames[min(n, len(frames) - 1)]


class Room:
    """A lit room of `cols` x `rows` floor cells inside a wall, drawn at SCALE."""

    def __init__(self, drawn, variants, cols, rows):
        self.cols, self.rows = cols, rows
        self.w, self.h = cols + 2, rows + 2
        floor = "floor of a room"
        self.floors = [drawn[floor][0]] + [list(v) for v in variants.get(floor, [])]
        self.wall = drawn["main walls horizontal"][0]
        self.side = drawn["main walls vertical"][0]
        self.W, self.H = self.w * TILE * SCALE, self.h * TILE * SCALE
        self.by_packed = {rgba(i): i for i in range(len(COLOURS))}

    def image(self, cells):
        """`cells` is {(col, row): packed sprite} on the floor."""
        out = [0] * (self.W * self.H)
        for cy in range(self.h):
            for cx in range(self.w):
                if cy in (0, self.h - 1):
                    px = self.wall
                elif cx in (0, self.w - 1):
                    px = self.side
                else:
                    px = list(self.floors[hashi(cx, cy, 1) % len(self.floors)])
                    sprite = cells.get((cx - 1, cy - 1))
                    if sprite is not None:
                        px = monster_preview._shadow(px, sprite, self.by_packed)
                        px = [s if s & 255 else f for s, f in zip(sprite, px)]
                self._put(out, cx, cy, px)
        return out

    def _put(self, out, cx, cy, px):
        W = self.W
        for ty in range(TILE):
            for tx in range(TILE):
                p = px[ty * TILE + tx]
                if not p & 255:
                    continue
                for sy in range(SCALE):
                    base = ((cy * TILE + ty) * SCALE + sy) * W + (cx * TILE + tx) * SCALE
                    for sx in range(SCALE):
                        out[base + sx] = p


def write(path, tiles, drawn, variants):
    rows = hero_rows(tiles)
    room = Room(drawn, variants, max(len(r) for r in rows), len(rows))
    cells = {(x, y): drawn[k][0] for y, r in enumerate(rows) for x, k in enumerate(r)}
    pixelscale.write_png(path, room.W, room.H, room.image(cells))


def write_anim(path, tiles, drawn, variants):
    rows = hero_rows(tiles)
    room = Room(drawn, variants, max(len(r) for r in rows), len(rows))
    frames = []
    first = drawn[rows[0][0]]
    for what, n, ms in SCRIPT:
        cells = {(x, y): _picture(drawn[k], what, n) for y, r in enumerate(rows) for x, k in enumerate(r)}
        if ms is None:
            ms = first.ms[n] if first.ms else 400
        frames.append((room.image(cells), ms))
    apng.write(path, room.W, room.H, frames)


def write_frames(path, tiles, drawn, variants):
    keys = [k for r in hero_rows(tiles) for k in r]
    order = [("idle", i) for i in range(4)] + [("walk", i) for i in range(4)] + \
            [("attack", 0), ("attack", 1), ("hurt", 0), ("death", 0), ("death", 1), ("death", 2)]
    room = Room(drawn, variants, len(order), len(keys))
    cells = {}
    for y, k in enumerate(keys):
        for x, (what, n) in enumerate(order):
            cells[(x, y)] = _picture(drawn[k], what, n)
    pixelscale.write_png(path, room.W, room.H, room.image(cells))
