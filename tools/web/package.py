#!/usr/bin/env python3
"""Package a web export as PixelNethack-<version>-web.zip for itch.io.

itch.io's "HTML" upload wants index.html at the root of the zip. The export
directory must hold the whole "Web" export: index.html, index.js,
index.wasm, index.side.wasm, index.pck and the extension's side module
(the NetHack core is inside the .pck).

    tools/web/package.py export/web v0.9.0 --notices notices --out dist
"""

import argparse
import os
import sys
import zipfile

REQUIRED = ["index.html", "index.js", "index.wasm", "index.side.wasm", "index.pck"]
SIDE_MODULES = ["libpixelnethack.web."]


def package(export_dir, version, out_dir, notices=None):
    names = sorted(os.listdir(export_dir))
    missing = [n for n in REQUIRED if n not in names]
    missing += [p + "*.wasm" for p in SIDE_MODULES
                if not any(n.startswith(p) and n.endswith(".wasm") for n in names)]
    if missing:
        raise SystemExit("not a complete web export, missing: " + ", ".join(missing))
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "PixelNethack-%s-web.zip" % version)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for n in names:
            path = os.path.join(export_dir, n)
            if os.path.isfile(path):
                z.write(path, n)
        if notices:
            for n in sorted(os.listdir(notices)):
                z.write(os.path.join(notices, n), n)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("export_dir")
    ap.add_argument("version")
    ap.add_argument("--out", default="dist")
    ap.add_argument("--notices", help="directory of licence files to add at the root")
    args = ap.parse_args()
    print(package(args.export_dir, args.version, args.out, args.notices))
    return 0


if __name__ == "__main__":
    sys.exit(main())
