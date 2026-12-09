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

from palette import c
from wares import greyed, grid, look, place, sibling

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

GEM_COLOURS = {
    "white": ("water", 2), "red": ("blood", 0), "orange": ("fire", 1), "blue": ("water", 0),
    "black": ("stone", -3), "green": ("moss", 0), "yellow": ("gold", 0), "yellowish brown": ("earth", 1),
    "violet": ("magic", 0),
}


def gem(word):
    s = grid(GEM)
    ramp, d = GEM_COLOURS[word]
    s = s.recoloured({"stone": (ramp, d)})
    s.set(3, 1, c("white", 0))
    s.set(2, 2, c("white", 0))
    if word == "white":
        for x, y in ((5, 3), (7, 2)):
            s.set(x, y, c("white", 0))
    return place(s)


GENERIC = {
    "weapon": ("weapons", "long sword"), "armor": ("armour", "plate mail"), "ring": ("magic", "ring"),
    "amulet": ("magic", "amulet"), "tool": ("tools", "bag"), "food": ("food", "apple"),
    "potion": ("magic", "potion"), "scroll": ("magic", "scroll"), "spellbook": ("magic", "spellbook"),
    "wand": ("magic", "wand"),
}


def generic(word):
    if word in ("strange object", "strange"):
        s = grid(STRANGE)
        out = greyed(place(s))
        if word == "strange":
            # the class-only strange tile: the same bundle, a shade darker
            out = out.recoloured({"stone": ("stone", -1)})
        return out
    if word == "coin":
        return greyed(place(grid(GOLD)))
    if word == "gem":
        return greyed(place(grid(GEM).recoloured({"stone": ("stone", 1)})))
    if word == "large rock":
        return greyed(place(grid(BOULDER))).recoloured({"stone": ("stone", -1)})
    if word == "iron ball":
        return greyed(place(grid(BALL))).recoloured({"stone": ("stone", 2)})
    if word == "iron chain":
        return greyed(place(grid(CHAIN))).recoloured({"stone": ("stone", 2)})
    if word == "venom":
        return greyed(place(grid(VENOM)))
    mod, what = GENERIC[word]
    m = sibling(mod)
    if mod == "magic":
        args = {"ring": "iron", "amulet": "circular", "potion": "milky", "scroll": "unlabeled",
                "spellbook": "plain", "wand": "iron"}[what]
        pic = getattr(m, what)(args)
    elif mod == "food":
        pic = place(grid(m.GRIDS[what]))
    elif mod == "tools":
        pic = place(grid(m.TOOLS[what]))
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
        elif t.oclass == "coin":
            pic = place(grid(GOLD))
        elif t.oclass == "gem":
            if a == "gray":
                pic = place(grid(PEBBLE))
            elif a == "rock":
                pic = place(grid(ROCKS))
            else:
                pic = gem(a)
        elif t.oclass == "rock":
            pic = place(grid(BOULDER), ground=29) if a == "boulder" else place(grid(STATUE))
        elif t.oclass == "ball":
            pic = place(grid(BALL))
        elif t.oclass == "chain":
            pic = place(grid(CHAIN))
        elif t.oclass == "venom":
            pic = place(grid(VENOM))
        if pic is not None:
            cache[k] = pic
            out[t.key] = pic
    return out
