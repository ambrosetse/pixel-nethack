"""Gold, gems and stones, the boulder, the statue, the iron ball and chain,
venom, and the class-only tiles.

Gems are one cut stone recoloured by their colour word, so every "red"
gem -- ruby, garnet, jasper, red glass -- is one picture; the gray stones
are one smooth pebble. The class-only tiles (what NetHack draws for an
object it knows only the class of) are a grey copy of a member of the
class, and the strange object a small grey bundle with a question mark.

The statue tile is the one statue object; NetHack's statues of each
monster are numbered past the end of its tile files (win/share/tilemap.c),
so no tileset atlas holds a picture for them and the map shows none.
"""

from items import glint, grid, hold_for, lay, legend, pair, trio
from kit import Mat
from shapes import ellipse
from wares import greyed, look, place, sibling
from wares import grid as ware_grid

GOLD = [
    ".......hiijh.........",
    ".....hijjjiihg.......",
    "....hiiiiihhhgg......",
    ".....ghhhhhggg.......",
    "..hiijh.hiijjh.......",
    ".hjjjiihjjjiihg..hijh",
    "hiiiiihhiiiihhgghjjiih",
    ".ghhhhggghhhhgghiiiihg",
    "hiijjh..hijjjiihghhhg.",
    "jjjiihghjjiiihhggg....",
    "iiiihhggiiiihhgg......",
    ".ghhggg.ghhhggg.......",
]

GEM = [
    "....5666....",
    "..55W6665...",
    ".5W66665544.",
    "56666665544.",
    "455555444433",
    ".4444433332.",
    "..4443332...",
    "...43332....",
    "....332.....",
    ".....2......",
]

PEBBLE = [
    "...45555....",
    ".4566665543.",
    "456666555443",
    "455555544433",
    "344444443332",
    ".2333333222.",
]

ROCKS = [
    "......4555.....",
    ".....456654....",
    "..45.455544.3..",
    ".4565.34433.43.",
    "4566544...45542",
    "3455433.4556543",
    ".33332..3444332",
    "........23332..",
]

BOULDER = [
    ".........555555444........",
    "........555665554443......",
    "......5556666555444433....",
    ".....55666665555444433....",
    "....5556666555544444333...",
    "....55566655555444443333..",
    "...555555555544444433333..",
    "...5555555555444443333322.",
    "..55555555544444433333222.",
    "..55555553344444433332222.",
    "..55555553444444333332222.",
    ".4445555544433344433322221",
    ".4444555444443333333222221",
    ".4444444444433333332222211",
    "44444444444333333332222211",
    "43344444443333333322222111",
    ".4433444433333322222221111",
    ".444333333333332222221111.",
    ".333333333333222222211111.",
    "..33333333332222222111111.",
    "..2233333322222221111111..",
    "...22222222222211111111...",
    ".....1122222111111111.....",
    "......1111111111111.......",
]
STATUE = [
    ".......5665.......",
    "......566654......",
    "......566654......",
    ".......5544.......",
    ".....55666544.....",
    "....5666665443....",
    "...566.6665..43...",
    "...56..6665..43...",
    "...5...5654...3...",
    ".......5654.......",
    "......56544.......",
    "......56.44.......",
    "......55.44.......",
    "......54.43.......",
    "....5666666554....",
    "...566666665544...",
    "...444444444433...",
    "...566666665544...",
    "...555555554443...",
    "...444444444433...",
]

BALL = [
    "....3443....",
    "..23344432..",
    ".2345W54321.",
    ".23455443211",
    "234444333211",
    "233333322211",
    "122222221111",
    ".1222211110.",
    "..11111100..",
    "....1100....",
]

CHAIN = [
    "...............455..",
    "..............4...5.",
    "..............5...4.",
    "...............343..",
    "..............44....",
    ".............44.....",
    "..........455.......",
    ".........4...5......",
    ".........5...4......",
    "..........343.......",
    ".........44.........",
    "........44..........",
    ".....455............",
    "....4...5...........",
    "....5...4...........",
    ".....343............",
]

VENOM = [
    "......o.......",
    ".....pqo......",
    "....pqqpo.....",
    "...opqpppo....",
    "...opppopo....",
    "....oppoo.....",
    "..o..ooo..o...",
    ".po.........p.",
    "...nnnoooonn..",
    ".noooppppooonn",
    "..nnnnoooonn..",
]

