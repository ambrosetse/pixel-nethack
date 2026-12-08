#!/usr/bin/env python3
"""Fetch the Dungeon Crawl tiles the Dungeon Crawl tileset uses, at a pinned
commit, and check them against the SHA-256 sums in
godot/tilesets/dcss/SOURCE.txt.

The sprites are committed, so a build never needs this. It exists so that
anyone can confirm the committed files are the published ones, unmodified,
and so that the committed set follows the map:

    tools/tilesets/fetch_dcss.py --check   # download, compare, write nothing
    tools/tilesets/fetch_dcss.py           # fetch what map.json names, pin it,
                                           # and remove sprites it no longer names
    tools/tilesets/fetch_dcss.py --index   # rewrite tools/tilesets/dcss_files.txt
    tools/tilesets/fetch_dcss.py --excluded
        # rewrite tools/tilesets/dcss_excluded.txt: the pixel and file
        # digests of every upstream sprite the packager could not clear,
        # so dcss.py check also refuses a copy of one under another name

Source: the Dungeon Crawl Stone Soup tiles as packaged by
https://github.com/crawl/tiles, which releases them under CC0 1.0 (see
godot/tilesets/dcss/README.txt). Local paths start with the release they
come from: "2015/" is releases/Nov-2015/ and "2010/" is
releases/Ancient/Oct-5-2010/ in that repository. The project's own notes
(README.md, ARTISTS.md, TILES_UNDER_UNKNOWN_LICENSE.md) and the 2010
release's LICENSE.txt and README.txt are pinned with the sprites.
"""

import argparse
import hashlib
import json
import os
import sys
import tempfile
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DEST = os.path.join(ROOT, "godot", "tilesets", "dcss")
SOURCE = os.path.join(DEST, "SOURCE.txt")
MAP = os.path.join(DEST, "map.json")
INDEX = os.path.join(HERE, "dcss_files.txt")
REPO = "crawl/tiles"
COMMIT = "a6ea1655db5c044829d9eea19a232fa6fcac87b0"
# Local prefix -> path in the upstream repository.
RELEASES = {"2015/": "releases/Nov-2015/", "2010/": "releases/Ancient/Oct-5-2010/"}
NOTES = {
    "README.md": "README.md",
    "ARTISTS.md": "ARTISTS.md",
    "TILES_UNDER_UNKNOWN_LICENSE.md": "TILES_UNDER_UNKNOWN_LICENSE.md",
    "2010/LICENSE.txt": "releases/Ancient/Oct-5-2010/LICENSE.txt",
    "2010/README.txt": "releases/Ancient/Oct-5-2010/README.txt",
}
# Folders whose sprites are offered to the map: not the player doll
# parts (but the cats and the dragon and other forms), the interface or
# the spell icons.
INDEXED = ("mon/", "dc-mon/", "item/", "dngn/", "dc-dngn/", "effect/", "misc/", "dc-misc/",
           "UNUSED/monsters/", "UNUSED/features/", "UNUSED/other/", "UNUSED/food/",
           "UNUSED/armour/", "UNUSED/weapons/", "UNUSED/potions/", "UNUSED/rings/", "UNUSED/books/",
           "player/felids/", "player/transform/")


def upstream(local):
    if local in NOTES:
        return NOTES[local]
    for prefix, path in RELEASES.items():
        if local.startswith(prefix):
            return path + local[len(prefix):]
    raise SystemExit("%s: not under any of %s" % (local, ", ".join(RELEASES)))


def read_source():
    commit, sums = None, {}
    if not os.path.exists(SOURCE):
        return COMMIT, sums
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
        f.write("# Dungeon Crawl Stone Soup tiles, CC0 1.0, as packaged by https://github.com/%s\n" % REPO)
        f.write("# Unmodified copies from https://github.com/%s/tree/%s\n" % (REPO, commit))
        f.write("# 2015/ is releases/Nov-2015/, 2010/ is releases/Ancient/Oct-5-2010/.\n")
        f.write("# Check with tools/tilesets/fetch_dcss.py --check\n")
        f.write("commit %s\n" % commit)
        for path in sorted(sums):
            f.write("%s  %s\n" % (sums[path], path))


def download(commit, local):
    url = "https://raw.githubusercontent.com/%s/%s/%s" % (REPO, commit, urllib.parse.quote(upstream(local)))
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read()


def wanted():
    """The files the tileset needs: every sheet map.json names, and the notes."""
    with open(MAP, encoding="utf-8") as f:
        return set(json.load(f)["sheets"]) | set(NOTES)


