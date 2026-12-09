"""Tools: containers, light sources, instruments and the rest, each a
hand-drawn grid lit from the top left.

Drawn from appearance only: every bag is the one "bag", the two lamps
the one "lamp", the two candles, whistles, flutes, harps and drums one
picture each, and the four horns one horn, since NetHack shows them so.
"""

from items import lay, pair, stacked, trio
from kit import Mat
from shapes import disc, ellipse, polygon, rect
from wares import grid, look, place

LARGE_BOX = [
    "..eeeeeeeeeeeeeeeed.",
    ".eddddddddddddddddcc",
    "eddddddddddddddddccb",
    "eeeeeeeeeeeeeeeeddcb",
    "edcdddcdddcddddcdccb",
    "edddddddddddddddccbb",
    "edcdddcddddcdddcdccb",
    "edddddddddddddddccbb",
    "ecccccccccccccccccbb",
    "edddddddddddddddccbb",
    "edcdddcdddcddddcdccb",
    "edddddddddddddddccbb",
    "ecccccccccccccccbbb.",
    ".bbbbbbbbbbbbbbbbb..",
]

CHEST = [
    "...eeeeeeeeeeeeee...",
    "..e5dddddd5ddddd5c..",
    ".ed5dddddd5ddddd5cc.",
    "ed5ddddddd5dddddd5cb",
    "e55555555565555555cb",
    "edd5dddddjjhddd5dccb",
    "edd5ddddjhhghdd5dccb",
    "edd5ddddihgggdd5dccb",
    "edd5ddddd.gddd5ddcbb",
    "ecc5cccccccccc5cccbb",
    "edd5ddddddddd5dddcbb",
    "e555555555555555ccbb",
    ".bbbbbbbbbbbbbbbbbb.",
]

ICE_BOX = [
    ".666666666666666666.",
    "6WWWWWWWWWWWWWWWW665",
    "66666666666666666554",
    "65555555555555555544",
    "655555555CDDC5555444",
    "655555555DEEC5555443",
    "6555555555CC55555443",
    "65555555555555555443",
    "65555555555555555443",
    "55555555555555555433",
    "44444444444444444332",
    ".333333333333333332.",
]

BAG = [
    "......b.c.....",
    ".....cdbbc....",
    "......dcc.....",
    ".....eddcc....",
    "....eedddcc...",
    "...eeddddccb..",
    "..eeedddddccb.",
    ".eeedddcdddccb",
    ".eedddcddddccb",
    "eeedddddddcccb",
    "eeddddcdddcccb",
    "edddddddddccbb",
    ".dddddddcccbb.",
    "..cccccccbbb..",
]

LAMP = [
    "..........K.....",
    ".........KLK....",
    "..........J.....",
    "...hiijjiih.....",
    "..ijjjjiihhh....",
    "hhiiijiiihhhgii.",
    "hg.iiiiihhhggg.i",
    "h...hhhhhggg..ih",
    ".hhhggggggggihh.",
    "....hhhgggg.....",
    "...ijiihhhgg....",
]

LANTERN = [
    ".....hhhh.....",
    "....h....h....",
    "...iiiihhhg...",
    "..ijiiiihhgg..",
    "...h.JJ.ghg...",
    "...hJKLJhg....",
    "...iJLKJhg....",
    "...hJKKIhg....",
    "...iIJJIhg....",
    "..ijiiihhhgg..",
    "...hhhhggg....",
]

CANDLE = [
    "...K...",
    "..KLJ..",
    "...J...",
    "...1...",
    "..WV6..",
    "..V66..",
    "..V65..",
    "..V65..",
    "..V65..",
    "..V65..",
    ".VV655.",
    "ihhhhhg",
    ".ggggg.",
]

KEY = [
    "..ijjh............",
    ".ij..hh...........",
    ".i....h...........",
    ".hh..hgiiiiiiiiiih",
    "..hhhg.hhhhhhhhhg.",
    "............h.h.h.",
    "............g.g...",
]

