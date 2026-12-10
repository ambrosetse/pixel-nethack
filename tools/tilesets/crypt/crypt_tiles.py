#!/usr/bin/env python3
"""Crypt: a 32 px tileset from Pixel_Poem's "2D Pixel Dungeon Asset Pack
v2.0" and "Enemy Animations Set" (pixel-poem.itch.io), used under the asset
licence. What the packs do not draw is drawn in their style (drawn_*.py,
crypt_creatures/).

    crypt_tiles.py build      # write godot/tilesets/crypt/ (sheets, map.json)
    crypt_tiles.py check      # CI: fail if anything is stale or wrong
    crypt_tiles.py preview    # docs/images/crypt_*.png
    crypt_tiles.py coverage   # what the packs draw, per kind

The pack's PNGs are vendored unmodified under source/ (SOURCE.txt pins
each file's SHA-256); nothing else of the packs is read.

**Pixel scale.** Every pack pixel is drawn 2x2 (nearest neighbour), so the
16 px terrain, items and characters fill the map's 32 px tile, and the
32 px Enemy Animations Set frames, whose figures are drawn at the same 16 px
scale with room around them for a swing or a fall, become 64 px action
frames: map.json "cell_sizes" says sheet 1 has 64 px cells, and the map
draws a larger action frame centred on its cell. A creature with enemy
frames idles on its idle strip cut to the 16 px window its figure stands in
(centred, feet on the bottom row), and every action frame is moved by the
same amount, so it does not jump when it starts or ends an action.

**Facing.** The map flips a creature that faces the way it walks, and
expects the art to face left; the pack's characters face right, so every
creature picture is mirrored.

**Fallback.** The build reads godot/tilesets/lantern/map.json: the
paperdoll's layer order, families and two-handed list come from it, and a
tile Crypt did not draw would take Lantern's picture, frames, actions and
variants from Lantern's own sheets (../lantern/*.png), which map.json
lists. `coverage` counts any such tile. Rebuild after Lantern changes;
`check` fails until then.
"""

import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(TOOLS))
sys.path.insert(0, TOOLS)
sys.path.insert(0, HERE)

from pixelscale import read_png, write_png  # noqa: E402
import dawnlike  # noqa: E402  (NetHack's tile list)
import drawn_terrain  # noqa: E402  (what the packs lack, in their style)
import drawn_effects  # noqa: E402
import drawn_objects  # noqa: E402
import drawn_gear  # noqa: E402
from pack_style import delta_e  # noqa: E402
from crypt_creatures import creatures  # noqa: E402  (pack-style monsters and heroes)
from crypt_creatures import preview as creature_preview  # noqa: E402

SRC = os.path.join(HERE, "source")
SOURCE_TXT = os.path.join(HERE, "SOURCE.txt")
OUT = os.path.join(ROOT, "godot", "tilesets", "crypt")
LANTERN = os.path.join(ROOT, "godot", "tilesets", "lantern")
DOCS = os.path.join(ROOT, "docs", "images")

TILE = 32
SCALE = 2
ACTION = 64
COLS = 16
SHEET = "crypt.png"
ACTIONS_SHEET = "crypt_actions.png"
OWN_SHEETS = 2
IMPORT = '[remap]\n\nimporter="keep"\n'

CREDIT = ("2D Pixel Dungeon Asset Pack v2.0 and Enemy Animations Set by Pixel_Poem "
          "(pixel-poem.itch.io), used under the asset licence")

# How many frames of each enemy strip the map keeps, evenly spaced (death
# keeps its last). The map plays a walk within one step and a death in a
# moment, so the full strips would be a blur or a long wait.
KEEP = {"walk": 4, "attack": 6, "hurt": 4, "death": 8}


# --- pictures ----------------------------------------------------------------

