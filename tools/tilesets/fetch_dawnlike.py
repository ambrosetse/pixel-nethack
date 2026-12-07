#!/usr/bin/env python3
"""Fetch the DawnLike sheets the DawnLike tileset uses, at a pinned commit,
and check them against the SHA-256 sums in godot/tilesets/dawnlike/SOURCE.txt.

The sheets are committed, so a build never needs this. It exists so that
anyone can confirm the committed files are the published ones, unmodified:

    tools/tilesets/fetch_dawnlike.py --check      # download, compare, write nothing
    tools/tilesets/fetch_dawnlike.py              # download into the tileset folder
    tools/tilesets/fetch_dawnlike.py --pin A.png  # add a sheet and record its sum

Source: DawnLike v1.81 by DragonDePlatino and DawnBringer, as distributed
unmodified in the `original/DawnLike_181` folder of
https://github.com/tommyettinger/DawnLikeAtlas (licence CC BY 4.0).
"""

import argparse
import hashlib
import os
import sys
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEST = os.path.join(ROOT, "godot", "tilesets", "dawnlike")
SOURCE = os.path.join(DEST, "SOURCE.txt")
REPO = "tommyettinger/DawnLikeAtlas"
FOLDER = "original/DawnLike_181"


def read_source():
    commit, sums = None, {}
    with open(SOURCE, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("commit "):
                commit = line.split()[1]
            else:
                digest, path = line.split(None, 1)
                sums[path] = digest
    return commit, sums


def write_source(commit, sums):
    with open(SOURCE, "w", encoding="utf-8") as f:
        f.write("# DawnLike v1.81 (DragonDePlatino, DawnBringer), CC BY 4.0.\n")
        f.write("# Unmodified copies of https://github.com/%s/tree/%s/%s\n" % (REPO, commit, FOLDER))
        f.write("# Check with tools/tilesets/fetch_dawnlike.py --check\n")
        f.write("commit %s\n" % commit)
        for path in sorted(sums):
            f.write("%s  %s\n" % (sums[path], path))


def download(commit, path):
    url = "https://raw.githubusercontent.com/%s/%s/%s/%s" % (
        REPO, commit, FOLDER, urllib.parse.quote(path))
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="compare only; write nothing")
    ap.add_argument("--pin", nargs="*", default=[], help="sheets to add, e.g. Items/Ring.png")
    args = ap.parse_args()
    commit, sums = read_source()
    bad = 0
    for path in sorted(set(sums) | set(args.pin)):
        data = download(commit, path)
        digest = hashlib.sha256(data).hexdigest()
        if path in sums and digest != sums[path]:
            print("MISMATCH %s: published %s, pinned %s" % (path, digest, sums[path]))
            bad += 1
            continue
        sums[path] = digest
        local = os.path.join(DEST, path)
        if args.check:
            if not os.path.exists(local):
                print("missing  %s" % path)
                bad += 1
                continue
            with open(local, "rb") as f:
                if hashlib.sha256(f.read()).hexdigest() != digest:
                    print("CHANGED  %s (committed copy differs from the published one)" % path)
                    bad += 1
                    continue
            print("ok       %s" % path)
        else:
            os.makedirs(os.path.dirname(local), exist_ok=True)
            with open(local, "wb") as f:
                f.write(data)
            print("fetched  %s" % path)
    if not args.check and args.pin:
        write_source(commit, sums)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