PICK_AXE = [
    "..........5555......",
    ".......5556644455...",
    ".....56643322..445..",
    "...5643.ed.......45.",
    "..543..edc........45",
    ".43...edc..........4",
    "4....edc............",
    ".....dc.............",
    "....edc.............",
    "...edc..............",
    "..edc...............",
    ".edc................",
    "edc.................",
    "dc..................",
]

LOCK_PICK = [
    ".......5",
    "......54",
    ".....54.",
    "....54..",
    "...54...",
    "..ec....",
    ".edc....",
    "edc.....",
    "dc......",
]

CREDIT_CARD = [
    "666666666666",
    "6AAAAAAAAAA5",
    "6iiAAAAAAAA5",
    "6hhAAAAAAAA5",
    "6AAAAAAAAAA5",
    "6A6A6A6AAAA5",
    "555555555554",
]

CAMERA = [
    "...4444.........",
    "..433332........",
    "1111111111111111",
    "1W33333333333331",
    "1333322222333331",
    "133325566523W331",
    "13332CDDB5233331",
    "13332DBBA5233331",
    "1333325552333331",
    "1333332223333331",
    "1111111111111111",
]

MIRROR = [
    "....hiih....",
    "..hiiihhhg..",
    ".hiEFFEDDgg.",
    ".iEFFEDDCCg.",
    "hiFFEDDCCBgg",
    "hiFEDDCCBBgg",
    "hiEDDCCBBBgg",
    ".hDDCCBBBgg.",
    ".hgCCBBBggg.",
    "..hgggggggg.",
    ".....hg.....",
    ".....hg.....",
    ".....hg.....",
    "....ihhg....",
]

ORB = [
    "....EFFE....",
    "..EFFWEDDC..",
    ".EFWFEDDCCB.",
    ".EFFEDDCCCB.",
    "EFEEDDDCCCBA",
    "EEDDDDCCCBBA",
    "DDDDCCCCBBBA",
    ".DCCCCCBBBA.",
    ".BCCCBBBBAA.",
    "..BBBBBAAA..",
    "..ihhhhhgg..",
    ".ihhhhhgggg.",
]

LENSES = [
    "..5....5.....5..",
    ".5.....5......5.",
    "5....455554....5",
    ".4444.5..5.4444.",
    "4EFED45..54EFED4",
    "4FEDC4....4FDDC4",
    "4EDCB4....4EDCB4",
    ".4444......4444.",
]

BLINDFOLD = [
    "..........1.....",
    "......1111.1....",
    "..11122221..1...",
    ".1222333321......",
    "1223333332211....",
    "12333333332211...",
    ".1222222222211...",
    "..11111111111.1..",
    "...............1.",
]

TOWEL = [
    "..666666666666..",
    ".6WWWWWWWWWWW65.",
    "6666666666666654",
    "AAAAAAAAAAAAAAA4",
    "6666666666666654",
    "6666666666666544",
    "5555555555555444",
    "AAAAAAAAAAAAAA34",
    "5555555555554443",
    ".44444444444433.",
]

SADDLE = [
    "..e............e..",
    "..ed..........dc..",
    "...edd......ddc...",
    "....eeddddddddc...",
    "...eeedddddddccb..",
    "..eeddddddddcccbb.",
    ".edddiddddddcicccb",
    "edddddddddddccccbb",
    "dc.ddc.......dcbcb",
    "c..dc.........cb.b",
    "...ih.........hg..",
]

LEASH = [
    "......cbbc......",
    "....cb....bc....",
    "...c........c...",
    "..c..........b..",
    "..c..........b..",
    "...c........b...",
    "....bc....cb....",
    "......cbbc.c....",
    "...........hih..",
    "...........i.g..",
    "...........hgg..",
]

STETHOSCOPE = [
    ".2.....2....",
    ".2.....2....",
    "..2...2.....",
    "...2.2......",
    "....2.......",
    "....2.......",
    "....2.......",
    "....2..556..",
    ".....2565544",
    "......445543",
    ".......3443.",
]

