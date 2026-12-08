#!/usr/bin/env python3
"""Build and check the DawnLike tileset's map from NetHack tiles to DawnLike
sprites.

    tools/tilesets/dawnlike.py build    # write the DawnLike and DawnLike HD map.json
    tools/tilesets/dawnlike.py check    # fail if either is stale or wrong; print coverage

Inputs:
  thirdparty/NetHack/win/share/{monsters,objects,other}.txt
      NetHack's tiles, in the order its tilemap numbers them. Every glyph
      NetHack draws resolves to one of these tiles, so mapping every tile
      maps every glyph.
  tools/tilesets/dawnlike_names.tsv
      A name for each DawnLike sprite, by sheet, row and column
      (from DawnLikeAtlas, CC BY 4.0).
  tools/tilesets/dawnlike.map
      The hand-written choices: `nethack tile = dawnlike sprite`, or
      `= @Sheet/File.png col row`, or `= -` to keep NetHack's tile.
      Anything not listed is matched by name where the names agree.

Output map.json: {"tile_size", "sheets": [paths], "tiles": {key: [sheet, col, row]},
"frames": {key: [[sheet, col, row], ...]}, "coverage": {class: [mapped, total]}}.
A key is the tile's name in NetHack's tile files, with "#2", "#3"... on a
repeated name; the client computes the same keys from tiles.json. A tile
without a key falls back to NetHack's own tile. "frames" lists a tile's
animation frames after its first: DawnLike draws creatures, and some
decor, effects, traps and trees, on two sheets (Pest0.png, Pest1.png),
and the same cell on the "1" sheet is the second frame where it differs
(for the traps and the tree the map uses, it does not).

DawnLike HD (godot/tilesets/dawnlike_hd/map.json) is the same map at
HD_FACTOR times the size. Its sheets are Scale3x copies of these, made by
the build (tools/tilesets/pixelscale.py, run from SConstruct), so only its
map.json is committed.

Two rules keep the tileset from giving anything away or hiding anything:
objects that look alike in NetHack (the same appearance before " / ")
get the same sprite, and objects that look different get different
sprites. `check` fails on a break of the first and lists the second.
"""

import json
import os
import re
import struct
import sys
import zlib
from collections import OrderedDict, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
NH_SHARE = os.path.join(ROOT, "thirdparty", "NetHack", "win", "share")
TSV = os.path.join(HERE, "dawnlike_names.tsv")
RULES = os.path.join(HERE, "dawnlike.map")
TILESET = os.path.join(ROOT, "godot", "tilesets", "dawnlike")
OUT = os.path.join(TILESET, "map.json")
OUT_HD = os.path.join(ROOT, "godot", "tilesets", "dawnlike_hd", "map.json")
TILE = 16
# DawnLike HD's scale (Scale3x: 16 px to 48 px). SConstruct reads it too.
HD_FACTOR = 3

sys.path.insert(0, HERE)
import pixelscale  # noqa: E402

