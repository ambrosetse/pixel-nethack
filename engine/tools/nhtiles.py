"""Convert NetHack's tile text files (win/share/*.txt) into one PNG atlas.

Tiles are numbered in file order across the inputs, which is the numbering
NetHack's tilemap gives glyph_info.gm.tileidx, so tile N sits at
(N % columns, N // columns) in the atlas. The background colour
(71, 108, 108) becomes fully transparent so a glyph can be drawn over its
background glyph.

Pure Python (zlib only) so the build needs no image library.

    python3 nhtiles.py out.png out.json monsters.txt objects.txt other.txt
"""

import json
import re
import struct
import sys
import zlib

BACKGROUND = (71, 108, 108)
COLUMNS = 40

_palette_re = re.compile(r"^(\S) = \(\s*(\d+),\s*(\d+),\s*(\d+)\s*\)")
_tile_re = re.compile(r"^# tile (\d+) \((.*)\)")


def parse_tiles(path):
    """Yield (name, rows) for each tile; rows are lists of RGB tuples."""
    palette = {}
    tiles = []
    with open(path, encoding="latin-1") as f:
        lines = f.read().splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        m = _palette_re.match(line)
        if m:
            palette[m.group(1)] = tuple(int(m.group(n)) for n in (2, 3, 4))
            i += 1
            continue
        m = _tile_re.match(line)
        if m:
            name = m.group(2)
            i += 1
            while lines[i].strip() != "{":
                i += 1
            i += 1
            rows = []
            while lines[i].strip() != "}":
                rows.append([palette[c] for c in lines[i].strip()])
                i += 1
            tiles.append((name, rows))
        i += 1
    return tiles


def _png(width, height, rgba_rows):
    raw = b"".join(b"\x00" + bytes(row) for row in rgba_rows)

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def convert(png_path, json_path, txt_paths):
    tiles = []
    for p in txt_paths:
        tiles.extend(parse_tiles(p))
    size = len(tiles[0][1])
    rows_of_tiles = (len(tiles) + COLUMNS - 1) // COLUMNS
    width, height = COLUMNS * size, rows_of_tiles * size
    pixels = [bytearray(width * 4) for _ in range(height)]
    for n, (_, rows) in enumerate(tiles):
        ox, oy = (n % COLUMNS) * size, (n // COLUMNS) * size
        for y, row in enumerate(rows):
            line = pixels[oy + y]
            for x, rgb in enumerate(row):
                a = 0 if rgb == BACKGROUND else 255
                line[(ox + x) * 4:(ox + x) * 4 + 4] = bytes((*rgb, a))
    with open(png_path, "wb") as f:
        f.write(_png(width, height, pixels))
    with open(json_path, "w") as f:
        json.dump({"tile_size": size, "columns": COLUMNS, "count": len(tiles),
                   "names": [name for name, _ in tiles]}, f, indent=0)
        f.write("\n")


if __name__ == "__main__":
    convert(sys.argv[1], sys.argv[2], sys.argv[3:])
