"""Food: every food tile, each a hand-drawn grid lit from the top left.

Food names are its appearance (NetHack does not disguise food), so each
gets its own picture. The four globs are one puddle in four colours.
"""

from items import distinct, grid as mat_grid, lay, legend, pair, stacked, trio
from kit import Mat
from shapes import disc, ellipse, polygon
from wares import grid, place

APPLE = [
    "......c.....",
    ".....cbpq...",
    "..tuu.cop...",
    ".tuWuutts...",
    "tuWuutttss..",
    "tuuuutttssr.",
    "tuuutttttsr.",
    "ttuttttttsr.",
    ".tttttttssr.",
    ".sttttsssrr.",
    "..ssssssrr..",
    "...rrr.rr...",
]

ORANGE = [
    ".....nn.....",
    "...JKoJJI...",
    "..KLKJJJII..",
    ".KLKKJJJIIH.",
    ".KKKJJJJIIH.",
    "KKKJJJJJIIHG",
    "KJJJJJJIIIHG",
    "JJJJJJJIIIHG",
    ".JJJJIIIIHH.",
    ".IJIIIIIHHG.",
    "..IIIIHHHG..",
    "...HHHGGG...",
]

PEAR = [
    "....b....",
    "....bo...",
    "...qp....",
    "..qqpo...",
    "..qppo...",
    ".qqpppo..",
    "qqppppon.",
    "qWpppoon.",
    "qpppppon.",
    "pppppoonm",
    "ppppoonnm",
    ".pooonnm.",
    "..nnnmm..",
]

MELON = [
    "....qqpqqo....",
    "..qqpqqoqpon..",
    ".qqpqqoqqponn.",
    "qqpWqoqqpoonnm",
    "qpqqoqqpoqonnm",
    "qpqqoqqpoqonnm",
    "pqqoqqpooqnnmm",
    "pqqoqppooqnnm.",
    ".pooppoonnnmm.",
    "..onnnnnnmmm..",
    "....mmmmmm....",
]

BANANA = [
    "...........a",
    "..........bi",
    ".........hii",
    "........iih.",
    "......jiih..",
    "ab..jjiihh..",
    ".ijjjiihhg..",
    "..iiiihhg...",
    "...hhggg....",
]

CARROT = [
    "........op",
    ".......opq",
    "......onp.",
    ".....Kno..",
    "....KJJ...",
    "...KJJI...",
    "..KJJI....",
    ".KJJI.....",
    ".JII......",
    "JIH.......",
    "IH........",
]

EGG = [
    "...566...",
    "..56WW6..",
    ".56W6665.",
    ".566666554",
    "566666665",
    "566666654",
    "566666654",
    ".66666544",
    ".5666544.",
    "..44443..",
]

MEATBALL = [
    "..deed...",
    ".deefdd..",
    "deefddcc.",
    "deddddccb",
    "ddddcdccb",
    "dcdcdccbb",
    ".cccccbb.",
    "..bbbbb..",
]

BIG_MEATBALL = [
    ".....ddeedd.....",
    "...ddeefeddcc...",
    "..deeffeddddcc..",
    ".deefedddcdcccb.",
    ".deedddcddddccb.",
    "deedddddcddcccbb",
    "dddcdddddddcccbb",
    "ddddddcdddcccbbb",
    "dcdddddddccccbbb",
    ".dddcddcdcccbbb.",
    ".cccdcccccccbbb.",
    "..cccccccbbbbb..",
    "...bbbbbbbbbb...",
    ".....bbbbbb.....",
]

MEAT_STICK = [
    ".........dc",
    "........dcb",
    ".......edc.",
    "......edcb.",
    ".....edc...",
    "....edcb...",
    "...edc.....",
    "..edcb.....",
    ".ddc.......",
    "dcb........",
]

MEAT_RING = [
    "...ddeedd...",
    "..deeffddc..",
    ".dee....dcc.",
    "dde......ccb",
    "dd.......ccb",
    "dc.......cbb",
    ".dc.....cbb.",
    "..ccccccbb..",
    "...bbbbbb...",
]

TRIPE = [
    "....UUVUT.....",
    "..TUVVUUUTT...",
    ".TUVUUTUUTTS..",
    "TUUUTTUUTTTSS.",
    "TUTTUUTTTUTSS.",
    "TTUUTTTUTTSSS.",
    ".TTTTUTTTSSS..",
    "..SSSSSSSSS...",
]

