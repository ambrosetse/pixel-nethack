"""Terrain, dungeon features and traps the packs do not draw, in their
style (pack_style). Walls of other places are the packs' own wall pieces
retoned; the rest is drawn here."""

from pack_style import PAL, grid, outlined, retoned, noise

# The other places' walls: hue, saturation and lift of the pack's walls.
WALL_STYLES = {
    "mines": (28, 0.42, 1.05),       # earth and rock
    "gehennom": (356, 0.62, 1.08),  # hot red stone
    "knox": (40, 0.10, 1.15),       # pale dressed stone
    "sokoban": (215, 0.38, 1.05),   # blue puzzle stone
}

# An altar's cloth, by alignment: dark, light.
ALTAR_CLOTH = {"unaligned": "cv", "chaotic": "rR", "neutral": "sS", "lawful": "gG", "other": "uU"}


def draw(b, pk, floors, corridors, img_cls):
    def put(key, img, note):
        if key not in b.tiles:
            b.still(key, img, note)
            b.drawn.add(key)

    def frames(key, imgs, ms, note):
        if key not in b.tiles:
            b.animated(key, imgs, ms, note)
            b.drawn.add(key)

    floor = floors[0]

    def g(rows, pal=None):
        return grid(rows, img_cls, pal)

    def og(rows, pal=None):
        return outlined(grid(rows, img_cls, pal))

    def on_floor(img):
        return floor.over(img)

    # Walls of the other places: the main walls' pieces, retoned.
    horizontal = [pk.cell(c, 0) for c in (1, 2, 3, 4)]
    vertical = [pk.vertical(r) for r in (1, 2, 3)]
    pieces = {"horizontal": horizontal[0], "vertical": vertical[0],
              "tlcorn": pk.corner(True, True), "trcorn": pk.corner(False, True),
              "blcorn": pk.corner(True, False), "brcorn": pk.corner(False, False),
              "tdwall": horizontal[0], "tuwall": horizontal[0], "cross wall": horizontal[0],
              "tlwall": vertical[0], "trwall": vertical[0]}
    for place, (hue, sat, lift) in WALL_STYLES.items():
        for part, img in pieces.items():
            key = "%s walls %s" % (place, part)
            if key in b.tiles:
                continue
            put(key, retoned(img, hue, sat, lift), "%s wall, the pack's retoned" % place)
            if part in ("horizontal", "vertical"):
                more = horizontal[1:] if part == "horizontal" else vertical[1:]
                b.variants[key] = [b.cell(retoned(i, hue, sat, lift)) for i in more]

    # Solid rock: the void with a few chips.
    rock = img_cls(16, 16, [pk.void] * 256)
    for y in range(16):
        for x in range(16):
            if noise(x, y, 7) > 0.93:
                rock.px[y * 16 + x] = PAL["k"]
    put("stone", rock, "solid rock")

    bars = og(["s.s.s.s.s.s", "S.S.S.S.S.S", "SsSsSsSsSsS", "S.S.S.S.S.S", "S.S.S.S.S.S",
               "S.S.S.S.S.S", "S.S.S.S.S.S", "S.S.S.S.S.S", "SsSsSsSsSsS", "S.S.S.S.S.S",
               "s.s.s.s.s.s", "s.s.s.s.s.s"])
    put("iron bars", on_floor(bars), "iron bars")

    tree = og(["....EEEE....", "..EEjjEEEE..", ".EjjEEEEEEE.", ".EjEEEEeEEE.", "EEEEEEEEEEee",
               "EEEEeEEEEEee", ".eEEEEEEeee.", "..eeeWbeee..", ".....Wb.....", ".....Wb.....",
               "....wWbw....", "...ww..ww..."])
    put("tree", on_floor(tree), "tree")

    def engraving(base):
        img = img_cls(16, 16, base.px)
        for x, y in ((3, 5), (4, 5), (5, 6), (7, 5), (8, 5), (8, 6), (10, 5), (11, 6), (12, 5),
                     (4, 9), (5, 9), (6, 9), (8, 10), (9, 9), (10, 9), (11, 10)):
            img.px[y * 16 + x] = PAL["P"]
        return img
    put("engraving in a room", engraving(floor), "scratched floor")
    put("engraving in a corridor", engraving(corridors[0]), "scratched floor")

    # Ladders and the branch stairs: the pack's ladder, the branch ones
    # marked with a gold ring.
    ladder = pk.cell(9, 3)
    hole = pk.cell(8, 7)
    up = on_floor(ladder)
    down = hole.over(ladder.crop(0, 0, 16, 7), 0, 9)
    put("ladder up", up, "ladder")
    put("ladder down", down, "ladder into a hole")
    ring = og(["GGG", "G.G", "GGG"])
    put("branch staircase up", up.over(ring, 5, -5), "ladder, marked")
    put("branch staircase down", down.over(ring, 5, -5), "ladder into a hole, marked")
    put("branch ladder up", up.over(ring, 5, -5), "ladder, marked")
    put("branch ladder down", down.over(ring, 5, -5), "ladder into a hole, marked")

    for side, (dark, light) in ALTAR_CLOTH.items():
        altar = og(["............", "..X......X..", "..Y......Y..",
                    "XXXXXXXXXXXX", "xxXXXXXXXXxx", "SSxxxxxxxxss", "SSSSSSSSSSss",
                    ".SsssssssSs.", ".Ss.ssss.Ss.", ".Ss.ssss.Ss.", "SSSSSSSSSSss",
                    "ssssssssssss"],
                   {"X": PAL[light], "x": PAL[dark]})
        put("%s altar" % side, on_floor(altar), "%s altar" % side)

    grave = og(["...SSSS...", "..SSSSSs..", "..SS.SSs..", "..S...Ss..", "..SS.SSs..",
                "..SSSSSs..", "..SSSSSs..", "..sssssss.", ".wWWWWWWw.", "wWbWWWbWWw",
                "wwwwwwwwww"])
    put("grave", on_floor(grave), "headstone")

    throne = og(["..g....g..", ".gGg..gGg.", ".gGGGGGGg.", ".gGrrrrGg.", ".gGrRRrGg.",
                 ".gGrRRrGg.", ".gGrrrrGg.", "gGGGGGGGGg", "gGrrrrrrGg", "gGgggggggg",
                 ".gg....gg.", ".gg....gg."])
    put("throne", on_floor(throne), "throne")

    sink = og(["....ss......", "....sS......", "...sSSs.....", "....s.......",
               "SSSSSSSSSSSs", "SHHHHHHHHHSs", "SsllllllllSs", ".SsllllllSs.",
               "..SsssssSs..", "....SSs.....", "....SSs.....", "...SSSSs...."])
    put("sink", on_floor(sink), "sink")

    def fountain(t):
        drops = [(5, 0), (6, 1), (4, 2)] if t == 0 else [(6, 0), (5, 1), (7, 2)]
        rows = ["......LL....", ".....lLLl...", "......ll....", "......ss....",
                "...SSSSSSs..", ".SSHHHHHHSSs", "SSllLllLlllS", "SsllllllllsS",
                ".SSsssssssS.", "..SSSSSSSs.."]
        img = og(rows)
        for x, y in drops:
            img.px[(y + 3) * 16 + x + 2] = PAL["H"]
        return on_floor(img)
    frames("fountain", [fountain(0), fountain(1)], [500, 500], "stone basin")

    def water_tile(deep, light, crest, t, seed):
        img = img_cls(16, 16, [deep] * 256)
        for y in range(16):
            for x in range(16):
                if noise(x // 2, y // 2, seed) > 0.8:
                    img.px[y * 16 + x] = light
        for row in (3, 9, 14):
            for x in range(16):
                if (x + t * 2 + row) % 8 in (0, 1, 2):
                    img.px[row * 16 + x] = crest
                elif (x + t * 2 + row) % 8 in (3, 7):
                    img.px[((row + 1) % 16) * 16 + x] = light
        return img
    pool = [water_tile(PAL["t"], PAL["l"], PAL["L"], t, 11) for t in range(4)]
    frames("pool", pool, [400, 400, 400, 400], "water")
    frames("water", [water_tile(0x22385AFF, PAL["t"], PAL["l"], t, 12) for t in range(4)],
           [450, 450, 450, 450], "deep water")
    ice = img_cls(16, 16, [PAL["L"]] * 256)
    for y in range(16):
        for x in range(16):
            n = noise(x // 2, y // 2, 13)
            if n > 0.85:
                ice.px[y * 16 + x] = PAL["H"]
    for x, y in ((2, 3), (3, 4), (4, 4), (5, 5), (9, 9), (10, 10), (11, 10), (12, 11), (6, 12),
                 (7, 12), (8, 13)):
        ice.px[y * 16 + x] = PAL["l"]
    put("ice", ice, "ice")

    def lava_tile(t, crust):
        img = img_cls(16, 16, [PAL["r"]] * 256)
        for y in range(16):
            for x in range(16):
                n = noise((x + t * 2) // 2, y // 2, 21)
                if n > 0.94:
                    img.px[y * 16 + x] = PAL["G"]
                elif n > 0.74:
                    img.px[y * 16 + x] = PAL["o"]
                elif n < crust:
                    img.px[y * 16 + x] = PAL["n"]
        return img
    frames("molten lava", [lava_tile(t, 0.12) for t in range(3)], [500, 500, 500], "lava")
    frames("wall of lava", [lava_tile(t, 0.35) for t in range(3)], [500, 500, 500],
           "crusted lava")

    planks = img_cls(16, 16)
    for y in range(16):
        for x in range(16):
            planks.px[y * 16 + x] = PAL["W"] if x % 5 else PAL["w"]
            if y in (3, 12) and x % 5:
                planks.px[y * 16 + x] = PAL["s"]
    put("horizontal open drawbridge", planks, "lowered drawbridge")
    put("vertical open drawbridge", planks, "lowered drawbridge")
    gate = pk.cell(8, 3)
    put("horizontal closed drawbridge", on_floor(gate), "raised drawbridge")
    put("vertical closed drawbridge", on_floor(gate), "raised drawbridge")

    sky = img_cls(16, 16, [0x8FB4D0FF] * 256)
    for y in range(16):
        for x in range(16):
            if noise(x // 2, y // 2, 31) > 0.88:
                sky.px[y * 16 + x] = PAL["L"]
    put("air", sky, "open air")
    cloud = img_cls(16, 16, sky.px).over(og(["...HHHH.....", ".HHHHHHHH...", "HHHHHHHHHHH.",
                                            "SHHHHHHHHHHH", ".SSSSSSSSSS."]))
    put("cloud", cloud, "cloud")

    # Traps, over the floor the map puts under them.
    put("dart trap", og(["..........", "..ss......", "...sS.....", "....sS....", ".....sSr..",
                         "......rRr.", ".......r..", "ssssssssss"]), "dart")
    put("falling rock trap", og(["..s.....s...", "...SSs......", "..SSSss.....", "...sss...S..",
                                 "........SSs.", ".SSs.....s..", "SSSss.......", ".sss........"]),
        "falling rocks")
    put("squeaky board", og(["WWWWWWWWWWWW", "bbbbbWbbbbbb", "WWWWWWWWWWWW", "w.w......w.w"]),
        "loose board")
    put("bear trap", og([".S.S.S.S.S.S.", "SsSsSsSsSsSsS", "s...........s", "s...sssss...s",
                         "SsSsSsSsSsSsS", ".S.S.S.S.S.S."]), "jaws")
    put("land mine#2", og(["....r....", "....s....", "..SSSSs..", ".SHSSSSs.", "SSSSSSSss",
                           "sssssssss"]), "mine")
    put("rolling boulder trap", og(["...SSSS...", ".SSHSSSss.", "SSHSSSSsss", "SSSSSSssss",
                                    "SSSSSsssss", ".sSssssss.", "..ssssss..", "wwwwwwwwww"]),
        "boulder on a track")
    put("sleeping gas trap", og(["..UU..U...", ".U..UU.U..", "..U....U..", "...U.U....",
                                 "ssssssssss", "sKsKsKsKss", "ssssssssss"]), "gas vent")
    put("rust trap", og(["...ll.....", "...lL.....", "....l..l..", ".......lL.", "..l.......",
                         "ooBoooBooo", "BoooBoooBo"]), "dripping water")
    put("pit", og(["..wwwwwwww..", ".wKKKKKKKKw.", "wKKKKKKKKKKw", "wKKKKKKKKKKw",
                   ".wKKKKKKKKw.", "..wwwwwwww.."]), "pit")
    put("trap door", og(["WWWWWWWWWWWW", "WbbbbbbbbbbW", "WbWWWWWWWWbW", "WbWbbbbbbWbW",
                         "WbWWWWWWWWbW", "WbbbbsSbbbbW", "WWWWWWWWWWWW"]), "hatch")
    put("teleportation trap", og(["...UUUUU...", ".UU.....UU.", "U..iiiii..U", "U.i.....i.U",
                                  "U..iiiii..U", ".UU.....UU.", "...UUUUU..."]), "magic circle")
    put("level teleporter", og(["...lllll...", ".ll.....ll.", "l..LLLLL..l", "l.L.HHH.L.l",
                                "l..LLLLL..l", ".ll.....ll.", "...lllll..."]), "blue circle")
    put("magic portal", og(["...uUUu...", ".uUiiiiUu.", "uUi.uu.iUu", "Ui.uHHu.iU",
                            "uUi.uu.iUu", ".uUiiiiUu.", "...uUUu..."]), "swirling portal")
    put("statue trap", og(["....CQC....", "....QQC....", "...CQQCc...", "..CQQQQCc..",
                           "....QQC....", "....QcC....", "...ccccc...", "..sssssss.."]),
        "statue")
    put("magic trap", og(["....G....", ".G..G..G.", "..GYYYG..", "GGYHHHYGG", "..GYYYG..",
                          ".G..G..G.", "....G...."]), "sparkle")
    put("anti-magic field", og(["...sssss...", ".ss.....ss.", "s..s...s..s", "s...s.s...s",
                                "s....s....s", "s...s.s...s", "s..s...s..s", ".ss.....ss.",
                                "...sssss..."]), "null circle")
    put("polymorph trap", og(["...rRoG...", ".rR....Gj.", "r..UiiE..j", "R.U....E.E",
                              "r..UlLE..j", ".uU....lL.", "...uUlL..."]), "shifting colours")
    put("vibrating square", og(["UUUUUUU", "UiiiiiU", "UiHHHiU", "UiHHHiU", "UiHHHiU",
                                "UiiiiiU", "UUUUUUU"]), "glowing square")
    if "trapped door" not in b.tiles and "horizontal closed door" in b.tiles:
        b.tiles["trapped door"] = b.tiles["horizontal closed door"]
        b.notes["trapped door"] = "banded door"
        pass
    if "trapped chest" not in b.tiles and "chest" in b.tiles:
        b.tiles["trapped chest"] = b.tiles["chest"]
        b.notes["trapped chest"] = "chest"
        pass
