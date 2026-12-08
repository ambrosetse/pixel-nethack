#!/usr/bin/env python3
"""Draw, check and report on the Painted tileset: original 64 px art for
Pixel Nethack, made entirely by the scripts in this folder.

    tools/tilesets/painted/painted.py build      # draw the sheets, write map.json
    tools/tilesets/painted/painted.py check      # fail if anything is stale or wrong (CI)
    tools/tilesets/painted/painted.py coverage [KIND]   # coverage per kind; tiles not drawn

Every picture comes from code here, deterministically: no image is read
except NetHack's tile list (to know which tiles there are) and the
committed sheets (to compare). Nothing is fetched, traced or copied from
another game.

How it is organized:
  canvas.py   an anti-aliased raster: shapes as distance functions, noise
  paint.py    the house style: top-left light, outline, soft shading
  kinds/*.py  one module per kind of picture, found by the build; each
              draws one sheet, godot/tilesets/painted/<module>.png.
              A module defines `sprites(tiles)` -> {key: [frame, ...]}
              for the tiles it draws (Canvas frames of 64x64); the first
              frame is the tile, any more are its animation frames.
              A key is drawn by one module only. Adding monsters or
              objects is a new module and a new sheet; nothing else
              lists the modules.
  floors.txt  the coverage floor per kind of tile, in percent.

The output map.json is in the format of the other tilesets (see
tools/tilesets/dawnlike.py), so MapTileset.from_map() loads it as it is.
A tile no module draws falls back to NetHack's own.

`check` fails on: a stale map.json; a committed sheet whose pixels differ
from the generator's (by more than 1 per channel, which absorbs a
last-bit difference in a maths library), or one missing or left over; a
sheet without its Godot import file; a frame that is not 64x64 or is
blank; two different monsters drawn with the same pixels; objects that
look alike in NetHack drawn differently; any kind below its floor.
"""

import importlib.util
import json
import os
import sys
from collections import OrderedDict, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(TOOLS))
KINDS = os.path.join(HERE, "kinds")
FLOORS = os.path.join(HERE, "floors.txt")
OUT_DIR = os.path.join(ROOT, "godot", "tilesets", "painted")
MAP = os.path.join(OUT_DIR, "map.json")
TILE = 64
COLUMNS = 16
IMPORT = '[remap]\n\nimporter="keep"\n'

sys.path.insert(0, HERE)
sys.path.insert(0, TOOLS)
import dawnlike  # noqa: E402  NetHack's tile list and kinds, shared with the other sets
import pixelscale  # noqa: E402  PNG reading and writing


class Tile:
    """One of NetHack's tiles: `key` as map.json names it, `name` as the
    tile files do, its `section` (monsters, objects, other), its object
    class (objects only) and its `kind` (monster, hero, object, feature,
    effect, other)."""

    __slots__ = ("key", "name", "section", "oclass", "kind")

    def __init__(self, key, name, section, oclass):
        self.key, self.name, self.section, self.oclass = key, name, section, oclass
        self.kind = dawnlike.tile_class(name, section)

    def __repr__(self):
        return "Tile(%r)" % self.key


def nethack_tiles():
    return [Tile(*t) for t in dawnlike.nethack_tiles()]


# --- drawing -----------------------------------------------------------------

def kind_modules():
    """[(sheet name, module)] for every kinds/*.py, by file name."""
    out = []
    for fn in sorted(os.listdir(KINDS)):
        if not fn.endswith(".py") or fn.startswith("_"):
            continue
        name = fn[:-3]
        spec = importlib.util.spec_from_file_location("painted_kind_" + name, os.path.join(KINDS, fn))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        out.append((name, mod))
    return out


def draw_all(tiles, modules=None):
    """{sheet: OrderedDict(key: [packed frame pixels])}, and problems."""
    problems, owner, sheets = [], {}, OrderedDict()
    known = {t.key for t in tiles}
    for sheet, mod in (modules if modules is not None else kind_modules()):
        drawn = OrderedDict()
        for key, frames in mod.sprites(tiles).items():
            if key not in known:
                problems.append("%s draws %r, which is not a NetHack tile" % (sheet, key))
                continue
            if key in owner:
                problems.append("%r is drawn by both %s and %s" % (key, owner[key], sheet))
                continue
            owner[key] = sheet
            frames = frames if isinstance(frames, (list, tuple)) else [frames]
            packed = []
            for n, f in enumerate(frames):
                if (f.w, f.h) != (TILE, TILE):
                    problems.append("%s: frame %d of %s is %dx%d, not %dx%d"
                                    % (sheet, n, key, f.w, f.h, TILE, TILE))
                    continue
                px = f.packed()
                if not any(px):
                    problems.append("%s: frame %d of %s is blank" % (sheet, n, key))
                    continue
                packed.append(px)
            if packed:
                drawn[key] = packed
        sheets[sheet] = drawn
    return sheets, problems