CORPSE = [
    "....................",
    "......UVVUT.........",
    "....TUVUUUTTT.......",
    "...TUUUUUTTTTS......",
    "..TUUkUUTTTTTSS..W6.",
    "..TUUUUTTTTTSSSS6W5.",
    ".TUUUTTTTTTSSSSS65..",
    ".TTUTTTTTSSSSSSSS...",
    "..SSSttSSSSSSSSS....",
    "...SSSSttSSSSSS.....",
    "....SSSSSSSSS.......",
]

GLOB = [
    "....5665.....",
    "..55666654...",
    ".5W665554433.",
    "566655544433.",
    "5555554443332",
    ".44444443332.",
    "...3333332...",
]

KELP = [
    "......po.",
    ".....pon.",
    "....qon..",
    "...qpo...",
    "...pon...",
    "....pon..",
    ".....pon.",
    ".....pon.",
    "....qpo..",
    "...qpo...",
    "..qpon...",
    "..pon....",
    "...on....",
]

EUCALYPTUS = [
    "........op",
    ".......opq",
    "......opqq",
    ".....oppq.",
    "....oppqo.",
    "...oppqo..",
    "..oppqo...",
    "..opqo....",
    ".nopo.....",
    "nn........",
]

WOLFSBANE = [
    "...P.O...",
    "..POQON..",
    "...ONPO..",
    "..PO.N...",
    "...Np....",
    "..q.p.q..",
    "...pop...",
    "....p....",
    "....o....",
    "....o....",
]

GARLIC = [
    "....n....",
    "....6....",
    "...665...",
    "..6W665..",
    ".6W66554.",
    "6666655544",
    "666655544.",
    ".5555444..",
    "..4.4.3...",
]

SLIME_MOLD = [
    "...OPPO....",
    ".OPQPPOON..",
    "OPQPPPOONN.",
    "OPPPOPOONNM",
    "OPPOPPONNNM",
    ".NOOONNNMM.",
    "..MMMMMMM..",
]

ROYAL_JELLY = [
    "...ijji....",
    ".ijjjiiih..",
    "ijjjiiihhg.",
    "ijiiiihhhgg",
    "iiiiihhhhgg",
    ".hhhhhhggg.",
    "..ggggggg..",
]

CREAM_PIE = [
    "....6WW66.....",
    "..56W66665....",
    ".5666666655...",
    "56666666665...",
    "jiiiiiihhhhh..",
    "eddddddcccccb.",
    ".ddcdcdcdcbb..",
    "..bbbbbbbbb...",
]

CANDY_BAR = [
    "........tu.",
    "......ttuut",
    ".....tuu66s",
    "....tu66ts.",
    "...tu66ts..",
    "..tuutts...",
    ".ttutss....",
    "tuttss.....",
    "ssss.......",
]

FORTUNE_COOKIE = [
    "...ijji.....",
    "..ijiihh....",
    ".ijih.hhg...",
    "ijih...hgg..",
    "iih.66..gg..",
    "hhg.6...gg..",
    ".hhggghgg...",
    "..gggggg....",
]

PANCAKE = [
    ".....jj.......",
    "...ehjjhe.....",
    ".eeeeeeedd....",
    "eeeeeeeeddc...",
    "dddddddddccb..",
    "eeeeeeeeeddc..",
    "cccccccccbbb..",
]

LEMBAS = [
    "....pq.......",
    "...pqqp......",
    "..pqVVUp.....",
    ".pqVVVUUo....",
    "pqVVVUUUTo...",
    ".oUVUUUTTo...",
    "..oUUUTTo....",
    "...oUTTo.....",
    "....ooo......",
]

CRAM = [
    "...eeeeee...",
    "..eeeeeeeed.",
    ".eddddddddcc",
    "eddddddddccb",
    "ddddddddcccb",
    "dcddcddccccb",
    "ccccccccccbb",
    ".bbbbbbbbbb.",
]

FOOD_RATION = [
    "....VVVVVcVVVV....",
    "...VVVVVVcVVVVU...",
    "..VVVVVVVcVVVUUT..",
    ".ccccccccdccccccT.",
    "VVVVVVVVVcVVVUUTT.",
    "UUUUUUUUUcUUUTTTS.",
    "UUUUUUUUUcUUTTTTS.",
    "UUUUUUUUUcUTTTTSS.",
    "UUUUUUUUUcTTTTTSS.",
    "TTTTTTTTTcTTTSSSS.",
    ".SSSSSSSSbSSSSSS..",
]