TINNING_KIT = [
    "....66666666....",
    "...6555555554...",
    "..55555555555...",
    ".444444444444...",
    "65555555555554..",
    "6tttttttttts5433",
    "6tu666uttts54433",
    "6ttttttttss54433",
    "6555555555554433",
    "4444444444444333",
    ".33333333333332.",
]

TIN_OPENER = [
    "..........56",
    ".........564",
    "........564.",
    "...4...564..",
    "..5654564...",
    "...46664....",
    "....543.....",
    "...ed.......",
    "..edc.......",
    ".edc........",
    "edc.........",
    "dc..........",
]

GREASE = [
    "....45......",
    "....43......",
    "..566665....",
    ".5W666665...",
    ".FFFFEEEE...",
    ".FEFFEEED...",
    ".EEEEEDDD...",
    ".5666655544.",
    ".666665554..",
    ".5555544443.",
    "..3333333...",
]

FIGURINE = [
    "....565.....",
    "...56654....",
    "...56654....",
    "....543.....",
    "..5566544...",
    ".556665443..",
    ".5.56654.3..",
    "...56654....",
    "...55444....",
    "...54.43....",
    "..5554443...",
    ".444444333..",
]

MARKER = [
    "...........MN",
    "..........666",
    ".........6665",
    "........6665.",
    ".......6665..",
    "......6665...",
    ".....MMN5....",
    "....6665.....",
    "...6665......",
    "..5N54.......",
    "..MN4........",
    "..M..........",
]

LAND_MINE = [
    ".....GJ.......",
    ".....JI.......",
    "....5443......",
    "..mnnnnnnnm...",
    ".mnooooonnnm..",
    "mnooooooonnnm.",
    "nnnnnnnnnnmmm.",
    ".mmmmmmmmmmm..",
]

BEARTRAP = [
    "..4.4.4..4.4.4..",
    "..54545..54545..",
    ".5......4......4",
    "5.......4.......",
    "5..44444444444.4",
    "5..4..2222..4..4",
    ".5.44444444444.4",
    "..3333.....3333.",
]

WHISTLE = [
    "........i...",
    ".....hjjji..",
    "..ijjjiiihh.",
    "ijjihh.ihhhg",
    "hiihhgghhhgg",
    ".ggggggggg..",
]

FLUTE = [
    "................ed",
    "...............edc",
    ".............eedc.",
    "............eb.c..",
    "...........edc....",
    "..........eb.c....",
    ".........edc......",
    "........eb.c......",
    ".......edc........",
    "......edc.........",
    ".....edc..........",
    "....edc...........",
    "...ihg............",
    "..edc.............",
    ".edc..............",
    "dc................",
]

HORN = [
    "...............ih",
    "..............VU.",
    ".............VUT.",
    "............VUT..",
    "...........VUT...",
    "..........VUUT...",
    "........VVUUT....",
    "..ij..VVUUUT.....",
    ".ijjVVVUUUTT.....",
    "ijjVVUUUUTT......",
    "iiVUUUUTTS.......",
    "ihUUUTTSS........",
    ".hhTTSS..........",
    "..hhg............",
]

HARP = [
    ".hiijjjih........",
    "hj.......ih......",
    "hi.........ih....",
    "h6.6.6.6.6..ig...",
    "h6.6.6.6.6.6.hg..",
    "h6.6.6.6.6.6..hg.",
    "h6.6.6.6.6.6...h.",
    "h6.6.6.6.6.6..hg.",
    "h6.6.6.6.6.6.hg..",
    "h6.6.6.6.6.6hg...",
    "hiiiiiiiihhhg....",
    ".gggggggggg......",
]

BELL = [
    "....ij....",
    "...ijjh...",
    "...ijhh...",
    "..ijjhhg..",
    "..ijihhg..",
    ".ijjihhgg.",
    ".ijihhhgg.",
    "ijjihhhggg",
    "iiihhhhggg",
    "hhhhhgggg.",
    "....hg....",
]

