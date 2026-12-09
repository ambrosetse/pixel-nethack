"""Tools: containers, light sources, instruments and the rest, each a
hand-drawn grid lit from the top left.

Drawn from appearance only: every bag is the one "bag", the two lamps
the one "lamp", the two candles, whistles, flutes, harps and drums one
picture each, and the four horns one horn, since NetHack shows them so.
"""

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


def sprites(tiles):
    cache, out = {}, {}
    for t in tiles:
        if t.oclass != "tool":
            continue
        a = look(t)
        if a not in TOOLS:
            continue
        if a not in cache:
            cache[a] = place(grid(TOOLS[a]))
        out[t.key] = cache[a]
    return out
