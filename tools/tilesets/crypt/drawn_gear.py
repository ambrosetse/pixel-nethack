"""Objects the packs do not draw that each have a shape of their own:
weapons, armour, food, tools, and the generic picture of each class.

Drawn in the packs' style (pack_style): their palette, 16 px, a one-pixel
outline on four sides, lit from the top left. Things NetHack makes alike
share a family and differ by length, material or a mark (blades by length,
polearms by head, helmets, cloaks, boots, gloves and shields by
appearance, body armour by material, food by shape, tools by kind), so an
unidentified object shows its appearance and nothing more: objects with
one appearance get one picture, and two appearances never share one.

Long things lie on the tile's diagonal, hilt or butt at the bottom left,
like the packs' arrow turned. They are laid out on the diagonal's own
axes: `a` = x - y runs along it, `c` = x + y across it (15 is the middle,
smaller is the lit upper-left side).
"""

import math

from pack_style import PAL, grid, outlined

# The object classes drawn here.
CLASSES = ("weapon", "armor", "food", "tool", "generic")

# Materials: three tones, dark to light.
def _t(letters):
    return [PAL[ch] for ch in letters]


MAT = {
    "steel": _t("sSH"), "iron": [0x52525EFF, 0x7A7A88FF, 0xADC1CFFF],
    "dark iron": [0x362030FF, 0x52525EFF, 0x7A7A88FF], "silver": [0xADC1CFFF, 0xCAE6F5FF, 0xF4FAFFFF],
    "gold": _t("gGY"), "bronze": [0x7A4A24FF, 0xB0703AFF, 0xD8A060FF],
    "copper": [0x8A3E24FF, 0xC0643AFF, 0xE89A6AFF], "wood": _t("wWb"), "pale wood": _t("bBQ"),
    "dark wood": [0x2E1C1EFF, 0x523B40FF, 0x724736FF], "leather": _t("nWb"),
    "bone": _t("cCQ"), "crystal": [0x62ABD4FF, 0xA7D1E6FF, 0xEEF8FFFF], "mithril": [0x8A9AB8FF, 0xC0CCE0FF, 0xF0F4FFFF],
    "red": _t("rRY"), "green": _t("eEj"), "blue": [0x2A4FA0FF, 0x4A7BDAFF, 0x9AB8F0FF],
    "violet": _t("uUi"), "black": [0x1E1616FF, 0x362030FF, 0x593756FF], "white": _t("SHY"),
    "orange": _t("BoG"), "yellow": _t("gGY"), "mauve": _t("mMC"), "purple": _t("pPM"),
    "olive": [0x4A4A30FF, 0x6E6E48FF, 0x919173FF], "rubber": [0x2E3A2EFF, 0x4A5A44FF, 0x6E8060FF],
    "brown": _t("nWb"), "tan": _t("cCQ"), "grey": _t("sSH"), "cloth": [0x6A5A4AFF, 0x9A866EFF, 0xC4B49AFF],
    "pink": [0xB0566EFF, 0xE08AA0FF, 0xF6C4CEFF], "cyan": [0x2E7A86FF, 0x56B8C4FF, 0xA6E2E8FF],
    "dark green": [0x253D2AFF, 0x3F5A3CFF, 0x5F8A4AFF], "light green": [0x5F8A4AFF, 0x9CBF6AFF, 0xD3E6A0FF],
}


def tones(m, n2=None, n3=None):
    """Palette letters for a grid: x X Z the first material dark to light,
    a A d a second, y T z a third."""
    pal = {"x": m[0], "X": m[1], "Z": m[2]}
    if n2:
        pal.update({"a": n2[0], "A": n2[1], "d": n2[2]})
    if n3:
        pal.update({"y": n3[0], "T": n3[1], "z": n3[2]})
    return pal


# --- drawing on the diagonal ----------------------------------------------

def _set(img, x, y, colour):
    if 1 <= x <= 14 and 1 <= y <= 14:
        img.px[y * 16 + x] = colour


def band(img, a0, a1, c0, c1, colour):
    """Every pixel with a0 <= x - y <= a1 and c0 <= x + y <= c1."""
    for y in range(16):
        for x in range(16):
            if a0 <= x - y <= a1 and c0 <= x + y <= c1:
                _set(img, x, y, colour)


def shaded_band(img, a0, a1, c0, cols):
    """A band along the diagonal, `cols` across it from the lit side."""
    for k, col in enumerate(cols):
        if col is not None:
            band(img, a0, a1, c0 + k, c0 + k, col)