BUGLE = [
    "...............h",
    "..............ii",
    ".............ijh",
    "ihhhhhhhhhhhijhg",
    "...........ijhg.",
    "..hgggggggg.ih..",
    "..h........h.g..",
    "...ggggggggg....",
]

DRUM = [
    "..666666666666..",
    ".6WWWWWWWWWWW65.",
    "6666666666666655",
    "tuuuutttttttssss",
    "ti.tu.tt.ts.ss.s",
    "tt.i.tt.t.ss.s.s",
    "tuuu.tttt.sss.rs",
    "tttttttttsssssrr",
    "ssssssssssssrrrr",
    ".rrrrrrrrrrrrrr.",
]

GRAPPLING_HOOK = [
    "4.....45.....4",
    "54....65....45",
    ".54...65...45.",
    "..5546655445..",
    "....466543....",
    ".....654......",
    ".....d........",
    "....dc........",
    "...c..........",
    "..c...dcc.....",
    "..c..d...c....",
    "...cc.....c...",
    "......dcc.c...",
    ".....d...cc...",
    "......ccc.....",
]

UNICORN_HORN = [
    ".................W",
    "................W6",
    "...............W66",
    "..............W665",
    ".............W6656",
    "............W6656.",
    "...........W6656..",
    "..........W6556...",
    ".........66656....",
    "........66656.....",
    ".......W6656......",
    "......W6655.......",
    ".....66656........",
    "....66655.........",
    "...6656...........",
    "..6655............",
    ".655..............",
    "55................",
]

CANDELABRUM = [
    "K.....K.....K",
    "J.....J.....J",
    "6.....6.....6",
    "6.....6.....6",
    "i.....i.....i",
    "ih...hih...hg",
    ".ihhhhihhhhg.",
    "......ih.....",
    "......ih.....",
    "......ih.....",
    ".....ijhg....",
    "...iijhhggg..",
]

SILVER_BELL = [
    "....56....",
    "...5665...",
    "...5654...",
    "..566544..",
    "..565544..",
    ".56655444.",
    ".56555444.",
    "566555443.",
    "5555544443",
    "4444443333",
    "....43....",
]

TOOLS = {
    "large box": LARGE_BOX, "chest": CHEST, "ice box": ICE_BOX, "bag": BAG, "key": KEY,
    "lock pick": LOCK_PICK, "credit card": CREDIT_CARD, "candle": CANDLE, "brass lantern": LANTERN,
    "lamp": LAMP, "expensive camera": CAMERA, "looking glass": MIRROR, "glass orb": ORB,
    "lenses": LENSES, "blindfold": BLINDFOLD, "towel": TOWEL, "saddle": SADDLE, "leash": LEASH,
    "stethoscope": STETHOSCOPE, "tinning kit": TINNING_KIT, "tin opener": TIN_OPENER,
    "can of grease": GREASE, "figurine": FIGURINE, "magic marker": MARKER, "land mine": LAND_MINE,
    "beartrap": BEARTRAP, "whistle": WHISTLE, "flute": FLUTE, "horn": HORN, "harp": HARP,
    "bell": BELL, "bugle": BUGLE, "drum": DRUM, "pick-axe": PICK_AXE,
    "grappling hook": GRAPPLING_HOOK, "unicorn horn": UNICORN_HORN, "candelabrum": CANDELABRUM,
    "silver bell": SILVER_BELL,
}


# --- drawn to the v0.7.0 standard (items.py) --------------------------------------------

