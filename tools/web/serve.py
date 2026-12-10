#!/usr/bin/env python3
"""Serve a web export locally with the headers its threads need.

The threaded web build uses SharedArrayBuffer, which browsers only allow on a
cross-origin isolated page: every response carries
Cross-Origin-Opener-Policy: same-origin and
Cross-Origin-Embedder-Policy: require-corp.

    tools/web/serve.py export/web            # http://127.0.0.1:8060/
    tools/web/serve.py export/web --port 9000 --host 0.0.0.0
"""

import argparse
import functools
import http.server
import sys


class IsolatedHandler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".wasm": "application/wasm",
        ".js": "application/javascript",
        ".pck": "application/octet-stream",
    }

    def end_headers(self):
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", help="the export directory, with index.html")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8060)
    args = ap.parse_args()
    handler = functools.partial(IsolatedHandler, directory=args.root)
    with http.server.ThreadingHTTPServer((args.host, args.port), handler) as httpd:
        print("serving %s at http://%s:%d/" % (args.root, args.host, args.port), flush=True)
        httpd.serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
