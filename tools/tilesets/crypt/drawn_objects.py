"""Objects the packs do not draw whose class shares one shape: potions,
rings, amulets, scrolls, spellbooks, wands, gems and stones, boulders and
statues, the iron ball and venom. Each class is one picture in the packs'
style (pack_style), coloured and marked by the object's appearance, so
every appearance NetHack tells apart can be told apart here too
(crypt_tiles.py check enforces it)."""

import zlib

from pack_style import PAL, grid, outlined, ramp_of, delta_e

# Appearance colours: three tones, dark to light.
def _r(letters):
    return [PAL[c] for c in letters]


COLOURS = {
    "ruby": _r("rRY"), "red": _r("rRY"), "pink": [0xB0566EFF, 0xE08AA0FF, 0xF6C4CEFF],
    "orange": _r("BoG"), "yellow": _r("gGY"), "golden": [0xA0702AFF, 0xD8A040FF, 0xFFE08AFF], "gold": _r("gGY"),
    "emerald": [0x2E8A4AFF, 0x46C066FF, 0x9AE8A8FF], "green": _r("eEj"),
    "dark green": [0x2A5030FF, 0x3E7A46FF, 0x64A86AFF],
    "light green": [0x5F8A4AFF, 0x9CBF6AFF, 0xD3E6A0FF], "jade": [0x3F6A55FF, 0x5F9A78FF, 0x9CCFA8FF],
    "cyan": [0x2E7A86FF, 0x56B8C4FF, 0xA6E2E8FF], "turquoise": [0x2E7A86FF, 0x56B8C4FF, 0xA6E2E8FF],
    "sky blue": _r("lLH"), "light blue": _r("lLH"), "brilliant blue": [0x2A4FA0FF, 0x4A7BDAFF, 0x9AB8F0FF],
    "blue": [0x2A4FA0FF, 0x4A7BDAFF, 0x9AB8F0FF], "dark blue": [0x1E2C5AFF, 0x2E4A6AFF, 0x4A6A9AFF],
    "indigo": [0x2A2460FF, 0x463E8EFF, 0x7468C0FF], "magenta": [0x8A2E7AFF, 0xC04AAEFF, 0xE89AD8FF],
    "purple": _r("uUi"), "violet": _r("uUi"), "purple-red": [0x7A2440FF, 0xB03A5AFF, 0xD87A8EFF],
    "puce": [0x7A5560FF, 0xA87A84FF, 0xD0AAB0FF], "milky": _r("CQY"), "white": _r("SHY"),
    "black": [0x101010FF, 0x262626FF, 0x444444FF], "dark": [0x1E2A3AFF, 0x2E4258FF, 0x4A6480FF],
    "brown": _r("nWb"), "tan": _r("cCQ"), "light brown": _r("WbB"), "dark brown": [0x3A241AFF, 0x523B40FF, 0x724736FF],
    "gray": _r("sSH"), "grey": _r("sSH"), "murky": [0x4A4434FF, 0x726A52FF, 0x9C947AFF],
    "clear": [0x90919EFF, 0xADC1CFFF, 0xCAE6F5FF], "yellowish brown": _r("gbG"),
    "silver": _r("sSH"), "steel": [0x4E5C6EFF, 0x7C8CA0FF, 0xB4C2D4FF], "iron": [0x3E3E48FF, 0x62626EFF, 0x8A8A96FF],
    "platinum": [0x9AA4ACFF, 0xC8D2DAFF, 0xEEF4F8FF], "tin": [0x7A8088FF, 0xA4AAB2FF, 0xD0D4DAFF],
    "aluminum": [0x9A9A90FF, 0xC4C4B8FF, 0xE8E8DCFF], "zinc": [0x6E7880FF, 0x98A2AAFF, 0xC6CED4FF],
    "iridium": [0x5A4A78FF, 0x8270A8FF, 0xB4A4D8FF], "uranium": [0x4A6A2AFF, 0x7AA040FF, 0xB8D870FF],
    "brass": [0x7E7024FF, 0xB8A844FF, 0xE4DA8AFF], "bronze": [0x6E5A2AFF, 0xA08A48FF, 0xCCB878FF],
    "copper": [0x8A3E24FF, 0xC0643AFF, 0xE89A6AFF], "glass": _r("lLH"), "crystal": [0x7E9CB4FF, 0xD4ECF8FF, 0xFFFFFFFF],
    "marble": [0xA8948EFF, 0xD8CCC4FF, 0xF4EEE8FF], "wooden": _r("wWb"), "balsa": _r("cCQ"), "maple": _r("WbB"),
    "pine": _r("bBQ"), "redwood": [0x6A2A20FF, 0x9A3E30FF, 0xC06A50FF], "oak": _r("nWb"),
    "ebony": [0x1E1616FF, 0x2E2228FF, 0x4C3A44FF], "granite": _r("ksS"), "opal": [0x9A7AB8FF, 0xD8B8E8FF, 0xFFE8F4FF],
    "clay": _r("WBo"), "coral": [0xB0564AFF, 0xE0806AFF, 0xF6B49AFF], "black onyx": [0x1E1616FF, 0x362030FF, 0x6E6A78FF],
    "moonstone": [0x8A9AB8FF, 0xC0CCE0FF, 0xF0F4FFFF], "tiger eye": _r("ngG"), "agate": _r("Bor"),
    "topaz": _r("gGY"), "sapphire": [0x2A4FA0FF, 0x4A7BDAFF, 0x9AB8F0FF], "diamond": _r("SHY"),
    "pearl": [0xB8A890FF, 0xE8DCC8FF, 0xFFF8ECFF], "ivory": _r("CQY"), "twisted": [0x5A6A5AFF, 0x8AA08AFF, 0xC0D8C0FF],
    "wire": [0x6A665CFF, 0x96928AFF, 0xC8C4B8FF], "engagement": _r("gGY"), "shiny": _r("SHY"),
}