def upstream_sprites(commit):
    """Every PNG in the two releases, by local path."""
    url = "https://api.github.com/repos/%s/git/trees/%s?recursive=1" % (REPO, commit)
    with urllib.request.urlopen(url, timeout=60) as r:
        tree = json.load(r)
    if tree.get("truncated"):
        raise SystemExit("the tree listing came back truncated")
    out = []
    for item in tree["tree"]:
        if item["type"] != "blob" or not item["path"].endswith(".png"):
            continue
        for prefix, path in RELEASES.items():
            if item["path"].startswith(path):
                out.append(prefix + item["path"][len(path):])
    return out


def write_excluded(commit):
    sys.path.insert(0, HERE)
    import dcss
    denied = dcss.unknown_licence()
    if denied is None:
        raise SystemExit("%s is missing: run fetch_dcss.py first" % dcss.UNKNOWN_LICENCE)
    paths = [p for p in upstream_sprites(commit) if dcss.licence_denied(p, denied)]
    lines = []
    with tempfile.TemporaryDirectory() as tmp:
        for path in sorted(paths):
            full = os.path.join(tmp, "sprite.png")
            with open(full, "wb") as f:
                f.write(download(commit, path))
            pixels, data = dcss.digests(full)
            lines.append("%s %s %s" % (pixels or "-", data, path))
    with open(dcss.EXCLUDED, "w", encoding="utf-8") as f:
        f.write("# Pixel and file SHA-256 of every sprite of https://github.com/%s at %s\n" % (REPO, commit))
        f.write("# that TILES_UNDER_UNKNOWN_LICENSE.md excludes (\"-\": not decodable).\n")
        f.write("# Written by tools/tilesets/fetch_dcss.py --excluded; read by dcss.py check.\n")
        f.write("\n".join(lines) + "\n")
    print("pinned %d excluded sprites" % len(lines))


def write_index(commit):
    out = [p for p in upstream_sprites(commit) if p.split("/", 1)[1].startswith(INDEXED)]
    with open(INDEX, "w", encoding="utf-8") as f:
        f.write("# Every sprite of https://github.com/%s at %s that the map may use.\n" % (REPO, commit))
        f.write("# Written by tools/tilesets/fetch_dcss.py --index; read by dcss.py.\n")
        f.write("\n".join(sorted(out)) + "\n")
    print("indexed %d sprites" % len(out))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="compare only; write nothing")
    ap.add_argument("--index", action="store_true", help="rewrite the list of upstream sprites")
    ap.add_argument("--excluded", action="store_true",
                    help="rewrite the digests of the sprites under an unknown licence")
    args = ap.parse_args()
    commit, sums = read_source()
    if args.index:
        write_index(commit)
        return 0
    if args.excluded:
        write_excluded(commit)
        return 0
    need = wanted()
    bad = 0
    if args.check:
        for path in sorted(need - set(sums)):
            print("UNPINNED %s (map.json names it; run fetch_dcss.py)" % path)
            bad += 1
        for path in sorted(set(sums) - need):
            print("UNUSED   %s (pinned but map.json does not name it; run fetch_dcss.py)" % path)
            bad += 1
    for path in sorted(need):
        local = os.path.join(DEST, path)
        if not args.check and path in sums and os.path.exists(local):
            with open(local, "rb") as f:
                if hashlib.sha256(f.read()).hexdigest() == sums[path]:
                    continue
        data = download(commit, path)
        digest = hashlib.sha256(data).hexdigest()
        if path in sums and digest != sums[path]:
            print("MISMATCH %s: published %s, pinned %s" % (path, digest, sums[path]))
            bad += 1
            continue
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
            continue
        sums[path] = digest
        os.makedirs(os.path.dirname(local), exist_ok=True)
        with open(local, "wb") as f:
            f.write(data)
        print("fetched  %s" % path)
    if args.check:
        print("%d files checked" % len(need))
        return 1 if bad else 0
    for path in sorted(set(sums) - need):
        del sums[path]
        for name in (path, path + ".import"):
            full = os.path.join(DEST, name)
            if os.path.exists(full):
                os.remove(full)
        print("removed  %s" % path)
    # Imported with "keep", so the sprites ship as they are and
    # MapTileset reads them as plain PNG bytes.
    for path in need:
        if path.endswith(".png"):
            imp = os.path.join(DEST, path + ".import")
            if not os.path.exists(imp):
                with open(imp, "w", encoding="utf-8") as f:
                    f.write('[remap]\n\nimporter="keep"\n')
    for folder, dirs, files in os.walk(DEST, topdown=False):
        if folder != DEST and not os.listdir(folder):
            os.rmdir(folder)
    write_source(commit, sums)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