def at(img, a, c, colour):
    if (a + c) % 2 == 0:
        _set(img, (a + c) // 2, (c - a) // 2, colour)


def paste(img, rows, pal, x0, y0):
    """Palette-letter rows drawn onto `img` with their top left at (x0, y0)."""
    full = dict(PAL, **pal)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch not in ". ":
                _set(img, x0 + x, y0 + y, full[ch])
    return img


def sword(img_cls, blade, hilt, grip, length, width=2, guard=3, grip_len=4, curve=0,
          notched=False, fuller=False, pommel=None):
    """A sword or dagger: a blade `length` long from the guard, `width`
    wide; a guard `guard` either side; a grip; a pommel."""
    img = img_cls(16, 16)
    length *= 2
    span = 2 + grip_len + 2 + length
    start = -(span // 2) - 1
    g = start + 2 + grip_len        # where the guard sits on the axis
    tip = g + 1 + length
    for a in range(g + 2, min(tip, 13) + 1):
        bend = 0 if not curve else -round(curve * ((a - g) / max(1, length)) ** 2)
        w = width if a < tip - 2 else 1
        c0 = 15 + bend
        cols = [blade[2]] + [blade[1]] * (w - 1) if w > 1 else [blade[1]]
        if w >= 3:
            cols = [blade[2], blade[0] if fuller else blade[1]] + [blade[1]] * (w - 2)
        if notched and a % 3 == 0 and w > 1:
            cols = cols[:-1]
        shaded_band(img, a, a, c0, cols)
    band(img, g, g + 1, 15 - guard, 16 + guard, hilt[1])
    band(img, g, g, 15 - guard, 16 + guard, hilt[2])
    shaded_band(img, g - grip_len, g - 1, 15, [grip[2], grip[0]])
    pm = pommel or hilt
    band(img, g - grip_len - 2, g - grip_len - 1, 14, 17, pm[1])
    at(img, g - grip_len - 1, 14, pm[2])
    return img


def shaft(img, a0, a1, wood, width=2):
    shaded_band(img, a0, a1, 15, [wood[2], wood[0]][:width] if width > 1 else [wood[1]])
    return img


def polearm(img_cls, head, pal, wood="wood", top=4, x0=7, y0=1, butt=-13):
    """A pole on the diagonal with `head` rows pasted at the top right."""
    img = img_cls(16, 16)
    shaft(img, butt, top, MAT[wood])
    paste(img, head, pal, x0, y0)
    return img


def arrow_of(img_cls, head, wood, fletch, length=12, thin=True):
    img = img_cls(16, 16)
    a1 = -11 + length
    band(img, -12, a1 - 2, 15, 15, wood[1])
    band(img, a1 - 1, a1, 14, 16, head[1])
    band(img, a1 + 1, a1 + 1, 15, 15, head[2])
    band(img, -12, -9, 13, 14, fletch[2])
    band(img, -12, -9, 16, 17, fletch[1])
    if not thin:
        band(img, -12, a1 - 2, 16, 16, wood[0])
    return img


# --- weapons ----------------------------------------------------------------

def weapons(img_cls):
    S, I, D, SV = MAT["steel"], MAT["iron"], MAT["dark iron"], MAT["silver"]
    W, PW, DW, L, G = MAT["wood"], MAT["pale wood"], MAT["dark wood"], MAT["leather"], MAT["gold"]
    GR, BN = MAT["green"], MAT["bone"]
    out = {}

    def o(key, img, note):
        out[key] = (outlined(img), note)

    # Arrows and other missiles.
    o("runed arrow / elven arrow", arrow_of(img_cls, SV, PW, GR), "arrow, green fletching")
    o("crude arrow / orcish arrow", arrow_of(img_cls, D, DW, MAT["black"], thin=False), "crude arrow")
    o("silver arrow", arrow_of(img_cls, SV, SV, MAT["white"]), "silver arrow")
    o("bamboo arrow / ya", arrow_of(img_cls, S, MAT["olive"], MAT["red"], length=14), "long bamboo arrow")
    o("crossbow bolt", arrow_of(img_cls, I, W, MAT["tan"], length=8, thin=False), "short bolt")
    dart = img_cls(16, 16)
    band(dart, -5, 3, 15, 15, S[1])
    band(dart, 4, 5, 14, 16, S[2])
    band(dart, -6, -3, 13, 14, MAT["red"][2])
    band(dart, -6, -3, 16, 17, MAT["red"][1])
    o("dart", dart, "dart")
    o("throwing star / shuriken", grid(["...xZ...", "...xZ...", "xxxXZZZZ", "ZZZZXxxx",
                                         "...ZX...", "...Zx...", "........"], img_cls, tones(S)),
      "throwing star")
    o("boomerang", grid(["XZZ.......", "XXZZ......", ".xXZZ.....", "..xXZZZZZZ", "...xxXXXXX",
                         "....xxxxxx"], img_cls, tones(W)), "boomerang")

    # Spears: a shaft and a head.
    def spear(head_rows, pal, wood=W, top=2, butt=-13, x0=10):
        img = img_cls(16, 16)
        shaft(img, butt, top, wood)
        paste(img, head_rows, pal, x0, 1)
        return img
    leaf = ["..XZ", ".xXZ", "xXX.", "xx.."]
    o("spear", spear(leaf, tones(S)), "spear")
    o("runed spear / elven spear", spear(["..XZ", ".xZd", "xXA.", "xx.."], tones(SV, GR), PW), "pale spear")
    o("crude spear / orcish spear", spear(["Z.XZ", ".xXx", "xXX.", "xx.x"], tones(D), DW), "barbed spear")
    o("stout spear / dwarvish spear", spear([".XZZ", "xXXZ", "xXXZ", "xxx."], tones(I)), "broad-headed spear")
    o("silver spear", spear(["...XZ", "..XZZ", ".xXZ.", "dAd..", "Aa..."], tones(SV, G), SV, x0=9),
      "silver spear, gilt collar")
    jav = img_cls(16, 16)
    band(jav, -11, 6, 15, 15, W[1])
    paste(jav, [".Z", "X."], tones(S), 12, 2)
    o("throwing spear / javelin", jav, "javelin")
    o("trident", spear(["Z.Z.Z", "X.X.X", "xXXXx", ".xXx.", "..x.."], tones(S), top=0), "trident")

    # Daggers and knives.
    o("dagger", sword(img_cls, S, I, L, 5, guard=2, grip_len=3), "dagger")
    o("runed dagger / elven dagger", sword(img_cls, SV, GR, PW, 5, guard=2, grip_len=3), "pale dagger")
    o("crude dagger / orcish dagger", sword(img_cls, D, D, DW, 5, guard=1, grip_len=3, notched=True),
      "crude dagger")
    o("silver dagger", sword(img_cls, SV, SV, L, 5, guard=2, grip_len=3), "silver dagger")
    o("athame", sword(img_cls, S, MAT["black"], MAT["black"], 6, guard=2, grip_len=3, curve=1),
      "black-handled dagger")
    o("scalpel", sword(img_cls, SV, SV, SV, 2, width=1, guard=0, grip_len=5), "scalpel")
    o("knife", sword(img_cls, S, W, W, 4, guard=0, grip_len=4), "knife")
    o("stiletto", sword(img_cls, S, I, MAT["black"], 7, width=1, guard=2, grip_len=3), "stiletto")
    o("worm tooth", sword(img_cls, BN, BN, BN, 7, guard=0, grip_len=1, curve=2), "long tooth")
    o("crysknife", sword(img_cls, MAT["white"], BN, BN, 7, guard=1, grip_len=3, curve=1), "milky knife")

    # Axes.
    axe = polearm(img_cls, ["..xX..", ".xXZZ.", "xXXZZ.", "xXZZ..", ".xX...", "......"],
                  tones(S), top=-1, x0=8, y0=2, butt=-12)
    o("axe", axe, "axe")
    o("double-headed axe / battle-axe",
      polearm(img_cls, ["xX...Z", "xXZ.XZ", "xXZZXZ", ".XZZX.", "xXZXZZ", "xX..ZZ"],
              tones(S), top=1, x0=8, y0=1, butt=-12), "double-headed axe")

    # Swords, by length.
    o("short sword", sword(img_cls, S, I, L, 7), "short sword")
    o("runed short sword / elven short sword", sword(img_cls, SV, GR, PW, 7), "pale short sword")
    o("crude short sword / orcish short sword", sword(img_cls, D, D, DW, 7, notched=True, guard=2),
      "crude short sword")
    o("broad short sword / dwarvish short sword", sword(img_cls, I, G, L, 7, width=3), "broad short sword")
    o("curved sword / scimitar", sword(img_cls, S, G, L, 9, curve=3, guard=2), "curved sword")
    o("silver saber", sword(img_cls, SV, G, MAT["blue"], 9, curve=2, guard=2), "silver saber")
    o("broadsword", sword(img_cls, S, I, L, 9, width=3, fuller=True), "broadsword")
    runed = sword(img_cls, SV, GR, PW, 9, width=3, fuller=True)
    o("runed broadsword / elven broadsword", runed, "pale broadsword")
    o("runed broadsword / runesword", runed, "pale broadsword")
    # Excalibur is a long sword; its base picture is the knightly blade.
    o("long sword", sword(img_cls, S, G, MAT["blue"], 10, fuller=False, pommel=G), "long sword")
    o("two-handed sword", sword(img_cls, S, I, L, 10, width=3, fuller=True, guard=4, grip_len=5),
      "two-handed sword")
    o("samurai sword / katana", sword(img_cls, SV, G, MAT["black"], 10, width=2, guard=1, curve=1),
      "katana")
    o("long samurai sword / tsurugi", sword(img_cls, SV, G, MAT["red"], 11, width=2, guard=1,
                                             grip_len=5, curve=1), "long katana")

    # Polearms: one shaft, told apart by their heads.
    heads = {
        "vulgar polearm / partisan": (["...Z..", "..XZ..", ".xXZ..", "XxXZZX", "...x..", "......"],
                                      "winged spearhead"),
        "hilted polearm / ranseur": (["..Z...", "..X...", "Z.X.Z.", ".XXX..", "..x...", "......"],
                                     "three-pronged head"),
        "forked polearm / spetum": (["Z...Z.", ".X.X..", "..XX..", ".xXx..", "......", "......"],
                                    "forked head"),
        "single-edged polearm / glaive": (["...ZZ.", "..XZZ.", ".xXZ..", "xXZ...", "xX....", "......"],
                                          "long single-edged blade"),
        "angled poleaxe / halberd": (["....Z.", "xx.XZ.", "xXXX..", "xXX...", "x.x...", "......"],
                                     "axe and spike"),
        "long poleaxe / bardiche": (["..xxX.", ".xXXZ.", ".xXZ..", ".xXZ..", ".xX...", "..x..."],
                                    "long crescent axe"),
        "pole cleaver / voulge": (["..XZ..", ".xXZZ.", ".xXZZ.", ".xXZ..", "..x...", "......"],
                                  "cleaver blade"),
        "pole sickle / fauchard": (["..XXZ.", ".x..Z.", "....X.", "...X..", "..x...", "......"],
                                   "sickle"),
        "pruning hook / guisarme": (["XXZ...", "x.XZ..", "...X..", "..X...", ".x....", "......"],
                                    "pruning hook"),
        "hooked polearm / bill-guisarme": (["X..Z..", "x.XZ..", "xX.X..", "..X...", ".x....", "......"],
                                           "hook and spike"),
        "pronged polearm / lucern hammer": (["..Z.Z.", ".XXXX.", "Z.XX..", ".XXX..", "..x...", "......"],
                                            "pronged hammer"),
        "beaked polearm / bec de corbin": (["...Z..", "..XZ..", "XXXX..", "xx.X..", "..x...", "......"],
                                           "beaked hammer"),
    }
    for key, (head, note) in heads.items():
        o(key, polearm(img_cls, head, tones(S), top=2, x0=9, y0=1), note)
    o("broad pick / dwarvish mattock",
      polearm(img_cls, ["xXX...", "...XZ.", "...XZZ", "..x.ZZ", ".x....", "......"],
              tones(I), top=0, x0=8, y0=2, butt=-12), "broad pick")
    lance = img_cls(16, 16)
    shaded_band(lance, -13, -6, 15, [W[2], W[0]])
    band(lance, -7, -6, 11, 20, S[1])
    for a in range(-5, 14):
        w = max(1, round(5 - (a + 5) * 4.5 / 18))
        c0 = 15 - (w - 1) // 2
        shaded_band(lance, a, a, c0, [S[2]] + [S[1]] * max(0, w - 2) + ([S[0]] if w > 1 else []))
    o("lance", lance, "lance")

    # Clubs, maces and flails.
    def club(head, pal, top=2, x0=9, y0=1, butt=-12):
        return polearm(img_cls, head, pal, top=top, x0=x0, y0=y0, butt=butt)
    mace = [".XZX.", "XZZZX", "xXZXx", ".xXx.", "....."]
    o("mace", club(mace, tones(I), top=-2, x0=8, y0=2), "mace")
    o("silver mace", club(mace, tones(SV), top=-2, x0=8, y0=2), "silver mace")
    o("morning star", club(["..Z..", ".xXZ.", "ZXZXZ", ".xXx.", "..x.."], tones(I), top=-2, x0=8, y0=2),
      "spiked ball")
    o("war hammer", club(["..xXZ", ".xXXZ", "xXXZ.", ".x...", "....."], tones(I), top=-2, x0=8, y0=2),
      "war hammer")
    clb = img_cls(16, 16)
    shaded_band(clb, -12, -4, 15, [W[2], W[0]])
    shaded_band(clb, -3, 10, 14, [W[2], W[1], W[0]])
    band(clb, 11, 11, 15, 15, W[1])
    o("club", clb, "club")
    hose = img_cls(16, 16)
    for y in range(3, 14):
        x = 4 + round(3 * math.sin(y * 0.9)) + (y - 3) // 2
        _set(hose, x, y, MAT["rubber"][1])
        _set(hose, x + 1, y, MAT["rubber"][0])
    o("rubber hose", hose, "rubber hose")
    staff = img_cls(16, 16)
    shaded_band(staff, -14, 14, 15, [W[2], W[0]])
    band(staff, 12, 13, 14, 17, W[2])
    o("staff / quarterstaff", staff, "quarterstaff")
    aklys = img_cls(16, 16)
    shaded_band(aklys, -10, -2, 15, [W[2], W[0]])
    shaded_band(aklys, -1, 9, 14, [W[2], W[1], W[0]])
    paste(aklys, ["xx.", "x.x", ".xx"], tones(L), 1, 12)
    o("thonged club / aklys", aklys, "club on a thong")
    flail = img_cls(16, 16)
    shaded_band(flail, -13, -3, 15, [W[2], W[0]])
    paste(flail, ["..s.", ".s..", "s...", "s..."], {}, 6, 4)
    paste(flail, [".XZX.", "XZZZX", "xXXXx", ".xxx."], tones(I), 9, 1)
    o("flail", flail, "flail")
    o("bullwhip", grid(["...xXXX...", "..x....X..", ".x......X.", ".x.......X", "..x......X",
                        "...xx....X", ".....xxXX.", "....aAa...", "...aAa....", "..aAa.....",
                        ".aa......."], img_cls, tones(L, MAT["dark wood"])), "coiled whip")

    # Bows and slings.
    def bow(wood, string, tall=12, top_heavy=False):
        img = img_cls(16, 16)
        y0 = (16 - tall) // 2
        for i in range(tall):
            t = (i - (tall - 1) / 2) / ((tall - 1) / 2)
            bend = round(3 * (1 - t * t))
            x = 4 + bend if not top_heavy else 4 + round(3 * (1 - ((i - tall * 0.4) / (tall * 0.6)) ** 2))
            _set(img, x, y0 + i, wood[1])
            _set(img, x + 1, y0 + i, wood[0])
            if 0 < i < tall - 1:
                _set(img, 4, y0 + i, string)
        _set(img, 7, y0 + tall // 2, PAL["n"])
        _set(img, 8, y0 + tall // 2, PAL["n"])
        return img
    o("bow", bow(W, PAL["Q"]), "bow")
    o("runed bow / elven bow", bow(PW, PAL["j"]), "pale bow")
    o("crude bow / orcish bow", bow(DW, PAL["c"], tall=10), "crude bow")
    o("long bow / yumi", bow(MAT["olive"], PAL["Q"], tall=14, top_heavy=True), "tall bow")
    o("sling", grid(["Q........", ".Q.......", "..Q...xx.", "...QxXZXx", "....xXXXx", ".....xxx."],
                    img_cls, tones(L)), "sling")
    o("crossbow", grid(["..x....x..", "...xxxx...", "....aA....", "x..xaAx..x", ".xx.aA.xx.",
                        "....aA....", "....aA....", "....aA....", "....aa...."], img_cls,
                       tones(I, W) | {"x": PAL["s"]}), "crossbow")
    return out


# --- armour -------------------------------------------------------------------

def pattern(img, m, fn):
    """Mark `img`'s pixels of tone m[1] (the middle one) by fn(x, y): 0 the
    dark tone, 2 the light, None as it is."""
    for y in range(16):
        for x in range(16):
            if img.px[y * 16 + x] == m[1]:
                t = fn(x, y)
                if t is not None:
                    img.px[y * 16 + x] = m[t]
    return img


CUIRASS = [".xXx....xXx.", "xXZZx..xZZXx", "xXZZZXXZZZXx", "xXXZZZZZZXXx", ".xXZZXXZZXx.",
           ".xXXXXXXXXx.", ".xXXXXXXXXx.", ".xXXXXXXXXx.", ".xxXXXXXXxx.", "..xxxxxxxx.."]
SHIRT = ["xXZx....xZXx", "XZZZXxxXZZZX", "XZZZZZZZZZZX", "xXxZZZZZZxXx", "..xZZZZZZx..",
         "..xZZZZZZx..", "..xZZZZZZx..", "..xXZZZZXx..", "..xxxxxxxx.."]
CLOAK = ["...xXXXXx...", "..xXZZZZXx..", "..xXZXXZXx..", ".xXZZXXZZXx.", ".xXZZXXZZXx.",
         ".xXZXXXXZXx.", "xXZZXXXXZZXx", "xXZXXXXXXZXx", "xXZXXXXXXZXx", "xxxxxxxxxxxx"]
HELM = ["...xXXZ...", "..xXXZZZ..", ".xXXXZZZX.", ".xXXXXZXX.", ".xXXXXXXX.", ".xx....xx.",
        ".xx....xx.", ".x......x."]
GLOVE = ["..x.x.x...", ".xXxXxXx..", ".xXZXZXZx.", ".xXZZZZZx.", "xXxZZZZZx.", "xXXZZZZZx.",
         ".xXXZZZXx.", "..xXXXXx..", "..aAAAAa..", "..aaaaaa.."]
BOOT_HIGH = ["..xXZZx...", "..xXZZx...", "..xXZZx...", "..xXZZx...", "..xXZZx...", "..xXZZXx..",
             "..xXZZZXXx", ".xXXZZZZZX", ".aaaaaaaaa"]
BOOT_LOW = ["..xXZx....", "..xXZXXx..", ".xXZZZZXXx", ".xXZZZZZZX", ".aaaaaaaaa"]
BOOT_MID = ["..xXZZx...", "..xXZZx...", "..xXZZx...", "..xXZZXx..", "..xXZZZXXx", ".xXXZZZZZX",
            ".aaaaaaaaa"]
SHIELD = ["xXXXXXXXXx", "xXZZZZZZXx", "xXZZZZZZXx", "xXZZZZZZXx", "xXZZZZZZXx", ".xXZZZZXx.",
          ".xXZZZZXx.", "..xXZZXx..", "...xXXx...", "....xx...."]
ROUND = ["...xxxx...", ".xxXXXXxx.", ".xXZZZZXx.", "xXZZZZZZXx", "xXZZZZZZXx", "xXZZZZZZXx",
         "xXZZZZZZXx", ".xXZZZZXx.", ".xxXXXXxx.", "...xxxx..."]
DRAGONS = ("gray", "gold", "silver", "shimmering", "red", "white", "orange", "black", "blue",
           "green", "yellow")


def dragon(name):
    return {"gray": [0x5A5A66FF, 0x7E7E8AFF, 0xA4A4B0FF], "gold": MAT["gold"], "silver": MAT["steel"],
            "shimmering": [0x4A6A9AFF, 0x8AB0D8FF, 0xD8B0F0FF], "red": MAT["red"],
            "white": [0xD8D0C0FF, 0xF4F0E8FF, 0xFFFFFFFF], "orange": MAT["orange"], "black": MAT["black"],
            "blue": MAT["blue"], "green": MAT["green"], "yellow": [0xB09030FF, 0xE8C848FF, 0xFFF1A0FF]}[name]


def armour(img_cls):
    out = {}
    S, I, D, L = MAT["steel"], MAT["iron"], MAT["dark iron"], MAT["leather"]

    def o(key, img, note):
        out[key] = (outlined(img), note)

    def shape(rows, m, pal2=None, fn=None):
        img = grid(rows, img_cls, tones(m, pal2 or MAT["gold"]))
        return pattern(img, m, fn) if fn else img

    # Helmets, by appearance.
    cap = ["....xXZ.....", "...xXXZZ....", "..xXXXXZZ...", ".xXXXXXXZX..", "xxXXXXXXXXx.",
           "xxxxxxxxxxx."]
    elven = shape(cap, L)
    paste(elven, ["A", "a"], tones(L, MAT["green"]), 6, 6)
    o("leather hat / elven leather helm", elven, "leather cap with a leaf")
    o("iron skull cap / orcish helm", shape(["...xXXZ...", "..xXXXZZ..", ".xXXXXXZX.", ".xXXXXXXX.",
                                             ".xxxxxxxx."], D, fn=lambda x, y: 2 if y == 8 and x % 2 else None),
      "iron skull cap")
    o("hard hat / dwarvish iron helm", shape(["....xXXZ....", "...xXXXZZ...", "..xXXXXXZX..",
                                              "..xXXXXXXX..", "xxXXXXXXXXxx", "xxxxxxxxxxxx",
                                              "....aaaa...."], I, L), "hard hat")
    o("fedora", shape(["....xX.XZ...", "...xXXxXZZ..", "...xXXXXZZ..", "...aaaaaaa..", ".xxXXXXXXXx.",
                       "xxxxxxxxxxxx"], MAT["brown"], MAT["black"]), "fedora")
    cone = shape([".....Z.....", ".....ZX....", "....xZX....", "....xZXX...", "...xXZXX...",
                  "...xXGXXX..", "..xXXXXXX..", "..xXXXXXXX.", "xxxxxxxxxxx"], MAT["blue"])
    o("conical hat / cornuthaum", cone, "conical hat with a star")
    o("conical hat / dunce cap", cone, "conical hat with a star")
    o("dented pot", shape(["..xXXXXZx...", "..xXXXZZx...", "..xXXXXZx...", "..xXX.XZx...",
                           "..xXXXXXxxxx", "...xxxxx...."], I), "pot with a handle")
    o("crystal helmet / helm of brilliance", shape(HELM, MAT["crystal"]), "crystal helmet")
    o("plumed helmet / helmet", shape(["....aAd...", "....aAd...", "...xXZZ...", "..xXXZZZ..",
                                       ".xXXXZZZX.", ".xXXXXZXX.", ".xXXXXXXX.", ".xx....xx.",
                                       ".xx....xx."], S, MAT["red"]), "helmet with a plume")
    etched = shape(HELM, S)
    paste(etched, ["G.G.G", ".G.G."], {}, 6, 6)
    o("etched helmet / helm of caution", etched, "etched helmet")
    o("crested helmet / helm of opposite alignment",
      shape(["....dd....", "...xdAZ...", "..xXdAZZ..", ".xXXdAZZX.", ".xXXXXZXX.", ".xXXXXXXX.",
             ".xx....xx.", ".xx....xx."], S), "crested helmet")
    o("visored helmet / helm of telepathy",
      shape(["...xXXZ...", "..xXXZZZ..", ".xXXXZZZX.", ".xXXXXZXX.", ".xXXXXXXX.", ".xKKKKKKx.",
             ".xXXXXXXx.", ".xXX.XXXx.", ".xx....xx."], S), "visored helmet")

    # Dragon scale mail, and the scales on their own.
    for colour in DRAGONS:
        m = dragon(colour)
        o("%s dragon scale mail" % colour,
          paste(shape(CUIRASS, m, fn=lambda x, y: 0 if y % 2 == 0 and (x + y // 2) % 3 == 0 else
                      (2 if x in (7, 8) else None)), ["Z..Z", ".ZZ."], tones(m), 6, 2),
          "%s dragon scale mail" % colour)
        o("%s dragon scales" % colour, shape(["...xXZ......", "..xXXZZ.....", ".xXXXXZ.xXZ.",
                                              ".xXXXXXxXXZZ", "..xxXxXXXXXZ", "xXZ.xxXXXXX.",
                                              "xXXZZ.xxxxx.", "xXXXXZ......", ".xxxxx......"], m),
          "%s scales" % colour)

    # Body armour: one shape, by material and how it is made.
    plates = lambda x, y: 0 if x == 7 or y in (9, 11) else None  # noqa: E731
    links = lambda x, y: 0 if (x + y) % 2 == 0 else None  # noqa: E731
    rings = lambda x, y: 0 if x % 2 == 0 and y % 2 == 0 else None  # noqa: E731
    o("plate mail", shape(CUIRASS, S, fn=plates), "plate mail")
    o("crystal plate mail", shape(CUIRASS, MAT["crystal"], fn=lambda x, y: 2 if (x + y) % 5 == 0 else None),
      "crystal plate mail")
    o("bronze plate mail", shape(CUIRASS, MAT["bronze"], fn=plates), "bronze plate mail")
    o("splint mail", shape(CUIRASS, I, fn=lambda x, y: 0 if x % 2 == 0 else None), "splint mail")
    o("banded mail", shape(CUIRASS, S, fn=lambda x, y: 0 if y % 2 == 1 else None), "banded mail")
    o("dwarvish mithril-coat", shape(CUIRASS, MAT["mithril"], fn=lambda x, y: 2 if (x * 3 + y) % 7 == 0
                                     else None), "mithril coat")
    o("elven mithril-coat", shape(CUIRASS, MAT["mithril"], fn=lambda x, y: 0 if x == 7 and y > 8 else
                                  (2 if (x + y * 2) % 6 == 0 else None)), "fine mithril coat")
    o("chain mail", shape(CUIRASS, S, fn=links), "chain mail")
    o("crude chain mail / orcish chain mail", shape(CUIRASS, D, fn=links), "crude chain mail")
    o("scale mail", shape(CUIRASS, MAT["bronze"], fn=lambda x, y: 0 if y % 2 == 0 and x % 2 == 0 else
                          (2 if y % 2 == 1 and x % 2 == 1 else None)), "scale mail")
    studded = shape(CUIRASS, L)
    for y in range(16):
        for x in range(16):
            if studded.px[y * 16 + x] == L[1] and x % 2 == 1 and y % 2 == 0:
                studded.px[y * 16 + x] = PAL["S"]
    o("studded leather armor", studded, "studded leather")
    o("ring mail", shape(CUIRASS, I, fn=rings), "ring mail")
    o("crude ring mail / orcish ring mail", shape(CUIRASS, D, fn=rings), "crude ring mail")
    o("leather armor", shape(CUIRASS, L, fn=lambda x, y: 0 if x == 7 and y > 6 else None), "leather armour")
    o("leather jacket", shape(["xXZx....xZXx", "XZZZXx.XZZZX", "XZZXdx.xdZZX", "xXxXdx.xdxXx",
                               "..xXXx.xXXx.", "..xXXx.xXXx.", "..xXXx.xXXx.", "..xxxx.xxxx."],
                              MAT["black"], MAT["silver"]), "leather jacket")
    hawaii = shape(SHIRT, MAT["cyan"])
    for x, y in ((5, 6), (9, 7), (6, 9), (8, 10), (10, 9)):
        hawaii.px[y * 16 + x] = PAL["R"]
        hawaii.px[y * 16 + x + 1] = PAL["G"]
    o("Hawaiian shirt", hawaii, "flowered shirt")
    o("T-shirt", shape(SHIRT, MAT["white"]), "T-shirt")
    o("mummy wrapping", shape(["...xXXZZ...", "..xXZZZZZ..", ".xXXxZZxZZ.", ".xXZZxZZZx.", "..xXZZxZx..",
                               "...xxXZx...", "....xXZZx..", ".....xXZZx.", "......xxx.."], MAT["tan"]),
      "linen wrappings")

    # Cloaks, by appearance.
    o("faded pall / elven cloak", shape(CLOAK, MAT["olive"]), "faded grey-green cloak")
    o("coarse mantelet / orcish cloak", shape(CLOAK, MAT["dark wood"],
                                              fn=lambda x, y: 0 if (x * 7 + y * 3) % 5 == 0 else None),
      "coarse brown mantle")
    o("hooded cloak / dwarvish cloak", shape(["...xXXXXx...", "..xXZZZZXx..", "..xXKKKKXx..", "..xXKKKKXx..",
                                              ".xXZXXXXZXx.", ".xXZXXXXZXx.", "xXZZXXXXZZXx",
                                              "xXZXXXXXXZXx", "xxxxxxxxxxxx"], MAT["brown"]), "hooded cloak")
    o("slippery cloak / oilskin cloak", shape(CLOAK, MAT["dark green"],
                                              fn=lambda x, y: 2 if (x - y) % 4 == 0 else None), "glossy cloak")
    o("robe", shape(["...xXXXXx...", "..xXZZZZXx..", ".xXZZXXZZXx.", "xXZZXXXXZZXx", "XZx.XXXX.xZX",
                     "...xXaaXx...", "...xXXXXx...", "..xXXXXXXx..", "..xXXXXXXx..", "..xxxxxxxx.."],
                    MAT["red"]), "red robe")
    o("apron / alchemy smock", shape(["...xx..xx...", "...x....x...", "..xXZZZZXx..", "..xXZZZZXx..",
                                      "aaaaaaaaaaaa", "..xXZZZZXx..", "..xXZAAZXx..", "..xXZAAZXx..",
                                      "..xXZZZZXx..", "..xxxxxxxx.."], MAT["white"], MAT["cloth"]), "apron")
    o("leather cloak", shape(CLOAK, L), "leather cloak")
    o("tattered cape / cloak of protection", shape(CLOAK[:-1] + ["x.xx.x.xx.xx"], MAT["purple"]),
      "tattered cape")
    o("opera cloak / cloak of invisibility",
      shape(["...xXXXXx...", "..xXZZZZXx..", "..xXZrrZXx..", ".xXZrrrrZXx.", ".xXZrrrrZXx.", ".xXZrrrrZXx.",
             "xXZZrrrrZZXx", "xXZrrrrrrZXx", "xXZrrrrrrZXx", "xxxxxxxxxxxx"], MAT["black"]),
      "black cloak lined red")
    o("ornamental cope / cloak of magic resistance",
      shape(["...dAAAAd...", "..dXZZZZXd..", "..AXZXXZXA..", ".AXZZXXZZXA.", ".AXZZXXZZXA.", ".AXZXXXXZXA.",
             "AXZZXXXXZZXA", "AXZXXXXXXZXA", "AXZXXXXXXZXA", "aaaaaaaaaaaa"], MAT["violet"]),
      "cope trimmed in gold")
    o("piece of cloth / cloak of displacement",
      shape(["xXXXXXXXXZ", "xXZZZZZZZZ", "xXZXXXXXZZ", "xXZXXXXXZx", "xXXXXXXXXx", "xXXXXXXXXx",
             ".xxXXXXXxx", "...xxxxx.."], MAT["cloth"]), "folded cloth")

    # Shields.
    wooden = shape(SHIELD, MAT["wood"], I, fn=lambda x, y: 0 if x in (5, 10) else None)
    paste(wooden, ["AA", "AA"], tones(MAT["wood"], I), 7, 6)
    for key in ("wooden shield / small shield", "wooden shield / shield of drain resistance",
                "wooden shield / shield of shock resistance"):
        o(key, wooden, "wooden shield")
    B, GN = MAT["blue"], MAT["green"]
    elven = shape(SHIELD, B)
    for i, p in enumerate(elven.px):
        if i % 16 >= 8 and p in B:
            elven.px[i] = GN[B.index(p)]
    o("blue and green shield / elven shield", elven, "blue and green shield")
    uruk = shape(SHIELD, MAT["black"])
    paste(uruk, ["Y.Y.Y", "YYYYY", ".YYY.", ".YY.."], {}, 6, 5)
    o("white-handed shield / Uruk-hai shield", uruk, "black shield, white hand")
    orc = shape(SHIELD, D)
    paste(orc, [".RRR.", "RrKrR", ".RRR."], {}, 6, 6)
    o("red-eyed shield / orcish shield", orc, "shield with a red eye")
    dwarf = shape(ROUND, I, fn=lambda x, y: 0 if (x - 7.5) ** 2 + (y - 7.5) ** 2 < 3 else None)
    o("large round shield / dwarvish roundshield", dwarf, "round iron shield")
    mirror = shape(ROUND, MAT["silver"])
    paste(mirror, ["Y.", ".Y"], {}, 5, 5)
    o("polished silver shield / shield of reflection", mirror, "polished silver shield")

    # Gloves, by appearance.
    o("old gloves / leather gloves", shape(GLOVE, L, L, lambda x, y: 0 if (x * 5 + y) % 6 == 0 else None),
      "worn leather gloves")
    o("padded gloves / gauntlets of fumbling", shape(GLOVE, MAT["cloth"], MAT["cloth"],
                                                     lambda x, y: 0 if (x + y) % 3 == 0 else None),
      "padded gloves")
    o("riding gloves / gauntlets of power", shape(GLOVE, MAT["black"], MAT["brown"]), "riding gloves")
    o("fencing gloves / gauntlets of dexterity", shape(GLOVE, MAT["white"], MAT["white"]),
      "white fencing gloves")

    # Boots, by appearance.
    o("walking shoes / low boots", shape(BOOT_LOW, MAT["brown"], MAT["black"]), "walking shoes")
    o("hard shoes / iron shoes", shape(BOOT_LOW, I, D), "iron shoes")
    o("jackboots / high boots", shape(BOOT_HIGH, MAT["black"], D), "tall black boots")
    o("combat boots / speed boots", shape(BOOT_HIGH, MAT["olive"], MAT["black"],
                                          lambda x, y: 2 if x == 7 and y % 2 == 0 else None),
      "laced combat boots")
    o("jungle boots / water walking boots", shape(BOOT_MID, MAT["green"], MAT["dark green"]), "jungle boots")
    o("hiking boots / jumping boots", shape(BOOT_MID, MAT["brown"], MAT["red"],
                                            lambda x, y: 2 if x == 7 and y % 2 == 1 else None), "hiking boots")
    mud = shape(BOOT_MID, MAT["dark wood"], MAT["olive"])
    paste(mud, ["v.v..vv", "vvv.vvvv"], {}, 3, 9)
    o("mud boots / elven boots", mud, "mud-caked boots")
    buckled = shape(BOOT_MID, [0x5A2028FF, 0x8A3A40FF, 0xB86068FF], MAT["black"])
    paste(buckled, ["GGG", "G.G", "GGG"], {}, 5, 6)
    o("buckled boots / kicking boots", buckled, "oxblood boots with a buckle")
    riding = shape(BOOT_HIGH, MAT["dark wood"], MAT["black"])
    paste(riding, ["Y"], {}, 3, 12)
    o("riding boots / fumble boots", riding, "riding boots with a spur")
    o("snow boots / levitation boots", shape(["..ddddd...", "..xXZZx...", "..xXZZx...", "..xXZZXx..",
                                              "..xXZZZXXx", ".xXXZZZZZX", ".aaaaaaaaa"],
                                             MAT["blue"], MAT["white"]), "fur-topped boots")
    return out


# --- food ---------------------------------------------------------------------

def _pile(img_cls, rows, pal, spots):
    """`rows` drawn at each (x, y) of `spots`, back to front, outlined each."""
    img = img_cls(16, 16)
    for x, y in spots:
        img = img.over(outlined(paste(img_cls(16, 16), rows, pal, x, y)))
    return img


def food(img_cls):
    out = {}

    def o(key, img, note, variants=None):
        out[key] = (outlined(img), note, variants or [])

    def g(rows, m, m2=None, m3=None):
        return grid(rows, img_cls, tones(m, m2, m3))

    meat = [0x8A3A3AFF, 0xB85A50FF, 0xE09080FF]
    # Meat: by shape.
    o("tripe ration", g(["..xXXXZZ..", ".xXZZXXZZ.", "xXXxXZZXZx", "xXZZXXxXXx", ".xXXZZXXx.",
                         "..xxxxxx.."], [0x9A6A60FF, 0xC89488FF, 0xEAC4B8FF]), "folds of tripe")
    corpse = ["......AdA..", "xXXXZZXAd..", "XZZZZZZXx..", "XXXZZZXXXxx", ".xXXXXXXXx.", "..dA..dA..."]
    pal = tones(meat, MAT["bone"])
    o("corpse", g(corpse, meat, MAT["bone"]), "carcass",
      [_pile(img_cls, corpse, pal, [(1, 3), (4, 8)]),
       _pile(img_cls, corpse, pal, [(0, 2), (5, 4), (2, 9)])])
    egg = [".xZ.", "xXZZ", "xXXZ", ".xx."]
    epal = tones(MAT["white"])
    o("egg", g(["..xZZ..", ".xXZZZ.", "xXXZZZZ", "xXXXZZZ", "xXXXXZX", ".xXXXX.", "..xxx.."], MAT["white"]),
      "egg", [_pile(img_cls, egg, epal, [(4, 6), (8, 7)]),
              _pile(img_cls, egg, epal, [(4, 5), (8, 6), (6, 9)])])
    brown = [0x5A3020FF, 0x8A5030FF, 0xB87A50FF]
    o("meatball", g(["..xXZ..", ".xXXZZ.", "xXXXXZZ", "xXXXXXZ", ".xXXXX.", "..xxx.."], brown), "meatball")
    o("meat stick", g(["........xZ", ".......xXZ", "......xXZ.", ".....xXZ..", "....xXZ...",
                       "...xXZ....", "..xXZ.....", ".xXZ......", "xXZ.......", "xx........"], brown),
      "stick of jerky")
    o("enormous meatball", g(["....xXXZZ....", "..xXXXXXZZZ..", ".xXXXXXXXZZZ.", "xXXxXXXXXXZZZ",
                              "xXXXXXxXXXXZZ", "xXXXXXXXXXXXZ", "xXxXXXXXXxXXX", ".xXXXXXXXXXX.",
                              "..xXXXXXXXX..", "....xxxxx...."], brown), "huge meatball")
    o("meat ring", g(["..xXXZ..", ".xXZZZX.", "xXZ..ZXx", "xX....Xx", "xXx..xXx", ".xXXXXx.",
                      "..xxxx.."], brown), "ring of meat")
    blob = ["...xXZ...", "..xXXZZ..", ".xXXXXZZ.", "xXXXXXXZx", "xXXXXXXXx", ".xxXXXxx.", "...xxx..."]
    o("glob of gray ooze", g(blob, MAT["grey"]), "grey glob")
    o("glob of brown pudding", g(blob, brown), "brown glob")
    o("glob of green slime", g(blob, MAT["light green"]), "green glob")
    o("glob of black pudding", g(blob, MAT["black"]), "black glob")
    # Leaves and plants.
    o("kelp frond", g(["...xZ..", "..xXZ..", "..xZ...", ".xXZ...", ".xZZ...", "..xXZ..", "...xZ..",
                       "..xXZ..", "..xZ...", ".xX....", ".x....."], MAT["dark green"]), "kelp frond")
    o("eucalyptus leaf", g(["......xZ", ".....xXZ", "....xXZZ", "...xXZZ.", "..xXZZ..", ".xXZZ...",
                            ".xXZ....", "xX......"], [0x3A6A60FF, 0x6A9A88FF, 0xA8CCBCFF]), "eucalyptus leaf")
    o("sprig of wolfsbane", g(["..ada...", ".adAda..", "..aAa...", "...X....", "..xX.a..", "...Xada.",
                               "...X.a..", "...X....", "..xX...."], MAT["green"], MAT["violet"]),
      "violet flowers")
    o("clove of garlic", g(["...ZX...", "...ZX...", "..xZZX..", ".xXZZZX.", "xXXZZZZX", "xXXZZZZX",
                            ".xXXXXx.", "..xxxx.."], MAT["white"]), "garlic")
    # Fruit and vegetables.
    leaf = MAT["green"]
    o("apple", g(["....a...", "...aA...", ".xxX.XZ.", "xXXXXZZZ", "xXXXXXZZ", "xXXXXXXZ", ".xXXXXX.",
                  "..xxxx.."], MAT["red"], leaf), "apple")
    o("orange", g(["....aA..", "..xXXZ..", ".xXXXZZ.", "xXXXXXZZ", "xXXXXXXZ", ".xXXXXX.", "..xxxx.."],
                  MAT["orange"], leaf), "orange")
    pear = [0x7A8A2AFF, 0xB0C04AFF, 0xE0E890FF]
    o("pear", g(["...a....", "...xZ...", "..xXZ...", "..xXZZ..", ".xXXXZZ.", "xXXXXXZZ", "xXXXXXXZ",
                 ".xXXXXX.", "..xxxx.."], pear, leaf), "pear")
    o("melon", g(["...xXXXZ...", ".xXxXXxZZZ.", "xXXxXXxXXZZ", "xXXxXXxXXXZ", "xXXxXXxXXXX", ".xXxXXxXXx.",
                  "...xxxxx..."], MAT["green"]), "striped melon")
    o("banana", g(["........xZ", ".......xXZ", "......xXZ.", ".....xXZZ.", "xx.xxXXZ..", ".xXXXXZ...",
                   "..xxxx...."], MAT["yellow"]), "banana")
    o("carrot", g(["......a.a", ".......Aa", "......xX.", ".....xXZ.", "....xXZ..", "...xXZ...",
                   "..xXZ....", ".xX......", "x........"], MAT["orange"], leaf), "carrot")
    o("slime mold", g(["..xXXZ..", ".xXdXZZ.", "xXXXXdZZ", "xXdXXXXZ", "xXXXXdXx", ".xXXXXx.", "..xxxx.."],
                      MAT["pink"], MAT["white"]), "spotted slime mold")
    o("lump of royal jelly", g(["...xZZ..", "..xXZZZ.", ".xXXXZZZ", "xXXXXXZZ", "xXXXXXXX", ".xxxxxxx"],
                               [0xB08A20FF, 0xE8C040FF, 0xFFF0A0FF]), "lump of royal jelly")
    # Baked and packed.
    o("cream pie", g(["...ZdZdZ...", "..dZdZdZd..", ".xXXXXXXXx.", "xXZZZZZZZXx", "xXXXXXXXXXx",
                      ".xxxxxxxxx."], MAT["pale wood"], MAT["white"]), "cream pie")
    o("candy bar", g(["xXXXXXXXXZ", "xaAddAaXXZ", "xaAAAAaXXZ", "xXXXXXXXXx", ".xxxxxxxxx"],
                     MAT["red"], MAT["white"]), "candy bar")
    o("fortune cookie", g(["...xXZZ..", "..xXXXZZ.", ".xXX.XXZZ", "xXX...XXZ", "xXx...xXx", ".xx...xx."],
                          MAT["pale wood"]), "fortune cookie")
    o("pancake", g(["..xXZZZZx..", ".xXXXXXXXx.", "xaaaaaaaaax", "xXXXXZZZXXx", "xaaaaaaaaax",
                    ".xxxxxxxxx."], MAT["pale wood"], MAT["wood"]), "stack of pancakes")
    o("lembas wafer", g(["...aAAd...", "..aAAAdd..", ".xXZZZZZX.", "xXZZZZZZZX", ".xXXXXXXx.",
                         "..xxxxxx.."], MAT["tan"], MAT["green"]), "wafer in a leaf")
    o("cram ration", g(["xXXXXXXZ", "xXZZZZXZ", "xXZXXZXZ", "xXZZZZXZ", "xXXXXXXX", "xxxxxxxx"],
                       MAT["tan"]), "cram cake")
    o("food ration", g(["..aa......", "xXaaXXXXZ.", "xXaaZZZZZx", "xXaaZZZZXx", "xXaaXXXXXx", "xXaaXXXXXx",
                        ".xxxxxxxxx"], MAT["cloth"], MAT["brown"]), "parcel of food")
    o("K-ration", g(["xXXXXXXZ", "xXdXdXXZ", "xXddXXXZ", "xXdXdXXZ", "xXXXXXXx", "xxxxxxxx"],
                    MAT["olive"], MAT["white"]), "small olive box")
    o("C-ration", g([".xXXXZ.", "xXXXXZZ", "xaaaaaa", "xXdXdZZ", "xXddXZZ", "xXdXdZZ", "xaaaaaa",
                     ".xxxxx."], MAT["olive"], MAT["black"]), "olive can")
    o("tin", g([".xXXZZ.", "xXXXZZZ", "xaaaaaa", "xXXXZZZ", "xXXXZZZ", "xaaaaaa", ".xxxxx."],
               MAT["steel"], MAT["iron"]), "tin can")
    return out


# --- tools ----------------------------------------------------------------------

def tools(img_cls):
    out = {}

    def o(key, img, note):
        out[key] = (outlined(img), note)

    def g(rows, m, m2=None, m3=None):
        return grid(rows, img_cls, tones(m, m2, m3))

    S, I, W, L, G = MAT["steel"], MAT["iron"], MAT["wood"], MAT["leather"], MAT["gold"]
    sack = g(["....aa....", "...xAAx...", "....xx....", "..xXXZZ...", ".xXXXXZZ..", "xXXXXXXZZ.",
              "xXXXXXXXZx", "xXXXXXXXXx", ".xXXXXXXx.", "..xxxxxx.."], MAT["cloth"], L)
    for key in ("bag / sack", "bag / oilskin sack", "bag / bag of holding", "bag / bag of tricks"):
        o(key, sack, "tied bag")
    o("lock pick", g(["........Z", ".......X.", "......X..", ".....X...", "....X....", "...aa....",
                      "..aAa....", ".aAa.....", "aa......."], S, W), "lock pick")
    o("credit card", grid(["xXXXXXXXXZ", "xaaaaaaaaZ", "xXXXXXXXXZ", "xXdddXXXXZ", "xXXXXXXXXx",
                           "xxxxxxxxxx"], img_cls, tones(MAT["blue"], MAT["gold"]) | {"a": PAL["K"]}),
      "credit card")
    o("brass lantern", g(["...xx...", "..x..x..", "..xXZx..", ".xXXZZx.", ".xGYYGx.", ".xGYYGx.",
                          ".xGGGGx.", ".xXXXZx.", "xXXXXXZx", ".xxxxxx."], G), "brass lantern")
    # A lamp, one picture for the oil lamp and the magic lamp alike.
    lamp = g([".....dd.....", ".....Ad.....", "....xXZ.....", "xx.xXXZZ....", "x.xXXXXZZxxZ",
              "xxXXXXXXXXx.", "..xXXXXXXx..", "...xxXXxx...", "..xXXXXXZx..", "..xxxxxxxx.."],
             G, MAT["orange"])
    o("lamp / oil lamp", lamp, "brass lamp")
    o("lamp / magic lamp", lamp, "brass lamp")
    o("expensive camera", g(["..xXZ.....", "xXXXXXXXXZ", "xXXaAAdXXZ", "xXaAKKAdXZ", "xXaAKKAaXx",
                             "xXXaAAaXXx", "xxxxxxxxxx"], MAT["black"], MAT["steel"]), "camera")
    o("looking glass / mirror", _mirror(img_cls), "hand mirror")
    # The crystal ball: a glass orb with a glint, on a gold stand.
    o("glass orb / crystal ball", g(["...xXXZ...", "..xXXZZY..", ".xXXXXZZZ.", ".xXXXXXZZ.",
                                     ".xXXXXXXZ.", "..xXXXXX..", "...xxxx...", "..aAAAdd..",
                                     ".aaaaaaaa."], MAT["crystal"], G), "crystal ball on a stand")
    o("lenses", g(["............", ".aaaa..aaaa.", "aXZZXaaXZZXa", "aXXZXa.aXXZa", ".aaaa..aaaa."],
                  MAT["crystal"], MAT["black"]), "spectacles")
    o("blindfold", g([".........xX", "........xX.", "xXXXXXXXXX.", "xXZZZZZZXX.", "xXXXXXXXXx.",
                      "........xX.", ".........xX"], MAT["black"]), "blindfold")
    o("towel", g(["xXXXXXXXXZ", "xXZZZZZZZZ", "xaaaaaaaaa", "xXZZZZZZZZ", "xaaaaaaaaa", "xXXXXXXXXZ",
                  "xxxxxxxxxx"], MAT["white"], MAT["red"]), "striped towel")
    o("saddle", g(["xX.......xX.", "xXXx...xXXX.", ".xXXZZZZXXx.", ".xXZZZZZZXx.", "..xXXXXXXx..",
                   "...aa..aa...", "...a....a...", "...d....d..."], L, S), "saddle")
    o("leash", g(["..xXXx....", ".x....x...", ".x....x...", "..xXXx....", ".....x....", "......x...",
                  ".......x..", "......xXZ.", "......xXx."], L), "leash and collar")
    o("stethoscope", g(["..x..x...", "..x..x...", "..x..x...", "...xx....", "....x....", "....x....",
                        "....x.aA.", "....xaAdA", ".....aAAa", "......aa."], MAT["black"], S), "stethoscope")
    # The tinning kit: an open case, its blade and its tin.
    o("tinning kit", g(["xXXXXXXXXXZ", "xaaaaaaaaaZ", "xaSSSa.dTa.", "xaaaaa.yTa.", "xXXXXXXXXXx",
                        "xXZZZZZZZXx", "xXXXXXXXXXx", "xxxxxxxxxxx"], MAT["red"], MAT["dark wood"], S),
      "open tinning kit")
    o("tin opener", g(["........Z", ".......XZ", "......XZ.", ".....XZ..", "....aa...", "...aAa...",
                       "..aAa....", ".aAa.....", ".aa......"], S, MAT["red"]), "tin opener")
    o("can of grease", g([".xXXZZ.", "xXXXZZZ", "xaaaaaa", "xXdddXZ", "xXdXdXZ", "xXdddXZ", "xaaaaaa",
                          ".xxxxx.", "..k...."], MAT["olive"], MAT["black"]), "grease can")
    o("figurine", g(["...ZX...", "..xZXx..", "...Xx...", "..ZXXx..", ".Z.XXx..", "...Xx...", "..xX.x..",
                     ".aaaaaa.", ".aaaaaa."], MAT["bone"], MAT["wood"]), "figurine")
    o("magic marker", g(["........d", ".......dA", "......xX.", ".....xXZ.", "....xXZ..", "...xXZ...",
                         "..xXZ....", ".aA......", "aA......."], MAT["black"], MAT["red"]), "marker")
    o("land mine", g(["....aa....", "..xXXZZx..", ".xXXXXZZx.", "xXXXXXXXZx", "xxxxxxxxxx"],
                     MAT["olive"], MAT["red"]), "land mine")
    o("beartrap", g(["x.x.x..x.x.x", "XxXxX..XxXxX", "XZZZX..XZZZX", ".XXXXxxXXXX.", "..xxXaaXxx..",
                     ".....aa....."], I, MAT["dark iron"]), "open bear trap")
    whistle = g(["xXXXXXZZ..", "XZZZZZZZXx", "xXXXXX.XXx", ".......xx."], MAT["steel"])
    o("whistle / tin whistle", whistle, "whistle")
    o("whistle / magic whistle", whistle, "whistle")
    flute = g(["........xZ", ".......xXZ", "......xKZ.", ".....xXZ..", "....xKZ...", "...xXZ....",
               "..xKZ.....", ".xXZ......", "xXZ.......", "xx........"], W)
    o("flute / wooden flute", flute, "flute")
    o("flute / magic flute", flute, "flute")
    horn = g(["xx........", "XZx.......", ".XZx......", "..XZx.....", "..xXZxx...", "...xXZZx..",
              "....xXZZXx", "....xXXZZx", ".....xxXXx", ".......xx."], MAT["bone"])
    for key in ("horn / tooled horn", "horn / frost horn", "horn / fire horn", "horn / horn of plenty"):
        o(key, horn, "horn")
    harp = g(["xXZ.......", "xXdZx.....", "xXa.dXx...", "xXa.a.dZx.", "xXa.a.a.Zx", "xXa.a.a.xX",
              "xXa.a.a.xX", "xXa.a.xXX.", "xXa.xXX...", "xXXXX.....", "xxx......."], G, MAT["white"])
    o("harp / wooden harp", harp, "harp")
    o("harp / magic harp", harp, "harp")
    o("bell", g(["....aa....", "...xXZ....", "..xXXZZ...", "..xXXZZ...", ".xXXXXZZ..", ".xXXXXXZ..",
                 "xXXXXXXXZ.", "xxxxxxxxx.", "....aa...."], MAT["bronze"], MAT["dark iron"]), "bronze bell")
    o("bugle", g(["xX........", "XZXXXXXXx.", "xXZZZZZXXx", ".......XXx", "..xXXXXXx.", "..xxxxxx.."],
                 G), "bugle")
    drum = g(["..xXXXZZ..", ".xZZZZZZZ.", "xXZZZZZZZZ", "xaXXaXXaXx", "xXaXaXaXXx", "xXXaXXXaXx",
              ".xxxxxxxx."], MAT["red"], MAT["white"])
    o("drum / leather drum", drum, "drum")
    o("drum / drum of earthquake", drum, "drum")
    pick = img_cls(16, 16)
    shaft(pick, -12, 4, W)
    paste(pick, ["xXXZ...", "...xXZ.", "....XZZ", "...x.XZ", "..x..XZ", "......Z"], tones(I), 8, 1)
    o("pick-axe", pick, "pick-axe")
    o("grappling hook", g(["..xXZ.....", "...XZ.....", "...XZ.....", "X..XZ..Z..", "XZ.XZ.XZ..",
                           ".XZXZXZ...", "..XXXZ....", "...xx.....", "....a.....", ".....a....",
                           "....a.....", "...a......"], I, L), "grappling hook")
    # The unicorn horn: a long twisted spiral.
    uni = img_cls(16, 16)
    for a in range(-13, 14):
        w = 3 if a < -4 else (2 if a < 8 else 1)
        c0 = 15 - (1 if w == 3 else 0)
        for k in range(w):
            twist = ((a + k) // 2) % 3
            at(uni, a, c0 + k, MAT["white"][2] if twist == 0 else
               (MAT["white"][1] if twist == 1 else MAT["bone"][1]))
    o("unicorn horn", uni, "twisted unicorn horn")
    # The Bell of Opening: silver, chased and with a ring at its crown.
    o("silver bell / Bell of Opening", g(["...aAa....", "...a.a....", "...xXZ....", "..xXXZZ...",
                                          "..xXdXZ...", ".xXdXdZZ..", ".xXXXXXZ..", "xGGGGGGGZ.",
                                          "xxxxxxxxx.", "....dd...."], MAT["silver"], G), "silver bell")
    return out


def _mirror(img_cls):
    img = grid(["..xXXx..", ".xaAddx.", "xXaAAdZx", "xXaaAAXx", ".xXaaXx.", "..xXXx..", "...ab...",
                "...ab...", "...aa..."], img_cls, tones(MAT["wood"], MAT["silver"]) | {"b": PAL["w"]})
    for i, p in enumerate(img.px):
        if i // 16 >= 9 and p == MAT["silver"][0]:
            img.px[i] = PAL["W"]
    return img


# --- the generic picture of each class -------------------------------------

def generic(img_cls):
    """Each class's "some object of this kind" picture: its plainest shape,
    in the packs' muted mauve, as an object seen but not made out."""
    out = {}
    M = MAT["mauve"]

    def o(key, rows, note):
        out[key] = (outlined(grid(rows, img_cls, tones(M))), note)
    query = ["..xXXZ..", ".xX..ZZ.", ".....XZ.", "....XZ..", "...XZ...", "...xX...", "........",
             "...XZ...", "...xx..."]
    out["strange object"] = (outlined(grid(query, img_cls, tones(MAT["bone"]))), "question mark")
    o("strange / generic strange", query, "question mark")
    o("weapon / generic weapon", ["........XZ", ".......XZ.", "......XZ..", ".....XZ...", "....XZ....",
                                  ".x.XZ.....", "..xX......", ".xXx......", "xx..x....."], "plain sword")
    o("armor / generic armor", CUIRASS, "plain cuirass")
    o("ring / generic ring", ["...XZZ...", "..X...x..", ".X.....x.", ".X.....x.", "..x...x..", "...xxx..."],
      "plain ring")
    o("amulet / generic amulet", ["X.....x", ".X...x.", "..X.x..", "...X...", "..XZx..", "..XXx..",
                                  "...x..."], "plain amulet")
    o("tool / generic tool", ["....XX....", "...x..x...", "..xXXZZ...", ".xXXXXZZ..", "xXXXXXXZZ.",
                              "xXXXXXXXXx", ".xxxxxxxx."], "plain bag")
    o("food / generic food", ["....x...", "...xX...", ".xxX.XZ.", "xXXXXZZZ", "xXXXXXZZ", ".xXXXXX.",
                              "..xxxx.."], "plain fruit")
    o("potion / generic potion", ["..xx..", "..XZ..", ".xXZZ.", "xXXXZZ", "xXXXXZ", ".xxxx."], "plain flask")
    o("scroll / generic scroll", [".ZZZZZZZZ.", "XZZZZZZZZX", "XZZZZZZZZX", "XZZZZZZZZX", ".XXXXXXXX."],
      "plain scroll")
    o("spellbook / generic spellbook", ["xXXXXXXXX", "xXZZZZZXX", "xXXXXXXXX", "xXXXXXXXX", "xZZZZZZZZ",
                                        "xxxxxxxxx"], "plain book")
    o("wand / generic wand", ["........Z", ".......X.", "......X..", ".....X...", "....X....", "...X.....",
                              "..X......", ".x......."], "plain wand")
    o("coin / generic coin", ["..xXZ..", ".xXZZZ.", "xXZXXZZ", "xXXXXZX", ".xXXXX.", "..xxx.."], "plain coin")
    o("gem / generic gem", ["..XXX..", ".XZZXx.", "XZZXXxx", ".XXxxx.", "..Xxx..", "...x..."], "plain gem")
    o("large rock / generic large rock", ["...xXXZ....", ".xXXXXZZZ..", "xXXXXXXXZZ.", "xXXXXXXXXZx",
                                          ".xxxxxxxxx."], "plain rock")
    o("iron ball / generic iron ball", ["..xXXZ..", ".xXXXZZ.", "xXXXXXZZ", "xXXXXXXZ", ".xXXXXX.",
                                        "..xxxx.."], "plain ball")
    o("iron chain / generic iron chain", ["xXx.....", "x.xXx...", "xXx.xXx.", "...xXx.x", ".....xXx"],
      "plain chain")
    o("venom / generic venom", ["..X...X..", ".XZX.XZx.", "XZXXxXXxx", ".XXxxxxx.", "..X.x.x.."],
      "plain splash")
    return out


# --- one-offs in other classes -------------------------------------------------

def book_of_the_dead(img_cls):
    """The Book of the Dead: black, a bone skull on its cover, papyrus
    edges; not the papyrus cover a spellbook of its appearance would get,
    since no other book has it."""
    img = grid(["xXXXXXXXXX", "xXXXZZXXXX", "xXXZddZXXX", "xXXdKdKXXX", "xXXZdddXXX", "xXXXd.dXXX",
                "xXXXXXXXXX", "xQcQcQcQcQ", "xxxxxxxxxx"], img_cls, tones(MAT["black"], MAT["bone"]))
    return {"papyrus / Book of the Dead": (outlined(img), "black book with a skull")}


# --- into the tileset ---------------------------------------------------------

PARTS = (weapons, armour, food, tools, generic, book_of_the_dead)


def pictures(img_cls):
    """{key: (picture, note, [variant pictures])} for every tile drawn here."""
    out = {}
    for part in PARTS:
        for key, entry in part(img_cls).items():
            out[key] = entry if len(entry) == 3 else (entry[0], entry[1], [])
    return out


def draw(b, img_cls, keys_by_class):
    """Every picture above into the builder `b`, as a still tile drawn in
    the packs' style. Keys already in `b` keep their pictures."""
    known = {k for keys in keys_by_class.values() for k in keys}
    for key, (img, note, variants) in pictures(img_cls).items():
        if key not in known:
            raise SystemExit("drawn_gear: not a NetHack tile: %s" % key)
        if key in b.tiles:
            continue
        b.still(key, img, note)
        if variants:
            b.variants[key] = [b.cell(v) for v in variants]
        b.drawn.add(key)