def _open_box(chest):
    """The box with its lid thrown back: the lid standing behind, the dark
    inside, the body and its lock in front."""
    m = Mat()
    m.fill(rect(6, 4, 26, 12), "wood")
    if chest:
        m.fill(ellipse(16, 4.5, 10, 3), "wood", 1)
    for y in range(6, 12, 3):
        for x in range(7, 25):
            m.set(x, y, ("wood", -1))
    for x in (8, 23):
        m.fill(rect(x, 2 if chest else 4, x + 2, 12), "band")
    m.fill(rect(6, 12, 26, 15), "inside")
    m.fill(rect(5, 15, 27, 26), "wood")
    for y in range(18, 26, 3):
        for x in range(6, 26):
            m.set(x, y, ("wood", -1))
    m.fill(rect(5, 15, 27, 16), "band")
    for x in (8, 23):
        m.fill(rect(x, 15, x + 2, 26), "band")
    m.fill(rect(14, 16, 18, 19), "lock")
    m.set(16, 17, ("ink", 0))
    return m, {"wood": ("umber", 3), "band": ("steel", 3) if chest else ("umber", 1), "lock": ("brass", 4),
               "inside": ("umber", 0)}


def _box(chest):
    """A box seen from the front and above: lid, body, bands, lock."""
    m = Mat()
    if chest:
        m.fill(ellipse(16, 13, 11, 4), "wood", 1).fill(rect(5, 13, 27, 16), "wood", 1)
    else:
        m.fill(polygon([(7, 9), (27, 9), (25, 13), (5, 13)]), "wood", 1)
    m.fill(rect(5, 16 if chest else 13, 27, 26), "wood")
    for y in range(17 if chest else 14, 26, 3):
        for x in range(6, 26):
            m.set(x, y, ("wood", -1))           # the planks
    m.fill(rect(5, 15 if chest else 13, 27, 17 if chest else 14), "band")
    for x in (8, 23):
        m.fill(rect(x, 10 if chest else 9, x + 2, 26), "band")
    m.fill(rect(14, 16 if chest else 13, 18, 20 if chest else 17), "lock")
    m.set(16, 18 if chest else 15, ("ink", 0))
    return m, {"wood": ("umber", 3), "band": ("steel", 3) if chest else ("umber", 1), "lock": ("brass", 4)}


def _bag():
    m = Mat().fill(ellipse(16, 20, 8.5, 7), "cloth").fill(polygon([(12, 11), (20, 11), (22, 15), (10, 15)]), "cloth")
    m.fill(ellipse(16, 9.5, 4, 2), "cloth", 1)
    for x in range(12, 21):
        m.set(x, 12, ("tie", 0))
    m.set(21, 13, ("tie", 0))
    m.set(22, 14, ("tie", 0))
    for x, y in ((12, 18), (13, 21), (19, 19), (18, 23)):
        m.set(x, y, ("cloth", -1))
    return m, {"cloth": ("umber", 4), "tie": ("crimson", 3)}


def _key():
    m = Mat().fill(disc(9, 19, 4), "metal").fill(rect(12, 18, 25, 20), "metal")
    for x, y in sorted(disc(9, 19, 1.8)):
        m.set(x, y, None)
    for x in (20, 23):
        m.fill(rect(x, 20, x + 2, 23), "metal")
    return m, {"metal": ("brass", 4)}


def _lamp():
    m = Mat().fill(ellipse(15, 21, 8, 4), "metal").fill(polygon([(22, 19), (28, 16), (28, 18), (23, 22)]), "metal")
    m.fill(ellipse(14, 17.5, 3.5, 1.4), "metal", 1)
    for x, y in ((6, 20), (5, 19), (5, 21), (6, 22), (7, 23)):
        m.set(x, y, ("metal", -1))              # the handle
    m.set(28, 15, ("flame", 0))
    m.set(28, 14, ("flame", 1))
    return m, {"metal": ("brass", 3), "flame": ("saffron", 4)}


def _lantern():
    m = Mat()
    m.fill(rect(11, 11, 21, 25), "glass")
    for x in (11, 15, 16, 20):
        m.fill(rect(x, 11, x + 1, 25), "metal")
    m.fill(rect(10, 9, 22, 11), "metal").fill(rect(10, 25, 22, 27), "metal")
    m.fill(polygon([(12, 9), (20, 9), (16, 5)]), "metal")
    for x, y in ((14, 4), (15, 3), (16, 3), (17, 3), (18, 4)):
        m.set(x, y, ("metal", -1))
    m.fill(ellipse(16, 18.5, 2, 3.5), "flame")
    m.set(15, 17, ("white", 0))
    return m, {"metal": ("brass", 3), "glass": ("saffron", 4), "flame": ("brass", 5)}


