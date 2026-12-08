#!/usr/bin/env python3
"""Build and check the Dungeon Crawl tileset's map from NetHack tiles to
Dungeon Crawl Stone Soup sprites (32 px, CC0).

    tools/tilesets/dcss.py build      # write godot/tilesets/dcss/map.json
    tools/tilesets/dcss.py check      # fail if it is stale or wrong; print coverage
    tools/tilesets/dcss.py unmapped   # list the NetHack tiles it leaves out

Inputs:
  thirdparty/NetHack/win/share/{monsters,objects,other}.txt
      NetHack's tiles, as for DawnLike (tools/tilesets/dawnlike.py).
  tools/tilesets/dcss_files.txt
      Every upstream sprite the map may use, by local path
      (tools/tilesets/fetch_dcss.py --index writes it).
  tools/tilesets/dcss.map
      The hand-written choices: `nethack tile = sprite`, where a sprite is
      a path from dcss_files.txt or a file name without ".png" (underscores
      as spaces, and trailing digits optional when the name is unique), or
      `-` to keep NetHack's tile. `= a | b | c` gives animation frames: a
      is the picture, b and c the frames after it. Anything not listed is
      matched by name where the names agree. A `[monsters]`, `[objects]`
      or `[features]` header says which folders a name is looked up in
      first; an object class header (`[potion]`) scopes the rules under it
      to that class, by appearance, as in dawnlike.map.

Each sprite is its own sheet: map.json's "sheets" are the sprite files the
map uses, and every cell is [sheet, 0, 0]. Those files are committed
unmodified under godot/tilesets/dcss/ (tools/tilesets/fetch_dcss.py
fetches them and pins their sums). Output shape: as DawnLike's.

The rules DawnLike follows hold here too, and `check` enforces them the
same way: objects that look alike in NetHack get the same sprite, objects
that look different get different sprites (listed), an object is matched
by appearance only, never by what it really is. Different monsters get
different sprites too. `check` also refuses a sprite the packager lists
as under an unknown licence, by name or by path, and any sprite with the
same pixels as one it lists (tools/tilesets/dcss_excluded.txt), so a copy
under another name cannot slip through.
"""

import hashlib
import json
import os
import re
import struct
import sys
import zlib
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
INDEX = os.path.join(HERE, "dcss_files.txt")
RULES = os.path.join(HERE, "dcss.map")
TILESET = os.path.join(ROOT, "godot", "tilesets", "dcss")
OUT = os.path.join(TILESET, "map.json")
UNKNOWN_LICENCE = os.path.join(TILESET, "TILES_UNDER_UNKNOWN_LICENSE.md")
EXCLUDED = os.path.join(HERE, "dcss_excluded.txt")
TILE = 32

sys.path.insert(0, HERE)
import dawnlike as dl  # noqa: E402
import pixelscale  # noqa: E402

# Lookup order of a name, by kind of NetHack tile: the folders searched,
# newest release first, each release's UNUSED folder after its others.
BUCKETS = {
    "monsters": ("mon/", "dc-mon/", "UNUSED/monsters/", "player/felids/", "player/transform/"),
    "objects": ("item/", "UNUSED/other/", "UNUSED/food/", "UNUSED/armour/", "UNUSED/weapons/",
                "UNUSED/potions/", "UNUSED/rings/", "UNUSED/books/"),
    "features": ("dngn/", "dc-dngn/", "effect/", "misc/", "dc-misc/", "UNUSED/features/"),
}
SECTION_BUCKET = {"monsters": "monsters", "objects": "objects", "other": "features"}


def norm(name):
    return dl.norm(name)


def read_index():
    with open(INDEX, encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip() and not line.startswith("#")]


def name_index(paths):
    """{bucket: {name: path}}: each sprite under its file name and, when
    that ends in digits, the name without them. The first path in lookup
    order wins a name."""
    out = {}
    for bucket, folders in BUCKETS.items():
        names, loose = {}, {}
        for release in ("2015/", "2010/"):
            for folder in folders:
                for path in paths:
                    if not path.startswith(release + folder):
                        continue
                    stem = norm(os.path.basename(path)[:-4])
                    names.setdefault(stem, path)
                    bare = re.sub(r"\s*\d+$", "", stem)
                    if bare != stem:
                        loose.setdefault(bare, path)
        for k, v in loose.items():
            names.setdefault(k, v)
        out[bucket] = names
    return out


