"""Food: every food tile, each a hand-drawn grid lit from the top left.

Food names are its appearance (NetHack does not disguise food), so each
gets its own picture. The four globs are one puddle in four colours.
"""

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


def _glob(ramp, d=0):
    return place(grid(GLOB).recoloured({"stone": (ramp, d)}))


GRIDS = {
    "tripe ration": TRIPE, "corpse": CORPSE, "egg": EGG, "meatball": MEATBALL,
    "meat stick": MEAT_STICK, "enormous meatball": BIG_MEATBALL, "meat ring": MEAT_RING,
    "kelp frond": KELP, "eucalyptus leaf": EUCALYPTUS, "apple": APPLE, "orange": ORANGE,
    "pear": PEAR, "melon": MELON, "banana": BANANA, "carrot": CARROT,
    "sprig of wolfsbane": WOLFSBANE, "clove of garlic": GARLIC, "slime mold": SLIME_MOLD,
    "lump of royal jelly": ROYAL_JELLY, "cream pie": CREAM_PIE, "candy bar": CANDY_BAR,
    "fortune cookie": FORTUNE_COOKIE, "pancake": PANCAKE, "lembas wafer": LEMBAS,
    "cram ration": CRAM, "food ration": FOOD_RATION, "K-ration": K_RATION,
    "C-ration": C_RATION, "tin": TIN,
}

GLOBS = {
    "glob of gray ooze": ("stone", 0), "glob of brown pudding": ("earth", 0),
    "glob of green slime": ("moss", 0), "glob of black pudding": ("stone", -3),
}


def sprites(tiles):
    out = {}
    for t in tiles:
        if t.oclass != "food":
            continue
        if t.name in GRIDS:
            out[t.key] = place(grid(GRIDS[t.name]))
        elif t.name in GLOBS:
            out[t.key] = _glob(*GLOBS[t.name])
    return out
