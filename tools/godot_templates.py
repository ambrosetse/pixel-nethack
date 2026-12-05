#!/usr/bin/env python3
"""Install Godot export templates from a release's .tpz without downloading
all of it.

The .tpz is a zip of every platform's templates (over 1 GB). This reads its
central directory and the chosen members with HTTP range requests, so a
build that exports one or two platforms fetches only their templates.

    tools/godot_templates.py --list
    tools/godot_templates.py --dest DIR linux_release.x86_64 version.txt
"""

import argparse
import io
import os
import shutil
import sys
import urllib.error
import urllib.request
import zipfile

DEFAULT_URL = ("https://github.com/godotengine/godot/releases/download/"
               "4.7.2-stable/Godot_v4.7.2-stable_export_templates.tpz")


class RangeFile(io.RawIOBase):
    """A read-only, seekable view of a remote file, read by HTTP ranges."""

    def __init__(self, url):
        self.origin = url
        self.pos = 0
        self._resolve()

    def _resolve(self):
        # Release downloads redirect to a short-lived signed URL.
        req = urllib.request.Request(self.origin, method="HEAD")
        with urllib.request.urlopen(req) as r:
            self.url = r.geturl()
            self.size = int(r.headers["Content-Length"])

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, offset, whence=io.SEEK_SET):
        base = {io.SEEK_SET: 0, io.SEEK_CUR: self.pos, io.SEEK_END: self.size}[whence]
        self.pos = base + offset
        return self.pos

    def readinto(self, buf):
        if self.pos >= self.size:
            return 0
        end = min(self.pos + len(buf), self.size) - 1
        for attempt in range(3):
            req = urllib.request.Request(self.url, headers={"Range": "bytes=%d-%d" % (self.pos, end)})
            try:
                with urllib.request.urlopen(req) as r:
                    data = r.read()
                break
            except urllib.error.HTTPError:
                if attempt == 2:
                    raise
                self._resolve()  # the signed URL expired
        n = len(data)
        buf[:n] = data
        self.pos += n
        return n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", default=DEFAULT_URL)
    ap.add_argument("--dest", help="export templates directory, e.g. "
                    "~/.local/share/godot/export_templates/4.7.2.stable")
    ap.add_argument("--list", action="store_true", help="list the templates in the .tpz")
    ap.add_argument("names", nargs="*", help="template file names, e.g. linux_release.x86_64")
    args = ap.parse_args()

    remote = io.BufferedReader(RangeFile(args.url), buffer_size=8 << 20)
    with zipfile.ZipFile(remote) as z:
        members = {os.path.basename(i.filename): i for i in z.infolist() if not i.is_dir()}
        if args.list:
            for name, info in sorted(members.items()):
                print("%12d  %s" % (info.file_size, name))
            return 0
        if not args.dest or not args.names:
            ap.error("give --dest and at least one template name, or --list")
        os.makedirs(args.dest, exist_ok=True)
        for name in args.names:
            if name not in members:
                sys.exit("not in the templates archive: " + name)
            out = os.path.join(args.dest, name)
            print("extracting", name, "->", out, flush=True)
            with z.open(members[name]) as src, open(out, "wb") as dst:
                shutil.copyfileobj(src, dst, 8 << 20)
            if not name.endswith((".zip", ".apk", ".txt")):
                os.chmod(out, 0o755)
    return 0


if __name__ == "__main__":
    sys.exit(main())
