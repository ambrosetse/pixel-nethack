#!/usr/bin/env python3
"""Checks that an exported build carries the translated data files: every
file the build stages under nethack/dat/i18n/<locale>/ (i18n_dat), present
and not empty. Also the tiles: NetHack's atlas and its upscaled copies,
and every tileset's map.json and each sheet it names (frame sheets and the
built DawnLike HD sheets included). And the files the Painted UI style
reads at run time: its art's margins and the art's and font's licences.

    python3 -I tools/check_export.py export/linux/PixelNethack.pck
    python3 -I tools/check_export.py export/android/PixelNethack.apk

A .pck is read from its directory (Godot 4 pack format 2 to 4, unencrypted);
an .apk is a zip with the project's files under assets/.
"""

import glob
import json
import os
import posixpath
import struct
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import i18n_dat  # noqa: E402

PCK_RESERVED_BYTES = 16 * 4
GODOT = os.path.join(HERE, "..", "godot")
NETHACK_TILES = ["nethack/tiles.png", "nethack/tiles.json", "nethack/tiles_x2.png", "nethack/tiles_x3.png"]
UI_FILES = ["assets/ui/painted/painted.json", "assets/ui/painted/LICENSE.txt", "nethack/licenses/cinzel.txt"]


def tileset_files():
    """Every file the tilesets need at run time, as res paths."""
    out = list(NETHACK_TILES)
    for path in sorted(glob.glob(os.path.join(GODOT, "tilesets", "*", "map.json"))):
        folder = os.path.relpath(os.path.dirname(path), GODOT).replace(os.sep, "/")
        out.append(folder + "/map.json")
        with open(path, encoding="utf-8") as f:
            out += [posixpath.normpath(folder + "/" + s) for s in json.load(f)["sheets"]]
    return list(dict.fromkeys(out))


def pck_files(path):
    """{res path: size} from a Godot pack file."""
    with open(path, "rb") as f:
        magic, version = struct.unpack("<4sI", f.read(8))
        if magic != b"GDPC" or version not in (2, 3, 4):
            raise ValueError("%s: not a Godot 4 pack (%r, version %d)" % (path, magic, version))
        _major, _minor, _patch = struct.unpack("<III", f.read(12))
        flags, _file_base = struct.unpack("<IQ", f.read(12))
        if flags & 1:
            raise ValueError("%s: the directory is encrypted" % path)
        if version >= 3:
            (dir_offset,) = struct.unpack("<Q", f.read(8))
            f.seek(dir_offset)
        else:
            _reserved = f.read(PCK_RESERVED_BYTES)
        (count,) = struct.unpack("<I", f.read(4))
        files = {}
        for _ in range(count):
            (n,) = struct.unpack("<I", f.read(4))
            name = f.read(n).rstrip(b"\0").decode("utf-8")
            _offset, size = struct.unpack("<QQ", f.read(16))
            _md5, _flags = struct.unpack("<16sI", f.read(20))
            files[name.removeprefix("res://")] = size
        return files


def apk_files(path):
    with zipfile.ZipFile(path) as z:
        return {i.filename.removeprefix("assets/"): i.file_size
                for i in z.infolist() if i.filename.startswith("assets/")}


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip())
        return 2
    path = argv[1]
    files = apk_files(path) if path.endswith(".apk") else pck_files(path)
    problems = []
    found = 0
    for loc in i18n_dat.LOCALES:
        for name in ["manifest.txt"] + i18n_dat.staged_names(loc):
            res = "nethack/dat/i18n/%s/%s" % (loc, name)
            size = files.get(res)
            if size is None:
                problems.append("missing: " + res)
            elif size == 0:
                problems.append("empty: " + res)
            else:
                found += 1
    tiles = 0
    for res in tileset_files() + UI_FILES:
        size = files.get(res)
        if size is None:
            problems.append("missing: " + res)
        elif size == 0:
            problems.append("empty: " + res)
        else:
            tiles += 1
    print("%s: %d files, %d translated data files, %d tileset and UI files" % (path, len(files), found, tiles))
    for p in problems:
        print("  " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
