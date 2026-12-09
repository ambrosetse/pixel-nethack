#!/usr/bin/env python3
"""Draw, check and report on the Lantern tileset: original 32 px pixel art
for Pixel Nethack, made entirely by the scripts in this folder.

    tools/tilesets/lantern/lantern.py build      # draw the sheets, write map.json
    tools/tilesets/lantern/lantern.py check      # fail if anything is stale or wrong (CI)
    tools/tilesets/lantern/lantern.py coverage [KIND]   # coverage per kind; tiles not drawn
    tools/tilesets/lantern/lantern.py preview    # docs/images/lantern_terrain.png, lantern_monsters.png, lantern_objects.png

Originality: every picture comes from code here, deterministically. No
image is read except NetHack's tile list (to know which tiles there are)
and the committed sheets (to compare). Nothing is fetched, traced or
copied from another game or asset pack; other games are a reference for
the genre's standard only.

How it is organized:
  palette.py  the master palette: named, hue-shifted ramps. Every pixel
              is one of its colours, or transparent.
  sprite.py   Sprite (a grid of palette indices), character-grid
              authoring, selective outline, flips, recolour by ramp,
              stable hashes.
  shapes.py   masks (rect, ellipse, line, polygon) and the top-left
              light (bevel, shade_round).
  bodies.py   per-class parametric creature bodies.
  dungeon.py  floors, corridors, rock and three-quarter walls, shared by
              the sheets that stand things on a floor.
  figure.py   material grids: hand-drawn grids whose letters are a
              material and a shade, so one drawing is dressed and
              recoloured; the breath frame.
  outfits.py  the people: a body per gender and the gear that dresses
              it, worn by every hero role and the human monsters.
  creatures.py, beasts.py
              hand-drawn creature bodies and their second frames.
  early.py    the early monsters, hand-drawn one by one.
  classes.py  the class plans: every other monster from its class's
              body in its NetHack colour, size and features.
  monlist.py  NetHack's monster facts, read from monsters.h.
  cast.py     which sheet draws which monster.
  preview.py  the terrain and object preview images (the preview command);
  monster_preview.py  the heroes-and-monsters preview image.
  wares.py    shared by the object sheets: the character legend objects
              are drawn in, placing an object on the tile, and the words
              of NetHack's appearances (an object is drawn from those only).
  kinds/*.py  one module per sheet, found by the build; each draws
              godot/tilesets/lantern/<module>.png. A module defines
                sprites(tiles) -> {key: Sprite or [Sprite, ...]}
              for the tiles it draws (TILE x TILE sprites); the first is
              the tile, any more its animation frames. It may define
                variants(tiles) -> {key: [Sprite, ...]}
              for tiles it draws: extra still pictures the map picks
              between per cell (subtle wear on floors and walls). A key
              is drawn by one module only. A new kind of picture is a
              new module and a new sheet; nothing else lists them.
  floors.txt  the coverage floor per kind of tile, in percent.

map.json is in the format of the other tilesets (see
tools/tilesets/dawnlike.py), so MapTileset.from_map() loads it, plus:
  "variants": {key: [[sheet, col, row], ...]}  extra still pictures
  "shadows": true                              the client may drop shadows
A tile no module draws falls back to NetHack's own.

`check` fails on: a stale map.json; a committed sheet whose pixels differ
from the generator's, or one missing or left over; a sheet without its
Godot import file; a frame or variant that is not TILE x TILE or is
blank; any pixel colour outside the palette, or alpha other than 0 or
255; variants for a tile the module does not draw; two different
monsters drawn with the same pixels; objects that look alike in NetHack
drawn differently; any kind below its floor.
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
OUT_DIR = os.path.join(ROOT, "godot", "tilesets", "lantern")
MAP = os.path.join(OUT_DIR, "map.json")
PREVIEW = os.path.join(ROOT, "docs", "images", "lantern_terrain.png")
MONSTER_PREVIEW = os.path.join(ROOT, "docs", "images", "lantern_monsters.png")
PREVIEW_OBJECTS = os.path.join(ROOT, "docs", "images", "lantern_objects.png")
COLUMNS = 16
IMPORT = '[remap]\n\nimporter="keep"\n'

sys.path.insert(0, HERE)
sys.path.insert(0, TOOLS)
import dawnlike  # noqa: E402  NetHack's tile list and kinds, shared with the other sets
import palette  # noqa: E402
import pixelscale  # noqa: E402  PNG reading and writing
from sprite import TILE  # noqa: E402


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
        spec = importlib.util.spec_from_file_location("lantern_kind_" + name, os.path.join(KINDS, fn))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        out.append((name, mod))
    return out


def _pack(sheet, key, what, n, s, problems):
    if (s.w, s.h) != (TILE, TILE):
        problems.append("%s: %s %d of %s is %dx%d, not %dx%d" % (sheet, what, n, key, s.w, s.h, TILE, TILE))
        return None
    px = s.packed()
    if not any(px):
        problems.append("%s: %s %d of %s is blank" % (sheet, what, n, key))
        return None
    return px


def draw_all(tiles, modules=None):
    """({sheet: OrderedDict(key: [packed frame pixels])},
    {sheet: OrderedDict(key: [packed variant pixels])}, problems)."""
    problems, owner, sheets, extras = [], {}, OrderedDict(), OrderedDict()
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
            packed = [p for p in (_pack(sheet, key, "frame", n, f, problems) for n, f in enumerate(frames)) if p]
            if packed:
                drawn[key] = packed
        sheets[sheet] = drawn
        more = OrderedDict()
        for key, pics in (mod.variants(tiles).items() if hasattr(mod, "variants") else ()):
            if key not in drawn:
                problems.append("%s gives variants of %r, which it does not draw" % (sheet, key))
                continue
            packed = [p for p in (_pack(sheet, key, "variant", n, v, problems) for n, v in enumerate(pics)) if p]
            if packed:
                more[key] = packed
        extras[sheet] = more
    return sheets, extras, problems


def layout(drawn, extra=None):
    """Place one sheet's sprites: each distinct picture once, COLUMNS to a
    row, tiles and frames first, then variants. Gives (width, height,
    pixels), {key: [(col, row) per frame]} and {key: [(col, row) per
    variant]}."""
    cells, where, vwhere = OrderedDict(), OrderedDict(), OrderedDict()

    def place(pics):
        spots = []
        for px in pics:
            t = tuple(px)
            if t not in cells:
                cells[t] = len(cells)
            n = cells[t]
            spots.append((n % COLUMNS, n // COLUMNS))
        return spots
    for key, frames in drawn.items():
        where[key] = place(frames)
    for key, pics in (extra or {}).items():
        vwhere[key] = place(pics)
    rows = max(1, (len(cells) + COLUMNS - 1) // COLUMNS)
    w, h = COLUMNS * TILE, rows * TILE
    out = [0] * (w * h)
    for t, n in cells.items():
        ox, oy = (n % COLUMNS) * TILE, (n // COLUMNS) * TILE
        for y in range(TILE):
            out[(oy + y) * w + ox:(oy + y) * w + ox + TILE] = t[y * TILE:(y + 1) * TILE]
    return w, h, out, where, vwhere


# --- map.json ----------------------------------------------------------------

def render(tiles, placed, vplaced=None):
    """map.json's text and the coverage per kind. `placed` is
    {sheet file: {key: [(col, row), ...]}}, `vplaced` the same for
    variants."""
    sheets = sorted(placed)
    index = {s: i for i, s in enumerate(sheets)}
    cell, vcell = {}, {}
    for sheet, where in placed.items():
        for key, spots in where.items():
            cell[key] = [(index[sheet], c, r) for c, r in spots]
    for sheet, where in (vplaced or {}).items():
        for key, spots in where.items():
            vcell[key] = [(index[sheet], c, r) for c, r in spots]
    coverage = OrderedDict()
    for t in tiles:
        done, total = coverage.get(t.kind, (0, 0))
        coverage[t.kind] = (done + (t.key in cell), total + 1)

    def spots(lst):
        return ", ".join("[%d, %d, %d]" % f for f in lst)
    lines = ["{", '"tile_size": %d,' % TILE, '"sheets": %s,' % json.dumps(sheets),
             '"shadows": true,',
             '"coverage": %s,' % json.dumps({k: list(v) for k, v in coverage.items()}),
             '"tiles": {']
    lines.append(",\n".join("%s: [%d, %d, %d]" % ((json.dumps(t.key),) + cell[t.key][0])
                            for t in tiles if t.key in cell))
    lines.append("},")
    lines.append('"frames": {')
    lines.append(",\n".join("%s: [%s]" % (json.dumps(t.key), spots(cell[t.key][1:]))
                            for t in tiles if t.key in cell and len(cell[t.key]) > 1))
    lines.append("},")
    lines.append('"variants": {')
    lines.append(",\n".join("%s: [%s]" % (json.dumps(t.key), spots(vcell[t.key]))
                            for t in tiles if t.key in vcell))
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


def palette_problems(name, w, px):
    """The first pixel of a sheet outside the palette (or half transparent)."""
    for i, p in enumerate(px):
        if not palette.in_palette(p):
            return ["%s has a colour outside the palette at %d,%d: #%08x" % (name, i % w, i // w, p)]
    return []


def sheet_problems(images):
    """Compare each sheet with the committed file. `images` is
    {file name: (w, h, packed pixels)}."""
    out = []
    for name, (w, h, px) in images.items():
        path = os.path.join(OUT_DIR, name)
        rel = os.path.relpath(path, ROOT)
        if not os.path.exists(path):
            out.append("%s is missing: run lantern.py build" % rel)
            continue
        if not os.path.exists(path + ".import"):
            out.append("%s.import is missing: run lantern.py build" % rel)
        cw, ch, cpx = pixelscale.read_png(path)
        out += palette_problems(rel, cw, cpx)
        if (cw, ch) != (w, h):
            out.append("%s is %dx%d, the generator draws %dx%d: run lantern.py build" % (rel, cw, ch, w, h))
            continue
        for i, (a, b) in enumerate(zip(px, cpx)):
            if a != b:
                out.append("%s differs from the generator's output at %d,%d: run lantern.py build"
                           % (rel, i % w, i // w))
                break
    for fn in sorted(os.listdir(OUT_DIR)) if os.path.isdir(OUT_DIR) else []:
        if fn.endswith(".png") and fn not in images:
            out.append("%s is not drawn by any module: delete it" % os.path.relpath(os.path.join(OUT_DIR, fn), ROOT))
    return out


# --- main --------------------------------------------------------------------

def generate(tiles, modules=None):
    sheets, extras, problems = draw_all(tiles, modules)
    images, placed, vplaced, drawn, variants = OrderedDict(), OrderedDict(), OrderedDict(), {}, {}
    for sheet, sprites in sheets.items():
        if not sprites:
            continue
        w, h, px, where, vwhere = layout(sprites, extras.get(sheet))
        images[sheet + ".png"] = (w, h, px)
        placed[sheet + ".png"] = where
        vplaced[sheet + ".png"] = vwhere
        drawn.update(sprites)
        variants.update(extras.get(sheet, {}))
        problems += palette_problems(sheet + ".png (generated)", w, px)
    text, coverage = render(tiles, placed, vplaced)
    problems += picture_problems(tiles, drawn)
    return images, placed, drawn, variants, text, coverage, problems


def print_coverage(coverage, floors):
    print("Lantern coverage of NetHack's tiles (floor in brackets):")
    total = [0, 0]
    for kind, (done, count) in coverage.items():
        total[0] += done
        total[1] += count
        print("  %-8s %4d / %4d  (%3d%%)  [%d%%]" % (kind, done, count, 100 * done // count, floors.get(kind, 0)))
    print("  %-8s %4d / %4d  (%3d%%)" % ("all", total[0], total[1], 100 * total[0] // total[1]))


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "check"
    if cmd not in ("build", "check", "coverage", "preview"):
        print(__doc__.strip())
        return 2
    tiles = nethack_tiles()
    floors = read_floors()
    images, placed, drawn, variants, text, coverage, problems = generate(tiles)
    if cmd == "preview":
        import preview
        preview.write(PREVIEW, drawn, variants)
        print("wrote %s" % os.path.relpath(PREVIEW, ROOT))
        import monster_preview
        monster_preview.write(MONSTER_PREVIEW, tiles, drawn, variants)
        print("wrote %s" % os.path.relpath(MONSTER_PREVIEW, ROOT))
        preview.write_objects(PREVIEW_OBJECTS, drawn, variants, tiles)
        print("wrote %s" % os.path.relpath(PREVIEW_OBJECTS, ROOT))
        return 1 if problems else 0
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
            problems.append("%s is out of date: run lantern.py build" % os.path.relpath(MAP, ROOT))
        problems += sheet_problems(images)
    problems += floor_problems(coverage, floors)
    print_coverage(coverage, floors)
    print("Tiles with animation frames: %d; with variants: %d" % (
        sum(1 for v in drawn.values() if len(v) > 1), len(variants)))
    for p in problems:
        print("ERROR " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
