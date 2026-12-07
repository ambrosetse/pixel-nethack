#!/usr/bin/env python3
"""Checks that an exported build carries the translated data files: every
file the build stages under nethack/dat/i18n/<locale>/ (i18n_dat), present
and not empty.

    python3 -I tools/check_export.py export/linux/PixelNethack.pck
    python3 -I tools/check_export.py export/android/PixelNethack.apk

A .pck is read from its directory (Godot 4 pack format 2 to 4, unencrypted);
an .apk is a zip with the project's files under assets/.
"""

import os
import struct
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import i18n_dat  # noqa: E402


def pck_files(path):
    """{res path: size} from a Godot pack file."""
    with open(path, "rb") as f:
        magic, version = struct.unpack("<4sI", f.read(8))
        if magic != b"GDPC" or version not in (2, 3, 4):
            raise ValueError("%s: not a Godot 4 pack (%r, version %d)" % (path, magic, version))
        f.read(12)  # engine major, minor, patch
        flags, _file_base = struct.unpack("<IQ", f.read(12))
        if flags & 1:
            raise ValueError("%s: the directory is encrypted" % path)
        if version >= 3:
            (dir_offset,) = struct.unpack("<Q", f.read(8))
            f.seek(dir_offset)
        else:
            f.read(16 * 4)  # reserved
        (count,) = struct.unpack("<I", f.read(4))
        files = {}
        for _ in range(count):
            (n,) = struct.unpack("<I", f.read(4))
            name = f.read(n).rstrip(b"\0").decode("utf-8")
            _offset, size = struct.unpack("<QQ", f.read(16))
            f.read(16 + 4)  # md5, flags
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
    print("%s: %d files, %d translated data files" % (path, len(files), found))
    for p in problems:
        print("  " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