# Spellbook covers whose names would otherwise share a colour with another
# book's: each its own, so every appearance can be told apart.
BOOK_COVERS = {
    "parchment": [0xB8A060FF, 0xE6D088FF, 0xFFF0C0FF], "plain": [0x3A5A6AFF, 0x5A8AA0FF, 0x9AC0D0FF],
    "vellum": [0xC0A098FF, 0xEAD0C8FF, 0xFFF0ECFF], "turquoise": [0x2E8A78FF, 0x4CC0A8FF, 0x9AE8D6FF],
    "violet": [0x6A3A9AFF, 0xA070D8FF, 0xD0B0F4FF], "silver": [0x9AA4B0FF, 0xD0D8E0FF, 0xFFFFFFFF],
    "dull": [0x5E5A60FF, 0x86828AFF, 0xA8A4ACFF], "gold": [0xA87A20FF, 0xE0B040FF, 0xFFE070FF],
    "paperback": [0xB45E34FF, 0xE48A5AFF, 0xF8C098FF],
    "leathery": [0x4A2018FF, 0x703428FF, 0x985040FF], "dog eared": [0xA0703AFF, 0xD09A5AFF, 0xF0C890FF],
    "stained": [0x5A4030FF, 0x8A6448FF, 0xB89470FF],
    "cloth": [0x2E5A4AFF, 0x467E68FF, 0x7AAA92FF], "dusty": [0x8A6A6AFF, 0xB49494FF, 0xDCC0C0FF],
    "thick": [0x4A2A3AFF, 0x6E4256FF, 0x9A6A7EFF],
}

# Potions whose liquid is named for a look, not a colour.
POTION_LIQUIDS = {
    "bubbly": [0x7A9A2AFF, 0xB0D040FF, 0xE0F088FF], "cloudy": [0x8890A0FF, 0xB8C0CCFF, 0xE0E6EEFF],
    "golden": [0x9A5A10FF, 0xD08A20FF, 0xF8C060FF], "effervescent": [0x3A9070FF, 0x6AD0A8FF, 0xB8F4DCFF],
    "fizzy": [0x6A5AA0FF, 0x9A88D0FF, 0xD4CCF0FF], "swirly": [0x8A3A2AFF, 0xC86A4AFF, 0xF0A890FF],
    "smoky": [0x4A4A5AFF, 0x76768AFF, 0xA8A8BCFF], "white": [0xD8D8D8FF, 0xF2F2F2FF, 0xFFFFFFFF],
    "clear": [0x7AA0C0FF, 0xA7D1E6FF, 0xCAE6F5FF],
}


# Wands whose materials differ by less than this (CIE 1976 delta E) are
# told apart by their bands instead.
BAND_DELTA_E = 25


def colour(name):
    if name in COLOURS:
        return COLOURS[name]
    h = zlib.crc32(name.encode()) % 360
    return ramp_of(h, 0.45)


def seeded(name, n):
    return zlib.crc32(name.encode()) % n