def layout(drawn):
    """Place one sheet's sprites: each distinct picture once, COLUMNS to a
    row, in the order they are drawn. Gives (width, height, pixels) and
    {key: [(col, row) per frame]}."""
    cells, where = OrderedDict(), OrderedDict()
    for key, frames in drawn.items():
        spots = []
        for px in frames:
            t = tuple(px)
            if t not in cells:
                cells[t] = len(cells)
            n = cells[t]
            spots.append((n % COLUMNS, n // COLUMNS))
        where[key] = spots
    rows = max(1, (len(cells) + COLUMNS - 1) // COLUMNS)
    w, h = COLUMNS * TILE, rows * TILE
    out = [0] * (w * h)
    for t, n in cells.items():
        ox, oy = (n % COLUMNS) * TILE, (n // COLUMNS) * TILE
        for y in range(TILE):
            out[(oy + y) * w + ox:(oy + y) * w + ox + TILE] = t[y * TILE:(y + 1) * TILE]
    return w, h, out, where


# --- map.json ----------------------------------------------------------------

def render(tiles, placed):
    """map.json's text and the coverage per kind. `placed` is
    {sheet file: {key: [(col, row), ...]}}."""
    sheets = sorted(placed)
    index = {s: i for i, s in enumerate(sheets)}
    cell = {}
    for sheet, where in placed.items():
        for key, spots in where.items():
            cell[key] = [(index[sheet], c, r) for c, r in spots]
    coverage = OrderedDict()
    for t in tiles:
        done, total = coverage.get(t.kind, (0, 0))
        coverage[t.kind] = (done + (t.key in cell), total + 1)
    lines = ["{", '"tile_size": %d,' % TILE, '"sheets": %s,' % json.dumps(sheets),
             '"coverage": %s,' % json.dumps({k: list(v) for k, v in coverage.items()}),
             '"tiles": {']
    lines.append(",\n".join("%s: [%d, %d, %d]" % ((json.dumps(t.key),) + cell[t.key][0])
                            for t in tiles if t.key in cell))
    lines.append("},")
    lines.append('"frames": {')
    lines.append(",\n".join("%s: [%s]" % (json.dumps(t.key), ", ".join("[%d, %d, %d]" % f for f in cell[t.key][1:]))
                            for t in tiles if t.key in cell and len(cell[t.key]) > 1))
    lines.append("}")
    lines.append("}")
    return "\n".join(lines) + "\n", coverage


# --- rules -------------------------------------------------------------------

def read_floors(path=FLOORS):
    floors = {}
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) != 2 or not parts[1].isdigit() or int(parts[1]) > 100:
                raise SystemExit("%s:%d: expected `kind percent`" % (path, n))
            floors[parts[0]] = int(parts[1])
    return floors


def floor_problems(coverage, floors):
    out = []
    for kind, (done, total) in coverage.items():
        if kind not in floors:
            out.append("%s has no coverage floor in %s" % (kind, os.path.relpath(FLOORS, ROOT)))
        elif done * 100 < floors[kind] * total:
            out.append("%s coverage %d / %d is below its floor of %d%%" % (kind, done, total, floors[kind]))
    for kind in floors:
        if kind not in coverage:
            out.append("%s in %s is not a kind of tile" % (kind, os.path.relpath(FLOORS, ROOT)))
    return out


def monster_base(t):
    """A monster's identity: its name without ",male"/",female", keeping
    any "#n" (werewolf,male#2 is the @, not the animal)."""
    base = t.name.rsplit(",", 1)[0]
    return base + t.key[len(t.name):]


def picture_problems(tiles, drawn):
    """Two different monsters with the same pixels; objects that look alike
    in NetHack drawn differently. `drawn` is {key: [packed frames]}."""
    out = []
    first = {k: tuple(v[0]) for k, v in drawn.items()}
    by_pixels = defaultdict(set)
    for t in tiles:
        if t.kind in ("monster", "hero") and t.key in first:
            by_pixels[first[t.key]].add(monster_base(t))
    for bases in by_pixels.values():
        if len(bases) > 1:
            out.append("different monsters drawn with the same pixels: %s" % ", ".join(sorted(bases)))
    groups = defaultdict(set)
    for t in tiles:
        if t.section == "objects" and t.key in first:
            groups[(t.oclass, dawnlike.appearance(t.name))].add(first[t.key])
    for (oclass, look), pics in sorted(groups.items()):
        if len(pics) > 1:
            out.append("objects that look alike in NetHack are drawn differently: %s %s" % (oclass, look))
    return out


def sheet_problems(images):
    """Compare each sheet with the committed file. `images` is
    {file name: (w, h, packed pixels)}."""
    out = []
    for name, (w, h, px) in images.items():
        path = os.path.join(OUT_DIR, name)
        rel = os.path.relpath(path, ROOT)
        if not os.path.exists(path):
            out.append("%s is missing: run painted.py build" % rel)
            continue
        if not os.path.exists(path + ".import"):
            out.append("%s.import is missing: run painted.py build" % rel)
        cw, ch, cpx = pixelscale.read_png(path)
        if (cw, ch) != (w, h):
            out.append("%s is %dx%d, the generator draws %dx%d: run painted.py build" % (rel, cw, ch, w, h))
            continue
        for i, (a, b) in enumerate(zip(px, cpx)):
            if a != b and any(abs(((a >> s) & 255) - ((b >> s) & 255)) > 1 for s in (24, 16, 8, 0)):
                out.append("%s differs from the generator's output at %d,%d: run painted.py build"
                           % (rel, i % w, i // w))
                break
    for fn in sorted(os.listdir(OUT_DIR)) if os.path.isdir(OUT_DIR) else []:
        if fn.endswith(".png") and fn not in images:
            out.append("%s is not drawn by any module: delete it" % os.path.relpath(os.path.join(OUT_DIR, fn), ROOT))
    return out


# --- main --------------------------------------------------------------------

def generate(tiles):
    sheets, problems = draw_all(tiles)
    images, placed, drawn = OrderedDict(), OrderedDict(), {}
    for sheet, sprites in sheets.items():
        if not sprites:
            continue
        w, h, px, where = layout(sprites)
        images[sheet + ".png"] = (w, h, px)
        placed[sheet + ".png"] = where
        drawn.update(sprites)
    text, coverage = render(tiles, placed)
    problems += picture_problems(tiles, drawn)
    return images, placed, drawn, text, coverage, problems


def print_coverage(coverage, floors):
    print("Painted coverage of NetHack's tiles (floor in brackets):")
    total = [0, 0]
    for kind, (done, count) in coverage.items():
        total[0] += done
        total[1] += count
        print("  %-8s %4d / %4d  (%3d%%)  [%d%%]" % (kind, done, count, 100 * done // count, floors.get(kind, 0)))
    print("  %-8s %4d / %4d  (%3d%%)" % ("all", total[0], total[1], 100 * total[0] // total[1]))


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "check"
    if cmd not in ("build", "check", "coverage"):
        print(__doc__.strip())
        return 2
    tiles = nethack_tiles()
    floors = read_floors()
    images, placed, drawn, text, coverage, problems = generate(tiles)
    if cmd == "coverage":
        print_coverage(coverage, floors)
        only = argv[2] if len(argv) > 2 else None
        for t in tiles:
            if t.key not in drawn and (only is None or t.kind == only):
                print("%-8s %s" % (t.kind, t.key))
        return 0
    if cmd == "build":
        os.makedirs(OUT_DIR, exist_ok=True)
        for name, (w, h, px) in images.items():
            path = os.path.join(OUT_DIR, name)
            pixelscale.write_png(path, w, h, px)
            if not os.path.exists(path + ".import"):
                with open(path + ".import", "w", encoding="utf-8") as f:
                    f.write(IMPORT)
        with open(MAP, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        current = open(MAP, encoding="utf-8").read() if os.path.exists(MAP) else ""
        if current != text:
            problems.append("%s is out of date: run painted.py build" % os.path.relpath(MAP, ROOT))
        problems += sheet_problems(images)
    problems += floor_problems(coverage, floors)
    print_coverage(coverage, floors)
    print("Tiles with animation frames: %d" % sum(1 for v in drawn.values() if len(v) > 1))
    for p in problems:
        print("ERROR " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
