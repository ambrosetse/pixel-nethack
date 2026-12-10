#!/usr/bin/env python3
"""Build the bundled CJK font: Noto Sans CJK, cut down to the characters the
translations use.

    uv run --with fonttools==4.69.1 python3 tools/subset_cjk_font.py [--check]

Downloads NotoSansCJKsc-Regular.otf and its licence from the noto-cjk release
tag below, checks both against pinned SHA-256 sums, and writes
godot/assets/fonts/NotoSansCJK-Regular-subset.otf with every character of
godot/locale/*.po, godot/locale/core_text.json, i18n/dat and
the string literals of godot/scripts, plus CJK punctuation, full-width forms and
kana. One "SC" font carries Han, Hangul and kana, so it renders zh_TW, zh_CN,
ko and ja (Han characters in their Simplified Chinese shapes). Run it after
the catalogues gain characters; --check only reports which characters the
committed font lacks, and exits 1 if any (the headless tests check the same
with Godot).

Licence: SIL Open Font License 1.1, copied beside the font as OFL.txt.
"""

import glob
import hashlib
import io
import json
import os
import re
import sys
import urllib.request

TAG = "Sans2.004"
URL = "https://raw.githubusercontent.com/notofonts/noto-cjk/%s/%s" % (TAG, "%s")
SOURCE = ("Sans/OTF/SimplifiedChinese/NotoSansCJKsc-Regular.otf",
          "2c76254f6fc379fddfce0a7e84fb5385bb135d3e399294f6eeb6680d0365b74b")
LICENCE = ("LICENSE", "6a73f9541c2de74158c0e7cf6b0a58ef774f5a780bf191f2d7ec9cc53efe2bf2")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT_DIR = os.path.join(ROOT, "godot", "assets", "fonts")
OUT = os.path.join(OUT_DIR, "NotoSansCJK-Regular-subset.otf")
# Always kept: CJK symbols and punctuation, hiragana, katakana, half- and
# full-width forms, so a new translation's punctuation never shows as boxes.
RANGES = [(0x3000, 0x30FF), (0xFF00, 0xFFEF)]
LITERAL_RE = re.compile(r'"((?:[^"\\]|\\.)*)"')


def fetch(path, sha256):
    with urllib.request.urlopen(URL % path, timeout=300) as resp:
        data = resp.read()
    got = hashlib.sha256(data).hexdigest()
    if got != sha256:
        raise SystemExit("%s: SHA-256 %s, expected %s" % (path, got, sha256))
    return data


def used_characters():
    """Every non-ASCII character the translations can show."""
    texts = []
    paths = (glob.glob(os.path.join(ROOT, "godot", "locale", "*.po"))
             + [os.path.join(ROOT, "godot", "locale", "core_text.json"),
                os.path.join(ROOT, "godot", "scripts", "i18n", "language.gd")]
             + glob.glob(os.path.join(ROOT, "i18n", "dat", "*", "*")))
    for path in sorted(paths):
        with open(path, encoding="utf-8") as f:
            text = f.read()
        if path.endswith(".json"):
            text = "\n".join("\n".join(row) for row in json.loads(text)["rows"])
        texts.append(text)
    # String literals of the scripts: what they show without a catalogue.
    for path in sorted(glob.glob(os.path.join(ROOT, "godot", "scripts", "**", "*.gd"), recursive=True)):
        with open(path, encoding="utf-8") as f:
            for line in f:
                code = line if not line.lstrip().startswith("#") else ""
                texts.extend(LITERAL_RE.findall(code))
    chars = {ord(c) for c in "".join(texts) if ord(c) > 0x7E}
    for lo, hi in RANGES:
        chars.update(range(lo, hi + 1))
    return chars | set(range(0x20, 0x7F))


def missing(font_path, chars):
    from fontTools.ttLib import TTFont
    cmap = TTFont(font_path).getBestCmap()
    return sorted(c for c in chars if c not in cmap)


def main(argv):
    chars = used_characters()
    if "--check" in argv:
        lacking = [c for c in missing(OUT, chars) if c > 0x7E and not any(lo <= c <= hi for lo, hi in RANGES)]
        for c in lacking:
            print("missing U+%04X %s" % (c, chr(c)))
        return 1 if lacking else 0
    from fontTools import subset
    data = fetch(*SOURCE)
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "OFL.txt"), "wb") as f:
        f.write(fetch(*LICENCE))
    options = subset.Options()
    options.layout_features = ["*"]
    options.name_IDs = ["*"]
    options.name_languages = ["*"]
    options.notdef_outline = True
    options.drop_tables += ["DSIG"]
    font = subset.load_font(io.BytesIO(data), options)
    sub = subset.Subsetter(options)
    sub.populate(unicodes=chars)
    sub.subset(font)
    subset.save_font(font, OUT, options)
    print("%d characters requested -> %s (%d bytes, from %d)"
          % (len(chars), os.path.relpath(OUT, ROOT), os.path.getsize(OUT), len(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
