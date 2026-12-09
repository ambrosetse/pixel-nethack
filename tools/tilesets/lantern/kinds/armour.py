"""Armour: body armour, dragon scales, cloaks, helms, shields, gloves and
boots, each drawn from its appearance.

The silhouettes are hand-drawn grids in stone levels (a cuirass, a
shirt, a cloak, a helm, the shields, a glove, a boot); a material
recolours one (iron stays stone, leather is earth, bronze and gold are
gold, crystal is water) and a surface is laid over it: chain links,
rings, scales, bands, splints, studs, stitching or plate highlights.
Helms, cloaks, shields, gloves and boots differ in shape and trim by
appearance, so the helmets NetHack calls "plumed", "etched", "crested"
and "visored" are told apart only by what those words say.
"""

from palette import c, ramp_of, shift
from items import folded as folded_cloth, lay, pair, squashed, stacked
from kit import Mat
from shapes import disc, ellipse, polygon, rect
from sprite import Sprite
from wares import grid, look, place

# --- silhouettes ---------------------------------------------------------------------

CUIRASS = [
    ".556654..........556654.",
    "56666543........55665543",
    "666655435432234555665543",
    "555554325543345555555432",
    "444443225554455544444322",
    ".2332225555555555233222.",
    "...555555555555554432...",
    "...555555555555554433...",
    "....5555555555554443....",
    "....5555555555554443....",
    "....5555555555544433....",
    "....5555555555444333....",
    "....4444444444333332....",
    "....3333333333322222....",
    "....4555555554444332....",
    "....5555555544443332....",
    ".....44444444433322.....",
    ".....44444444333322.....",
    ".....43333333332222.....",
    ".....32222222222221.....",
]

SHIRT = [
    "....66656....55444.....",
    "...6666665..5655544....",
    "..666666665565555543...",
    ".66666666666665555443..",
    "6666666666666655554443.",
    "56666666666666555544433",
    ".66666666666655555.443.",
    "..6.66666666555554..4..",
    "....66666665555554.....",
    "....66666555555544.....",
    "....66655555555444.....",
    "....55555555554444.....",
    "....55555555444444.....",
    "....55555544444433.....",
    "....55544444444333.....",
    "....44444444433333.....",
    "....44444443333322.....",
    "....33333333333222.....",
    "....22333333222222.....",
    "....22222222222222.....",
]

CLOAK = [
    "......566554......",
    ".....66666554.....",
    ".....63333254.....",
    "....6632222454....",
    "....6632222454....",
    "....6663332554....",
    "...666666655544...",
    "...666666655544...",
    "...666666555544...",
    "...665666555444...",
    "...665665555444...",
    "..66655555544433..",
    "..55545555544433..",
    "..55545555444332..",
    "..55545554443332..",
    ".5555454444433221.",
    ".4444444444333221.",
    ".4444444433332211.",
    ".3444444333322111.",
    ".3333333333221111.",
    "322333333222111111",
    "222222222221111111",
    ".2211222211111111.",
    "....111....111....",
]

HELM = [
    ".......666655.......",
    ".....6666666554.....",
    "....666666665554....",
    "...66666666655544...",
    "..6666666666555443..",
    "..6666666665555443..",
    ".566666666655554433.",
    ".566666666555544433.",
    ".566666655555544432.",
    ".556665555555444332.",
    ".555555555554443332.",
    "55555555555554444333",
    "45555555544444433332",
    "33333333333332222222",
]

KITE = [
    "66666656665554444443",
    "66666666666655544433",
    "66655555555555544333",
    "66555555555555544333",
    "66555555555555544433",
    "66555555555555544433",
    "56555555555555544432",
    "56555555555555544432",
    "56555555555555544433",
    "56555555555555444433",
    "56555555555555444332",
    ".655555555555544433.",
    ".555555555555444433.",
    "..55555555554444332.",
    "..5555555554444333..",
    "..5555555444443332..",
    "...55554444443333...",
    "....444444443333....",
    ".....4444433333.....",
    "......44333333......",
    ".......333332.......",
    "........3322........",
    ".........22.........",
]

ROUND = [
    "........666555........",
    ".....666666665554.....",
    "....66655555555554....",
    "...6655555555555544...",
    "..665555555555555444..",
    ".66555555555555554443.",
    ".66555555555555554443.",
    ".66555555555555554443.",
    "5665555555555555444432",
    "5665555555555555444332",
    "5665555555555554444332",
    "5565555555555544443332",
    "5555555555555444443332",
    "5555555555554444433322",
    ".55555555554444433322.",
    ".45555554444444333322.",
    ".44444444444443333222.",
    "..444444444433333222..",
    "...3444443333332222...",
    "....33333333332222....",
    ".....233333222222.....",
    "........222222........",
]

BOOT = [
    ".6666554.........",
    ".2222222.........",
    ".6655543.........",
    ".6655543.........",
    ".6655543.........",
    ".6655543.........",
    ".6655543.........",
    ".6655543.........",
    ".6555543.........",
    ".6555543.........",
    ".6555443.........",
    ".5555443.........",
    ".55554433........",
    ".555544433.......",
    ".5555444433......",
    ".55554444433.....",
    ".455444444433....",
    ".3444444444333...",
    ".33333333333322..",
    "2222222222222221.",
    ".11111.....1111..",
]

SHOE = [
    "..6665554........",
    ".66555544333.....",
    ".655554443333....",
    ".6555444443333...",
    ".55544444443333..",
    ".444444444433332.",
    "2222222222222221.",
    ".1111......1111..",
]

GLOVE = [
    "....65.65........",
    "....65.65.54.....",
    ".65.65.65.54.....",
    ".65.65.65.54.....",
    ".65.65.65.54.....",
    ".65.65.65.54.....",
    ".65.65.65.54.....",
    ".65565565544...3.",
    ".6555555544...433",
    ".6555555544..443.",
    ".6555555444.4433.",
    "555555555444443..",
    "55555555444443...",
    "45555554444443...",
    "455555444443.....",
    "444444444443.....",
    ".44444444433.....",
    ".66666666654.....",
    ".55555555543.....",
    ".33333333332.....",
]


def material(s, ramp, d=0):
    """Recolour a stone silhouette into a material ramp (shifted by d)."""
    if ramp == "stone":
        return s.recoloured({"stone": ("stone", d)}) if d else s
    return s.recoloured({"stone": (ramp, d)})


def _mask(s):
    return s.opaque()


