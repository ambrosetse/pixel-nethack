"""Zaps, explosions, the inside of an engulfer and the other effect tiles
the packs do not draw, in their style (pack_style)."""

import math

from pack_style import PAL, grid, outlined, noise

# Each zap's three colours, dark to light, and each explosion's.
ZAPS = {
    "missile": "uUi", "fire": "roG", "frost": "lLH", "sleep": "uUH", "death": "kPQ",
    "lightning": "gGY", "poison gas": "eEj", "acid": "cvQ",
}
EXPLOSIONS = {
    "dark": "kPU", "noxious": "eEj", "muddy": "nWb", "wet": "tlL", "magical": "uUi",
    "fiery": "roG", "frosty": "lLH",
}
POSITIONS = ["top left", "top center", "top right", "middle left", "middle center",
             "middle right", "bottom left", "bottom center", "bottom right"]
# NetHack's warning levels, white to bright magenta.
WARNINGS = ["S", "R", "r", "r", "U", "i"]
DIGITS = {
    "0": ["SSS", "S.S", "S.S", "S.S", "SSS"], "1": [".S.", "SS.", ".S.", ".S.", "SSS"],
    "2": ["SSS", "..S", "SSS", "S..", "SSS"], "3": ["SSS", "..S", ".SS", "..S", "SSS"],
    "4": ["S.S", "S.S", "SSS", "..S", "..S"], "5": ["SSS", "S..", "SSS", "..S", "SSS"],
}


def draw(b, img_cls):
    def put(key, img, note):
        if key not in b.tiles:
            b.still(key, img, note)
            b.drawn.add(key)

    def blank():
        return img_cls(16, 16)

    def beam(dark, mid, light, direction):
        """A beam across the cell: a light core, a coloured edge, outlined."""
        img = blank()
        for t in range(16):
            for w in (-2, -1, 0, 1, 2):
                if direction == 0:
                    x, y = 8 + w, t
                elif direction == 1:
                    x, y = t, 8 + w
                elif direction == 2:
                    x, y = t + w, t
                else:
                    x, y = 15 - t + w, t
                if 0 <= x < 16 and 0 <= y < 16:
                    if abs(w) == 2:
                        continue
                    img.px[y * 16 + x] = light if w == 0 else mid
        for y in range(16):
            for x in range(16):
                if img.px[y * 16 + x] == mid and (x + y) % 4 == 0:
                    img.px[y * 16 + x] = dark
        return outlined(img)

    for n, (name, cols) in enumerate(ZAPS.items(), 1):
        dark, mid, light = (PAL[c] for c in cols)
        for d in range(4):
            put("%s zap %d %d" % (name, n, d), beam(dark, mid, light, d), "%s beam" % name)

    dig = outlined(grid(["..s.....", "....S..s", ".s..ss..", "...SSs..", "s.ss..S.", "..s..s.."],
                        img_cls))
    put("dig beam", dig, "flying rock chips")
    flash = outlined(grid(["....Y....", ".Y..Y..Y.", "..YHHHY..", "YYHHHHHYY", "..YHHHY..",
                           ".Y..Y..Y.", "....Y...."], img_cls))
    put("flash beam", flash, "flash")
    boom = outlined(grid(["WWWb....", "WbbbW...", ".WW.bW..", "....Wbb.", ".....Wb.",
                          "......W."], img_cls))
    put("boom left", boom, "boomerang")
    put("boom right", boom.mirrored(), "boomerang")
    for i in range(4):
        r = 2 + i
        sh = blank()
        for y in range(16):
            for x in range(16):
                dx, dy = x - 7.5, y - 7.5
                d = math.hypot(dx, dy)
                if abs(d - r * 1.4) < 0.8 and noise(x, y, i) > 0.35:
                    sh.px[y * 16 + x] = PAL["H"] if (x + y + i) % 3 else PAL["L"]
        put("shield%d" % (i + 1), sh, "sparkles")
    cloud = outlined(grid(["....jjj.....", "..jjEEEjj...", ".jEEEEEEEj..", "jEEEEeEEEEj.",
                           "EEEeEEEEEeEE", ".eEEEEEEEEe.", "..eeeEEeee..", ".....ee....."],
                          img_cls))
    put("poison cloud", cloud, "poison cloud")

    # The inside of an engulfer: a ring of flesh around the hero's cell.
    flesh = [PAL["k"], PAL["p"], PAL["r"], PAL["R"]]
    for i, pos in enumerate(POSITIONS):
        if pos == "middle center":
            continue
        cx, cy = i % 3, i // 3
        img = blank()
        for y in range(16):
            for x in range(16):
                gx, gy = cx * 16 + x - 23.5, cy * 16 + y - 23.5
                d = max(abs(gx), abs(gy)) + 0.35 * min(abs(gx), abs(gy))
                if d > 12:
                    ring = min(3, int((d - 12) / 4 + noise(x // 2, y // 2, i) * 0.6))
                    img.px[y * 16 + x] = flesh[3 - ring]
                elif d > 11:
                    img.px[y * 16 + x] = PAL["O"]
        put("swallow " + pos, img, "inside a belly")

    # Explosions: one 48 px blast, cut into nine cells.
    for kind, cols in EXPLOSIONS.items():
        dark, mid, light = (PAL[c] for c in cols)
        for i, pos in enumerate(POSITIONS):
            cx, cy = i % 3, i // 3
            img = blank()
            for y in range(16):
                for x in range(16):
                    gx, gy = cx * 16 + x - 23.5, cy * 16 + y - 23.5
                    a = math.atan2(gy, gx)
                    d = math.hypot(gx, gy) - 2.5 * math.sin(a * 7) \
                        + (noise((cx * 16 + x) // 3, (cy * 16 + y) // 3, 5) - 0.5) * 3
                    if d < 8:
                        c = light
                    elif d < 14:
                        c = mid
                    elif d < 20:
                        c = dark
                    elif d < 21.2:
                        c = PAL["O"]
                    else:
                        continue
                    img.px[y * 16 + x] = c
            put("explosion %s %s" % (kind, pos), img, "%s blast" % kind)

    for level, col in enumerate(WARNINGS):
        digit = grid(DIGITS[str(level)], img_cls, {"S": PAL[col]})
        put("warning %d" % level, outlined(digit), "warning %d" % level)


def draw_other(b, img_cls):
    def put(key, img, note):
        if key not in b.tiles:
            b.still(key, img, note)
            b.drawn.add(key)

    cursor = img_cls(16, 16)
    for t in range(5):
        for x, y in ((t, 0), (0, t), (15 - t, 0), (15, t), (t, 15), (0, 15 - t), (15 - t, 15),
                     (15, 15 - t)):
            cursor.px[y * 16 + x] = PAL["G"]
    put("valid position", cursor, "gold corners")
    dark = img_cls(16, 16, [PAL["O"]] * 256)
    put("unexplored", dark, "darkness")
    put("nothing", dark, "darkness")
