#!/usr/bin/env python3
"""Fetch the Painted UI style's display font: Cinzel, a serif by Natanael
Gama, under the SIL Open Font License 1.1.

    python3 tools/ui/fetch_font.py [--check] [--print-sums]

Downloads the variable font and its licence from the Google Fonts repository
at the commit below, checks both against pinned SHA-256 sums, and writes them
unmodified to godot/assets/fonts/cinzel/ (the font renamed only, since Godot
paths and the export filter do not take brackets well). --check compares the
committed files with the pinned sums without downloading; --print-sums
downloads and prints the sums, for moving the pin to a new commit.
"""

import hashlib
import os
import sys
import urllib.request

COMMIT = "c64935d1d8d5d77cdc359e99f57ee2252e6ce07d"
URL = "https://raw.githubusercontent.com/google/fonts/%s/ofl/cinzel/%s"
# (upstream name, committed name, SHA-256)
FILES = [
    ("Cinzel%5Bwght%5D.ttf", "Cinzel-Variable.ttf",
     "f4d83d34d1f6c741193e4acf4b3dff9531e5a67b6aa65228d00a7db72a4e0f34"),
    ("OFL.txt", "OFL.txt", "f2b3029aba64c378bf0963b62945eee15e564fe4330b934c8f2eb058282b5e83"),
]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "godot", "assets", "fonts", "cinzel"))


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def fetch(name):
    with urllib.request.urlopen(URL % (COMMIT, name), timeout=60) as r:
        return r.read()


def main(argv):
    if "--print-sums" in argv:
        for upstream, local, _ in FILES:
            print(local, sha256(fetch(upstream)))
        return 0
    check = "--check" in argv
    bad = 0
    for upstream, local, want in FILES:
        path = os.path.join(OUT_DIR, local)
        if check:
            have = sha256(open(path, "rb").read()) if os.path.exists(path) else "missing"
            if have != want:
                print("%s: %s, want %s" % (local, have, want))
                bad += 1
            continue
        data = fetch(upstream)
        if sha256(data) != want:
            print("%s: upstream SHA-256 %s, want %s" % (upstream, sha256(data), want))
            return 1
        os.makedirs(OUT_DIR, exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)
        print("wrote", path)
    if check:
        print("font: %s" % ("ok" if not bad else "%d file(s) differ" % bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