STRANGE = [
    ".......eddc.......",
    ".....eedddcc......",
    "....eddddddcc.....",
    "...edd5665dccb....",
    "..edddd..5dccb....",
    "..eddddd5ddccbb...",
    ".edddddd5dccccb...",
    ".edddddddccccbb...",
    ".eddddd5dcccbbb...",
    "..ddddddcccbbb....",
    "...cccccccbbb.....",
]

# --- drawn to the v0.7.0 standard (items.py) --------------------------------------------

# A gem colour word -> its kit ramp and base level. Every gem of a colour
# -- the precious stone and its worthless glass -- is one picture.
GEM_KIT = {
    "white": ("azure", 5), "red": ("crimson", 3), "orange": ("saffron", 3), "blue": ("azure", 2),
    "black": ("ash", 2), "green": ("forest", 3), "yellow": ("brass", 4), "yellowish brown": ("umber", 4),
    "violet": ("violet", 3),
}

# A cut stone seen from the side: the crown's table and star facets above
# the girdle, the pavilion's facets running down to the point below, each
# facet a hand step of the stone's light (the kit leaves FACETED slots
# unrounded, so the cut stays crisp), and a glint on the table.
GEM_ROWS = [
    "....CCCCCcx....",
    "...C*CCCCccx...",
    "..CC*CCCcccxx..",
    ".CCCCCCcccccxx.",
    "AAAAaAAaaAavvvv",
    "vAAaAAaaAavaavv",
    ".vAaAaaAavaavv.",
    "..vAaAaavaavv..",
    "...vAAaavavv...",
    "....vAaavvv....",
    ".....vAavv.....",
    "......vav......",
    ".......v.......",
]
GEM_LEG = legend(gem="aAv", crown="cCx")


def gem_laid(word, pose=0):
    """A gem on the tile; `pose` 1 two of it, 2 three (the variants)."""
    m = grid(GEM_ROWS, GEM_LEG, 8, 8)
    r, lv = GEM_KIT[word]
    laid = lay(m, {"gem": (r, lv), "crown": (r, lv + 1)})
    return (laid, pair(laid), trio(laid))[pose]


def gem(word):
    return gem_laid(word).sprite


def gem_anim(word, pose=0):
    return glint(gem_laid(word, pose), ms=hold_for(word))


# Gold: coins as small discs seen at a slant, piled. Each pile is a list of
# coins (x, y) from the back; the variants are other piles.
PILES = [
    [(9, 13), (15, 12), (21, 14), (6, 17), (12, 16), (18, 17), (24, 18), (9, 20), (15, 20), (21, 21), (13, 9)],
    [(11, 11), (17, 11), (8, 15), (14, 14), (20, 15), (11, 18), (17, 18), (23, 20), (7, 21)],
    [(14, 8), (10, 12), (17, 12), (7, 16), (13, 16), (20, 16), (10, 20), (16, 20), (22, 21), (25, 17)],
]


def gold_laid(pose=0):
    m = Mat()
    for x, y in PILES[pose]:
        face = ellipse(x + 0.5, y + 0.5, 3.5, 2.2)
        for px, py in sorted(face):
            if (px, py + 1) not in face:
                m.set(px, py, ("edge", 0))          # the coin's milled edge
                m.set(px, py + 1, ("edge", -1))
            elif (px, py - 1) not in face or (px - 1, py) not in face:
                m.set(px, py, ("coin", 1))
            else:
                m.set(px, py, ("coin", 0))
        m.set(x - 1, y, ("coin", -1))
        m.set(x + 1, y, ("coin", -1))
    return lay(m, {"coin": ("brass", 3), "edge": ("brass", 2)})


def gold_anim(pose=0):
    return glint(gold_laid(pose), ms=hold_for("gold piece"))


def pebble_laid(pose=0):
    """The gray stone: one smooth pebble; `pose` 1 two, 2 three (the
    variants). A pale grey, so it stands out on a lit stone floor."""
    m = Mat()
    m.fill(ellipse(16, 20, 7.5, 4.5), "stone")
    for x, y in ((12, 18), (13, 18), (12, 19)):
        m.set(x, y, ("stone", 2))
    laid = lay(m, {"stone": ("stone", 5)})
    return (laid, pair(laid), trio(laid))[pose]


# Rocks: a few stones of different sizes, three ways.
ROCK_PILES = [
    [(11, 19, 4, 3.2), (19, 18, 3.5, 3), (16, 22, 4.5, 3)],
    [(10, 21, 3.5, 2.8), (17, 20, 5, 3.6), (23, 22, 2.8, 2.2)],
    [(13, 18, 3, 2.6), (20, 21, 4, 3), (11, 22, 3.6, 2.6), (16, 23, 2.5, 2)],
]