def draw(b, pk, img_cls, keys_by_class):
    def put(key, img, note):
        if key not in b.tiles:
            b.still(key, img, note)
            b.drawn.add(key)

    def g(rows, pal):
        return outlined(grid(rows, img_cls, pal))

    def tones(c):
        return {"x": c[0], "X": c[1], "Z": c[2]}

    # Potions: the packs' own flask, its liquid in the potion's colour.
    flask = ["...OO...", ".OOBBOO.", ".OHHSSO.", "..OSSO..", ".OHXXHO.", "OHXXxxHO",
             "OHXxxxSO", "OHHxxSSO", ".OHSSSO.", "..OOOO.."]
    marks = {"bubbly": [(3, 5), (5, 7), (4, 6)], "fizzy": [(2, 5), (5, 5), (3, 7), (6, 6)],
             "effervescent": [(3, 4), (4, 6), (2, 6), (5, 7)], "swirly": [(2, 6), (3, 5), (5, 6), (4, 7)],
             "smoky": [(3, 0), (4, -1), (5, 0)], "cloudy": [(2, 5), (3, 5), (5, 6), (6, 6)]}
    for key in keys_by_class.get("potion", []):
        look = key.split(" / ")[0]
        base = {"fizzy": "orange", "effervescent": "yellow", "swirly": "magenta",
                "smoky": "gray", "dark": "dark", "clear": "clear"}.get(look, look)
        c = POTION_LIQUIDS.get(look) or colour(base)
        img = grid(flask, img_cls, tones(c))
        for x, y in marks.get(look, []):
            img.px[(3 + y) * 16 + 4 + x] = PAL["H"] if look != "smoky" else PAL["s"]
        if look == "clear":
            img = img.mapped(lambda p: PAL["L"] if p in (c[0], c[1]) else p)
        put(key, img, "%s flask" % look)

    # Rings: a band, and a stone or a pattern for the appearance.
    ring_stone = {"granite", "opal", "clay", "coral", "black onyx", "moonstone", "tiger eye",
                  "jade", "agate", "topaz", "sapphire", "ruby", "diamond", "pearl", "emerald"}
    for key in keys_by_class.get("ring", []):
        look = key.split(" / ")[0]
        if look == "engagement":
            band, stone = colour("gold"), colour("diamond")
        elif look in ring_stone:
            band, stone = colour("gold" if seeded(look, 2) else "silver"), colour(look)
        else:
            band, stone = colour(look), None
        if stone:
            rows = ["...dbb...", "..dbbba..", "...aaa...", "..X...x..", ".X.....x.",
                    ".X.....x.", "..X...x..", "...XXx..."]
        else:
            rows = ["...XZZx...", "..X....x..", ".X......x.", ".X......x.", "..X....x..",
                    "...Xxxx..."]
        pal = tones(band)
        if stone:
            pal.update({"a": stone[0], "b": stone[1], "d": stone[2]})
        img = grid(rows, img_cls, pal)
        if look == "twisted":
            img = img.mapped(lambda p: p)
            for i in range(0, 256, 2):
                if img.px[i] in (band[0], band[1]):
                    img.px[i] = band[2]
        put(key, outlined(img), "%s ring" % look)

    # Amulets: a chain and a pendant of the appearance's shape.
    pendants = {
        "circular": [".XXX.", "XZ.xX", "X...x", "Xx.xx", ".xxx."],
        "spherical": [".XXX.", "XZZXx", "XZXXx", "XXXxx", ".xxx."],
        "oval": [".XX.", "XZXx", "XZXx", "XXXx", "XXxx", ".xx."],
        "triangular": ["..X..", ".XZx.", ".XXx.", "XXXxx", "XXxxx"],
        "pyramidal": ["..Z..", ".ZXx.", ".ZXxx", "ZXXxx", "xxxxx"],
        "square": ["XXXXx", "XZZXx", "XZXXx", "XXXxx", "xxxxx"],
        "concave": ["X...x", "XX.xx", "XZXxx", "XXXxx", ".xxx."],
        "hexagonal": [".XXx.", "XZXXx", "XXXXx", "XXXxx", ".xxx."],
        "octagonal": [".XXX.", "XZXXx", "XXXXx", "XXXXx", "XXXxx", ".xxx."],
        "perforated": [".XXX.", "XZ.Xx", "X.X.x", "XX.xx", ".xxx."],
        "cubical": ["ZZZX.", "ZXXXx", "ZXXxx", "XXxxx", ".xxxx"],
    }
    for key in keys_by_class.get("amulet", []):
        look = key.split(" / ")[0]
        if look == "Amulet of Yendor":
            shape = [".XXXX.", "XZbbXx", "XbbbXx", "XbbbXx", "XXXXxx", ".xxxx."]
            c, chain = colour("gold") + [], colour("gold")
        else:
            shape, c, chain = pendants[look], colour(["gold", "silver", "copper", "ruby", "jade",
                                                      "sapphire", "amethyst"][seeded(look, 7)]), colour("gold")
        rows = ["..s.....s..", "...s...s...", "....s.s....", ".....s....."]
        top = grid(rows, img_cls, {"s": chain[1]})
        pend = grid(shape, img_cls, dict(tones(c), b=colour("sapphire")[1]))
        img = img_cls(16, 16).over(top, 0, -4).over(pend, 0, 2)
        put(key, outlined(img), "%s amulet" % look)

    # Scrolls: a rolled sheet, its writing and its seal from the label.
    seals = ["r", "l", "E", "G", "K", "H"]
    papers = [{}, {"Q": PAL["Y"], "C": PAL["g"]}, {"Q": PAL["C"], "C": PAL["c"]}]
    for n, key in enumerate(keys_by_class.get("scroll", [])):
        label = key.split(" / ")[0]
        paper, seal_at, corner = papers[n % 3], seals[(n // 3) % 6], (n // 18) % 3
        rows = [".QQQQQQQQQ.", "CQQQQQQQQQC", "CQQQQQQQQQC", "CQQQQQQQQQC", "CQQQQQQQQQC",
                "CQQQQQQQQQC", ".CCCCCCCCC."]
        img = grid(rows, img_cls, paper)
        if label == "stamped":
            img = grid(["QQQQQQQQQQQ", "QCQQQQQQQCQ", "QQCQQQQQCQQ", "QQQCQrQCQQQ", "QQQQCCCQQQQ",
                        "QQQQQQQQQQQ", "CCCCCCCCCCC"], img_cls, {})
        elif label != "unlabeled":
            h = zlib.crc32(label.encode())
            for line in range(3):
                for x in range(7):
                    if (h >> (line * 7 + x)) & 1 and x % 4 != 3:
                        img.px[(6 + line * 2) * 16 + 5 + x] = PAL["c"]
            seal = PAL[seal_at]
            sx, sy = ((9, 10), (3, 10), (9, 5))[corner]
            for x, y in ((sx + i, sy + j) for i in range(3) for j in range(2)):
                img.px[y * 16 + x] = seal
        put(key, outlined(img), "scroll, %s" % label.lower())

    # Spellbooks: a closed book, its cover in the appearance's colour.
    patterns = {"plaid", "checkered", "mottled", "stained", "ragged", "dog eared", "wrinkled",
                "dusty", "glittering", "shining", "velvet", "leathery", "cloth"}
    cover_of = {"parchment": "tan", "vellum": "white", "ragged": "brown", "dog eared": "light brown",
                "mottled": "green", "stained": "tan", "cloth": "dark blue", "leathery": "brown",
                "velvet": "purple-red", "plaid": "red", "wrinkled": "gray", "dusty": "gray",
                "glittering": "magenta", "shining": "yellow", "dull": "gray", "thin": "light blue",
                "thick": "dark brown", "checkered": "white", "plain": "tan", "paperback": "orange",
                "papyrus": "yellowish brown"}
    for key in keys_by_class.get("spellbook", []):
        look = key.split(" / ")[0]
        c = BOOK_COVERS.get(look) or colour(cover_of.get(look, look))
        thick = look in ("thick", "papyrus")
        rows = ["xXXXXXXXXX", "xXZZZZZZXX", "xXZXXXXZXX", "xXZZZZZZXX", "xXXXXXXXXX",
                "xXXXXXXXXX", "xXXXXXXXXX", "xQQQQQQQQQ" if not thick else "xQcQcQcQcQ",
                "xxxxxxxxxx"]
        if look == "thin":
            rows = rows[:2] + rows[4:]
        img = grid(rows, img_cls, tones(c))
        h = zlib.crc32(look.encode())
        if look in patterns:
            for y in range(2, 9):
                for x in range(4, 12):
                    on = {"plaid": (x + y) % 3 == 0 or x % 4 == 0, "checkered": (x // 2 + y // 2) % 2 == 0,
                          "glittering": (h >> ((x * 3 + y) % 24)) & 1 and (x + y) % 3 == 0,
                          "shining": (x + y) % 5 == 0}.get(look, ((h >> ((x * 5 + y * 3) % 28)) & 7) == 0)
                    p = img.px[(y + 1) * 16 + x]
                    if on and p & 255:
                        img.px[(y + 1) * 16 + x] = c[2] if look in ("glittering", "shining") else c[0]
        if look == "papyrus":
            for x, y in ((7, 5), (8, 5), (7, 6)):
                img.px[y * 16 + x] = PAL["Q"]
        put(key, outlined(img), "%s spellbook" % look)

    # Wands: a rod lying slantwise, its material's colour, its shape's tip,
    # and a band: its colour and place chosen so that no two wands whose
    # materials look close share one.
    wand_colours = {}
    for key in keys_by_class.get("wand", []):
        look = key.split(" / ")[0]
        wand_colours[key] = colour(look if look in COLOURS else
                                   ["oak", "steel", "brass", "ebony", "copper"][seeded(look, 5)])
    bands, chosen = [(c, at) for at in (0, 1) for c in "rGlEUH"], {}
    for key, c in wand_colours.items():
        taken = {chosen[k] for k in chosen if delta_e(wand_colours[k][1], c[1]) < BAND_DELTA_E}
        chosen[key] = next(b for b in bands if b not in taken)
    for key in keys_by_class.get("wand", []):
        look = key.split(" / ")[0]
        c = wand_colours[key]
        img = img_cls(16, 16)
        length = {"short": 6, "long": 12}.get(look, 9)
        band, at = chosen[key]
        band_ts = (1, 2, 3) if at == 0 else (length - 4, length - 3, length - 2)
        for t in range(length):
            x, y = 3 + t, 12 - t
            if look == "curved":
                y += [0, 0, 1, 1, 1, 1, 1, 0, 0][t] if t < 9 else 0
            img.px[y * 16 + x] = c[1]
            img.px[(y + 1) * 16 + x] = c[0]
            if look == "runed" and t % 2:
                img.px[y * 16 + x] = PAL["G"]
            if look == "hexagonal" and t % 3 == 0:
                img.px[(y + 1) * 16 + x] = c[2]
            if t in band_ts:
                img.px[y * 16 + x] = img.px[(y + 1) * 16 + x] = PAL[band]
        tx, ty = 3 + length - 1, 12 - length + 1
        tip = {"forked": [(1, -1), (1, 1), (2, -2), (2, 2)], "spiked": [(1, -1), (0, -1), (1, 0), (2, -2)],
               "jeweled": [(1, -1), (0, -1), (1, 0)]}.get(look, [(1, -1)])
        for dx, dy in tip:
            if 0 <= tx + dx < 16 and 0 <= ty + dy < 16:
                img.px[(ty + dy) * 16 + tx + dx] = PAL["r"] if look == "jeweled" else c[2]
        put(key, outlined(img), "%s wand" % look)

    # Gems and grey stones.
    gem = ["..XXX..", ".XZZXx.", "XZZXXxx", "XXXXxxx", ".XXxxx.", "..Xxx..", "...x..."]
    stone = ["..XXXx..", ".XZXXxx.", "XZXXXxxx", "XXXXXxxx", ".xxxxxx."]
    for key in keys_by_class.get("gem", []):
        look = key.split(" / ")[0]
        if key == "rock":
            rock = ["...XXx..", ".XZXXxx.", "XZXXxXxx", "XXxXXxxx", ".xxxx.x."]
            put(key, outlined(grid(rock, img_cls, tones([0x5A4A44FF, 0x7E6E66FF, 0xA89890FF]))),
                "rock")
            continue
        shape = stone if look == "gray" else gem
        put(key, outlined(grid(shape, img_cls, tones(colour(look)))), "%s stone" % look)

    put("boulder", outlined(grid(["....XXXXx....", "..XXZZXXxxx..", ".XZZXXXXXxxx.", "XZXXXXXXXxxxx",
                                  "XXXXXXXXxxxxx", "XXXXXXxxxxxxx", ".XXXxxxxxxxx.", "..xxxxxxxxx.."],
                                 img_cls, tones(colour("gray")))), "boulder")
    put("statue", outlined(grid(["....ZX....", "...ZXXx...", "....Xx....", "..ZXXXXx..", ".Z.XXXx.x.",
                                 "...XXXx...", "...X..x...", "...X..x...", "..ssssss..", ".ssssssss."],
                                img_cls, tones(colour("white")) | {"s": PAL["s"]})), "statue")
    put("heavy iron ball", outlined(grid(["..xXXx..", ".XZXXXx.", "XZXXXXxx", "XXXXXxxx", "XXXXxxxx",
                                          ".Xxxxxx.", "..xxxx.."], img_cls, tones(colour("iron")))),
        "iron ball")
    for key in keys_by_class.get("venom", []):
        c = colour("dark green" if "blinding" in key else "light green")
        put(key, outlined(grid(["..X...X..", ".XZX.XZx.", "XZXXxXXxx", ".XXxxxxx.", "..X.x.x.."],
                               img_cls, tones(c))), "splash")