# Sheet names in the TSV -> (sheet file, rows above the TSV's first row, or
# the sheet row of each TSV row where the TSV skips blank rows).
SHEETS = {
    "Ammo": ("Items/Ammo.png", 0), "Amulet": ("Items/Amulet.png", 0),
    "Armor": ("Items/Armor.png", 0), "Book": ("Items/Book.png", 0),
    "Boots": ("Items/Boot.png", 0), "Chest_Closed": ("Items/Chest0.png", 0),
    "Flesh": ("Items/Flesh.png", 0), "Food": ("Items/Food.png", 0),
    "Glove": ("Items/Glove.png", 0), "Hat": ("Items/Hat.png", 0),
    "Key": ("Items/Key.png", 0), "Light": ("Items/Light.png", 0),
    "LongWep": ("Items/LongWep.png", 0), "MedWep": ("Items/MedWep.png", 0),
    "Money": ("Items/Money.png", 0), "Music": ("Items/Music.png", 0),
    "Potion": ("Items/Potion.png", 0), "Ring": ("Items/Ring.png", 0),
    "Rock": ("Items/Rock.png", 0), "Scroll": ("Items/Scroll.png", 0),
    "Shield": ("Items/Shield.png", 0), "ShortWep": ("Items/ShortWep.png", 0),
    "Tool": ("Items/Tool.png", 0), "Wand": ("Items/Wand.png", 0),
    "Aquatic0": ("Characters/Aquatic0.png", 0), "Avian0": ("Characters/Avian0.png", 0),
    "Cat0": ("Characters/Cat0.png", 0), "Demon0": ("Characters/Demon0.png", 0),
    "Dog0": ("Characters/Dog0.png", 0), "Elemental0": ("Characters/Elemental0.png", 0),
    "Humanoid0": ("Characters/Humanoid0.png", 0), "Misc0": ("Characters/Misc0.png", 0),
    "Pest0": ("Characters/Pest0.png", 0), "Plant0": ("Characters/Plant0.png", 0),
    "Player0": ("Characters/Player0.png", [0, 1, 3, 4, 5, 7, 8, 11, 12, 13, 14]), "Quadruped0": ("Characters/Quadraped0.png", 0),
    "Reptile0": ("Characters/Reptile0.png", 0), "Rodent0": ("Characters/Rodent0.png", 0),
    "Slime0": ("Characters/Slime0.png", 0), "Undead0": ("Characters/Undead0.png", 0),
    "Decor": ("Objects/Decor0.png", 0), "Door_Closed": ("Objects/Door0.png", 0),
    "Door_Open": ("Objects/Door1.png", 0), "Effect0": ("Objects/Effect0.png", 0),
    "Floor": ("Objects/Floor.png", 2), "Ground": ("Objects/Ground0.png", 0),
    "Pit": ("Objects/Pit0.png", 0), "Tile": ("Objects/Tile.png", 0),
    "Trap": ("Objects/Trap0.png", 0), "Tree": ("Objects/Tree0.png", 0),
    "Wall": ("Objects/Wall.png", 3),
}

ROLES = {"archeologist", "barbarian", "cave dweller", "healer", "knight", "monk", "cleric",
         "ranger", "rogue", "samurai", "tourist", "valkyrie", "wizard"}

_tile_re = re.compile(r"^# tile (\d+) \((.*)\)")


def norm(name):
    name = name.lower().replace("-", " ").replace("_", " ")
    return re.sub(r"\s+", " ", name).strip()


# --- NetHack's tiles ---------------------------------------------------------

# objects.txt is in NetHack's object order, grouped by class; each class
# starts at the first of these. The tiles before "arrow" are the generic
# ones NetHack draws for an object it only knows the class of.
OBJECT_CLASSES = [
    ("arrow", "weapon"), ("leather hat / elven leather helm", "armor"),
    ("wooden / adornment", "ring"), ("circular / amulet of ESP", "amulet"),
    ("large box", "tool"), ("tripe ration", "food"), ("ruby / gain ability", "potion"),
    ("ZELGO MER / enchant armor", "scroll"), ("parchment / dig", "spellbook"),
    ("glass / light", "wand"), ("gold piece", "coin"), ("white / dilithium crystal", "gem"),
    ("boulder", "rock"), ("heavy iron ball", "ball"), ("iron chain", "chain"),
    ("splash of venom / splash of blinding venom", "venom"),
]


def nethack_tiles():
    """[(key, name, section, object class or None)] in tile order."""
    out, seen = [], defaultdict(int)
    starts = dict(OBJECT_CLASSES)
    for section in ("monsters", "objects", "other"):
        oclass = "generic" if section == "objects" else None
        with open(os.path.join(NH_SHARE, section + ".txt"), encoding="latin-1") as f:
            for line in f:
                m = _tile_re.match(line)
                if not m:
                    continue
                name = m.group(2)
                if section == "objects" and name in starts:
                    oclass = starts[name]
                seen[name] += 1
                key = name if seen[name] == 1 else "%s#%d" % (name, seen[name])
                out.append((key, name, section, oclass))
    return out