K_RATION = [
    "..oooooooo..",
    ".oppppppoon.",
    "oppp6pppoonn",
    "oppp66ppoonn",
    "oppp6p6poonn",
    "ooooooooonnn",
    "nnnnnnnnnnmm",
    ".mmmmmmmmmm.",
]

C_RATION = [
    "..oooooooo..",
    ".oppppppoon.",
    "oppp666poonn",
    "oppp6pppoonn",
    "oppp666poonn",
    "ooooooooonnn",
    "nnnnnnnnnnmm",
    ".mmmmmmmmmm.",
]

TIN = [
    "..5666665...",
    ".566WW66654.",
    "56666666655.",
    "45555555443.",
    "4tttttttss3.",
    "4tu66uttss3.",
    "4ttttttsss3.",
    "45555544433.",
    ".344443332..",
]


# --- drawn to the v0.7.0 standard (items.py) --------------------------------------------

LEG = legend(body="aAx", two="bBv", three="cCu", four="dDw")


def _apple():
    m = Mat().fill(ellipse(16, 19, 7.5, 7), "body")
    m.fill(ellipse(16, 12.5, 2.5, 1.2), "body", -1)          # the dimple round the stem
    for x, y in ((16, 9), (16, 10), (17, 11), (16, 11)):
        m.set(x, y, ("two", 0))
    m.fill(ellipse(20, 10, 2.6, 1.4), "three")
    m.set(12, 15, ("white", 0))
    m.set(13, 14, ("white", 0))
    return m, {"body": ("crimson", 3), "two": ("umber", 2), "three": ("forest", 3)}


def _orange():
    m = Mat().fill(disc(16, 19, 7.5), "body")
    for x, y in sorted(disc(16, 19, 7.5)):
        if (x * 5 + y * 3) % 7 == 0:
            m.set(x, y, ("body", -1))
    m.fill(ellipse(16, 12, 2, 1), "three")
    m.set(13, 15, ("white", 0))
    return m, {"body": ("saffron", 4), "three": ("forest", 3)}


def _pear():
    m = Mat().fill(ellipse(16, 21, 7, 6), "body").fill(ellipse(16, 14, 4, 5), "body")
    for x, y in ((16, 7), (16, 8), (17, 9)):
        m.set(x, y, ("two", 0))
    m.set(13, 13, ("white", 0))
    for x, y in ((18, 22), (14, 24), (20, 19)):
        m.set(x, y, ("body", -2))
    return m, {"body": ("forest", 4), "two": ("umber", 2)}