class Img:
    """Packed 0xRRGGBBAA pixels, 0 for transparent."""

    def __init__(self, w, h, px=None):
        self.w, self.h = w, h
        self.px = list(px) if px is not None else [0] * (w * h)

    @staticmethod
    def load(rel):
        w, h, px = read_png(os.path.join(SRC, rel))
        return Img(w, h, px)

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y * self.w + x]
        return 0

    def crop(self, x0, y0, w, h):
        return Img(w, h, [self.get(x0 + x, y0 + y) for y in range(h) for x in range(w)])

    def over(self, top, dx=0, dy=0):
        """A copy with `top`'s opaque pixels drawn on it at (dx, dy)."""
        out = Img(self.w, self.h, self.px)
        for y in range(top.h):
            for x in range(top.w):
                p = top.px[y * top.w + x]
                tx, ty = x + dx, y + dy
                if p & 255 and 0 <= tx < self.w and 0 <= ty < self.h:
                    out.px[ty * self.w + tx] = p
        return out

    def shifted(self, dx, dy):
        return Img(self.w, self.h).over(self, dx, dy)

    def mirrored(self):
        return Img(self.w, self.h, [self.px[y * self.w + self.w - 1 - x]
                                    for y in range(self.h) for x in range(self.w)])

    def scaled(self, n):
        return Img(self.w * n, self.h * n, [self.px[(y // n) * self.w + x // n]
                                            for y in range(self.h * n) for x in range(self.w * n)])

    def mapped(self, fn):
        return Img(self.w, self.h, [fn(p) if p & 255 else 0 for p in self.px])

    def blank(self):
        return not any(p & 255 for p in self.px)

    def key(self):
        return (self.w, self.h, tuple(self.px))


def darker(f):
    def fn(p):
        r, g, b = (p >> 24) & 255, (p >> 16) & 255, (p >> 8) & 255
        return (int(r * f) << 24) | (int(g * f) << 16) | (int(b * f) << 8) | 255
    return fn


def rehue(hue):
    """Brown and orange pixels (a cloak, a gem) turned to `hue` (degrees),
    keeping their lightness; everything else as it is."""
    import colorsys

    def fn(p):
        r, g, b = (p >> 24) & 255, (p >> 16) & 255, (p >> 8) & 255
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if not (15 / 360 <= h <= 55 / 360 and s > 0.12):
            return p
        r2, g2, b2 = colorsys.hsv_to_rgb(hue / 360, min(1.0, s * 1.3), v)
        return (round(r2 * 255) << 24) | (round(g2 * 255) << 16) | (round(b2 * 255) << 8) | (p & 255)
    return fn


# --- the pack's pictures -----------------------------------------------------

class Pack:
    def __init__(self):
        self.tileset = Img.load("Dungeon_Tileset.png")
        self.chars = Img.load("Dungeon_Character_2.png")
        self.void = self.tileset.get(2, 20)

    def cell(self, col, row):
        return self.tileset.crop(col * 16, row * 16, 16, 16)

    def char(self, col, row):
        return self.chars.crop(col * 16, row * 16, 16, 16)

    @staticmethod
    def frames(rel_stem, n=4):
        return [Img.load("%s_%d.png" % (rel_stem, i + 1)) for i in range(n)]

    @staticmethod
    def strip(name):
        img = Img.load("enemies/enemies-%s.png" % name)
        return [img.crop(i * 32, 0, 32, 32) for i in range(img.w // 32)]

    # Terrain: the room in the sheet's top left is walled by a 7 px pillar
    # strip on its left (x 9-15 of column 0) and right (column 5), a wall face
    # along the top (row 0) and a lower wall along the bottom (row 4).
    def floor(self, col, row):
        return self.cell(col, row)

    def with_void_right(self, img, from_x):
        out = Img(img.w, img.h, img.px)
        for y in range(img.h):
            for x in range(from_x, img.w):
                out.px[y * img.w + x] = self.void
        return out

    def vertical(self, row):
        # The left pillar strip, moved to sheet x 5-11, void either side.
        return self.with_void_right(self.tileset.crop(4, row * 16, 16, 16), 12)

    def corner(self, left, top):
        y = 0 if top else 64
        return self.tileset.crop(4 if left else 75, y, 16, 16)


def even(frames, n, keep_last=False):
    """`n` frames of `frames`, evenly spaced (with the last, if asked)."""
    m = len(frames)
    if m <= n:
        return list(frames)
    if keep_last:
        return [frames[round(i * (m - 1) / (n - 1))] for i in range(n)]
    return [frames[i * m // n] for i in range(n)]


def figure_window(strip):
    """The 16 px window of 32 px frames `strip` their figure stands in:
    centred on it across, its feet on the window's bottom row."""
    xs, ys = [], []
    for f in strip:
        for y in range(f.h):
            for x in range(f.w):
                if f.px[y * f.w + x] & 255:
                    xs.append(x)
                    ys.append(y)
    x0 = (min(xs) + max(xs) + 1) // 2 - 8
    return max(0, min(16, x0)), max(0, min(16, max(ys) - 15))


# --- what the packs draw -----------------------------------------------------

class Builder:
    """Collects cells for the two sheets and the map's entries."""

    def __init__(self):
        self.cells, self.cell_index = [], {}
        self.acts, self.act_index = [], {}
        self.tiles, self.frames, self.frame_ms = {}, {}, {}
        self.actions, self.variants, self.variant_frames, self.variant_actions = {}, {}, {}, {}
        self.decor = {}
        self.sources = set()
        self.notes = {}
        # Tiles drawn here in the packs' style (pack_style), not cut from them.
        self.drawn = set()

    def cell(self, img16):
        img = img16.scaled(SCALE)
        k = img.key()
        if k not in self.cell_index:
            n = len(self.cells)
            self.cell_index[k] = [0, n % COLS, n // COLS]
            self.cells.append(img)
        return list(self.cell_index[k])

    def act(self, img32):
        img = img32.scaled(SCALE)
        k = img.key()
        if k not in self.act_index:
            n = len(self.acts)
            self.act_index[k] = [1, n % COLS, n // COLS]
            self.acts.append(img)
        return list(self.act_index[k])

    def still(self, key, img, note):
        self.tiles[key] = self.cell(img)
        self.notes[key] = note

    def animated(self, key, imgs, ms, note):
        self.tiles[key] = self.cell(imgs[0])
        if len(imgs) > 1:
            self.frames[key] = [self.cell(i) for i in imgs[1:]]
            self.frame_ms[key] = list(ms)
        self.notes[key] = note


def build_entries():
    pk = Pack()
    b = Builder()

    # Terrain -----------------------------------------------------------------
    floors = [pk.floor(6, 0), pk.floor(7, 0), pk.floor(8, 0), pk.floor(9, 0), pk.floor(6, 1)]
    corridors = [pk.floor(0, 6), pk.floor(1, 6), pk.floor(2, 7)]

    def with_variants(key, imgs, note):
        b.still(key, imgs[0], note)
        b.variants[key] = [b.cell(i) for i in imgs[1:]]

    with_variants("floor of a room", floors, "room floor")
    with_variants("dark part of a room", [f.mapped(darker(0.55)) for f in floors], "room floor, darkened")
    with_variants("corridor", [c.mapped(darker(0.62)) for c in corridors], "floor, darkened")
    with_variants("lit corridor", corridors, "floor")
    for key in ("no door",):
        b.still(key, floors[0], "room floor")

    walls = "main walls "
    horizontal = [pk.cell(c, 0) for c in (1, 2, 3, 4)]
    vertical = [pk.vertical(r) for r in (1, 2, 3)]
    with_variants(walls + "horizontal", horizontal, "top wall face")
    with_variants(walls + "vertical", vertical, "side pillar")
    b.still(walls + "tlcorn", pk.corner(True, True), "top left corner")
    b.still(walls + "trcorn", pk.corner(False, True), "top right corner")
    b.still(walls + "blcorn", pk.corner(True, False), "bottom left corner")
    b.still(walls + "brcorn", pk.corner(False, False), "bottom right corner")
    for k in ("tdwall", "tuwall", "cross wall"):
        b.still(walls + k, horizontal[0], "top wall face")
    for k in ("tlwall", "trwall"):
        b.still(walls + k, vertical[0], "side pillar")

    closed = floors[0].over(pk.cell(8, 3))
    for key in ("vertical closed door", "horizontal closed door"):
        b.still(key, closed, "banded door")
    opened = floors[0].over(pk.cell(6, 5))
    for key in ("vertical open door", "horizontal open door"):
        b.still(key, opened, "door seen edge on")
    b.still("staircase up", floors[0].over(pk.cell(9, 3)), "ladder")
    hole = pk.cell(8, 7)
    b.still("staircase down", hole.over(pk.cell(9, 3).crop(0, 0, 16, 7), 0, 9), "ladder into a hole")
    b.still("hole", hole, "hole")

    # Traps, drawn over the floor the map puts under them.
    arrow = Pack.frames("props/arrow")
    b.animated("arrow trap", [a.crop(0, 4, 16, 16) for a in arrow], [1600, 110, 110, 160],
               "arrow trap")
    b.animated("spiked pit", Pack.frames("props/peaks"), [1400, 120, 900, 120], "spikes")
    fire = Pack.frames("props/flamethrower_1")
    b.animated("fire trap", [f.crop(0, 8, 16, 16) for f in fire], [900, 110, 110, 110],
               "flamethrower")
    b.still("web", pk.cell(4, 6), "cobweb")

    # Objects -----------------------------------------------------------------
    b.animated("gold piece", Pack.frames("props/coin"), [1800, 90, 90, 90], "coin")
    b.animated("chest", Pack.frames("props/chest"), [2400, 110, 110, 110], "chest")
    b.actions["chest"] = {"open": [b.cell(f) for f in Pack.frames("props/chest_open")]}
    b.animated("large box", Pack.frames("props/box_2"), [2600, 110, 110, 110], "wooden box")
    b.animated("ice box", Pack.frames("props/box_1"), [2600, 110, 110, 110], "iron box")
    b.animated("key / skeleton key", Pack.frames("props/keys_2"), [2000, 110, 110, 110], "key")
    candle = Pack.frames("props/candlestick_1")
    for key in ("candle / tallow candle", "candle / wax candle"):
        b.animated(key, candle, [140, 140, 140, 140], "candlestick")
    b.animated("candelabrum / Candelabrum of Invocation", Pack.frames("props/candlestick_2"),
               [140, 140, 140, 140], "candlestick")
    b.still("arrow", Img.load("props/Just_arrow.png"), "arrow")
    b.still("iron chain", pk.cell(5, 7), "chain")
    b.still("large shield", pk.cell(4, 7), "shield")
    # Four potion appearances, each its own flask, so no two look alike.
    flask_ms = [1500, 130, 130, 130]
    for key, stem in (("ruby / gain ability", "flasks_4"), ("pink / restore ability", "flasks_1"),
                      ("brilliant blue / invisibility", "flasks_3"),
                      ("sky blue / hallucination", "flasks_2")):
        b.animated(key, Pack.frames("props/" + stem), flask_ms, "flask")

    # Wall decorations the terrain animator draws (docs/GAME_UI.md).
    b.decor["torch"] = {"frames": [b.cell(f) for f in Pack.frames("props/torch")],
                        "frame_ms": [120, 120, 120, 120]}
    b.decor["banner"] = {"frames": [b.cell(f) for f in Pack.frames("props/flag")],
                         "frame_ms": [220, 220, 220, 220]}

    # What the packs lack, drawn in their style -----------------------------
    drawn_terrain.draw(b, pk, floors, [c.mapped(darker(0.62)) for c in corridors], Img)
    drawn_effects.draw(b, Img)
    drawn_effects.draw_other(b, Img)
    by_class = {}
    for key, _name, _section, oclass in dawnlike.nethack_tiles():
        by_class.setdefault(oclass, []).append(key)
    drawn_gear.draw(b, Img, by_class)
    drawn_objects.draw(b, pk, Img, by_class)

    # Creatures: mirrored, see the docstring --------------------------------
    def creature(keys, idle, note, enemy=None, recolour=None):
        """A creature's tile, idle frames and (from the Enemy Animations Set
        strips named `enemy`) actions. With an enemy, the idle frames are its
        idle strip cut to the 16 px window its figure stands in."""
        def look(img):
            img = img.mirrored()
            return img.mapped(recolour) if recolour else img
        if enemy:
            strip = Pack.strip(enemy + "_idle")
            x0, y0 = figure_window(strip)
            idle = [f.crop(x0, y0, 16, 16) for f in strip]
        imgs = [look(i) for i in idle]
        entry = {"tile": b.cell(imgs[0]), "frames": [b.cell(i) for i in imgs[1:]],
                 "frame_ms": [180 if enemy else 200] * len(imgs)}
        if enemy:
            acts = {}
            for action, name in (("walk", "movemen" if enemy == "skeleton2" else "movement"),
                                 ("attack", "attack"), ("hurt", "take_damage"),
                                 ("death", "death")):
                frames = even(Pack.strip("%s_%s" % (enemy, name)), KEEP[action], action == "death")
                acts[action] = [b.act(look(f.shifted(8 - x0, 8 - y0))) for f in frames]
            entry["actions"] = acts
        for key in keys:
            b.notes[key] = note
        return entry

    def place(keys, entry, variants=()):
        for key in keys:
            b.tiles[key] = entry["tile"]
            if entry["frames"]:
                b.frames[key] = entry["frames"]
                b.frame_ms[key] = entry["frame_ms"]
            if "actions" in entry:
                b.actions[key] = entry["actions"]
            if variants:
                b.variants[key] = [v["tile"] for v in variants]
                b.variant_frames[key] = [v["frames"] for v in variants]
                b.variant_actions[key] = [v.get("actions", {}) for v in variants]

    def both(name):
        return [name + ",male", name + ",female"]

    sword = creature(both("skeleton"), None, "skeleton, sword", "skeleton1")
    scythe = creature(both("skeleton"), None, "skeleton, scythe", "skeleton2")
    place(both("skeleton"), sword, [scythe])
    place(both("vampire"), creature(both("vampire"), None, "vampire", "vampire"))
    place(both("vampire leader"), creature(both("vampire leader"), None,
                                           "vampire, red cloak", "vampire", rehue(352)))
    place(both("vampire mage"), creature(both("vampire mage"), None,
                                         "vampire, violet cloak", "vampire", rehue(275)))
    place(both("ghoul"), creature(both("ghoul"), Pack.frames("idle/vampire_v2"),
                                  "hooded ghoul"))
    place(both("ghost"), creature(both("ghost"), Pack.frames("idle/skull_v2"), "floating skull"))
    place(both("shade"), creature(both("shade"), [pk.char(0, 1)], "blue flame"))
    place(both("aligned cleric"), creature(both("aligned cleric"), Pack.frames("idle/priest1_v1"),
                                           "priest with a staff"))
    place(both("high cleric"), creature(both("high cleric"), Pack.frames("idle/priest2_v1"),
                                        "priest"))
    place(both("cleric"), creature(both("cleric"), Pack.frames("idle/priest3_v1"),
                                   "priest with a dagger"))
    place(both("archeologist"), creature(both("archeologist"), [pk.char(2, 0), pk.char(3, 0)],
                                         "adventurer in a hat"))
    place(both("shopkeeper"), creature(both("shopkeeper"), [pk.char(1, 0), pk.char(0, 0)],
                                       "old man with a staff"))
    b.store = creatures.add(b, Img)
    return b


# --- the map -----------------------------------------------------------------

def remap(cell):
    return [cell[0] + OWN_SHEETS, cell[1], cell[2]]


def remap_lists(lists):
    return [[remap(c) for c in cells] for cells in lists]


def remap_actions(entry):
    return {a: [remap(c) for c in cells] for a, cells in entry.items()}


def remap_paperdoll_set(entry):
    out = dict(entry)
    for action in ("idle", "walk", "attack", "hurt", "death"):
        if isinstance(entry.get(action), list):
            out[action] = [remap(c) for c in entry[action]]
    return out


def lantern_map():
    with open(os.path.join(LANTERN, "map.json"), encoding="utf-8") as f:
        return json.load(f)


def build_map(b, lantern):
    keys = [k for k, _n, _s, _c in dawnlike.nethack_tiles()]
    unknown = sorted(set(b.tiles) - set(keys))
    if unknown:
        raise SystemExit("not NetHack tiles: %s" % ", ".join(unknown))
    sheets = [SHEET, ACTIONS_SHEET] + ["../lantern/" + s for s in lantern["sheets"]]
    base = len(sheets)
    sheets += [name for name, _imgs in b.store.sheets()]
    m = {"tile_size": TILE,
         "sheets": sheets,
         "cell_sizes": {"1": ACTION},
         "shadows": True}
    tiles, frames, frame_ms, actions = {}, {}, {}, {}
    variants, variant_frames, variant_actions = {}, {}, {}
    for key in keys:
        if key in b.tiles:
            tiles[key] = b.tiles[key]
            for src, dst in ((b.frames, frames), (b.frame_ms, frame_ms), (b.actions, actions),
                             (b.variants, variants), (b.variant_frames, variant_frames),
                             (b.variant_actions, variant_actions)):
                if key in src:
                    dst[key] = src[key]
            continue
        if key not in lantern["tiles"]:
            continue
        tiles[key] = remap(lantern["tiles"][key])
        if key in lantern.get("frames", {}):
            frames[key] = [remap(c) for c in lantern["frames"][key]]
        if key in lantern.get("frame_ms", {}):
            frame_ms[key] = lantern["frame_ms"][key]
        if key in lantern.get("actions", {}):
            actions[key] = remap_actions(lantern["actions"][key])
        if key in lantern.get("variants", {}):
            variants[key] = [remap(c) for c in lantern["variants"][key]]
        if key in lantern.get("variant_frames", {}):
            variant_frames[key] = remap_lists(lantern["variant_frames"][key])
        if key in lantern.get("variant_actions", {}):
            variant_actions[key] = [remap_actions(e) for e in lantern["variant_actions"][key]]
    m.update({"tiles": tiles, "frames": frames, "frame_ms": frame_ms, "actions": actions,
              "variants": variants, "variant_frames": variant_frames,
              "variant_actions": variant_actions})
    m["decor"] = b.decor
    pd = lantern.get("paperdoll")
    if isinstance(pd, dict) and getattr(b, "paperdoll", None):
        out = {k: v for k, v in pd.items() if k not in ("bodies", "layers")}
        out.update(b.paperdoll)
        m["paperdoll"] = out
    elif isinstance(pd, dict):
        out = {k: v for k, v in pd.items() if k not in ("bodies", "layers")}
        out["bodies"] = {k: remap_paperdoll_set(v) for k, v in pd.get("bodies", {}).items()
                         if k not in b.tiles}
        out["layers"] = {layer: {fam: remap_paperdoll_set(s) for fam, s in fams.items()}
                         for layer, fams in pd.get("layers", {}).items()}
        m["paperdoll"] = out
    m["coverage"] = coverage(b)
    return creatures.resolve(m, base)


def source_of(b, key):
    """Where `key`'s picture comes from: the packs, drawn in their style
    here, or Lantern."""
    if key in b.drawn:
        return "pack style"
    if key in b.tiles:
        return "pack"
    return "lantern"


def sources(b):
    """{kind: {"pack": n, "pack style": n, "lantern": n}}."""
    out = {}
    for key, _name, section, _oclass in dawnlike.nethack_tiles():
        kind = dawnlike.tile_class(key.split("#")[0], section)
        n = out.setdefault(kind, {"pack": 0, "pack style": 0, "lantern": 0})
        n[source_of(b, key)] += 1
    return out


def coverage(b):
    out = {}
    for key, _name, section, _oclass in dawnlike.nethack_tiles():
        kind = dawnlike.tile_class(key.split("#")[0], section)
        n = out.setdefault(kind, [0, 0])
        n[1] += 1
        if key in b.tiles:
            n[0] += 1
    return out


def sheet_pixels(imgs, size):
    rows = max(1, (len(imgs) + COLS - 1) // COLS)
    w, h = COLS * size, rows * size
    px = [0] * (w * h)
    for n, img in enumerate(imgs):
        x0, y0 = (n % COLS) * size, (n // COLS) * size
        for y in range(size):
            px[(y0 + y) * w + x0:(y0 + y) * w + x0 + size] = img.px[y * size:(y + 1) * size]
    return w, h, px


def map_text(m):
    return json.dumps(m, indent=1, sort_keys=False, ensure_ascii=False) + "\n"


LICENCE = """Crypt - 32x32 tileset for Pixel Nethack

{credit}.

crypt.png and crypt_actions.png are made from the pack's PNGs by
tools/tilesets/crypt/crypt_tiles.py (each pack pixel drawn 2x2, creatures
mirrored, enemy frames aligned to their idle pictures); the PNGs themselves
are vendored unmodified in tools/tilesets/crypt/source/. They are used and
redistributed in Pixel Nethack under the asset licence the project holds
for the packs; they are not under Pixel Nethack's own licence.

map.json lists the Lantern tileset's sheets in ../lantern/ and takes the
paperdoll's layer order and families from Lantern, but no tile is drawn
from those sheets; any picture that were would be Lantern's, under
CC BY-SA 4.0 (see ../lantern/LICENSE.txt). map.json says which picture
draws each tile.
"""


def sources_used():
    out = []
    for dirpath, _dirs, files in os.walk(SRC):
        for f in files:
            out.append(os.path.relpath(os.path.join(dirpath, f), SRC).replace(os.sep, "/"))
    return sorted(out)


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def outputs():
    """{relative path: bytes or (w, h, px)} the build writes into OUT."""
    b = build_entries()
    m = build_map(b, lantern_map())
    return b, m, {
        SHEET: sheet_pixels(b.cells, TILE),
        ACTIONS_SHEET: sheet_pixels(b.acts, ACTION),
        SHEET + ".import": IMPORT.encode(),
        ACTIONS_SHEET + ".import": IMPORT.encode(),
        "map.json": map_text(m).encode(),
        "LICENSE.txt": LICENCE.format(credit=CREDIT).encode(),
    } | {k: v for name, imgs in b.store.sheets()
         for k, v in ((name, sheet_pixels(imgs, TILE)), (name + ".import", IMPORT.encode()))}


def cmd_build():
    b, _m, files = outputs()
    os.makedirs(OUT, exist_ok=True)
    for name, data in files.items():
        path = os.path.join(OUT, name)
        if isinstance(data, bytes):
            with open(path, "wb") as f:
                f.write(data)
        else:
            write_png(path, *data)
    print_coverage(b)


def problems():
    out = []
    # The vendored PNGs are the pack's, unmodified.
    pinned = {}
    with open(SOURCE_TXT, encoding="utf-8") as f:
        for line in f:
            parts = line.split()
            if len(parts) == 2 and len(parts[0]) == 64:
                pinned[parts[1]] = parts[0]
    have = sources_used()
    for rel in have:
        if rel not in pinned:
            out.append("source/%s is not pinned in SOURCE.txt" % rel)
        elif sha(os.path.join(SRC, rel)) != pinned[rel]:
            out.append("source/%s differs from its pinned SHA-256" % rel)
    for rel in pinned:
        if rel not in have:
            out.append("source/%s is pinned but missing" % rel)
    b, m, files = outputs()
    for name, data in files.items():
        path = os.path.join(OUT, name)
        if not os.path.exists(path):
            out.append("%s is missing: run crypt_tiles.py build" % name)
            continue
        if isinstance(data, bytes):
            with open(path, "rb") as f:
                if f.read() != data:
                    out.append("%s is stale: run crypt_tiles.py build" % name)
        elif read_png(path) != data:
            out.append("%s differs from what the build draws: run crypt_tiles.py build" % name)
    extra = set(os.listdir(OUT)) - set(files)
    if extra:
        out.append("left over in godot/tilesets/crypt: %s" % ", ".join(sorted(extra)))
    for n, img in enumerate(b.cells):
        if img.blank():
            out.append("crypt.png cell %d is blank" % n)
    for n, img in enumerate(b.acts):
        if img.blank():
            out.append("crypt_actions.png cell %d is blank" % n)
    out += creatures.problems(b, m)
    # Two different monsters, or two objects NetHack tells apart by their
    # appearance, never share a picture. Objects of one class and one
    # appearance (the white gems, the gray stones) are meant to look alike.
    sections = {k: (s, c) for k, _n, s, c in dawnlike.nethack_tiles()}
    seen = {}
    for key, cell in b.tiles.items():
        section, oclass = sections[key]
        if section == "monsters":
            who = key.rsplit(",", 1)[0]
        elif section == "objects":
            who = "%s %s" % (oclass, appearance(key))
        else:
            continue
        other = seen.setdefault(tuple(cell), who)
        if other != who:
            out.append("%s and %s are drawn alike" % (other, who))
    # Objects NetHack shows alike, of the classes drawn_gear draws, share
    # one picture (an unidentified magic lamp is an oil lamp).
    alike = {}
    for key, cell in b.tiles.items():
        section, oclass = sections[key]
        if section == "objects" and oclass in drawn_gear.CLASSES:
            who = "%s %s" % (oclass, appearance(key))
            pic = (tuple(cell),) + tuple(tuple(v) for v in b.variants.get(key, []))
            if alike.setdefault(who, pic) != pic:
                out.append("%s: objects that look alike in NetHack are drawn differently" % who)
    # And within a class they differ enough to tell by eye.
    looks = {}
    for key, _name, section, oclass in dawnlike.nethack_tiles():
        cell = b.tiles.get(key)
        if section == "objects" and cell is not None and cell[0] == 0:
            looks.setdefault(oclass, {}).setdefault(appearance(key), b.cells[cell[1] + cell[2] * COLS])
    for oclass, pics in looks.items():
        items = sorted(pics.items())
        for i, (one, a) in enumerate(items):
            for other, c in items[i + 1:]:
                if not told_apart(a, c):
                    out.append("%s %s and %s are hard to tell apart" % (oclass, one, other))
    # Every pack creature with actions has all four, the chest opens, and
    # frames have times.
    if len(b.actions.get("chest", {}).get("open", [])) != 4:
        out.append("chest has no open frames")
    for key, acts in b.actions.items():
        if key == "chest":
            continue
        for action in ("walk", "attack", "hurt", "death"):
            if not acts.get(action):
                out.append("%s has no %s frames" % (key, action))
    for key, cells in b.frames.items():
        if len(b.frame_ms.get(key, [])) != len(cells) + 1:
            out.append("%s: frame times are not one per frame" % key)
    # No object or map tile is Lantern's; only creatures may be.
    for key, _name, section, _oclass in dawnlike.nethack_tiles():
        kind = dawnlike.tile_class(key.split("#")[0], section)
        if key not in b.tiles and kind not in ("monster", "hero"):
            out.append("%s has no pack or pack-style picture" % key)
    # Lantern draws every tile, so the merge leaves none to NetHack.
    total = sum(v[1] for v in m["coverage"].values())
    if len(m["tiles"]) != total:
        out.append("%d of %d tiles are drawn; the rest would be NetHack's"
                   % (len(m["tiles"]), total))
    return out


# Two pictures are told apart when at least TOLD_APART_PIXELS of their pack
# pixels differ by TOLD_APART_DELTA_E or more (CIE 1976 colour difference in
# L*a*b*, where about 2 is just noticeable), or are there in one and not
# the other.
TOLD_APART_DELTA_E = 15
TOLD_APART_PIXELS = 6


def told_apart(a, c):
    """Whether two pictures can be told apart at a glance: enough of their
    pixels differ visibly in colour, or in shape (see TOLD_APART_DELTA_E)."""
    seen = {}
    differ = 0
    for p, q in zip(a.px, c.px):
        if not (p & 255 or q & 255):
            continue
        if (p & 255) != (q & 255):
            differ += 1
            continue
        if p != q:
            if (p, q) not in seen:
                seen[(p, q)] = delta_e(p, q) >= TOLD_APART_DELTA_E
            differ += seen[(p, q)]
    return differ // (SCALE * SCALE) >= TOLD_APART_PIXELS


def appearance(key):
    """What an object looks like before it is known: the part of its tile
    name before " / ", or the whole name."""
    return key.split("#")[0].split(" / ")[0]


def print_coverage(b):
    print("%-8s %6s %10s %8s" % ("kind", "pack", "pack style", "Lantern"))
    for kind, n in sources(b).items():
        print("%-8s %6d %10d %8d" % (kind, n["pack"], n["pack style"], n["lantern"]))
    creatures.print_coverage(b)


def cmd_check():
    found = problems()
    for p in found:
        print("crypt: " + p)
    if found:
        sys.exit(1)
    print("crypt: ok")


def cmd_coverage():
    b, _m, _files = outputs()
    print_coverage(b)
    for key in sorted(b.notes):
        print("  %-40s %s" % (key, b.notes[key]))


# --- previews ----------------------------------------------------------------

def cmd_preview():
    sys.path.insert(0, os.path.join(TOOLS, "lantern"))
    import apng
    b, m, files = outputs()
    sheets = {}

    def sheet(i):
        if i not in sheets:
            name = m["sheets"][i]
            if name in files:
                w, h, px = files[name]
            else:
                w, h, px = read_png(os.path.join(LANTERN, os.path.basename(name)))
            sheets[i] = Img(w, h, px)
        return sheets[i]

    def pic(cell, size=TILE):
        return sheet(cell[0]).crop(cell[1] * size, cell[2] * size, size, size)

    # A room: walls, floors, a door, stairs, traps, objects and creatures.
    layout = [
        "TwwwwwwwwwwwwR",
        "|ffffffffffff|",
        "|ffffffffffff|",
        "|ffffffffffff|",
        "|ffffffffffff|",
        "LwwwwwDwwwwwwJ",
    ]
    things = {(2, 1): "skeleton,male", (4, 1): "vampire,male", (6, 1): "ghost,male",
              (8, 1): "aligned cleric,male", (10, 1): "archeologist,male",
              (12, 1): "shade,male", (3, 3): "gold piece", (5, 3): "chest", (7, 3): "ruby / gain ability",
              (9, 3): "key / skeleton key", (11, 3): "candelabrum / Candelabrum of Invocation",
              (2, 4): "arrow trap", (4, 4): "spiked pit", (6, 4): "fire trap",
              (8, 4): "staircase up", (10, 4): "staircase down", (12, 4): "large box",
              (12, 2): "vampire leader,male", (2, 2): "cleric,male", (4, 2): "high cleric,male",
              (6, 2): "vampire mage,male", (8, 2): "sky blue / hallucination",
              (10, 2): "web"}
    walls = {"T": "main walls tlcorn", "R": "main walls trcorn", "L": "main walls blcorn",
             "J": "main walls brcorn", "w": "main walls horizontal", "|": "main walls vertical",
             "f": "floor of a room", "D": "horizontal closed door"}
    cols, rows = len(layout[0]), len(layout)
    frames_out = []
    for f in range(4):
        canvas = Img(cols * TILE, rows * TILE)
        for y, line in enumerate(layout):
            for x, ch in enumerate(line):
                key = walls[ch]
                cell = m["tiles"][key]
                var = m["variants"].get(key, [])
                if var and ch in "fw|":
                    pick = (x * 7 + y * 13) % (len(var) + 1)
                    cell = cell if pick == 0 else var[pick - 1]
                canvas = canvas.over(pic(cell), x * TILE, y * TILE)
                if (x, y) in things:
                    k = things[(x, y)]
                    cells = [m["tiles"][k]] + m["frames"].get(k, [])
                    canvas = canvas.over(pic(cells[f % len(cells)]), x * TILE, y * TILE)
        frames_out.append((canvas.px, 200))
    w, h = cols * TILE, rows * TILE
    write_png(os.path.join(DOCS, "crypt_room.png"), w, h, frames_out[0][0])
    apng.write(os.path.join(DOCS, "crypt_room_anim.png"), w, h, frames_out)

    # Each pack creature's idle and every action frame, one row each.
    rows_out = []
    for key in ("skeleton,male", "vampire,male", "vampire leader,male", "vampire mage,male"):
        row = [pic(m["tiles"][key])] + [pic(c) for c in m["frames"].get(key, [])]
        line = [Img(ACTION, ACTION).over(r, 16, 16) for r in row]
        for action in ("walk", "attack", "hurt", "death"):
            line += [pic(c, ACTION) for c in m["actions"][key][action]]
        rows_out.append(line)
    sv = m["variant_actions"]["skeleton,male"][0]
    line = [Img(ACTION, ACTION).over(pic(c), 16, 16) for c in
            [m["variants"]["skeleton,male"][0]] + m["variant_frames"]["skeleton,male"][0]]
    for action in ("walk", "attack", "hurt", "death"):
        line += [pic(c, ACTION) for c in sv[action]]
    rows_out.append(line)
    rows_out.append([Img(ACTION, ACTION).over(pic(c), 16, 16) for c in
                     [m["tiles"]["chest"]] + m["actions"]["chest"]["open"]])
    width = max(len(r) for r in rows_out) * ACTION
    canvas = Img(width, len(rows_out) * ACTION, [0x2A1F2EFF] * (width * len(rows_out) * ACTION))
    for y, line in enumerate(rows_out):
        for x, img in enumerate(line):
            canvas = canvas.over(img, x * ACTION, y * ACTION)
    write_png(os.path.join(DOCS, "crypt_creatures.png"), canvas.w, canvas.h, canvas.px)

    # Every tile drawn in the packs' style, on the room floor, in NetHack's order.
    drawn = [k for k, _n, _s, _c in dawnlike.nethack_tiles() if k in b.drawn]
    cols = 24
    floor = pic(m["tiles"]["floor of a room"])
    canvas = Img(cols * TILE, (len(drawn) + cols - 1) // cols * TILE)
    for i, key in enumerate(drawn):
        x, y = i % cols * TILE, i // cols * TILE
        canvas = canvas.over(floor, x, y).over(pic(m["tiles"][key]), x, y)
    write_png(os.path.join(DOCS, "crypt_drawn.png"), canvas.w, canvas.h, canvas.px)
    more = creature_preview.write(m, pic, Img, write_png, DOCS, floor)
    print("wrote docs/images/crypt_room.png, crypt_room_anim.png, crypt_creatures.png, "
          "crypt_drawn.png, " + ", ".join(more))


SOURCE_HEAD = """# Pixel_Poem's asset packs (pixel-poem.itch.io), vendored unmodified:
#   Dungeon_*.png, idle/, props/  from "2D Pixel Dungeon Asset Pack v2.0"
#   enemies/                      from "Enemy Animations Set"
# Used under the asset licence the project holds (godot/tilesets/crypt/LICENSE.txt).
# SHA-256 of each file under source/, checked by crypt_tiles.py check.
"""


def cmd_pin():
    """Write SOURCE.txt for the files now under source/ (after vendoring)."""
    with open(SOURCE_TXT, "w", encoding="utf-8") as f:
        f.write(SOURCE_HEAD)
        for rel in sources_used():
            f.write("%s %s\n" % (sha(os.path.join(SRC, rel)), rel))


def main(argv):
    cmds = {"build": cmd_build, "check": cmd_check, "preview": cmd_preview,
            "coverage": cmd_coverage, "pin": cmd_pin}
    if len(argv) != 2 or argv[1] not in cmds:
        print(__doc__)
        sys.exit(2)
    cmds[argv[1]]()


if __name__ == "__main__":
    main(sys.argv)