def _pick():
    m = Mat()
    for k in range(20):
        for d in (0, 1):
            m.set(7 + k + d, 27 - k, ("haft", 0))
    for x, y in ((14, 8), (15, 7), (16, 6), (17, 6), (18, 6), (19, 6), (20, 7), (21, 7), (22, 8), (23, 9),
                 (24, 10), (25, 11), (26, 13), (27, 15), (13, 9), (12, 10), (11, 12)):
        m.set(x, y, ("head", 0))
        m.set(x, y + 1, ("head", -1))
    return m, {"haft": ("umber", 3), "head": ("steel", 4)}


def _camera():
    m = Mat().fill(rect(6, 13, 26, 25), "body").fill(rect(9, 10, 15, 13), "body", 1)
    m.fill(disc(17, 19, 4.5), "lens")
    m.fill(disc(17, 19, 2.5), "glass")
    m.set(16, 18, ("white", 0))
    m.fill(rect(21, 11, 25, 13), "flash")
    return m, {"body": ("ash", 3), "lens": ("steel", 4), "glass": ("azure", 2), "flash": ("linen", 5)}


def _blindfold():
    m = Mat()
    for x in range(5, 28):
        y = 18 + (x - 16) * (x - 16) // 30
        for d in range(3):
            m.set(x, y + d, ("cloth", 1 if d == 0 else 0))
    for x, y in ((6, 21), (5, 22), (6, 23), (27, 21), (28, 22), (27, 23)):
        m.set(x, y, ("cloth", -1))
    return m, {"cloth": ("ash", 3)}


def _tinning_kit(opened=False):
    """A tinning kit: a steel case with a handle and a latch; opened, its
    lid stands behind and a tin and a blade lie inside."""
    m = Mat()
    if opened:
        m.fill(rect(6, 4, 26, 12), "case", -1)
        m.fill(rect(7, 12, 25, 15), "inside")
        m.fill(disc(11.5, 12.5, 2.6), "tin")
        m.set(10, 11, ("tin", 2))
        for x in range(16, 24):
            m.set(x, 13, ("blade", 0))
        m.set(15, 13, ("handle", 0))
        m.set(14, 13, ("handle", 0))
        top = 15
    else:
        for x in range(12, 21):
            m.set(x, 8, ("handle", 1 if x < 16 else 0))
        for y in (9, 10):
            m.set(12, y, ("handle", 0))
            m.set(20, y, ("handle", 0))
        top = 11
        m.fill(rect(5, top, 27, top + 3), "case", 1)
    m.fill(rect(5, top + (0 if opened else 3), 27, 26), "case")
    m.fill(rect(15, top + 3, 18, top + 6), "latch")
    m.fill(rect(8, 19, 12, 23), "label")
    return m, {"case": ("steel", 3), "handle": ("ash", 2), "latch": ("brass", 4), "label": ("crimson", 3),
               "inside": ("ash", 0), "tin": ("steel", 5), "blade": ("steel", 5)}


def _stethoscope():
    """A stethoscope: two earpieces, the tubes running down to join, and
    one tube on to the chest piece."""
    m = Mat()
    for x, y in ((8, 4), (9, 5), (24, 4), (23, 5)):
        m.set(x, y, ("ear", 0))
    left = [(10, 6), (10, 7), (10, 8), (11, 9), (11, 10), (12, 11), (13, 12), (14, 13), (15, 14)]
    right = [(22, 6), (22, 7), (22, 8), (21, 9), (21, 10), (20, 11), (19, 12), (18, 13), (17, 14)]
    tail = [(16, 15), (16, 16), (15, 17), (14, 18), (13, 19), (13, 20), (14, 21), (15, 22), (17, 22), (19, 22)]
    for x, y in left + right + tail:
        m.set(x, y, ("tube", 0))
        m.set(x + 1, y, ("tube", -1))
    m.fill(disc(23.5, 22.5, 3.6), "piece")
    m.fill(disc(23.5, 22.5, 1.8), "piece", 2)
    return m, {"ear": ("steel", 5), "tube": ("ash", 2), "piece": ("steel", 4)}