def rocks_laid(pose=0):
    m = Mat()
    for i, (x, y, rx, ry) in enumerate(ROCK_PILES[pose]):
        for px, py in sorted(ellipse(x, y, rx, ry)):
            m.set(px, py, ("rock%d" % (i % 2), 0))
        m.set(int(x - rx / 2), int(y - ry / 2), ("rock%d" % (i % 2), 2))
    # paler than a lit floor, so a pile reads on it
    return lay(m, {"rock0": ("stone", 5), "rock1": ("stone", 4)})


GENERIC = {
    "weapon": ("weapons", "long sword"), "armor": ("armour", "plate mail"), "ring": ("magic", "ring"),
    "amulet": ("magic", "amulet"), "tool": ("tools", "bag"), "food": ("food", "apple"),
    "potion": ("magic", "potion"), "scroll": ("magic", "scroll"), "spellbook": ("magic", "spellbook"),
    "wand": ("magic", "wand"),
}


def generic(word):
    if word in ("strange object", "strange"):
        s = ware_grid(STRANGE)
        out = greyed(place(s))
        if word == "strange":
            # the class-only strange tile: the same bundle, a shade darker
            out = out.recoloured({"stone": ("stone", -1)})
        return out
    if word == "coin":
        return greyed(place(ware_grid(GOLD)))
    if word == "gem":
        return greyed(place(ware_grid(GEM).recoloured({"stone": ("stone", 1)})))
    if word == "large rock":
        return greyed(place(ware_grid(BOULDER))).recoloured({"stone": ("stone", -1)})
    if word == "iron ball":
        return greyed(place(ware_grid(BALL))).recoloured({"stone": ("stone", 2)})
    if word == "iron chain":
        return greyed(place(ware_grid(CHAIN))).recoloured({"stone": ("stone", 2)})
    if word == "venom":
        return greyed(place(ware_grid(VENOM)))
    mod, what = GENERIC[word]
    m = sibling(mod)
    if mod == "magic":
        args = {"ring": "iron", "amulet": "circular", "potion": "milky", "scroll": "unlabeled",
                "spellbook": "plain", "wand": "iron"}[what]
        pic = getattr(m, what)(args)
    elif mod == "food":
        pic = place(ware_grid(m.GRIDS[what]))
    elif mod == "tools":
        pic = place(ware_grid(m.TOOLS[what]))
    else:
        pic = m.makers()[what]()
    return greyed(pic).recoloured({"stone": ("stone", -1)})


def sprites(tiles):
    cache, out = {}, {}
    for t in tiles:
        if t.section != "objects":
            continue
        a = look(t)
        k = (t.oclass, a)
        if k in cache:
            out[t.key] = cache[k]
            continue
        pic = None
        if t.oclass == "generic":
            pic = generic(a)
        elif t.oclass in ("coin", "gem"):
            pic = _kit(t.oclass, a, 0)
        elif t.oclass == "rock":
            pic = place(ware_grid(BOULDER), ground=29) if a == "boulder" else place(ware_grid(STATUE))
        elif t.oclass == "ball":
            pic = place(ware_grid(BALL))
        elif t.oclass == "chain":
            pic = place(ware_grid(CHAIN))
        elif t.oclass == "venom":
            pic = place(ware_grid(VENOM))
        if pic is not None:
            cache[k] = pic
            out[t.key] = pic
    return out


def _kit(oclass, a, pose):
    """Gold, a gem, the gray stone or rocks in `pose` (0 the tile, 1 and 2
    the variants): gold and gems glint, stones lie still."""
    if oclass == "coin":
        return gold_anim(pose)
    if a == "gray":
        return pebble_laid(pose).sprite
    if a == "rock":
        return rocks_laid(pose).sprite
    return gem_anim(a, pose)


def variants(tiles):
    """Gold, every gem colour, the gray stone and rocks, two more ways
    each; by appearance, so a ruby and red glass share theirs."""
    cache, out = {}, {}
    for t in tiles:
        if t.oclass not in ("coin", "gem"):
            continue
        k = (t.oclass, look(t))
        if k not in cache:
            cache[k] = [_kit(t.oclass, k[1], p) for p in (1, 2)]
        out[t.key] = cache[k]
    return out