def surface(s, kind, accent=None):
    """Lay a surface over a silhouette's pixels, along each pixel's ramp."""
    pts = sorted(_mask(s))
    for x, y in pts:
        v = s.get(x, y)
        if v is None:
            continue
        if kind == "chain":
            if (x + y) % 2 == 0 and y % 2 == 0:
                s.set(x, y, shift(v, -1))
            elif (x + y) % 2 == 1 and y % 2 == 1:
                s.set(x, y, shift(v, 1))
        elif kind == "rings":
            if x % 3 == 1 and y % 3 == 1:
                s.set(x, y, shift(v, -2))
            elif (x % 3 == 1) != (y % 3 == 1):
                s.set(x, y, shift(v, 1)) if (x + y) % 2 else None
        elif kind == "scales":
            off = 2 if (y // 2) % 2 else 0
            if y % 2 == 1 and (x + off) % 4 in (0, 3):
                s.set(x, y, shift(v, -1))
            elif y % 2 == 0 and (x + off) % 4 == 1:
                s.set(x, y, shift(v, 1))
        elif kind == "bands":
            if y % 3 == 2:
                s.set(x, y, shift(v, -2))
            elif y % 3 == 0:
                s.set(x, y, shift(v, 1))
        elif kind == "splint":
            if x % 3 == 2:
                s.set(x, y, shift(v, -2))
            elif x % 3 == 0:
                s.set(x, y, shift(v, 1))
        elif kind == "studs":
            if x % 3 == 1 and y % 3 == 1:
                s.set(x, y, c("gold", 3))
        elif kind == "stitch":
            if x % 2 == 0 and y % 5 == 3:
                s.set(x, y, shift(v, -2))
        elif kind == "mesh":
            if (x + y) % 2 == 0:
                s.set(x, y, shift(v, 1))
            if (x * 7 + y * 5) % 23 == 0:
                s.set(x, y, c("white", 0))
    return s


def plate_marks(s, ox=0):
    """A plate cuirass's central ridge and two lit plate edges."""
    for y in range(6, 12):
        v = s.get(12 + ox, y)
        if v is not None:
            s.set(12 + ox, y, shift(v, 2))
        v = s.get(13 + ox, y)
        if v is not None:
            s.set(13 + ox, y, shift(v, -1))
    return s


def _armour_body(ramp="stone", d=0, finish=None, accent=None, belt=None):
    s = grid(CUIRASS)
    s = material(s, ramp, d)
    if finish:
        surface(s, finish)
    if finish in (None, "plate"):
        plate_marks(s)
    if belt:
        for x in range(4, 20):
            v = s.get(x, 12)
            if v is not None:
                s.set(x, 12, c(*belt))
        s.set(11, 12, c("gold", 3))
        s.set(12, 12, c("gold", 2))
    return place(s)


def _shirt(ramp, d=0, flowers=None, wraps=False, jacket=False):
    s = material(grid(SHIRT), ramp, d)
    if flowers:
        for x, y in sorted(s.opaque()):
            k = (x * 5 + y * 3) % 11
            if k == 0:
                s.set(x, y, c(flowers[0], flowers[1]))
            elif k == 6 and y % 2:
                s.set(x, y, c("moss", 3))
    if wraps:
        for x, y in sorted(s.opaque()):
            if (y + x // 6) % 3 == 0:
                v = s.get(x, y)
                s.set(x, y, shift(v, -1))
            if (x + 2 * y) % 13 == 0:
                s.set(x, y, c("earth", 2))
    if jacket:
        for y in range(2, 20):
            s.set(10, y, c("earth", 1))
            s.set(11, y, c("stone", 0) if y > 2 else c("earth", 1))
            s.set(12, y, c("earth", 1))
        for y in range(4, 18, 4):
            s.set(9, y, c("stone", 5))
    return place(s)


DRAGONS = {
    "gray": ("stone", 0), "gold": ("gold", 0), "silver": ("stone", 1), "shimmering": ("magic", 1),
    "red": ("blood", 0), "white": ("water", 2), "orange": ("fire", 0), "black": ("stone", -2),
    "blue": ("water", 0), "green": ("moss", 0), "yellow": ("fire", 2),
}


def _dragon_colour(word):
    return DRAGONS[word]


def dragon_mail(word):
    ramp, d = _dragon_colour(word)
    s = material(grid(CUIRASS), ramp, d)
    surface(s, "scales")
    # spined shoulders
    for x in (1, 4, 19, 22):
        s.set(x, 0, c(ramp, 1))
    if word == "shimmering":
        for x, y in sorted(s.opaque()):
            if (x * 3 + y) % 7 == 0:
                s.set(x, y, c("water", 4))
    if word == "white":
        for x, y in sorted(s.opaque()):
            if (x + y) % 5 == 0:
                s.set(x, y, c("white", 0))
    return place(s)


HIDE = [
    "......45555544..........",
    "....4566666665543.......",
    "...456666666666554......",
    "..45666666666666554.....",
    "..56666666666666655443..",
    ".456666666666666665554..",
    ".5666666666666666665554.",
    "45666666666666666655543.",
    "55666666666666666555443.",
    ".5566666666666665554433.",
    ".455566666666655554433..",
    "..44555556665555444332..",
    "...4445555555544433322..",
    "....3444445444433332....",
    ".....33344433333322.....",
    "........333.3332........",
]


def dragon_scales(word):
    """A flayed hide: an irregular sheet covered in overlapping scales,
    each lit on its upper edge, with a ridge of spines down its middle."""
    ramp, d = _dragon_colour(word)
    s = grid(HIDE)
    for x, y in sorted(s.opaque()):
        v = s.get(x, y)
        off = 2 if (y // 3) % 2 else 0
        if y % 3 == 2 and (x + off) % 4 != 0:
            s.set(x, y, shift(v, -2))
        elif y % 3 == 0 and (x + off) % 4 == 1:
            s.set(x, y, shift(v, 1))
    for y in range(2, 13, 2):
        x = 11 + (y % 4 == 0)
        s.set(x, y, c("stone", 6))
        s.set(x + 1, y + 1, c("stone", 4))
    s = material(s, ramp, d)
    for x, y in sorted(s.opaque()):
        if word == "shimmering" and (x * 3 + y) % 7 == 0:
            s.set(x, y, c("water", 4))
        if word == "white" and (x + y) % 5 == 0:
            s.set(x, y, c("white", 0))
    return place(s)


# --- cloaks -------------------------------------------------------------------------

def _cloak(ramp, d=0, trim=None, ragged=False, lining=None, gloss=False, plain=False):
    s = material(grid(CLOAK), ramp, d)
    # folds falling from the shoulders, and a clasp at the throat
    for x0, y0 in ((5, 9), (9, 8), (12, 10)):
        for y in range(y0, 22):
            x = x0 - (y - y0) // 6 if x0 < 9 else x0 + (y - y0) // 6 if x0 > 9 else x0
            v = s.get(x, y)
            if v is not None:
                s.set(x, y, shift(v, -1))
                if s.get(x - 1, y) is not None:
                    s.set(x - 1, y, shift(s.get(x - 1, y), 1))
    for x, lv in ((8, 3), (9, 2)):
        s.set(x, 6, c("gold", lv))
    if trim:
        for x, y in sorted(s.opaque()):
            if y >= 21 or (y == 20 and x in (0, 17)):
                s.set(x, y, c(*trim))
        for y in range(6, 20):
            v = s.get(8, y)
            if v is not None and y % 2 == 0:
                s.set(8, y, c(trim[0], trim[1]))
    if lining:
        for (x, y) in ((6, 2), (7, 2), (8, 2), (9, 2), (10, 2), (11, 2), (6, 3), (11, 3), (6, 4), (11, 4)):
            s.set(x, y, c(*lining))
    if ragged:
        for x in range(0, 18):
            if x % 3 == 1:
                s.set(x, 23, None)
                s.set(x, 22, None)
            if x % 4 == 0:
                s.set(x, 21, None)
    if gloss:
        for y in range(6, 18):
            v = s.get(5, y)
            if v is not None:
                s.set(5, y, shift(v, 2))
    if plain:
        for y in range(2, 6):
            for x in range(6, 12):
                v = s.get(x, y)
                if v is not None and ramp_of(v)[1] <= 2:
                    s.set(x, y, c(ramp, 3))
    return place(s)


APRON = [
    ".....5....3......",
    ".....5....3......",
    "......6555.......",
    "......6554.......",
    "......6554.......",
    "...56666555443...",
    "35.66666555544.33",
    "...66666555544...",
    "...66666555444...",
    "...66665555444...",
    "...66655554444...",
    "...66555544443...",
    "...55555544433...",
    "...55555444433...",
    "...55554444333...",
    "...55444444333...",
    "...44444443332...",
    "...33333333222...",
]

CLOTH = [
    "......5666655.....",
    "....566666665544..",
    "..5666666655554433",
    ".56666665555544433",
    "5666665555544443332",
    ".555555554444433322",
    "..4455544443333222.",
    "....444433332222...",
    ".....333322221.....",
]


def _apron():
    s = grid(APRON)
    s = material(s, "stone", 1)
    for x in range(7, 11):
        s.set(x, 8, c("water", 3))
    return place(s)


def _cloth():
    s = material(grid(CLOTH), "magic", 0)
    for x, y in sorted(s.opaque()):
        if (x - y) % 4 == 0:
            s.set(x, y, shift(s.get(x, y), 1))
    return place(s)


# --- helms --------------------------------------------------------------------------

LEATHER_HAT = [
    ".....deeedd.....",
    "...deeeeeedcc...",
    "..deeeeeeddccb..",
    "..eeeeeeddcccb..",
    "..dddddddcccbb..",
    "..cbbbbbbbbbba..",
    "dddddddddcccccbb",
    ".bbbbbbbbbbbbaa.",
]

SKULL_CAP = [
    "......4443......",
    "....44443332....",
    "...4443333322...",
    "..444433333222..",
    "..434433334222..",
    ".44333333332222.",
    ".33333333322222.",
    ".22222222222221.",
]

HARD_HAT = [
    "......5665......",
    "....55666544....",
    "...5566665443...",
    "..556666554433..",
    "..556665544433..",
    "..j5555544443h..",
    "..i.444443343g..",
    "4555555544444433",
    ".33333333333222.",
]

FEDORA = [
    "......3443......",
    "....3343343.....",
    "....43322332....",
    "...4433333322...",
    "...uuutttttss...",
    "...3333333322...",
    "54433333333322221",
    ".5333333333222211",
    "...22222222111...",
]

CONE = [
    ".........j......",
    "........NO......",
    ".......NPN......",
    "......NPPN......",
    "......OPON......",
    ".....OPPON......",
    ".....OPOON......",
    "....OPPOONM.....",
    "....OPOOONM.....",
    "...OPPOONNM.....",
    "...POOONNMM.....",
    "..OPOOONNNMM....",
    "..iiiihhhhhgg...",
    ".POOOONNNNNMMM..",
    "..NNNNMMMMMMM...",
]

POT = [
    "...5666665554...",
    "..544444443332..",
    "..5333333332223.",
    "..5544444443323.",
    "..55554444433.2.",
    "...5555444433...",
    "...4444444333...",
    "....33333322....",
]


def _helm(ramp="stone", d=0, plume=None, etch=False, crest=False, visor=False, rivets=False):
    s = material(grid(HELM), ramp, d)
    if etch:
        for x, y in sorted(s.opaque()):
            if y < 11 and (x + y) % 5 == 0:
                s.set(x, y, c("gold", 3 if x < 10 else 2))
    if visor:
        for x in range(4, 16):
            s.set(x, 9, c(ramp, 0) if ramp != "stone" else c("stone", 0))
            if x % 2 == 0:
                s.set(x, 10, c("stone", 1))
    if rivets:
        for x in range(2, 18, 3):
            s.set(x, 12, c("stone", 6))
    big = Sprite()
    big.paste(s, 6, 12)
    if plume:
        for (x, y, lv) in ((15, 11, 3), (16, 10, 3), (17, 9, 3), (18, 8, 2), (19, 8, 2), (20, 8, 3), (21, 9, 2),
                           (22, 10, 1), (16, 11, 2), (17, 10, 2), (18, 9, 3), (19, 9, 1), (20, 9, 2), (23, 11, 1),
                           (17, 11, 1), (14, 11, 2)):
            big.set(x, y, c(plume, lv))
    if crest:
        for x in range(9, 21):
            big.set(x, 11, c("gold", 2 if x > 15 else 3))
            big.set(x, 10, c("gold", 1 if x > 15 else 2) if 10 < x < 20 else None)
    return place(big)


# --- shields -------------------------------------------------------------------------

def _shield(shape, ramp="stone", d=0, rim=None, emblem=None, boss=False, halves=None, glint=False, grain=False):
    s = material(grid(shape), ramp, d)
    w, h = s.w, s.h
    if halves:
        for x, y in sorted(s.opaque()):
            if x >= w // 2:
                lv = ramp_of(s.get(x, y))[1]
                s.set(x, y, c(halves, max(0, lv - 1)))
    if grain:
        for x, y in sorted(s.opaque()):
            if x % 4 == 3:
                s.set(x, y, shift(s.get(x, y), -1))
    if rim:
        mask = s.opaque()
        for x, y in sorted(mask):
            if any((x + dx, y + dy) not in mask for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                s.set(x, y, c(rim, 4 if (x < w // 2 and y < h // 2) else 2))
    if emblem:
        for (x, y), v in emblem(w, h):
            s.set(x, y, v)
    if boss:
        cx, cy = w // 2, h // 2 - (1 if shape is KITE else 0)
        for dx, dy, lv in ((-1, -1, 6), (0, -1, 5), (-1, 0, 5), (0, 0, 4), (1, 0, 3), (0, 1, 2), (1, 1, 2), (1, -1, 4), (-1, 1, 3)):
            s.set(cx + dx, cy + dy, c("stone", lv))
    if glint:
        for x, y in ((4, 4), (5, 4), (4, 5), (6, 3), (3, 6)):
            s.set(x, y, c("white", 0))
    return place(s)


def _hand_emblem(w, h):
    hand = ["..W.W.", ".WWWWW", ".WWWWW", "WWWWWW", ".WWWW.", "..WW.."]
    out = []
    for y, row in enumerate(hand):
        for x, ch in enumerate(row):
            if ch == "W":
                out.append(((w // 2 - 3 + x, 6 + y), c("stone", 6)))
    return out


def _eye_emblem(w, h):
    cx, cy = w // 2, h // 2
    pts = [(-3, 0, 2), (-2, -1, 2), (-1, -1, 3), (0, -1, 3), (1, -1, 2), (2, 0, 2), (-2, 1, 1), (-1, 1, 2),
           (0, 1, 2), (1, 1, 1), (-1, 0, 3), (0, 0, 0), (1, 0, 3), (-2, 0, 3)]
    return [((cx + dx, cy + dy), c("blood", lv) if lv else c("stone", 0)) for dx, dy, lv in pts]


# --- hands and feet -------------------------------------------------------------------

def _glove(ramp, d=0, cuff=None, quilt=False, worn=False, studs=False):
    s = material(grid(GLOVE), ramp, d)
    if studs:
        for x in range(2, 11, 2):
            s.set(x, 12, c("gold", 3))
            s.set(x + 1, 14, c("gold", 2))
    if cuff:
        for x in range(1, 12):
            for y in (17, 18):
                if s.get(x, y) is not None:
                    s.set(x, y, c(cuff, 3 if y == 17 else 2))
    if quilt:
        for x, y in sorted(s.opaque()):
            if y > 10 and (x + y) % 3 == 0:
                s.set(x, y, shift(s.get(x, y), -1))
    if worn:
        # holed fingertips and a patch on the back
        for x, y in ((4, 0), (5, 0), (7, 0), (2, 2)):
            s.set(x, y, None)
        for x in range(3, 8):
            for y in range(11, 15):
                s.set(x, y, c("moss", 1 if (x + y) % 2 else 2))
    return place(s)


def _boot(shape, ramp, d=0, laces=None, buckle=False, fur=False, mud=False, spur=False, sole=None,
          low=0, glint=False):
    rows = shape[:2] + shape[2 + low:]
    s = material(grid(rows), ramp, d)
    w = s.w
    if laces:
        for y in range(2, 14 - low, 2):
            s.set(3, y, c(*laces))
            s.set(5, y + 1, c(*laces))
    if buckle:
        for x, y, v in ((2, 9, ("gold", 3)), (3, 9, ("gold", 2)), (4, 9, ("gold", 2)), (2, 10, ("gold", 2)), (4, 10, ("gold", 1)),
                        (2, 11, ("gold", 2)), (3, 11, ("gold", 1)), (4, 11, ("gold", 1))):
            s.set(x, y, c(*v))
    if fur:
        for x in range(0, 9):
            for y in (0, 1, 2):
                if (x + y) % 3 != 2 or y < 2:
                    s.set(x, y, c("stone", 6 if (x + y) % 2 else 5))
    if mud:
        for x, y in sorted(s.opaque()):
            if y > 14 and (x * 3 + y) % 4 == 0:
                s.set(x, y, c("earth", 1))
    if spur:
        big = Sprite(w + 3, s.h)
        big.paste(s, 3, 0)
        for x, y, lv in ((2, 17, 5), (1, 17, 4), (0, 16, 5), (0, 18, 3)):
            big.set(x, y, c("stone", lv))
        s = big
    if sole:
        for x, y in sorted(s.opaque()):
            if y >= s.h - 2:
                s.set(x, y, c(*sole) if (x % 3 or y < s.h - 1) else None)
    if glint:
        for y in range(3, s.h - 5):
            x = min(x for x in range(s.w) if s.get(x, y) is not None) + 1
            s.set(x, y, c("white", 0) if y % 4 else shift(s.get(x, y), 1))
    return place(s)


# --- the sheet --------------------------------------------------------------------------

# --- drawn to the v0.7.0 standard (items.py) --------------------------------------------

def _cuirass_parts():
    """The body armour's parts as masks in a 32 x 32 map: the shoulders and
    short sleeves, the torso, the belt, the skirt of lames below it."""
    body = polygon([(4.5, 9), (10, 6), (22, 6), (27.5, 9), (28.5, 14), (23, 14.5), (22.5, 19), (9.5, 19),
                    (9, 14.5), (3.5, 14)])
    neck = ellipse(16, 5.5, 3.8, 2.6)
    belt = rect(9, 19, 23, 21)
    skirt = polygon([(9, 21), (23, 21), (24, 26), (8, 26)])
    return set(), body - neck, belt, skirt


def _finish(m, cells, kind):
    """A body armour's surface as hand steps and studs over `cells`."""
    cells = set(cells)
    for x, y in sorted(cells):
        v = m.get(x, y)
        if v is None:
            continue
        slot = v[0]
        if kind == "chain" and (x + y) % 2 == 0:
            m.set(x, y, (slot, -2))
        elif kind == "rings" and x % 3 == 0 and y % 2 == 0:
            m.set(x, y, (slot, -2))
        elif kind == "rings" and x % 3 == 1 and y % 2 == 0:
            m.set(x, y, (slot, 1))
        elif kind == "scales" and (y % 3 == 2 or (x + (y // 3) * 2) % 4 == 0 and y % 3 == 1):
            m.set(x, y, (slot, -2 if y % 3 == 2 else 1))
        elif kind == "splint" and x % 3 == 0:
            m.set(x, y, (slot, -2))
        elif kind == "bands" and y % 3 == 0:
            m.set(x, y, (slot, -2))
        elif kind == "mesh" and (x * 2 + y) % 3 == 0:
            m.set(x, y, (slot, 1))
        elif kind == "studs" and x % 3 == 1 and y % 3 == 1:
            m.set(x, y, ("stud", 0))
        elif kind == "stitch" and (x in (13, 19) and y % 2 == 0):
            m.set(x, y, (slot, -2))


KIT_ARMOUR = {
    # word: (metal, finish, belt, plate lines)
    "plate mail": (("steel", 4), None, ("leather", 3), True),
    "crystal plate mail": (("azure", 5), None, ("azure", 3), True),
    "bronze plate mail": (("brass", 3), None, ("leather", 3), True),
    "splint mail": (("steel", 4), "splint", ("leather", 3), False),
    "banded mail": (("steel", 4), "bands", ("leather", 3), False),
    "dwarvish mithril-coat": (("steel", 5), "mesh", None, False),
    "elven mithril-coat": (("azure", 4), "mesh", None, False),
    "chain mail": (("steel", 4), "chain", ("leather", 3), False),
    "crude chain mail": (("stone", 3), "chain", ("crimson", 1), False),
    "scale mail": (("steel", 4), "scales", ("leather", 3), False),
    "studded leather armor": (("leather", 3), "studs", ("leather", 2), False),
    "ring mail": (("steel", 4), "rings", ("leather", 3), False),
    "crude ring mail": (("umber", 2), "rings", ("crimson", 1), False),
    "leather armor": (("leather", 4), "stitch", ("leather", 2), False),
}


def armour_map(word):
    metal, finish, belt, plates = KIT_ARMOUR[word]
    pauldrons, torso, belt_m, skirt = _cuirass_parts()
    m = Mat()
    m.fill(torso, "metal").fill(skirt, "metal").fill(pauldrons, "metal")
    for y in range(8, 19):
        m.set(16, y, ("metal", -1))              # the breastplate's ridge
    for y in range(8, 15):
        for x in (9 + (y - 8) // 4, 23 - (y - 8) // 4):
            m.set(x, y, ("metal", -2))           # the sleeves' seams
    for y in (23, 25):
        for x in range(8, 25):
            if m.get(x, y):
                m.set(x, y, ("metal", -2))       # the lames
    if plates:
        for y in (11, 15):
            for x in range(11, 22):
                m.set(x, y, ("metal", -2))
        for x, y in ((7, 10), (25, 10), (11, 8), (21, 8)):
            m.set(x, y, ("stud", 0))
    if finish:
        _finish(m, torso | skirt, finish)
    m.fill(belt_m, "belt" if belt else "metal", 0 if belt else -1)
    if belt:
        m.set(16, 19, ("stud", 1))
        m.set(16, 20, ("stud", 0))
        m.set(17, 19, ("stud", 0))
    mats = {"metal": metal, "belt": belt or metal, "stud": ("brass", 4)}
    return m, mats


def folded(m):
    """Body armour folded: the sleeves turned in over the torso and the
    skirt turned up over its lower half, the fold a dark line."""
    out = Mat()
    for y in range(5, 22):
        for x in range(9, 24):
            out.set(x, y + 4, m.get(x, y))
    for y in range(21, 27):
        for x in range(9, 24):
            v = m.get(x, y)
            if v is not None:
                out.set(x, 46 - y, v)
    for x in range(9, 24):
        v = out.get(x, 21)
        out.set(x, 20, ((v[0] if v else "metal"), -2))
    return out


def kit_armour(word, pose=0):
    """Body armour laid flat; `pose` 1 folded, 2 two folded in a pile
    (the variants)."""
    m, mats = armour_map(word)
    if pose:
        laid = lay(folded(m), mats)
        return (laid if pose == 1 else stacked(laid)).sprite
    return lay(m, mats).sprite


def makers():
    m = {
        # body armour
        "plate mail": lambda: _armour_body("stone", 0, "plate"),
        "crystal plate mail": lambda: _armour_body("water", 1, "plate"),
        "bronze plate mail": lambda: _armour_body("gold", -1, "plate"),
        "splint mail": lambda: _armour_body("stone", 0, "splint", belt=("earth", 2)),
        "banded mail": lambda: _armour_body("stone", 0, "bands", belt=("earth", 2)),
        "dwarvish mithril-coat": lambda: _armour_body("stone", 1, "mesh"),
        "elven mithril-coat": lambda: _armour_body("water", 2, "mesh"),
        "chain mail": lambda: _armour_body("stone", 0, "chain", belt=("earth", 2)),
        "crude chain mail": lambda: _armour_body("stone", -1, "chain", belt=("blood", 0)),
        "scale mail": lambda: _armour_body("stone", 0, "scales", belt=("earth", 2)),
        "studded leather armor": lambda: _armour_body("earth", 0, "studs"),
        "ring mail": lambda: _armour_body("stone", 0, "rings", belt=("earth", 2)),
        "crude ring mail": lambda: _armour_body("earth", -1, "rings", belt=("blood", 0)),
        "leather armor": lambda: _armour_body("earth", 0, "stitch", belt=("earth", 1)),
        "leather jacket": lambda: _shirt("earth", 0, jacket=True),
        "Hawaiian shirt": lambda: _shirt("water", 0, flowers=("blood", 3)),
        "T-shirt": lambda: _shirt("stone", 0),
        "mummy wrapping": lambda: _shirt("skin", 0, wraps=True),
        # cloaks
        "faded pall": lambda: _cloak("moss", 1, plain=True),
        "coarse mantelet": lambda: _cloak("earth", -1, ragged=True),
        "hooded cloak": lambda: _cloak("earth", 0, trim=("stone", 4)),
        "slippery cloak": lambda: _cloak("water", -1, gloss=True),
        "robe": lambda: _cloak("blood", 0, trim=("gold", 2)),
        "apron": _apron,
        "leather cloak": lambda: _cloak("earth", 1),
        "tattered cape": lambda: _cloak("stone", -1, ragged=True, plain=True),
        "opera cloak": lambda: _cloak("stone", -3, lining=("blood", 2)),
        "ornamental cope": lambda: _cloak("magic", 0, trim=("gold", 3), lining=("gold", 2)),
        "piece of cloth": _cloth,
        # helms
        "leather hat": lambda: place(grid(LEATHER_HAT)),
        "iron skull cap": lambda: place(grid(SKULL_CAP)),
        "hard hat": lambda: place(grid(HARD_HAT)),
        "fedora": lambda: place(grid(FEDORA)),
        "conical hat": lambda: place(grid(CONE)),
        "dented pot": lambda: place(grid(POT)),
        "crystal helmet": lambda: _helm("water", 1),
        "plumed helmet": lambda: _helm("stone", 0, plume="blood", rivets=True),
        "etched helmet": lambda: _helm("stone", 0, etch=True),
        "crested helmet": lambda: _helm("stone", 0, crest=True),
        "visored helmet": lambda: _helm("stone", 0, visor=True),
        # shields
        "wooden shield": lambda: _shield(ROUND, "earth", 0, rim="stone", boss=True, grain=True),
        "blue and green shield": lambda: _shield(KITE, "water", 0, halves="moss", rim="gold"),
        "white-handed shield": lambda: _shield(KITE, "stone", -3, emblem=_hand_emblem),
        "red-eyed shield": lambda: _shield(ROUND, "earth", -1, rim="stone", emblem=_eye_emblem),
        "large shield": lambda: _shield(KITE, "stone", 0, rim="stone", boss=True),
        "large round shield": lambda: _shield(ROUND, "stone", -1, rim="gold", boss=True),
        "polished silver shield": lambda: _shield(ROUND, "stone", 1, rim="stone", glint=True),
        # gloves
        "old gloves": lambda: _glove("earth", 0, worn=True),
        "padded gloves": lambda: _glove("stone", 0, quilt=True),
        "riding gloves": lambda: _glove("blood", -1, cuff="stone", studs=True),
        "fencing gloves": lambda: _glove("stone", 1, cuff="gold"),
        # boots
        "walking shoes": lambda: _boot(SHOE, "earth", 0),
        "hard shoes": lambda: _boot(SHOE, "stone", 0, sole=("stone", 1)),
        "jackboots": lambda: _boot(BOOT, "stone", -3, glint=True),
        "combat boots": lambda: _boot(BOOT, "earth", -2, laces=("stone", 5), sole=("stone", 0), low=5),
        "jungle boots": lambda: _boot(BOOT, "moss", 0, laces=("earth", 1)),
        "hiking boots": lambda: _boot(BOOT, "earth", 1, laces=("blood", 2), sole=("stone", 1), low=8),
        "mud boots": lambda: _boot(BOOT, "stone", 0, mud=True),
        "buckled boots": lambda: _boot(BOOT, "blood", -1, buckle=True, low=3),
        "riding boots": lambda: _boot(BOOT, "earth", -1, spur=True, glint=True),
        "snow boots": lambda: _boot(BOOT, "water", 1, fur=True),
    }
    for colour in DRAGONS:
        m["%s dragon scale mail" % colour] = (lambda w=colour: dragon_mail(w))
        m["%s dragon scales" % colour] = (lambda w=colour: dragon_scales(w))
    return m


# --- worn pieces drawn to the v0.7.0 standard: shields, helms, gloves, cloaks, shirts ---

def _edge(mask):
    return {(x, y) for x, y in mask
            if any((x + dx, y + dy) not in mask for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


def _kite():
    return polygon([(5.5, 3), (26.5, 3), (27, 14), (22.5, 22), (16, 29.5), (9.5, 22), (5, 14)])


def _hand_mark(m, mats, cx, cy):
    rows = ["..W.W.W.", ".WWWWWW.", ".WWWWWW.", "WWWWWWW.", "WWWWWWW.", ".WWWWW..", "..WWWW..", "..WWW..."]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "W":
                m.set(cx - 4 + x, cy - 4 + y, ("mark", 0))
    mats["mark"] = ("linen", 5)


def _eye_mark(m, mats, cx, cy):
    m.fill(ellipse(cx + 0.5, cy + 0.5, 6, 3), "mark")
    for x, y in disc(cx + 0.5, cy + 0.5, 1.9):
        m.set(x, y, ("ink", 0))
    m.set(cx - 1, cy - 1, ("white", 0))
    mats["mark"] = ("crimson", 3)


def shield_map(shape, face, rim=None, boss=False, halves=None, mark=None, glint=False, grain=False):
    """A shield lying face up: round or kite, its face, a rim, a boss, a
    second colour on its right half, a painted mark, planks, a polish."""
    mask = disc(16, 15.5, 12.6) if shape == "round" else _kite()
    m = Mat().fill(mask, "face")
    mats = {"face": face}
    xs = [p[0] for p in mask]
    ys = [p[1] for p in mask]
    cx = (min(xs) + max(xs)) // 2
    cy = (min(ys) + max(ys)) // 2 - (3 if shape == "kite" else 0)
    if halves:
        for x, y in mask:
            if x > cx:
                m.set(x, y, ("half", 0))
        mats["half"] = halves
    if grain:
        for x, y in mask:
            if x % 4 == 3:
                m.set(x, y, ("face", -1))
    if rim:
        e = _edge(mask)
        for x, y in e | _edge(mask - e):
            m.set(x, y, ("rim", 0))
        mats["rim"] = rim
    if mark:
        mark(m, mats, cx, cy)
    if boss:
        m.fill(disc(cx + 0.5, cy + 0.5, 2.7), "boss")
        m.set(cx - 1, cy - 1, ("boss", 2))
        mats["boss"] = ("steel", 4)
    if glint:
        for x, y in ((cx - 8, cy - 4), (cx - 7, cy - 5), (cx - 6, cy - 6), (cx - 5, cy - 7), (cx - 8, cy - 3),
                     (cx - 4, cy - 8), (cx + 5, cy + 6), (cx + 6, cy + 5)):
            if (x, y) in mask:
                m.set(x, y, ("white", 0))
    return m, mats


KIT_SHIELDS = {
    "wooden shield": ("round", ("umber", 3), dict(rim=("steel", 3), boss=True, grain=True)),
    "blue and green shield": ("kite", ("azure", 3), dict(halves=("forest", 3), rim=("brass", 4))),
    "white-handed shield": ("kite", ("ash", 1), dict(mark=_hand_mark)),
    "red-eyed shield": ("round", ("umber", 2), dict(rim=("steel", 2), mark=_eye_mark)),
    "large shield": ("kite", ("steel", 3), dict(rim=("steel", 1), boss=True)),
    "large round shield": ("round", ("steel", 2), dict(rim=("brass", 3), boss=True)),
    "polished silver shield": ("round", ("steel", 5), dict(rim=("steel", 3), glint=True)),
}


def _dome(m, cx, base, rx, ry, slot="metal"):
    for x, y in ellipse(cx, base, rx, ry):
        if y < base:
            m.set(x, y, (slot, 0))


def helm_map(metal, plume=None, etch=False, crest=False, visor=False, rivets=False, glints=False):
    """A helmet seen from the front: its dome, browband and cheek guards,
    and what its word names: a plume, etching, a crest, a visor, rivets."""
    m = Mat()
    _dome(m, 16, 19, 11, 11)
    m.fill(rect(5, 19, 28, 22), "metal", -1)
    m.fill(rect(6, 22, 10, 27), "metal").fill(rect(23, 22, 27, 27), "metal")
    for y in range(9, 19):
        m.set(16, y, ("metal", 1))                   # the ridge over the crown
    mats = {"metal": metal}
    if etch:
        for y in range(9, 19):
            for x in range(6, 27):
                if m.get(x, y) and (x * 2 + y) % 5 == 0 and x != 16:
                    m.set(x, y, ("etch", 0))
        mats["etch"] = ("brass", 4)
    if visor:
        for x in range(7, 26):
            m.set(x, 15, ("ink", 0))
            m.set(x, 16, ("metal", -2) if x % 3 else ("metal", 1))
            m.set(x, 14, ("metal", 1))
    if rivets:
        for x in range(6, 28, 3):
            m.set(x, 20, ("white", 0))
    if crest:
        m.fill(rect(14, 3, 19, 9), "crest").fill(rect(15, 2, 18, 3), "crest", 1)
        mats["crest"] = ("brass", 3)
    if plume:
        import math
        for i in range(18):
            t = i / 17.0
            x = 16 + t * 11
            y = 8 - math.sin(t * math.pi) * 6
            for dx, dy in ((0, 0), (0, 1), (1, 0), (0, -1)):
                m.set(int(x) + dx, int(y) + dy, ("plume", 1 if dy < 0 else (-1 if dy > 0 else 0)))
        mats["plume"] = plume
    if glints:
        for x, y in ((9, 12), (10, 11), (11, 10), (9, 13), (22, 16)):
            m.set(x, y, ("white", 0))
    return m, mats


def hat_map(word):
    """The other headgear, each its own shape."""
    m = Mat()
    if word == "leather hat":
        _dome(m, 16, 19, 9.5, 9)
        m.fill(rect(5, 19, 28, 21), "metal", -1)
        m.fill(polygon([(6, 19), (9, 19), (8, 25), (5, 24)]), "metal")
        m.fill(polygon([(24, 19), (27, 19), (28, 24), (25, 25)]), "metal")
        for y in range(11, 19, 2):
            m.set(16, y, ("metal", -2))
        return m, {"metal": ("umber", 4)}
    if word == "iron skull cap":
        _dome(m, 16, 21, 10, 10)
        m.fill(rect(6, 21, 27, 24), "metal", -1)
        for x in range(7, 27, 4):
            m.set(x, 22, ("metal", 2))
        return m, {"metal": ("steel", 1)}
    if word == "hard hat":
        m.fill(ellipse(16, 21, 12.5, 4), "metal", -1)
        _dome(m, 16, 21, 9, 11)
        for y in range(11, 21):
            m.set(16, y, ("metal", 1))
            m.set(17, y, ("metal", -1))
        return m, {"metal": ("steel", 3)}
    if word == "fedora":
        m.fill(ellipse(16, 21.5, 12.5, 4), "felt", -1)
        m.fill(polygon([(9, 9), (23, 9), (24.5, 20), (7.5, 20)]), "felt")
        for y in range(9, 13):
            m.set(16, y, ("felt", -2))
        m.set(15, 9, None)
        m.set(16, 9, None)
        m.set(17, 9, None)
        m.fill(rect(8, 16, 25, 19), "band")
        return m, {"felt": ("umber", 2), "band": ("ash", 1)}
    if word == "conical hat":
        m.fill(ellipse(16, 25, 11, 3), "felt", -1)
        m.fill(polygon([(16.5, 3.5), (23.5, 24), (9.5, 24)]), "felt")
        for x, y in ((14, 12), (18, 17), (13, 20), (16, 7), (19, 22)):
            m.set(x, y, ("star", 0))
        return m, {"felt": ("violet", 3), "star": ("brass", 5)}
    # dented pot
    m.fill(rect(7, 10, 26, 22), "metal").fill(ellipse(16.5, 22, 9.5, 4), "metal")
    m.fill(ellipse(16.5, 10, 10, 2.6), "metal", 1)
    m.fill(ellipse(16.5, 10, 7.5, 1.4), "ink")
    for x, y in ((27, 12), (28, 13), (28, 14), (28, 15), (27, 16)):
        m.set(x, y, ("metal", -1))
    for x, y in ((18, 15), (19, 15), (19, 16), (20, 16), (18, 16)):
        m.set(x, y, ("metal", -2))
    return m, {"metal": ("ash", 3)}


KIT_HELMS = {
    "crystal helmet": dict(metal=("azure", 4), glints=True),
    "plumed helmet": dict(metal=("steel", 3), plume=("crimson", 3), rivets=True),
    "etched helmet": dict(metal=("steel", 3), etch=True),
    "crested helmet": dict(metal=("steel", 3), crest=True),
    "visored helmet": dict(metal=("steel", 3), visor=True),
}
HATS = ("leather hat", "iron skull cap", "hard hat", "fedora", "conical hat", "dented pot")


def glove_map(cloth, cuff=None, quilt=False, worn=False, studs=False):
    """A glove lying palm down, fingers up: four fingers, the thumb, the
    back of the hand, the cuff."""
    m = Mat()
    m.fill(rect(10, 11, 23, 21), "glove")
    for x0, top in ((10, 6), (13, 4), (16, 5), (19, 7)):
        m.fill(rect(x0, top, x0 + 3, 12), "glove")
        m.set(x0 + 2, top, ("glove", -1))
    for x in (12, 15, 18):
        for y in range(6, 11):
            m.set(x, y, ("glove", -2))
    m.fill(polygon([(10, 13), (5.5, 9), (4.5, 11.5), (9, 19)]), "glove")
    m.fill(rect(9, 21, 24, 27), "cuff", 0 if cuff else -1)
    mats = {"glove": cloth, "cuff": cuff or cloth}
    if quilt:
        for y in range(11, 21):
            for x in range(10, 23):
                if (x + y) % 3 == 0:
                    m.set(x, y, ("glove", -2))
    if studs:
        for x in range(11, 23, 2):
            m.set(x, 13, ("stud", 0))
        mats["stud"] = ("brass", 4)
    if worn:
        for x, y in ((14, 4), (15, 4), (20, 7), (11, 6)):
            m.set(x, y, None)
        m.fill(rect(13, 14, 19, 19), "patch")
        mats["patch"] = ("forest", 2)
    return m, mats


KIT_GLOVES = {
    "old gloves": dict(cloth=("umber", 3), worn=True),
    "padded gloves": dict(cloth=("linen", 3), quilt=True),
    "riding gloves": dict(cloth=("crimson", 2), cuff=("steel", 3), studs=True),
    "fencing gloves": dict(cloth=("steel", 5), cuff=("brass", 3)),
}


def cloak_map(cloth, trim=None, ragged=False, lining=None, gloss=False, plain=False, hood=False, sleeves=False):
    """A cloak laid out: a bell of cloth from the collar to the hem, its
    folds, the clasp; and what its word names: a trim, a ragged hem, a
    lining, a gloss, a hood, sleeves."""
    m = Mat()
    m.fill(polygon([(12, 4), (20, 4), (23, 8), (28.5, 28), (3.5, 28), (9, 8)]), "cloth")
    if sleeves:
        m.fill(polygon([(9, 8), (2.5, 21), (6.5, 22.5), (11, 12)]), "cloth", -1)
        m.fill(polygon([(23, 8), (29.5, 21), (25.5, 22.5), (21, 12)]), "cloth", -1)
    for (x0, y0), (x1, y1) in (((13, 9), (8, 27)), ((16, 10), (16, 27)), ((19, 9), (24, 27))):
        for y in range(y0, y1 + 1):
            x = int(round(x0 + (x1 - x0) * (y - y0) / float(y1 - y0)))
            m.set(x, y, ("cloth", -1))
            if m.get(x - 1, y):
                m.set(x - 1, y, ("cloth", 1))
    mats = {"cloth": cloth}
    if lining:
        m.fill(polygon([(12.5, 4), (19.5, 4), (16, 11)]), "lining")
        mats["lining"] = lining
    if hood:
        m.fill(ellipse(16, 6, 6, 4), "cloth", 1)
        m.fill(ellipse(16, 6.5, 3, 2.2), "ink")
    if not plain:
        for x in (15, 16, 17):
            m.set(x, 7, ("clasp", 0 if x != 15 else 1))
        mats["clasp"] = ("brass", 4)
    if trim:
        for x in range(0, 32):
            for y in (26, 27):
                if m.get(x, y):
                    m.set(x, y, ("trim", 0))
        for y in range(9, 26, 2):
            m.set(16, y, ("trim", 0))
        mats["trim"] = trim
    if ragged:
        for x in range(0, 32):
            if x % 3 == 1:
                m.set(x, 27, None)
                m.set(x, 26, None)
            if x % 5 == 0:
                m.set(x, 25, None)
    if gloss:
        for y in range(10, 25, 3):
            for k in range(2):
                m.set(9 + (y - 10) // 4 + k, y + k, ("white", 0))
    return m, mats


def apron_map():
    m = Mat()
    m.fill(rect(12, 7, 21, 13), "cloth").fill(polygon([(8, 13), (25, 13), (26.5, 28), (6.5, 28)]), "cloth")
    for k in range(6):
        m.set(12 - k // 2, 7 - k, ("tie", 0))
        m.set(20 + k // 2, 7 - k, ("tie", 0))
    for x in range(4, 8):
        m.set(x, 14 + (x % 2), ("tie", 0))
    for x in range(26, 29):
        m.set(x, 14 + (x % 2), ("tie", 0))
    m.fill(rect(13, 18, 21, 23), "pocket")
    return m, {"cloth": ("linen", 4), "tie": ("linen", 3), "pocket": ("azure", 3)}


def cloth_map():
    m = Mat()
    m.fill(polygon([(3, 15), (10, 8), (21, 7), (29, 11), (28, 22), (18, 27), (6, 25)]), "cloth")
    for x in range(32):
        for y in range(32):
            if m.get(x, y) and (x - y) % 4 == 0:
                m.set(x, y, ("cloth", 1))
    for k in range(12):
        m.set(9 + k, 12 + k // 2, ("cloth", -2))
    return m, {"cloth": ("violet", 4)}


KIT_CLOAKS = {
    "faded pall": dict(cloth=("forest", 2), plain=True),
    "coarse mantelet": dict(cloth=("umber", 1), ragged=True),
    "hooded cloak": dict(cloth=("umber", 3), hood=True, trim=("linen", 4)),
    "slippery cloak": dict(cloth=("azure", 2), gloss=True),
    "robe": dict(cloth=("crimson", 3), trim=("brass", 3), sleeves=True),
    "leather cloak": dict(cloth=("umber", 4)),
    "tattered cape": dict(cloth=("steel", 2), ragged=True, plain=True),
    "opera cloak": dict(cloth=("ash", 1), lining=("crimson", 3)),
    "ornamental cope": dict(cloth=("violet", 3), trim=("brass", 3), lining=("brass", 4)),
}


def shirt_map(cloth, flowers=False, wraps=False, jacket=False):
    """A shirt laid flat: the body, short sleeves (long for a jacket) and
    the collar; flowers, wrappings or a zip as its word says."""
    m = Mat()
    body = polygon([(4.5, 9), (10, 6), (22, 6), (27.5, 9), (29, 15), (24, 16), (23.5, 28), (8.5, 28), (8, 16),
                    (3, 15)])
    if jacket:
        body |= polygon([(4.5, 9), (9, 9), (9.5, 27), (4, 27)]) | polygon([(23, 9), (27.5, 9), (28, 27), (22.5, 27)])
    body -= ellipse(16, 5.5, 3.6, 2.4)
    m.fill(body, "cloth")
    for y in range(9, 16):
        for x in (9 + (y - 9) // 4, 23 - (y - 9) // 4):
            m.set(x, y, ("cloth", -2))
    for x, y in ((13, 6), (12, 7), (19, 6), (20, 7)):
        m.set(x, y, ("cloth", 1))
    mats = {"cloth": cloth}
    if flowers:
        for x, y in sorted(body):
            k = (x * 5 + y * 3) % 11
            if k == 0:
                m.set(x, y, ("flower", 0))
                m.set(x + 1, y, ("flower", -1))
            elif k == 6 and y % 2:
                m.set(x, y, ("leaf", 0))
        for y in range(9, 27, 4):
            m.set(16, y, ("white", 0))
        mats.update({"flower": ("crimson", 3), "leaf": ("forest", 4)})
    if wraps:
        for x, y in sorted(body):
            if (y + x // 6) % 3 == 0:
                m.set(x, y, ("cloth", -1))
            if (x + 2 * y) % 13 == 0:
                m.set(x, y, ("stain", 0))
        mats["stain"] = ("umber", 2)
    if jacket:
        for y in range(7, 28):
            m.set(16, y, ("zip", 0))
        for x, y in ((13, 7), (14, 8), (14, 9), (19, 7), (18, 8), (18, 9)):
            m.set(x, y, ("cloth", 2))
        mats["zip"] = ("steel", 4)
    return m, mats


KIT_SHIRTS = {
    "Hawaiian shirt": dict(cloth=("azure", 3), flowers=True),
    "T-shirt": dict(cloth=("linen", 5)),
    "leather jacket": dict(cloth=("umber", 2), jacket=True),
    "mummy wrapping": dict(cloth=("linen", 3), wraps=True),
}


def wear_map(word):
    """(material map, mats, kind) of a worn piece drawn in the kit."""
    if word in KIT_SHIELDS:
        shape, face, kw = KIT_SHIELDS[word]
        return shield_map(shape, face, **kw) + ("shield",)
    if word in KIT_HELMS:
        return helm_map(**KIT_HELMS[word]) + ("helm",)
    if word in HATS:
        return hat_map(word) + ("helm",)
    if word in KIT_GLOVES:
        return glove_map(**KIT_GLOVES[word]) + ("glove",)
    if word in KIT_CLOAKS:
        return cloak_map(**KIT_CLOAKS[word]) + ("cloak",)
    if word == "apron":
        return apron_map() + ("cloak",)
    if word == "piece of cloth":
        return cloth_map() + ("cloth",)
    return shirt_map(**KIT_SHIRTS[word]) + ("shirt",)


KIT_WEAR = (set(KIT_SHIELDS) | set(KIT_HELMS) | set(HATS) | set(KIT_GLOVES) | set(KIT_CLOAKS)
            | {"apron", "piece of cloth"} | set(KIT_SHIRTS))


def kit_wear(word, pose=0):
    """A worn piece in `pose`: 0 the tile; 1 its variant -- a shield lying
    flat, a helmet on its side, a pair of gloves, a cloak or shirt folded,
    the cloth crumpled the other way -- or None."""
    m, mats, kind = wear_map(word)
    if pose == 0:
        return lay(m, mats).sprite
    if pose > 1:
        return None
    if kind == "shield":
        return lay(squashed(m, 0.55), mats).sprite
    if kind == "helm":
        return lay(m.rotated(False), mats).sprite
    if kind == "glove":
        return pair(lay(m, mats), back=lay(m.flipped(), mats)).sprite
    if kind == "cloth":
        return lay(m.rotated(True), mats).sprite
    box = m.bbox()
    inset = 5 if kind == "cloak" else 4
    return lay(folded_cloth(m, box[0] + inset, box[2] - inset, at=0.45), mats).sprite


def sprites(tiles):
    make = makers()
    cache, out = {}, {}
    for t in tiles:
        if t.oclass != "armor":
            continue
        a = look(t)
        if a not in make and a not in KIT_ARMOUR and a not in KIT_WEAR:
            continue
        if a not in cache:
            cache[a] = (kit_armour(a) if a in KIT_ARMOUR else kit_wear(a) if a in KIT_WEAR else make[a]())
        out[t.key] = cache[a]
    return out


def variants(tiles):
    """The kit's body armour folded, and two folded in a pile; the worn
    pieces another way each (kit_wear); by appearance, so look-alikes
    share them."""
    cache, out = {}, {}
    for t in tiles:
        a = look(t)
        if t.oclass != "armor" or (a not in KIT_ARMOUR and a not in KIT_WEAR):
            continue
        if a not in cache:
            if a in KIT_ARMOUR:
                cache[a] = [kit_armour(a, 1), kit_armour(a, 2)]
            else:
                cache[a] = [v for v in (kit_wear(a, 1), kit_wear(a, 2)) if v is not None]
        if cache[a]:
            out[t.key] = cache[a]
    return out