def _lock_pick():
    """A lock pick: a ring to hold it by and a thin bent pick."""
    m = Mat()
    for x, y in sorted(disc(9.5, 21.5, 3.5) - disc(9.5, 21.5, 1.6)):
        m.set(x, y, ("metal", 0))
    for i in range(13):
        x, y = 12 + i, 20 - (i * 2) // 3
        m.set(x, y, ("metal", 1))
        m.set(x, y + 1, ("metal", -1))
    for x, y in ((25, 11), (26, 11), (26, 10), (27, 12)):
        m.set(x, y, ("metal", 0))
    return m, {"metal": ("steel", 4)}


KIT_TOOLS = {"large box": lambda: _box(False), "chest": lambda: _box(True), "bag": _bag, "key": _key,
             "lamp": _lamp, "brass lantern": _lantern, "pick-axe": _pick, "expensive camera": _camera,
             "blindfold": _blindfold, "tinning kit": _tinning_kit, "stethoscope": _stethoscope,
             "lock pick": _lock_pick}


def _laid(word, how=None):
    m, mats = KIT_TOOLS[word]()
    if how == "tipped":
        m = m.rotated(False)
    elif how == "turned":
        m = m.flipped()
    return lay(m, mats)


# Each kit tool's variants: other ways the same thing lies.
TOOL_POSES = {
    "large box": [lambda: lay(*_open_box(False))],
    "chest": [lambda: lay(*_open_box(True))],
    "bag": [lambda: _laid("bag", "tipped"), lambda: pair(_laid("bag"))],
    "key": [lambda: pair(_laid("key")), lambda: trio(_laid("key"))],
    "lamp": [lambda: _laid("lamp", "tipped"), lambda: pair(_laid("lamp"))],
    "brass lantern": [lambda: _laid("brass lantern", "tipped")],
    "pick-axe": [lambda: _laid("pick-axe", "tipped"), lambda: _laid("pick-axe", "turned")],
    "expensive camera": [lambda: _laid("expensive camera", "tipped")],
    "blindfold": [lambda: pair(_laid("blindfold")), lambda: stacked(_laid("blindfold"))],
    "tinning kit": [lambda: lay(*_tinning_kit(True))],
    "stethoscope": [lambda: _laid("stethoscope", "tipped")],
    "lock pick": [lambda: _laid("lock pick", "tipped"), lambda: stacked(_laid("lock pick"))],
}


def kit_tool(word, pose=0):
    """A tool drawn in the kit; `pose` 1 and 2 its variants (TOOL_POSES),
    or None for a pose it has not got."""
    if pose == 0:
        return _laid(word).sprite
    poses = TOOL_POSES.get(word, [])
    laid = poses[pose - 1]() if pose <= len(poses) else None
    return laid.sprite if laid else None


def sprites(tiles):
    cache, out = {}, {}
    for t in tiles:
        if t.oclass != "tool":
            continue
        a = look(t)
        if a not in TOOLS:
            continue
        if a not in cache:
            cache[a] = kit_tool(a) if a in KIT_TOOLS else place(grid(TOOLS[a]))
        out[t.key] = cache[a]
    return out


def variants(tiles):
    """The kit's tools other ways (TOOL_POSES); by appearance."""
    cache, out = {}, {}
    for t in tiles:
        a = look(t)
        if t.oclass == "tool" and a in KIT_TOOLS:
            if a not in cache:
                cache[a] = [v for v in (kit_tool(a, 1), kit_tool(a, 2)) if v is not None]
            if cache[a]:
                out[t.key] = cache[a]
    return out