def read_rules():
    """[(scope, bucket, lhs, rhs, line number)] from dcss.map."""
    rules, scope, bucket = [], None, "monsters"
    classes = {c for _, c in dl.OBJECT_CLASSES} | {"generic"}
    with open(RULES, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("["):
                head = line.strip("[]").strip()
                scope = head if head in classes else None
                if scope:
                    bucket = "objects"
                elif head in BUCKETS:
                    bucket = head
                continue
            if "=" not in line:
                raise SystemExit("%s:%d: expected `nethack tile = sprite`" % (RULES, n))
            lhs, rhs = (s.strip() for s in line.rsplit("=", 1))
            rules.append((scope, bucket, lhs, rhs, n))
    return rules


def resolve_one(ref, bucket, names, paths, where):
    if "/" in ref:
        if ref not in paths:
            raise SystemExit("%s: %s is not in dcss_files.txt" % (where, ref))
        return ref
    order = [bucket] + [b for b in BUCKETS if b != bucket]
    for b in order:
        hit = names[b].get(norm(ref))
        if hit:
            return hit
    raise SystemExit("%s: no sprite named %r" % (where, ref))


def resolve(rhs, bucket, names, paths, where):
    """None for `-`, else a list of sprite paths: the picture, then frames."""
    if rhs == "-":
        return None
    return [resolve_one(r.strip(), bucket, names, paths, where) for r in rhs.split("|")]


def build_map():
    """{key: [paths]} by the same precedence as dawnlike.build_map()."""
    tiles = dl.nethack_tiles()
    paths = read_index()
    pathset = set(paths)
    names = name_index(paths)
    plain, scoped, used = {}, {}, set()
    for scope, bucket, lhs, rhs, n in read_rules():
        target = resolve(rhs, bucket, names, pathset, "%s:%d" % (RULES, n))
        table = scoped if scope else plain
        k = (scope, lhs) if scope else lhs
        if k in table:
            raise SystemExit("%s:%d: %s is mapped twice" % (RULES, n, lhs))
        table[k] = target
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
        if target == "missing" and oclass and (oclass, dl.appearance(name)) in scoped:
            target = scoped[(oclass, dl.appearance(name))]
            used.add((oclass, dl.appearance(name)))
        if target == "missing":
            target = None
            if oclass not in dl.NO_NAME_MATCH:
                hit = names[SECTION_BUCKET[section]].get(norm(dl.appearance(name) if oclass else base))
                target = [hit] if hit else None
        if target is not None:
            mapping[key] = target
    unused = sorted("%s%s" % ("[%s] " % s if s else "", l)
                    for s, l in (set((None, l) for l in plain) | set(scoped)) - used)
    if unused:
        raise SystemExit("rules that match no NetHack tile: %s" % "; ".join(unused))
    return tiles, mapping


# The 2010 release still uses the folder names crawl-ref had before it
# renamed them; the packager's list names files by the newer ones.
OLD_FOLDERS = (("dc-mon/", "mon/"), ("dc-dngn/", "dngn/"), ("dc-misc/", "misc/"))


def rltiles_paths(path):
    """A local sprite path (2010/dc-mon/x.png) as crawl-ref's rltiles/ has
    named it: as is (dc-mon/x.png), and renamed (mon/x.png)."""
    rel = path.split("/", 1)[1]
    out = {rel}
    for old, new in OLD_FOLDERS:
        if rel.startswith(old):
            out.add(new + rel[len(old):])
    return out


def unknown_licence():
    """(file names, rltiles/ paths) the packager could not clear for reuse:
    the flat list of names at the top of TILES_UNDER_UNKNOWN_LICENSE.md,
    and every path under its later headings (taken from NetHack, and each
    artist's tiles "excluded until/if we hear back")."""
    if not os.path.exists(UNKNOWN_LICENCE):
        return None
    with open(UNKNOWN_LICENCE, encoding="utf-8") as f:
        text = f.read()
    names, paths = set(), set()
    for m in re.finditer(r"^\s*- (\S+\.png)\s*$", text, re.M):
        entry = m.group(1)
        if "rltiles/" in entry:
            paths.add(entry.split("rltiles/", 1)[1])
        elif "/" not in entry:
            names.add(entry)
    return names, paths


def licence_denied(path, denied):
    names, paths = denied
    return os.path.basename(path) in names or bool(rltiles_paths(path) & paths)


ADAM7 = ((0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4),
         (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2))


def read_interlaced_rgba(data):
    """(width, height, pixels) of an interlaced 8-bit RGBA PNG, packed as
    pixelscale.read_png packs them. Some of the listed upstream files are
    interlaced, which read_png does not read; None for any other kind."""
    pos, idat, w = 8, b"", None
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        kind, body = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + ln]
        if kind == b"IHDR":
            w, h, bd, ct, _c, _f, interlace = struct.unpack(">IIBBBBB", body)
            if (bd, ct, interlace) != (8, 6, 1):
                return None
        elif kind == b"IDAT":
            idat += body
        pos += 12 + ln
    if w is None:
        return None
    raw, i, px = zlib.decompress(idat), 0, [0] * (w * h)
    for x0, y0, dx, dy in ADAM7:
        pw, ph = (w - x0 + dx - 1) // dx, (h - y0 + dy - 1) // dy
        if pw <= 0 or ph <= 0:
            continue
        stride, prev = pw * 4, bytearray(pw * 4)
        for row in range(ph):
            f, line = raw[i], bytearray(raw[i + 1:i + 1 + stride])
            i += 1 + stride
            for x in range(stride):
                a = line[x - 4] if x >= 4 else 0
                b, c = prev[x], (prev[x - 4] if x >= 4 else 0)
                if f == 1:
                    line[x] = (line[x] + a) & 255
                elif f == 2:
                    line[x] = (line[x] + b) & 255
                elif f == 3:
                    line[x] = (line[x] + (a + b) // 2) & 255
                elif f == 4:
                    pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                    pred = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
                    line[x] = (line[x] + pred) & 255
            prev = line
            for col in range(pw):
                r, g, bl, al = line[col * 4:col * 4 + 4]
                px[(y0 + row * dy) * w + x0 + col * dx] = (r << 24 | g << 16 | bl << 8 | al) if al else 0
    return w, h, px


def digests(full):
    """(pixel digest, file digest) of a PNG: the pixel digest is the same
    for two files that draw the same picture however they are encoded, and
    is None for a PNG neither reader decodes."""
    with open(full, "rb") as f:
        data = f.read()
    try:
        w, h, px = pixelscale.read_png(full)
    except ValueError:
        decoded = read_interlaced_rgba(data)
        if decoded is None:
            return None, hashlib.sha256(data).hexdigest()
        w, h, px = decoded
    pixels = hashlib.sha256(struct.pack(">II", w, h) + struct.pack(">%dI" % len(px), *px))
    return pixels.hexdigest(), hashlib.sha256(data).hexdigest()


def read_excluded():
    """{digest: upstream path} for every upstream sprite the packager could
    not clear, by pixels and by file (tools/tilesets/fetch_dcss.py
    --excluded writes the list). None if the list is missing."""
    if not os.path.exists(EXCLUDED):
        return None
    out = {}
    with open(EXCLUDED, encoding="utf-8") as f:
        for line in f:
            if line.strip() and not line.startswith("#"):
                pixels, data, path = line.split(None, 2)
                if pixels != "-":
                    out[pixels] = path.strip()
                out[data] = path.strip()
    return out


def picture(path):
    """What a sprite looks like, so that two files with the same pixels
    count as one sprite: the releases carry several identical copies under
    different paths. A sprite not fetched yet is known only by its path."""
    full = os.path.join(TILESET, path)
    if not os.path.exists(full):
        return path
    w, h, px = pixelscale.read_png(full)
    return (w, h, tuple(px))


def shared_monster_sprites(tiles, mapping):
    """Groups of different monsters drawn with the same picture: a
    lycanthrope and its animal, say, which NetHack tells apart on the map."""
    by_picture, pictures = OrderedDict(), {}
    for key, name, section, _ in tiles:
        if section == "monsters" and key in mapping:
            path = mapping[key][0]
            if path not in pictures:
                pictures[path] = picture(path)
            group = by_picture.setdefault(pictures[path], OrderedDict())
            group.setdefault(name.rsplit(",", 1)[0], path)
    return [(", ".join(sorted(set(g.values()))), list(g)) for g in by_picture.values() if len(g) > 1]


def sprite_problems(mapping):
    bad, seen = [], {}
    denied = unknown_licence()
    if denied is None:
        bad.append("%s is missing: run tools/tilesets/fetch_dcss.py" % UNKNOWN_LICENCE)
        denied = (set(), set())
    excluded = read_excluded()
    if excluded is None:
        bad.append("%s is missing: run tools/tilesets/fetch_dcss.py --excluded" % EXCLUDED)
        excluded = {}
    for key, frames in mapping.items():
        for path in frames:
            if licence_denied(path, denied):
                bad.append("%s: %s is under an unknown licence" % (key, path))
            if path not in seen:
                full = os.path.join(TILESET, path)
                if not os.path.exists(full):
                    seen[path] = "%s is not in %s: run tools/tilesets/fetch_dcss.py" % (path, TILESET)
                else:
                    w, h, px = pixelscale.read_png(full)
                    if (w, h) != (TILE, TILE):
                        seen[path] = "%s is %dx%d, not %dx%d" % (path, w, h, TILE, TILE)
                    elif not any(px):
                        seen[path] = "%s is blank" % path
                    else:
                        copy = [excluded.get(d) for d in digests(full) if d in excluded]
                        seen[path] = ("%s is a copy of %s, which is under an unknown licence"
                                      % (path, copy[0]) if copy else None)
            if seen[path]:
                bad.append("%s: %s" % (key, seen[path]))
    return bad


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    tiles, mapping = build_map()
    cells = OrderedDict((k, (v[0], 0, 0)) for k, v in mapping.items())
    extra = OrderedDict((k, [(p, 0, 0) for p in v[1:]]) for k, v in mapping.items() if len(v) > 1)
    text, coverage = dl.render(tiles, cells, extra, TILE)
    problems = []
    split, shared = dl.appearance_problems(tiles, cells)
    problems += ["objects that look alike in NetHack get different sprites: %s" % a for a in split]
    problems += ["different monsters share %s: %s" % (p, ", ".join(n))
                 for p, n in shared_monster_sprites(tiles, mapping)]
    if cmd == "build":
        os.makedirs(TILESET, exist_ok=True)
        with open(OUT, "w", encoding="utf-8") as f:
            f.write(text)
    elif cmd == "check":
        problems += sprite_problems(mapping)
        current = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if current != text:
            problems.append("%s is out of date: run tools/tilesets/dcss.py build" % OUT)
    elif cmd == "unmapped":
        for key, name, section, _ in tiles:
            if key not in mapping:
                print("%-8s %s" % (dl.tile_class(name, section), key))
        return 0
    else:
        raise SystemExit("usage: dcss.py build|check|unmapped")
    total = [0, 0]
    print("Dungeon Crawl coverage of NetHack's tiles:")
    for cls, (done, count) in coverage.items():
        total[0] += done
        total[1] += count
        print("  %-8s %4d / %4d  (%3d%%)" % (cls, done, count, 100 * done // count))
    print("  %-8s %4d / %4d  (%3d%%)" % ("all", total[0], total[1], 100 * total[0] // total[1]))
    print("Sprites used: %d; tiles with animation frames: %d"
          % (len({p for v in mapping.values() for p in v}), len(extra)))
    if shared:
        print("Different-looking objects sharing a sprite:")
        for group in shared:
            print("  " + ", ".join(group))
    for p in problems:
        print("ERROR " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