def tile_class(name, section):
    if section == "monsters":
        base = name.rsplit(",", 1)[0]
        return "hero" if base in ROLES else "monster"
    if section == "objects":
        return "object"
    n = name.lower()
    if re.search(r"zap|beam|boom|shield\d|explosion|swallow|warning|poison cloud", n):
        return "effect"
    if n in ("unexplored", "nothing", "valid position"):
        return "other"
    return "feature"


# --- DawnLike's sprites ------------------------------------------------------

def dawnlike_names():
    """{normalized name: (sheet path, col, row)}; the first sheet wins a repeated name."""
    names = {}
    with open(TSV, encoding="utf-8") as f:
        lines = f.read().splitlines()[1:]
    sheet, row, prev_blank = None, 0, True
    for line in lines:
        cells = line.split("\t")
        filled = [c for c in cells if c]
        if not filled:
            prev_blank = True
            continue
        if prev_blank and len(filled) == 1 and cells[0] and not any(cells[1:]):
            sheet, row, prev_blank = cells[0], 0, False
            continue
        prev_blank = False
        if sheet in SHEETS:
            path, offset = SHEETS[sheet]
            for col, cell in enumerate(cells):
                if cell:
                    sheet_row = offset[row] if isinstance(offset, list) else row + offset
                    names.setdefault(norm(cell), (path, col, sheet_row))
        row += 1
    return names


# --- rules -------------------------------------------------------------------