def _melon():
    mask = ellipse(16, 19, 10.5, 7.5)
    m = Mat().fill(mask, "body")
    for x, y in sorted(mask):
        k = (x - 16) * (x - 16) // 9
        if (x + k // 3) % 4 == 0:
            m.set(x, y, ("two", 0))
    m.set(16, 11, ("three", 0))
    m.set(16, 10, ("three", 0))
    m.set(10, 15, ("white", 0))
    return m, {"body": ("forest", 4), "two": ("forest", 2), "three": ("umber", 2)}


def _banana():
    pts = [(7, 16), (8, 18), (10, 20), (12, 21), (15, 22), (18, 22), (21, 21), (23, 19), (25, 17)]
    m = Mat()
    for (x, y), (u, v) in zip(pts, pts[1:]):
        for i in range(4):
            cx, cy = x + (u - x) * i / 4.0, y + (v - y) * i / 4.0
            m.fill(ellipse(cx + 0.5, cy + 0.5, 2.6, 2.6), "body")
    for x, y in pts[1:-1]:
        m.set(x, y + 2, ("body", -1))
    for x, y in ((6, 14), (6, 15), (7, 15)):
        m.set(x, y, ("two", 0))
    m.set(26, 16, ("two", 0))
    return m, {"body": ("brass", 4), "two": ("umber", 1)}


def _carrot():
    m = Mat().fill(polygon([(8, 14), (12, 12), (25, 24), (24, 25)]), "body")
    for i in range(10, 24, 3):
        m.set(i, i + 1, ("body", -2))
    for x, y in ((7, 10), (6, 9), (8, 9), (9, 10), (5, 11), (7, 8), (10, 9)):
        m.set(x, y, ("three", 0))
    for x, y in ((8, 11), (9, 12), (7, 12)):
        m.set(x, y, ("three", -1))
    return m, {"body": ("saffron", 3), "three": ("forest", 4)}


def _egg():
    m = Mat().fill(ellipse(16, 20, 5.5, 7), "body")
    m.set(14, 16, ("white", 0))
    m.set(14, 17, ("white", 0))
    for x, y in ((18, 22), (13, 23), (17, 18)):
        m.set(x, y, ("body", -1))
    return m, {"body": ("linen", 4)}


FOOD_RATION_ROWS = [
    "......aaaaaaaccaaaaaa.....",
    ".....aAAAAAAAccAAAAAAa....",
    "....aAAAAAAAAccAAAAAAaa...",
    "...cccccccccccCccccccccc..",
    "..aaaaaaaaaaaaccaaaaaaaxx.",
    "..aaaaaaaaaaaaccaaaaaaxxx.",
    "..aaaaaaaaaaaaccaaaaaaxxx.",
    "..aaaabbbbbbbaccaaaaaaxxx.",
    "..aaaabBBBBBbaccaaaaaaxxx.",
    "..aaaabbbbbbbaccaaaaaaxxx.",
    "..aaaaaaaaaaaaccaaaaaaxxx.",
    "..xxxxxxxxxxxxuuxxxxxxxx..",
]

CRAM_ROWS = [
    "....aaaaaaaaaaaaaa....",
    "...aAAAAAAAAAAAAAAa...",
    "..aAAAAAAAAAAAAAAAAa..",
    "..aaaaaaaaaaaaaaaaaxx.",
    "..abbbbbbbbbbbbbbbbxx.",
    "..ab.c..c..c..c..cbxx.",
    "..abbbbbbbbbbbbbbbbxx.",
    "..aaaaaaaaaaaaaaaaaxx.",
    "..xxxxxxxxxxxxxxxxxx..",
]

LEMBAS_ROWS = [
    "..........bbb.........",
    "........bbBBbbb.......",
    "......bbaaaaaabbb.....",
    "....bbaaAAAAaaaabbb...",
    "..bbaaAAAAaaaaaaaabbb.",
    ".bbaaaaaaaaacaaaaaavv.",
    "..vvaaaaaaacaaaaavvv..",
    "....vvaaaaaaaaavvv....",
    "......vvaaaaavvv......",
    "........vvvvvv........",
]

TIN_ROWS = [
    "....aAAAAAAAAAa.....",
    "..aAAA*AAAAAAAAAa...",
    ".aAAAAAAAAAAAAAAAx..",
    ".xaaaaaaaaaaaaaaxx..",
    ".abbbbbbbbbbbbbbvx..",
    ".abBBBbbccbbbbbbvx..",
    ".abBBbbcCCcbbbbbvx..",
    ".abbbbbbccbbbbbbvx..",
    ".abbbbbbbbbbbbbbvx..",
    ".xaaaaaaaaaaaaaaxx..",
    "..xxxxxxxxxxxxxxx...",
]

FORTUNE_ROWS = [
    "......aaaa.......",
    "....aaAAAAaa.....",
    "...aAAAAaaaaa....",
    "..aAAAaaxaaaaa...",
    ".aAAaaax.xaaaaa..",
    ".aAaaax...xaaaax.",
    "aaaaax.bb..xaaax.",
    "aaaax..bBb..xaxx.",
    ".axx....bb...xx..",
]

GARLIC_ROWS = [
    ".......c......",
    "......cc......",
    ".....aAAa.....",
    "....aAAAaa....",
    "...aAAaaaaa...",
    "..aAAaaxaaaa..",
    ".aAAaaaxaaaax.",
    ".aAaaaxaaaaax.",
    "aaaaaaxaaaaaxx",
    "aaaaaaxaaaaxxx",
    ".aaaaaxaaaxxx.",
    "..xxxxxxxxxx..",
]

WOLFSBANE_ROWS = [
    "......dd.dd...",
    ".....dDDdDDd..",
    "......dddddw..",
    "...dd..ddw....",
    "..dDDd.b......",
    "...ddw.b..dd..",
    "......bb.dDDd.",
    "...bb.b..wddw.",
    "..bBBbb.bb....",
    "...bbbb.bBb...",
    "......bbbb....",
    ".......b......",
    ".......b......",
    "......bb......",
]

GRID_FOODS = {
    "food ration": (FOOD_RATION_ROWS, {"body": ("umber", 4), "two": ("linen", 4), "three": ("crimson", 3)}),
    "cram ration": (CRAM_ROWS, {"body": ("linen", 4), "two": ("azure", 3), "three": ("linen", 5)}),
    "lembas wafer": (LEMBAS_ROWS, {"body": ("brass", 4), "two": ("forest", 3), "three": ("brass", 2)}),
    "tin": (TIN_ROWS, {"body": ("steel", 4), "two": ("crimson", 3), "three": ("linen", 5)}),
    "fortune cookie": (FORTUNE_ROWS, {"body": ("brass", 3), "two": ("linen", 5)}),
    "clove of garlic": (GARLIC_ROWS, {"body": ("linen", 4), "three": ("umber", 3)}),
    "sprig of wolfsbane": (WOLFSBANE_ROWS, {"two": ("forest", 3), "four": ("violet", 3)}),
}

KIT_FOODS = {"apple": _apple, "orange": _orange, "pear": _pear, "melon": _melon, "banana": _banana,
             "carrot": _carrot, "egg": _egg}


def kit_map(name):
    if name in KIT_FOODS:
        return KIT_FOODS[name]()
    rows, mats = GRID_FOODS[name]
    w = max(len(r) for r in rows)
    return mat_grid(rows, LEG, 16 - w // 2, 26 - len(rows)), dict(mats)


def kit_food(name):
    m, mats = kit_map(name)
    return lay(m, mats).sprite


def _glob(ramp, d=0, grow=True):
    return place(grid(GLOB).recoloured({"stone": (ramp, d)}), grow=grow)


def more_of(pics, pose):
    """A food two more ways, the variants: `pose` 1 two of it side by
    side, or stacked when two side by side would not fit; 2 three of it,
    or a stack of three. `pics` are its picture as the tile has it, then
    smaller (not grown), tried in turn so a big food still piles. None
    when nothing fits."""
    for pic in pics:
        laid = (pair(pic) or stacked(pic)) if pose == 1 else (trio(pic) or stacked(pic, 3))
        if laid:
            return laid.sprite
    return None


GRIDS = {
    "tripe ration": TRIPE, "corpse": CORPSE, "meatball": MEATBALL,
    "meat stick": MEAT_STICK, "enormous meatball": BIG_MEATBALL, "meat ring": MEAT_RING,
    "kelp frond": KELP, "eucalyptus leaf": EUCALYPTUS, "slime mold": SLIME_MOLD,
    "lump of royal jelly": ROYAL_JELLY, "cream pie": CREAM_PIE, "candy bar": CANDY_BAR,
    "pancake": PANCAKE, "K-ration": K_RATION, "C-ration": C_RATION,
    # drawn in the kit for the tiles (KIT_FOODS, GRID_FOODS); the grids stay
    # for the class-only food tile
    "egg": EGG, "apple": APPLE, "orange": ORANGE, "pear": PEAR, "melon": MELON, "banana": BANANA,
    "carrot": CARROT, "sprig of wolfsbane": WOLFSBANE, "clove of garlic": GARLIC,
    "fortune cookie": FORTUNE_COOKIE, "lembas wafer": LEMBAS, "cram ration": CRAM,
    "food ration": FOOD_RATION, "tin": TIN,
}

GLOBS = {
    "glob of gray ooze": ("stone", 0), "glob of brown pudding": ("earth", 0),
    "glob of green slime": ("moss", 0), "glob of black pudding": ("stone", -3),
}


def food(name, pose=0):
    """A food tile's picture in `pose`: 0 the tile, 1 and 2 its variants
    (more_of), or None. Food is never disguised, so each name is its own
    picture."""
    if name in KIT_FOODS or name in GRID_FOODS:
        pics = [kit_food(name)]
    elif name in GLOBS:
        pics = [_glob(*GLOBS[name]), _glob(*GLOBS[name], grow=False)]
    else:
        pics = [place(grid(GRIDS[name])), place(grid(GRIDS[name]), grow=False)]
    return pics[0] if pose == 0 else more_of(pics, pose)


def sprites(tiles):
    return {t.key: food(t.name) for t in tiles if t.oclass == "food" and (t.name in GRIDS or t.name in GLOBS)}


def variants(tiles):
    """Every food two more ways (more_of): two of it, three of it; a pile
    that would read as the other is left out (items.distinct)."""
    out = {}
    for t in tiles:
        if t.oclass == "food" and (t.name in GRIDS or t.name in GLOBS):
            vs = distinct(food(t.name), [food(t.name, 1), food(t.name, 2)])
            if vs:
                out[t.key] = vs
    return out
