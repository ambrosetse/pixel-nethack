#!/usr/bin/env python3
"""Draw, check and report on the Lantern tileset: original 32 px pixel art
for Pixel Nethack, made entirely by the scripts in this folder.

    tools/tilesets/lantern/lantern.py build      # draw the sheets, write map.json
    tools/tilesets/lantern/lantern.py check      # fail if anything is stale or wrong (CI)
    tools/tilesets/lantern/lantern.py coverage [KIND]   # coverage per kind; tiles not drawn
    tools/tilesets/lantern/lantern.py preview    # the docs/images/lantern_*.png previews

Originality: every picture comes from code here, deterministically. No
image is read except NetHack's tile list (to know which tiles there are)
and the committed sheets (to compare). Nothing is fetched, traced or
copied from another game or asset pack; other games are a reference for
the genre's standard only.

How it is organized:
  palette.py  the master palette: named, hue-shifted ramps. Every pixel
              is one of its colours, or transparent. palette.KIT names
              the longer ramps the kit draws with.
  sprite.py   Sprite (a grid of palette indices), character-grid
              authoring, selective outline, flips, recolour by ramp,
              stable hashes.
  shapes.py   masks (rect, ellipse, line, polygon) and the top-left
              light (bevel, shade_round).
  kit.py      the v0.7.0 standard, for every sheet redrawn to it: draw a
              picture flat as a material map (Mat: grids in kit.LEGEND
              letters, or masks filled with a slot), pose it (shifted,
              flipped, rotated), then render(mat, {slot: (ramp, level)})
              lights it the one way -- the volume light (volume.py: each
              figure and each of its materials read as a rounded solid,
              lit from the top left, with a core shadow and reflected
              light) in up to five tones a material, cast shadows under
              other materials, surface detail by material (kit.detail:
              metal glints and sheen, cloth creases, hair strands,
              grain, fur),
              a rim light on the right of the upper body, the
              selective outline. Size rules: kit.BOX[NetHack size] is the
              most a creature fills (monlist.SIZES), kit.fits() tests it,
              kit.stand() puts the feet on kit.FOOT, the cell's ground
              line, where the client's drop shadow sits.
  anim.py     Anim(idle frames, ms=[...], actions={"walk": [...],
              "attack": [...], "hurt": [...], "death": [...]}), and
              anim.RULES, the frame counts check asks of a creature.
  people.py   the heroes: a posable body per gender built in kit
              material space, each role's clothes, headgear and weapon,
              and the poses of every frame.
  bodies.py   per-class parametric creature bodies.
  dungeon.py  floors, corridors, rock and three-quarter walls, shared by
              the sheets that stand things on a floor; weather(), the
              stone texture of furniture and traps.
  figure.py   material grids: hand-drawn grids whose letters are a
              material and a shade, so one drawing is dressed and
              recoloured; the breath frame.
  outfits.py  the people drawn before the kit: a body per gender and the
              gear that dresses it, worn by the human monsters.
  creatures.py, beasts.py
              hand-drawn creature bodies, sized to the kit's boxes.
  motion.py   Body: a kit material map with the gait that poses it
              (legs, upright, float, wings, slime, serpent, rooted) into
              idle, walk, attack, hurt and death frames.
  menagerie.py  the common monsters drawn one by one (HAND), each with
              its variants; drawn from:
  critters.py the small creatures' grids, materials and variants;
  folk.py     kobolds, gnomes, hobbits and goblins;
  beasts4.py  dogs, cats, jackals and the horse family on one rig;
  townsfolk.py  people-bodied monsters (watch, soldiers, shopkeepers,
              priests, nymphs, dwarves, orcs) dressed from people.py.
  early.py    small gear grids worn by the class plans.
  classes.py  the class plans: every other monster from its class's
              body in its NetHack colour, size and features.
  herd.py     the class-planned monsters' animations, split over the
              bestiary sheets.
  monlist.py  NetHack's monster facts, read from monsters.h.
  cast.py     which sheet draws which monster.
  preview.py  the terrain preview image (the preview command);
  object_preview.py   the objects: a still with variants, and their sparkle;
  monster_preview.py  the monster previews: a still with every variant,
              and an animation;
  hero_preview.py     the heroes: a still, a frame sheet and an animation.
  paperdoll.py  the heroes taken apart (spec R5 to R9): 26 bodies in plain
              underclothes and the gear families, every frame lined up
              with the bodies, drawn to godot/tilesets/lantern/paperdoll.png;
              which object tile wears which family; each role's starting
              kit; a compositor for the previews and tests; the checks on
              map.json's "paperdoll" section.
  paperdoll_preview.py  docs/images/lantern_paperdoll.png: every role in
              its starting kit and three other outfits.
  apng.py     animated PNG writing and reading, pure Python.
  wares.py    shared by the object sheets: the character legend objects
              are drawn in, placing an object on the tile (lifted to the
              kit's ramps, edge and rim light), and the words of NetHack's
              appearances (an object is drawn from those only).
  items.py    objects drawn to the v0.7.0 standard: lay() lights a
              material map with the kit and sets it on the ground,
              ITEM_BOX, the poses and piles of variants, and the sparkle
              (glint, bubbles) of gold, gems, wands, rings, amulets and
              potions.
  kinds/*.py  one module per sheet, found by the build; each draws
              godot/tilesets/lantern/<module>.png. A module defines
                sprites(tiles) -> {key: Sprite, [Sprite, ...] or Anim}
              for the tiles it draws (TILE x TILE sprites); the first
              frame is the tile, any more its idle frames; an Anim adds
              frame times and action frames. It may define
                variants(tiles) -> {key: [Sprite or Anim, ...]}
              for tiles it draws: extra pictures the map picks between
              per cell, each with its own frames and actions when an
              Anim (as many frames as the tile, or only a still). A key
              is drawn by one module only. A new kind of picture is a
              new module and a new sheet; nothing else lists them.
  floors.txt  the coverage floor per kind of tile, in percent.
  actions_exempt.txt  monsters let off the animation rules until they
              are redrawn; temporary, it only shrinks.
  late_cells.txt  pictures placed at the end of their sheet: a frame
              that comes to differ from the picture it shared a cell
              with goes here, so no existing cell moves (other
              tilesets copy Lantern's cells).

map.json is in the format of the other tilesets (see
tools/tilesets/dawnlike.py), so MapTileset.from_map() loads it, plus
(spec R11, the client's contract; a cell is [sheet, col, row]):
  "shadows": true                         the client may drop shadows
  "frames": {key: [cell, ...]}            the idle frames after the first
  "frame_ms": {key: [ms, ...]}            one time per frame, the first included
  "actions": {key: {"walk": [cell, ...], "attack": [...], "hurt": [...], "death": [...]}}
  "variants": {key: [cell, ...]}          extra pictures, picked per cell
  "variant_frames": {key: [[cell, ...], ...]}       aligned with "variants"
  "variant_actions": {key: [{"walk": [...], ...}, ...]}  aligned with "variants"
  "paperdoll": {"order": [slot, ...], "bodies": {hero key: set},
                "layers": {slot: {family: set}}, "families": {slot:
                {object tile key: family}}, "two_handed": [family, ...]}
      a set is {"idle": [4 cells], "walk": [4], "attack": [2], "hurt": [1],
      "death": [3]} (bodies add "frame_ms"); "cloak_back" is a slot of
      "layers" keyed by the cloak's family (spec R5, paperdoll.py)
A tile no module draws falls back to NetHack's own.

`check` fails on: a stale map.json; a committed sheet whose pixels differ
from the generator's, or one missing or left over; a sheet without its
Godot import file; a frame, action frame or variant that is not TILE x
TILE or is blank; any pixel colour outside the palette, or alpha other
than 0 or 255; variants for a tile the module does not draw; two
different monsters drawn with the same pixels, variants included; two of
the common monsters drawn one by one (cast.HAND) sharing a silhouette,
variants included (silhouette_problems), or with a variant whose main
colour is another monster of its class's NetHack colour
(variant_colour_problems); objects that look alike in NetHack drawn or varied differently; any kind below
its floor; a hero, or a monster not on actions_exempt.txt, without a
4-frame idle with its times and a full action set within anim.RULES; a
name on actions_exempt.txt that is not a monster or is already drawn to
the rules; frame times not one per frame; an unknown or empty action;
variant frames or actions not aligned with the tile's variants
(contract_problems()); and in the "paperdoll" section a hero without a
body, a set without all its frames, a layer frame that does not line up
with the bodies, an object tile mapped to an unknown family or an armour
or weapon tile neither mapped nor on paperdoll.NO_LAYER, or a colour
outside the palette (paperdoll.problems()).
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
EXEMPT = os.path.join(HERE, "actions_exempt.txt")
LATE = os.path.join(HERE, "late_cells.txt")
OUT_DIR = os.path.join(ROOT, "godot", "tilesets", "lantern")
MAP = os.path.join(OUT_DIR, "map.json")
PREVIEW = os.path.join(ROOT, "docs", "images", "lantern_terrain.png")
MONSTER_PREVIEW = os.path.join(ROOT, "docs", "images", "lantern_monsters.png")
MONSTER_PREVIEW_ANIM = os.path.join(ROOT, "docs", "images", "lantern_monsters_anim.png")
PREVIEW_OBJECTS = os.path.join(ROOT, "docs", "images", "lantern_objects.png")
PREVIEW_OBJECTS_ANIM = os.path.join(ROOT, "docs", "images", "lantern_objects_anim.png")
PREVIEW_HEROES = os.path.join(ROOT, "docs", "images", "lantern_heroes.png")
PREVIEW_HEROES_ANIM = os.path.join(ROOT, "docs", "images", "lantern_heroes_anim.png")
PREVIEW_HEROES_FRAMES = os.path.join(ROOT, "docs", "images", "lantern_heroes_frames.png")
PREVIEW_PAPERDOLL = os.path.join(ROOT, "docs", "images", "lantern_paperdoll.png")
PAPERDOLL_SHEET = "paperdoll.png"
COLUMNS = 16
IMPORT = '[remap]\n\nimporter="keep"\n'

sys.path.insert(0, HERE)
sys.path.insert(0, TOOLS)
import anim  # noqa: E402
import paperdoll  # noqa: E402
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


class Look(list):
    """One tile's packed frames (the first its still picture), with its
    frame times (`ms`, or None) and action frames (`actions`: {name:
    [packed, ...]}). A plain list of frames to everything that only
    needs the pictures."""

    def __init__(self, frames, ms=None, actions=None):
        super().__init__(frames)
        self.ms = ms
        self.actions = actions or OrderedDict()


class Pic(list):
    """One variant's packed still picture, with the frames after it
    (`more`) and its own action frames (`actions`)."""

    def __init__(self, px, more=(), actions=None):
        super().__init__(px)
        self.more = list(more)
        self.actions = actions or OrderedDict()


def _pack(sheet, key, what, n, s, problems):
    if (s.w, s.h) != (TILE, TILE):
        problems.append("%s: %s %d of %s is %dx%d, not %dx%d" % (sheet, what, n, key, s.w, s.h, TILE, TILE))
        return None
    px = s.packed()
    if not any(px):
        problems.append("%s: %s %d of %s is blank" % (sheet, what, n, key))
        return None
    return px


def _pack_all(sheet, key, what, sprites, problems):
    """Every sprite packed, or None if any is blank or the wrong size."""
    out = [_pack(sheet, key, what, n, f, problems) for n, f in enumerate(sprites)]
    return None if any(p is None for p in out) else out


def _pack_anim(sheet, key, what, a, problems):
    """(frames, actions) of an Anim packed, or None if a picture is bad."""
    frames = _pack_all(sheet, key, what, a.frames, problems)
    actions = OrderedDict()
    for name in anim.ACTIONS + tuple(sorted(set(a.actions) - set(anim.ACTIONS))):
        if name not in a.actions:
            continue
        if name not in anim.ACTIONS:
            problems.append("%s: %s of %s has an action %r, which is not one of %s"
                            % (sheet, what, key, name, ", ".join(anim.ACTIONS)))
            continue
        packed = _pack_all(sheet, key, "%s %s" % (what, name), a.actions[name], problems)
        if packed is None:
            return None
        if packed:
            actions[name] = packed
    if not frames:
        return None
    return frames, actions


def draw_all(tiles, modules=None):
    """({sheet: OrderedDict(key: Look)}, {sheet: OrderedDict(key: [Pic, ...])},
    problems)."""
    problems, owner, sheets, extras = [], {}, OrderedDict(), OrderedDict()
    known = {t.key for t in tiles}
    for sheet, mod in (modules if modules is not None else kind_modules()):
        drawn = OrderedDict()
        for key, value in mod.sprites(tiles).items():
            if key not in known:
                problems.append("%s draws %r, which is not a NetHack tile" % (sheet, key))
                continue
            if key in owner:
                problems.append("%r is drawn by both %s and %s" % (key, owner[key], sheet))
                continue
            owner[key] = sheet
            a = anim.of(value)
            if a.ms is not None and len(a.ms) != len(a.frames):
                problems.append("%s: %s has %d frame times for %d frames"
                                % (sheet, key, len(a.ms), len(a.frames)))
            packed = _pack_anim(sheet, key, "frame", a, problems)
            if packed:
                drawn[key] = Look(packed[0], a.ms, packed[1])
        sheets[sheet] = drawn
        more = OrderedDict()
        for key, pics in (mod.variants(tiles).items() if hasattr(mod, "variants") else ()):
            if key not in drawn:
                problems.append("%s gives variants of %r, which it does not draw" % (sheet, key))
                continue
            out = []
            for n, v in enumerate(pics):
                a = anim.of(v)
                if len(a.frames) > 1 and len(a.frames) != len(drawn[key]):
                    problems.append("%s: variant %d of %s has %d frames, the tile %d"
                                    % (sheet, n, key, len(a.frames), len(drawn[key])))
                packed = _pack_anim(sheet, key, "variant %d" % n, a, problems)
                if packed:
                    out.append(Pic(packed[0][0], packed[0][1:], packed[1]))
            if out:
                more[key] = out
        extras[sheet] = more
    return sheets, extras, problems


def layout(drawn, extra=None, late=frozenset()):
    """Place one sheet's sprites: each distinct picture once, COLUMNS to a
    row: tiles and their frames, then their actions, then variants with
    their frames and actions. Gives (width, height, pixels) and a Spots
    with {key: [(col, row) per frame]} as `.frames`, and the same for
    actions, variants, variant frames and variant actions.

    A picture named in `late` (by identity(), see LATE) is placed after
    every other, so a frame that comes to differ from its neighbours takes
    a new cell at the sheet's end instead of moving the cells after it."""
    cells = OrderedDict()
    deferred = []

    def place(pics, *name):
        spots = []
        for i, px in enumerate(pics):
            t = tuple(px)
            if identity(*name, i) in late and t not in cells:
                deferred.append((spots, len(spots), t))
                spots.append(None)
                continue
            if t not in cells:
                cells[t] = len(cells)
            n = cells[t]
            spots.append((n % COLUMNS, n // COLUMNS))
        return spots
    where = Spots()
    for key, frames in drawn.items():
        where[key] = place(frames, "frame", key)
    for key, frames in drawn.items():
        acts = getattr(frames, "actions", None)
        if acts:
            where.actions[key] = OrderedDict((name, place(f, "action", key, name)) for name, f in acts.items())
    vwhere = Spots()
    for key, pics in (extra or {}).items():
        vwhere[key] = place(pics, "variant", key)
        vwhere.frames_of[key] = [place(getattr(p, "more", ()), "vframe", key, v) for v, p in enumerate(pics)]
        vwhere.actions_of[key] = [OrderedDict((name, place(f, "vaction", key, v, name))
                                              for name, f in getattr(p, "actions", {}).items())
                                  for v, p in enumerate(pics)]
    for spots, i, t in deferred:
        if t not in cells:
            cells[t] = len(cells)
        n = cells[t]
        spots[i] = (n % COLUMNS, n // COLUMNS)
    rows = max(1, (len(cells) + COLUMNS - 1) // COLUMNS)
    w, h = COLUMNS * TILE, rows * TILE
    out = [0] * (w * h)
    for t, n in cells.items():
        ox, oy = (n % COLUMNS) * TILE, (n // COLUMNS) * TILE
        for y in range(TILE):
            out[(oy + y) * w + ox:(oy + y) * w + ox + TILE] = t[y * TILE:(y + 1) * TILE]
    for key, frames in drawn.items():
        if getattr(frames, "ms", None) is not None:
            where.ms[key] = list(frames.ms)
    return w, h, out, where, vwhere


def identity(*parts):
    """One placed picture's name in LATE: its role ("frame", "action",
    "variant", "vframe" or "vaction"), the tile key, then the variant
    number and action name where they apply, and its frame number."""
    return "\t".join(str(p) for p in parts)


def read_late(path=LATE):
    """The pictures layout() places at the end of their sheet."""
    out = set()
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line and not line.startswith("#"):
                out.add(line)
    return out


class Spots(OrderedDict):
    """{key: [(col, row), ...]}: a sheet's places for tiles' frames (or
    variants' stills), with `.ms` {key: [ms]}, `.actions` {key: {name:
    [(col, row)]}}, and for variants `.frames_of` {key: [[(col, row)] per
    variant]} and `.actions_of` {key: [{name: [(col, row)]} per variant]}."""

    def __init__(self, *a):
        super().__init__(*a)
        self.ms, self.actions, self.frames_of, self.actions_of = {}, OrderedDict(), OrderedDict(), OrderedDict()


# --- map.json ----------------------------------------------------------------

def render(tiles, placed, vplaced=None, doll=None):
    """map.json's text and the coverage per kind. `placed` is
    {sheet file: Spots (or a plain {key: [(col, row), ...]})} for the
    tiles, `vplaced` the same for variants (see layout()); `doll`, if
    given, is (sheet file, pictures, {id(sprite): (col, row)}) for the
    "paperdoll" section (paperdoll.pictures())."""
    sheets = sorted(placed)
    index = {s: i for i, s in enumerate(sheets)}
    cell, vcell, ms, acts, vframes, vacts = {}, {}, {}, {}, {}, {}

    def at(sheet, lst):
        return [(index[sheet], c, r) for c, r in lst]
    for sheet, where in placed.items():
        for key, spots in where.items():
            cell[key] = at(sheet, spots)
        for key, times in getattr(where, "ms", {}).items():
            ms[key] = times
        for key, named in getattr(where, "actions", {}).items():
            acts[key] = OrderedDict((name, at(sheet, lst)) for name, lst in named.items())
    for sheet, where in (vplaced or {}).items():
        for key, spots in where.items():
            vcell[key] = at(sheet, spots)
        for key, per in getattr(where, "frames_of", {}).items():
            if any(per):
                vframes[key] = [at(sheet, lst) for lst in per]
        for key, per in getattr(where, "actions_of", {}).items():
            if any(per):
                vacts[key] = [OrderedDict((name, at(sheet, lst)) for name, lst in named.items())
                              for named in per]
    coverage = OrderedDict()
    for t in tiles:
        done, total = coverage.get(t.kind, (0, 0))
        coverage[t.kind] = (done + (t.key in cell), total + 1)

    def spots(lst):
        return "[%s]" % ", ".join("[%d, %d, %d]" % f for f in lst)

    def named(d):
        return "{%s}" % ", ".join("%s: %s" % (json.dumps(n), spots(lst)) for n, lst in d.items())

    def block(name, rows, last=False):
        return ['"%s": {' % name, ",\n".join(rows), "}" if last else "},"]
    order = [t.key for t in tiles]
    lines = ["{", '"tile_size": %d,' % TILE, '"sheets": %s,' % json.dumps(sheets),
             '"shadows": true,',
             '"coverage": %s,' % json.dumps({k: list(v) for k, v in coverage.items()})]
    lines += block("tiles", ["%s: [%d, %d, %d]" % ((json.dumps(k),) + cell[k][0]) for k in order if k in cell])
    lines += block("frames", ["%s: %s" % (json.dumps(k), spots(cell[k][1:]))
                              for k in order if k in cell and len(cell[k]) > 1])
    lines += block("frame_ms", ["%s: %s" % (json.dumps(k), json.dumps(ms[k])) for k in order if k in ms])
    lines += block("actions", ["%s: %s" % (json.dumps(k), named(acts[k])) for k in order if acts.get(k)])
    lines += block("variants", ["%s: %s" % (json.dumps(k), spots(vcell[k])) for k in order if k in vcell])
    lines += block("variant_frames", ["%s: [%s]" % (json.dumps(k), ", ".join(spots(v) for v in vframes[k]))
                                      for k in order if k in vframes])
    lines += block("variant_actions", ["%s: [%s]" % (json.dumps(k), ", ".join(named(v) for v in vacts[k]))
                                       for k in order if k in vacts], last=doll is None)
    if doll is not None:
        sheet, pics, spot = doll
        lines += paperdoll_lines(paperdoll.section(pics, lambda s: [index[sheet]] + list(spot[id(s)])))
    lines.append("}")
    return "\n".join(lines) + "\n", coverage


def paperdoll_lines(doc):
    """map.json's "paperdoll" section, one set or family map to a line."""
    def obj(name, d, inner):
        return ['%s: {' % json.dumps(name), ",\n".join(inner(k, v) for k, v in d.items()), "}"]

    def one(k, v):
        return "%s: %s" % (json.dumps(k), json.dumps(v))
    out = ['"paperdoll": {', '"order": %s,' % json.dumps(doc["order"])]
    out += obj("bodies", doc["bodies"], one)
    out[-1] += ","
    out.append('"layers": {')
    slots = list(doc["layers"].items())
    for i, (slot, fams) in enumerate(slots):
        out += obj(slot, fams, one)
        if i < len(slots) - 1:
            out[-1] += ","
    out.append("},")
    out += obj("families", doc["families"], one)
    out[-1] += ","
    out.append('"two_handed": %s' % json.dumps(doc["two_handed"]))
    out.append("}")
    return out


def draw_paperdoll(tiles):
    """(sheet (w, h, packed pixels), pictures, {id(sprite): (col, row)}):
    the paperdoll's bodies and layers, each distinct cell once."""
    pics = paperdoll.pictures(tiles)
    cells, spot = OrderedDict(), {}
    for _kind, _key, _slot, _fam, frames in pics:
        for s in frames:
            t = tuple(s.packed())
            if t not in cells:
                cells[t] = len(cells)
            n = cells[t]
            spot[id(s)] = (n % COLUMNS, n // COLUMNS)
    rows = max(1, (len(cells) + COLUMNS - 1) // COLUMNS)
    w, h = COLUMNS * TILE, rows * TILE
    out = [0] * (w * h)
    for t, n in cells.items():
        ox, oy = (n % COLUMNS) * TILE, (n // COLUMNS) * TILE
        for y in range(TILE):
            out[(oy + y) * w + ox:(oy + y) * w + ox + TILE] = t[y * TILE:(y + 1) * TILE]
    return (w, h, out), pics, spot


def cell_pixels(doc, images):
    """A function from a map.json cell [sheet, col, row] to its packed
    TILE x TILE pixels, from `images` ({file: (w, h, px)}); None off a sheet."""
    sheets = doc.get("sheets", [])

    def get(cell):
        s, col, row = cell
        if not (isinstance(s, int) and 0 <= s < len(sheets)) or sheets[s] not in images:
            return None
        w, h, px = images[sheets[s]]
        if not (0 <= col < w // TILE and 0 <= row < h // TILE):
            return None
        return [px[(row * TILE + y) * w + col * TILE + x] for y in range(TILE) for x in range(TILE)]
    return get


def contract_problems(doc, sheet_rows=None):
    """What in a parsed map.json breaks the client contract (spec R11):
    frame times not one per frame, actions that are unknown or empty,
    variant frames or actions not aligned with the tile's variants, a
    variant whose frames do not match the tile's frame times, cells off
    their sheet (`sheet_rows`: {sheet index: rows}, when known)."""
    out = []
    tiles, frames = doc.get("tiles", {}), doc.get("frames", {})
    variants, times_of = doc.get("variants", {}), doc.get("frame_ms", {})

    def cells_ok(where, lst):
        for f in lst:
            if (not isinstance(f, list) or len(f) != 3 or not 0 <= f[0] < len(doc.get("sheets", []))
                    or not 0 <= f[1] < COLUMNS or f[2] < 0
                    or (sheet_rows is not None and f[2] >= sheet_rows.get(f[0], 0))):
                out.append("%s: %r is not a cell of a sheet" % (where, f))
                return

    def actions_ok(where, named):
        if not isinstance(named, dict):
            out.append("%s is not a set of actions" % where)
            return
        for name, lst in named.items():
            if name not in anim.ACTIONS:
                out.append("%s has an action %r, which is not one of %s" % (where, name, ", ".join(anim.ACTIONS)))
            elif not lst:
                out.append("%s: %s has no frames" % (where, name))
            else:
                cells_ok("%s %s" % (where, name), lst)
    for key, times in times_of.items():
        n = 1 + len(frames.get(key, []))
        if key not in tiles:
            out.append("frame_ms of %r, which is not a tile" % key)
        elif len(times) != n:
            out.append("frame_ms of %r has %d times for %d frames" % (key, len(times), n))
        elif any(not isinstance(t, int) or t <= 0 for t in times):
            out.append("frame_ms of %r has a time that is not a positive whole number" % key)
    for key, named in doc.get("actions", {}).items():
        if key not in tiles:
            out.append("actions of %r, which is not a tile" % key)
        actions_ok("actions of %r" % key, named)
    for key, per in doc.get("variant_frames", {}).items():
        if len(per) != len(variants.get(key, [])):
            out.append("variant_frames of %r has %d lists for %d variants"
                       % (key, len(per), len(variants.get(key, []))))
            continue
        for i, lst in enumerate(per):
            if lst and key in times_of and len(lst) != len(frames.get(key, [])):
                out.append("variant %d of %r has %d frames after its first, the tile %d"
                           % (i, key, len(lst), len(frames.get(key, []))))
            cells_ok("variant_frames of %r" % key, lst)
    for key, per in doc.get("variant_actions", {}).items():
        if len(per) != len(variants.get(key, [])):
            out.append("variant_actions of %r has %d sets for %d variants"
                       % (key, len(per), len(variants.get(key, []))))
            continue
        for i, named in enumerate(per):
            actions_ok("variant %d actions of %r" % (i, key), named)
    for key, lst in list(frames.items()) + list(variants.items()):
        cells_ok(key, lst)
    return out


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


def picture_problems(tiles, drawn, variants=None):
    """Two different monsters with the same pixels, in their pictures or
    their variants'; objects that look alike in NetHack drawn differently,
    or given different variants. `drawn` is {key: [packed frames]},
    `variants` {key: [packed variant stills]}."""
    out = []
    variants = variants or {}
    first = {k: tuple(v[0]) for k, v in drawn.items()}
    by_pixels = defaultdict(set)
    for t in tiles:
        if t.kind in ("monster", "hero") and t.key in first:
            for pic in [first[t.key]] + [tuple(v) for v in variants.get(t.key, [])]:
                by_pixels[pic].add(monster_base(t))
    for bases in by_pixels.values():
        if len(bases) > 1:
            out.append("different monsters drawn with the same pixels: %s" % ", ".join(sorted(bases)))
    groups = defaultdict(set)
    for t in tiles:
        if t.section == "objects" and t.key in first:
            groups[(t.oclass, dawnlike.appearance(t.name))].add(
                (first[t.key],) + tuple(tuple(v) for v in variants.get(t.key, [])))
    for (oclass, look), pics in sorted(groups.items()):
        if len(pics) > 1:
            out.append("objects that look alike in NetHack are drawn differently: %s %s" % (oclass, look))
    return out


# Two pictures share a silhouette when their opaque masks differ in fewer
# than SILHOUETTE_MIN pixels or SILHOUETTE_SHARE of their union (spec R4).
SILHOUETTE_MIN = 10
SILHOUETTE_SHARE = 0.08


def mask(px):
    """The opaque pixels of a packed picture, as a set of indices."""
    return frozenset(i for i, p in enumerate(px) if p)


def same_silhouette(a, b):
    diff = len(a ^ b)
    return diff < max(SILHOUETTE_MIN, SILHOUETTE_SHARE * len(a | b))


def silhouette_problems(tiles, drawn, variants=None, names=None):
    """Two of the common monsters drawn one by one (`names`, by
    monster_base; cast.HAND by default) whose pictures, variants
    included, share a silhouette (spec R4)."""
    if names is None:
        import cast
        names = set(cast.HAND)
    variants = variants or {}
    pics = {}
    for t in tiles:
        base = monster_base(t)
        if t.kind != "monster" or base not in names or t.key not in drawn or base in pics:
            continue
        pics[base] = [mask(drawn[t.key][0])] + [mask(v) for v in variants.get(t.key, [])]
    out = []
    order = sorted(pics)
    for i, a in enumerate(order):
        for b in order[i + 1:]:
            if any(same_silhouette(x, y) for x in pics[a] for y in pics[b]):
                out.append("%s and %s share a silhouette" % (a, b))
    return out


# Which NetHack colour a kit ramp reads as, by the level its pixels sit
# at: [(lowest level, CLR_...), ...], the last that applies.
RAMP_COLOUR = {
    "umber": [(0, "CLR_BROWN")], "leather": [(0, "CLR_BROWN")],
    "brass": [(0, "CLR_BROWN"), (3, "CLR_YELLOW")], "saffron": [(0, "CLR_ORANGE")],
    "crimson": [(0, "CLR_RED")], "azure": [(0, "CLR_BLUE"), (5, "CLR_CYAN")], "forest": [(0, "CLR_GREEN")],
    "violet": [(0, "CLR_MAGENTA")], "linen": [(0, "CLR_BLACK"), (2, "CLR_GRAY"), (4, "CLR_WHITE")],
    "ash": [(0, "CLR_BLACK"), (4, "CLR_GRAY")], "steel": [(0, "CLR_BLACK"), (2, "CLR_GRAY"), (5, "CLR_WHITE")],
}


def colour_name(px):
    """The NetHack colour (CLR_...) a picture reads as: the ramp most of
    its pixels are in and the level they sit at (RAMP_COLOUR); None for a
    picture of skin, ink and white only."""
    levels = {}
    for p in px:
        if p & 255:
            of = _ramp_by_rgb().get((p >> 24 & 255, p >> 16 & 255, p >> 8 & 255))
            if of and of[0] in RAMP_COLOUR:
                levels.setdefault(of[0], []).append(of[1])
    if not levels:
        return None
    ramp, ls = max(levels.items(), key=lambda kv: len(kv[1]))
    level = sorted(ls)[len(ls) // 2]
    return [name for lo, name in RAMP_COLOUR[ramp] if level >= lo][-1]


_RAMPS_BY_RGB = {}


def _ramp_by_rgb():
    if not _RAMPS_BY_RGB:
        for i, col in enumerate(palette.COLOURS):
            _RAMPS_BY_RGB[col] = palette.ramp_of(i)
    return _RAMPS_BY_RGB


# NetHack colours that read as one family on a 32 px sprite.
_FAMILY = {"CLR_BRIGHT_GREEN": "CLR_GREEN", "CLR_BRIGHT_BLUE": "CLR_BLUE", "CLR_BRIGHT_MAGENTA": "CLR_MAGENTA",
           "CLR_BRIGHT_CYAN": "CLR_CYAN", "NO_COLOR": "CLR_GRAY"}


def variant_colour_problems(tiles, drawn, variants, names=None):
    """A variant of a common monster (`names`; cast.HAND by default) whose
    main colour moves off its NetHack colour to that of another monster
    of its class, so it could pass for that one (spec R10b): a white pony
    for the white unicorn. Only a monster whose picture reads as its own
    NetHack colour is held to it (a clothed person reads as the clothes)."""
    import classes
    import monlist
    if names is None:
        import cast
        names = set(cast.HAND)
    mons = monlist.by_tile_key(tiles)

    def family(colour):
        colour = classes.ALIAS.get(colour, colour)
        return _FAMILY.get(colour, colour)
    by_class = {}
    for m in mons.values():
        if not (m.has("M2_NOPOLY") or m.has("M2_PNAME")):  # quest people and named uniques
            by_class.setdefault(m.cls, {}).setdefault(family(m.color), set()).add(m.name)
    out, seen = [], set()
    for t in tiles:
        base = monster_base(t)
        if t.kind != "monster" or base not in names or t.key not in variants or base in seen:
            continue
        seen.add(base)
        mon = mons[t.key]
        own = colour_name(drawn[t.key][0])
        if own != family(mon.color):
            continue
        for i, v in enumerate(variants[t.key]):
            colour = colour_name(v)
            if colour == own:
                continue
            others = by_class.get(mon.cls, {}).get(colour, set()) - {mon.name}
            if others:
                out.append("%s variant %d reads as %s, the colour of %s" % (base, i + 1, colour, sorted(others)[0]))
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
    late = read_late() if modules is None else frozenset()
    images, placed, vplaced, drawn, variants = OrderedDict(), OrderedDict(), OrderedDict(), {}, {}
    for sheet, sprites in sheets.items():
        if not sprites:
            continue
        w, h, px, where, vwhere = layout(sprites, extras.get(sheet), late)
        images[sheet + ".png"] = (w, h, px)
        placed[sheet + ".png"] = where
        vplaced[sheet + ".png"] = vwhere
        drawn.update(sprites)
        variants.update(extras.get(sheet, {}))
        problems += palette_problems(sheet + ".png (generated)", w, px)
    doll_px, doll_pics, doll_spot = draw_paperdoll(tiles)
    images[PAPERDOLL_SHEET] = doll_px
    placed[PAPERDOLL_SHEET] = Spots()
    problems += palette_problems(PAPERDOLL_SHEET + " (generated)", doll_px[0], doll_px[2])
    text, coverage = render(tiles, placed, vplaced, (PAPERDOLL_SHEET, doll_pics, doll_spot))
    problems += picture_problems(tiles, drawn, variants)
    problems += silhouette_problems(tiles, drawn, variants, None if modules is None else set())
    problems += variant_colour_problems(tiles, drawn, variants, None if modules is None else set())
    problems += animation_problems(tiles, drawn, read_exempt() if modules is None else set())
    rows = {i: images[s][1] // TILE for i, s in enumerate(sorted(placed))}
    doc = json.loads(text)
    problems += contract_problems(doc, rows)
    problems += paperdoll.problems(doc.get("paperdoll"), cell_pixels(doc, images), tiles)
    return images, placed, drawn, variants, text, coverage, problems


def read_exempt(path=EXEMPT):
    """The monsters (by monster_base) let off the animation rules for now."""
    out = set()
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("# "):
                out.add(line)
    return out


def animation_problems(tiles, drawn, exempt=frozenset()):
    """A hero, or a monster not in `exempt`, without its idle frames and
    times or a full action set (anim.RULES); an exempt name that is not
    a monster, or that is drawn to the rules and can leave the list."""
    out, seen = [], {}
    bases = {monster_base(t) for t in tiles if t.kind == "monster"}
    for name in sorted(exempt - bases):
        out.append("%s is exempt from the animation rules but is not a monster" % name)

    def count(what, n, key):
        lo, hi = anim.RULES[what]
        if not lo <= n <= hi:
            want = str(lo) if lo == hi else "%d to %d" % (lo, hi)
            return ["%s: %s has %d frames, not %s" % (key, what, n, want)]
        return []
    for t in tiles:
        if t.kind not in ("hero", "monster") or t.key not in drawn:
            continue
        look = drawn[t.key]
        acts = getattr(look, "actions", {}) or {}
        own = count("idle", len(look), t.key)
        if getattr(look, "ms", None) is None:
            own.append("%s: its idle has no frame times" % t.key)
        for name in anim.ACTIONS:
            if name not in acts:
                own.append("%s has no %s frames" % (t.key, name))
            else:
                own += count(name, len(acts[name]), t.key)
        base = monster_base(t)
        if t.kind == "monster" and base in exempt:
            seen[base] = seen.get(base, True) and not own
            continue
        out += own
    for base in sorted(b for b, ok in seen.items() if ok):
        out.append("%s is drawn to the animation rules: take it off %s" % (base, os.path.relpath(EXEMPT, ROOT)))
    return out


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
        for path, write in ((MONSTER_PREVIEW, monster_preview.write), (MONSTER_PREVIEW_ANIM, monster_preview.write_anim)):
            write(path, tiles, drawn, variants)
            print("wrote %s" % os.path.relpath(path, ROOT))
        import object_preview
        for path, write in ((PREVIEW_OBJECTS, object_preview.write),
                            (PREVIEW_OBJECTS_ANIM, object_preview.write_anim)):
            write(path, tiles, drawn, variants)
            print("wrote %s" % os.path.relpath(path, ROOT))
        import hero_preview
        for path, write in ((PREVIEW_HEROES, hero_preview.write), (PREVIEW_HEROES_ANIM, hero_preview.write_anim),
                            (PREVIEW_HEROES_FRAMES, hero_preview.write_frames)):
            write(path, tiles, drawn, variants)
            print("wrote %s" % os.path.relpath(path, ROOT))
        import paperdoll_preview
        paperdoll_preview.write(PREVIEW_PAPERDOLL, paperdoll.bodies(tiles), paperdoll.layers())
        print("wrote %s" % os.path.relpath(PREVIEW_PAPERDOLL, ROOT))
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