def read_rules():
    """[(scope, lhs, rhs, line number)] from dawnlike.map.

    A `[potion]`-style header (any object class) scopes the rules under it
    to that class, by appearance: `ruby = ruby potion` maps every potion
    that looks ruby. Any other header is only a heading.
    """
    rules, scope = [], None
    classes = {c for _, c in OBJECT_CLASSES} | {"generic"}
    with open(RULES, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            # Only whole-line comments: a key may contain "#" ("wererat,male#2").
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("["):
                scope = line.strip("[]").strip()
                scope = scope if scope in classes else None
                continue
            if "=" not in line:
                raise SystemExit("%s:%d: expected `nethack tile = dawnlike sprite`" % (RULES, n))
            lhs, rhs = (s.strip() for s in line.rsplit("=", 1))
            rules.append((scope, lhs, rhs, n))
    return rules


def resolve(rhs, names, where):
    if rhs == "-":
        return None
    if rhs.startswith("@"):
        parts = rhs[1:].split()
        if len(parts) != 3:
            raise SystemExit("%s: expected `@Sheet/File.png col row`" % where)
        return (parts[0], int(parts[1]), int(parts[2]))
    hit = names.get(norm(rhs))
    if hit is None:
        raise SystemExit("%s: no DawnLike sprite named %r" % (where, rhs))
    return hit


def appearance(name):
    return name.split(" / ", 1)[0] if " / " in name else name


# Object classes whose appearances are words of their own (colours,
# materials, labels) that can collide with unrelated sprite names, so
# they are never matched by name: only by a scoped rule.
NO_NAME_MATCH = {"generic", "ring", "amulet", "potion", "scroll", "spellbook", "wand", "gem"}


def build_map():
    """Rules, most specific first: a tile's key; its name (for a monster,
    also without ",male"/",female", keeping any "#n"); the object's class
    and appearance. Then a name match: a monster or feature by its name,
    an object by its appearance only, never by what it really is, so an
    unidentified object gives nothing away."""
    tiles = nethack_tiles()
    names = dawnlike_names()
    plain, scoped, used = {}, {}, set()
    for scope, lhs, rhs, n in read_rules():
        target = resolve(rhs, names, "%s:%d" % (RULES, n))
        if scope:
            scoped[(scope, lhs)] = target
        else:
            plain[lhs] = target
    mapping = OrderedDict()
    for key, name, section, oclass in tiles:
        suffix = key[len(name):]
        base = name.rsplit(",", 1)[0] if section == "monsters" else name
        target = "missing"
        for lhs in (key, base + suffix, name, base):
            if lhs in plain:
                target = plain[lhs]
                used.add((None, lhs))
                break
        if target == "missing" and oclass and (oclass, appearance(name)) in scoped:
            target = scoped[(oclass, appearance(name))]
            used.add((oclass, appearance(name)))
        if target == "missing":
            target = None
            if oclass not in NO_NAME_MATCH:
                target = names.get(norm(appearance(name) if oclass else base))
        if target is not None:
            mapping[key] = target
    unused = sorted("%s%s" % ("[%s] " % s if s else "", l)
                    for s, l in (set((None, l) for l in plain) | set(scoped)) - used)
    if unused:
        raise SystemExit("rules that match no NetHack tile: %s" % "; ".join(unused))
    return tiles, mapping


# --- PNG reading, to check a chosen cell is not blank -------------------------

def png_alpha(path):
    data = open(path, "rb").read()
    pos, idat, trns = 8, b"", None
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        kind, body = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + ln]
        if kind == b"IHDR":
            w, h, bd, ct = struct.unpack(">IIBB", body[:10])
        elif kind == b"tRNS":
            trns = body
        elif kind == b"IDAT":
            idat += body
        pos += 12 + ln
    raw = zlib.decompress(idat)
    chans = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ct]
    bits = chans * bd
    stride, bpp = (w * bits + 7) // 8, max(1, bits // 8)
    alpha, prev, i = [], bytearray(stride), 0
    for _ in range(h):
        f, line = raw[i], bytearray(raw[i + 1:i + 1 + stride])
        i += 1 + stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0
            b, c = prev[x], (prev[x - bpp] if x >= bpp else 0)
            if f == 1:
                line[x] = (line[x] + a) & 255
            elif f == 2:
                line[x] = (line[x] + b) & 255
            elif f == 3:
                line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else (b if pb <= pc else c))) & 255
        row = []
        for x in range(w):
            if ct == 3:
                idx = line[x] if bd == 8 else (line[x * bd // 8] >> (8 - bd * (x % (8 // bd) + 1))) & ((1 << bd) - 1)
                row.append(trns[idx] if trns and idx < len(trns) else 255)
            elif ct in (4, 6):
                row.append(line[x * chans + chans - 1])
            else:
                row.append(255)
        alpha.append(row)
        prev = line
    return w, h, alpha


def blank_cells(mapping):
    sheets, bad = {}, []
    for key, (path, col, row) in mapping.items():
        if path not in sheets:
            full = os.path.join(TILESET, path)
            if not os.path.exists(full):
                bad.append("%s: sheet %s is not in %s" % (key, path, TILESET))
                continue
            sheets[path] = png_alpha(full)
        w, h, alpha = sheets[path]
        if (col + 1) * 16 > w or (row + 1) * 16 > h:
            bad.append("%s: %s %d,%d is outside the sheet" % (key, path, col, row))
        elif not any(alpha[row * 16 + y][col * 16 + x] for y in range(16) for x in range(16)):
            bad.append("%s: %s %d,%d is blank" % (key, path, col, row))
    return bad


# --- animation frames --------------------------------------------------------

# DawnLike's second-frame sheets: the same name ending in 1. Door0/Door1 and
# Chest0/Chest1 are closed and open pictures, not frames, so they never pair.
_frame_sheet_re = re.compile(r"^(Characters/\w+|Objects/(?:Decor|Effect|Ground|Pit|Trap|Tree))0\.png$")


def frame_sheet(path):
    m = _frame_sheet_re.match(path)
    return m.group(1) + "1.png" if m else None


def frames(mapping):
    """{key: [(sheet, col, row)]}: the second frame of every mapped tile
    whose sheet has a frame sheet, where that cell is drawn and differs."""
    images, out, missing = {}, OrderedDict(), set()

    def cell(path, col, row):
        if path not in images:
            images[path] = pixelscale.read_png(os.path.join(TILESET, path))
        w, _h, px = images[path]
        return [px[(row * TILE + y) * w + col * TILE + x] for y in range(TILE) for x in range(TILE)]

    for key, (path, col, row) in mapping.items():
        second = frame_sheet(path)
        if second is None:
            continue
        if not os.path.exists(os.path.join(TILESET, second)):
            missing.add(second)
            continue
        pixels = cell(second, col, row)
        if any(pixels) and pixels != cell(path, col, row):
            out[key] = [(second, col, row)]
    if missing:
        raise SystemExit("frame sheets missing; add them with fetch_dawnlike.py --pin: %s"
                         % " ".join(sorted(missing)))
    return out


# --- output ------------------------------------------------------------------

def render(tiles, mapping, extra, tile_size=TILE):
    sheets = sorted({v[0] for v in mapping.values()} | {f[0] for v in extra.values() for f in v})
    index = {s: i for i, s in enumerate(sheets)}
    coverage = OrderedDict()
    for key, name, section, _ in tiles:
        cls = tile_class(name, section)
        done, total = coverage.get(cls, (0, 0))
        coverage[cls] = (done + (key in mapping), total + 1)
    lines = ["{", '"tile_size": %d,' % tile_size, '"sheets": %s,' % json.dumps(sheets),
             '"coverage": %s,' % json.dumps({k: list(v) for k, v in coverage.items()}),
             '"tiles": {']
    entries = ["%s: [%d, %d, %d]" % (json.dumps(k), index[v[0]], v[1], v[2]) for k, v in mapping.items()]
    lines.append(",\n".join(entries))
    lines.append("},")
    lines.append('"frames": {')
    entries = ["%s: [%s]" % (json.dumps(k), ", ".join("[%d, %d, %d]" % (index[f[0]], f[1], f[2]) for f in v))
               for k, v in extra.items()]
    lines.append(",\n".join(entries))
    lines.append("}")
    lines.append("}")
    return "\n".join(lines) + "\n", coverage


def appearance_problems(tiles, mapping):
    groups = defaultdict(set)
    for key, name, section, oclass in tiles:
        if section == "objects" and key in mapping:
            groups[(oclass, appearance(name))].add(tuple(mapping[key]))
    split = sorted("%s %s" % a for a, t in groups.items() if len(t) > 1)
    by_tile = defaultdict(list)
    for a, t in groups.items():
        if len(t) == 1:
            by_tile[next(iter(t))].append(a)
    shared = sorted(sorted("%s %s" % a for a in v) for v in by_tile.values() if len(v) > 1)
    return split, shared


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    tiles, mapping = build_map()
    extra = frames(mapping)
    text, coverage = render(tiles, mapping, extra)
    outputs = ((OUT, text), (OUT_HD, render(tiles, mapping, extra, TILE * HD_FACTOR)[0]))
    problems = blank_cells(mapping)
    split, shared = appearance_problems(tiles, mapping)
    problems += ["objects that look alike in NetHack get different sprites: %s" % a for a in split]
    if cmd == "build":
        for path, body in outputs:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(body)
    elif cmd == "check":
        for path, body in outputs:
            current = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
            if current != body:
                problems.append("%s is out of date: run tools/tilesets/dawnlike.py build" % path)
    elif cmd == "unmapped":
        for key, name, section, _ in tiles:
            if key not in mapping:
                print("%-8s %s" % (tile_class(name, section), key))
        return 0
    else:
        raise SystemExit("usage: dawnlike.py build|check|unmapped")
    total = [0, 0]
    print("DawnLike coverage of NetHack's tiles:")
    for cls, (done, count) in coverage.items():
        total[0] += done
        total[1] += count
        print("  %-8s %4d / %4d  (%3d%%)" % (cls, done, count, 100 * done // count))
    print("  %-8s %4d / %4d  (%3d%%)" % ("all", total[0], total[1], 100 * total[0] // total[1]))
    print("Tiles with a second animation frame: %d" % len(extra))
    if shared:
        print("Different-looking objects sharing a sprite:")
        for group in shared:
            print("  " + ", ".join(group))
    for p in problems:
        print("ERROR " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
