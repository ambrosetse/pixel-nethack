"""Weapons: every weapon tile, lying on the floor point to the top right.

The common ones are hand-drawn grids (the long sword, short sword,
dagger, axe, mace, bow and arrows); the rest are built by the blade,
shaft and head makers below in the same light and outline, and the
racial and material variants come from their appearance words: "runed"
(elven) blades carry a line of pale runes and leaf-green grips, "crude"
(orcish) ones are dark, notched iron with a rusty edge, "broad" and
"stout" (dwarvish) ones are a pixel wider, "silver" ones are bright
with a cold sheen. Only the appearance is drawn, so the runed broadsword
and the runesword are one picture, as NetHack shows them.
"""

from shapes import line
from sprite import Sprite
from wares import grid, look, place

# --- hand-drawn -------------------------------------------------------------------

LONG_SWORD = [
    "........................W.",
    ".......................654",
    "......................6543",
    ".....................6543.",
    "....................6543..",
    "...................6543...",
    "..................6443....",
    ".................6443.....",
    "................6443......",
    "...............6443.......",
    "..............6443........",
    ".............6443.........",
    "........ji..6443..........",
    ".........ih6443...........",
    "..........ihh3............",
    "...........hih............",
    "..........edhih...........",
    ".........edc.hig..........",
    "........edc...gh..........",
    ".......edc................",
    "......edc.................",
    ".....ji...................",
    "....jih...................",
    "....ihg...................",
    ".....g....................",
]

SHORT_SWORD = [
    "...................6W.",
    "..................6654",
    ".................66543",
    "................66543.",
    "...............66543..",
    "..............66543...",
    ".............66543....",
    "............66543.....",
    "...........66543......",
    "......54..66543.......",
    ".......54665433.......",
    "........543332........",
    ".........4432.........",
    "........dc.443........",
    ".......edc..32........",
    "......edc.............",
    ".....edc..............",
    "....454...............",
    "....43................",
]

DAGGER = [
    ".............W",
    "............65",
    "...........654",
    "..........6543",
    ".........6543.",
    "........6543..",
    "....54.6543...",
    ".....546543...",
    "......5433....",
    "......d432....",
    ".....edc32....",
    "....edc.......",
    "...edc........",
    "..454.........",
    "..43..........",
]

AXE = [
    "..................56.....",
    "................55466....",
    "..............5544456....",
    "............55444444W6...",
    "...........544444444456..",
    "...........4444444444456.",
    "............33444444456..",
    "..........ed..3344444W6..",
    ".........edc....334456...",
    "........edc.......3356...",
    ".......edc..........5....",
    "......edc................",
    ".....edc.................",
    "....edc..................",
    "...edc...................",
    "..edc....................",
    ".edc.....................",
    "edc......................",
    "dc.......................",
]

MACE = [
    "...........4.........",
    "........5.554..4.....",
    ".........566654......",
    "........56666543.....",
    ".......4566654433....",
    "....5455665443334.4..",
    "........5544433......",
    ".........4433332.....",
    "........ed43332......",
    ".......edc.4..3......",
    "......edc.....3......",
    ".....edc.............",
    "....edc..............",
    "...edc...............",
    "..edc................",
    ".edc.................",
    "edc..................",
    "dc...................",
]

BOW = [
    "...................edc.",
    "................eddc.W.",
    "..............eddc..W..",
    ".............edc...W...",
    "...........edc....W....",
    "..........edc....W.....",
    ".........edc....W......",
    "........edc....W.......",
    "........dc....W........",
    ".......edc...W.........",
    ".......dc...W..........",
    "......edc..W...........",
    "......dc..W............",
    "......dc.W.............",
    ".....edcW..............",
    ".....dc6...............",
    ".....dW................",
    "....edc................",
    "....dc.................",
    "....dc.................",
    "....c..................",
]

ARROWS = [
    ".................5W..",
    "................5643.",
    ".........5W....5..3..",
    "........5643..e3.....",
    ".......5..3..e.......",
    "..........e.e........",
    ".........e.e.........",
    "........e.e..........",
    ".......e.e...........",
    "......e.e............",
    ".....e.e.............",
    "....e.e..............",
    "..ue.ue..............",
    ".ut.ut...............",
    "ut.us................",
    "t..s.................",
]


def _hand(rows, **extra):
    return place(grid(rows, extra))


# --- makers -------------------------------------------------------------------------

METALS = {
    "iron": ("6", "5", "4", "3"),     # lit edge, light, fuller, shade
    "crude": ("4", "4", "3", "2"),
    "silver": ("W", "6", "6", "4"),
    "runed": ("6", "5", "E", "3"),
    "wood": ("e", "d", "c", "b"),
    "bone": ("W", "V", "U", "T"),
}


def _px(s, x, y, ch):
    s.set(x, y, grid([ch]).px[0])


def blade(s, tip_x, tip_y, length, metal="iron", width=3, curve=0, notch=False):
    """A straight (or curved) blade from its tip down-left along the
    diagonal; returns the (x, y) of its base on the axis."""
    lit, light, fuller, shade = METALS[metal]
    _px(s, tip_x, tip_y, "W" if metal not in ("crude", "wood") else lit)
    x, y = tip_x, tip_y
    for k in range(1, length):
        bend = (curve * k * (length - k)) // (length * length // 4 + 1) if curve else 0
        x, y = tip_x - k + bend, tip_y + k
        across = [lit, light, fuller, shade] if width == 4 else [lit, fuller, shade]
        if k == 1:
            across = [lit, shade]
        for i, ch in enumerate(across):
            if notch and k % 4 == 2 and i == 0:
                continue
            _px(s, x - 1 + i, y, ch)
        if notch and k % 5 == 3:
            _px(s, x + len(across) - 2, y, "b")
    return x, y


def guard(s, x, y, half, metal="gold"):
    a, b, knob = {"gold": ("i", "h", "j"), "iron": ("5", "3", "6"), "crude": ("3", "2", "4"),
                  "wood": ("d", "c", "e"), "runed": ("D", "C", "E")}[metal]
    for t in range(-half, half + 1):
        _px(s, x + t, y + t, a)
        _px(s, x + t + 1, y + t, b)
    _px(s, x - half, y - half, knob)
    _px(s, x + half + 1, y + half, knob)


def grip(s, x, y, length, wrap="leather"):
    a, b, c_ = {"leather": ("e", "d", "c"), "dark": ("c", "b", "a"), "runed": ("p", "o", "n"),
                "bone": ("V", "U", "T"), "black": ("2", "1", "0")}[wrap]
    for k in range(1, length + 1):
        _px(s, x - k, y + k, a if k % 2 else b)
        _px(s, x - k + 1, y + k, c_)
    return x - length, y + length


def pommel(s, x, y, metal="gold"):
    hi, mid, lo = {"gold": ("j", "i", "g"), "iron": ("6", "4", "2"), "crude": ("4", "3", "1"),
                   "runed": ("F", "D", "B"), "black": ("3", "1", "0")}[metal]
    _px(s, x, y, hi)
    _px(s, x + 1, y, mid)
    _px(s, x - 1, y + 1, hi)
    _px(s, x, y + 1, mid)
    _px(s, x + 1, y + 1, lo)
    _px(s, x, y + 2, lo)


def runes(s, x, y, n, step=3):
    """Pale runes down a blade's fuller from (x, y)."""
    for k in range(n):
        _px(s, x - k * step, y + k * step, "F")


def sword(length, metal="iron", width=3, hilt="gold", wrap="leather", grip_len=5,
          guard_half=3, curve=0, notch=False, rune=False, pommel_metal=None):
    s = Sprite()
    bx, by = blade(s, 28, 1, length, metal, width, curve, notch)
    if rune:
        runes(s, 28 - 4, 1 + 4, (length - 6) // 3)
    if guard_half:
        guard(s, bx - 1, by + 1, guard_half, hilt)
    gx, gy = grip(s, bx, by + 1, grip_len, wrap)
    pommel(s, gx - 1, gy + 1, pommel_metal or (hilt if hilt in ("gold", "iron", "crude", "runed") else "iron"))
    return place(s)


def shaft(s, x0, y0, x1, y1, wood="d", lit="e", shade="c"):
    """A 2-wide wooden shaft from (x0, y0) to (x1, y1), lit on its upper side."""
    for x, y in line(x0, y0, x1, y1):
        _px(s, x, y, lit)
        _px(s, x + 1, y, shade)


def spear(head="iron", shaft_wood=("e", "d"), length=7, wide=False, barbs=False, thin=False):
    s = Sprite()
    shaft(s, 2, 29, 21, 10, lit=shaft_wood[0], shade=shaft_wood[1] if not thin else shaft_wood[1])
    if thin:
        for x, y in line(3, 29, 22, 10):
            s.set(x, y, None)
    bx, by = blade(s, 28, 3, length, head, 4 if wide else 3)
    if barbs:
        _px(s, bx - 2, by - 1, "3")
        _px(s, bx + 2, by + 1, "3")
    # the socket where head meets shaft
    _px(s, bx - 1, by + 1, "3")
    _px(s, bx, by + 1, "2")
    return place(s)


def trident():
    s = Sprite()
    shaft(s, 2, 29, 19, 12)
    prongs = [(20, 11, 27, 4), (17, 9, 23, 3), (22, 13, 28, 7)]
    for x0, y0, x1, y1 in prongs:
        for x, y in line(x0, y0, x1, y1):
            _px(s, x, y, "5")
            _px(s, x + 1, y, "3")
        _px(s, x1, y1, "W")
    for x, y in line(16, 10, 23, 15):
        _px(s, x, y, "4")
    return place(s)


def pole(head_rows, extra=None, length=24):
    """A polearm standing upright: a long shaft with its head on top."""
    head = grid(head_rows, extra)
    s = Sprite()
    hx = 16
    top = 1
    s.paste(head, hx - head.w // 2, top)
    for y in range(top + head.h - 1, 30):
        _px(s, hx - 1, y, "e")
        _px(s, hx, y, "c")
    _px(s, hx - 1, 29, "4")
    _px(s, hx, 29, "3")
    return place(s)


# Polearm heads, drawn upright and centred on the shaft (columns
# head.w // 2 - 1 and head.w // 2 are the shaft).
POLEHEADS = {
    "vulgar polearm": [          # partisan: a broad spearhead with two side lugs
        "....W....",
        "...654...",
        "...654...",
        "..66543..",
        "..66543..",
        "..65443..",
        "46.543.34",
        ".466543..",
        "...ec....",
    ],
    "hilted polearm": [          # ranseur: a spike with two up-curved side blades
        "....W....",
        "....64...",
        "....64...",
        "6...64..4",
        "56..64.43",
        ".5666443.",
        "...654...",
        "...ec....",
    ],
    "forked polearm": [          # spetum: a long point between two short forks
        "....W....",
        "....64...",
        "....64...",
        "5...64..4",
        ".5..64.3.",
        "..56654..",
        "...543...",
        "...ec....",
    ],
    "single-edged polearm": [    # glaive: a long knife blade
        "...6W....",
        "...654...",
        "..6654...",
        "..6654...",
        "..6654...",
        "..6543...",
        "...543...",
        "...543...",
        "...ec....",
    ],
    "angled poleaxe": [          # halberd: an axe blade, a back spike, a point
        "....W....",
        "....64...",
        "66..64...",
        "665564...",
        "6655644..",
        "66.5643.3",
        "6...64...",
        "....ec...",
    ],
    "long poleaxe": [            # bardiche: a long crescent blade down the shaft
        "....5....",
        "...665...",
        "..6654...",
        "..6654...",
        "..6654...",
        "..665e...",
        "...65e...",
        "....5e...",
        "....ec...",
    ],
    "pole cleaver": [            # voulge: a cleaver's broad blade
        "..66.....",
        "..665....",
        "..6654...",
        "..6654...",
        "..6654...",
        "..6544...",
        "...5ec...",
        "....ec...",
    ],
    "pole sickle": [             # fauchard: a curved sickle blade
        "...665...",
        "..6..65..",
        ".6....5..",
        ".6....64.",
        "......64.",
        ".....6e..",
        "....5ec..",
        "....ec...",
    ],
    "pruning hook": [            # guisarme: a hook bending back from the blade
        ".665.....",
        "6..65....",
        "6...64...",
        "....64...",
        "....64...",
        "...664...",
        "....54...",
        "....ec...",
    ],
    "hooked polearm": [          # bill-guisarme: a point, a hook and a blade
        "....W....",
        "....64...",
        ".66.64...",
        "6..564...",
        "...664...",
        "..6654...",
        "...554...",
        "....ec...",
    ],
    "pronged polearm": [         # lucern hammer: a pronged hammer head and a spike
        "....W....",
        "....64...",
        "....64...",
        "5.5.64...",
        "5556644..",
        "5.5.64.34",
        "....64...",
        "....ec...",
    ],
    "beaked polearm": [          # bec de corbin: a beak and a hammer
        "....W....",
        "....64...",
        "5...64...",
        "55..64...",
        "565564444",
        "....6443.",
        "....64...",
        "....ec...",
    ],
}


def pick(broad=False):
    rows = [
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
    if broad:
        rows = [
            "..........55555.....",
            ".......5556644455...",
            ".....56643322.4445..",
            "...5643.ed.....3445.",
            "..543..edc.......445",
            "543...edc.........44",
            "44...edc...........4",
            ".....dc.............",
            "....edc.............",
            "...edc..............",
            "..edc...............",
            ".edc................",
            "edc.................",
            "dc..................",
        ]
    return place(grid(rows))


CLUB = [
    "...............ed..",
    ".............eddcc.",
    "............eddddcb",
    "...........eddcdcb.",
    "..........eddddcb..",
    ".........eddcdcb...",
    "........eddddcb....",
    ".......edddcb......",
    "......eddcb........",
    ".....edcb..........",
    "....edc............",
    "...edc.............",
    "..edc..............",
    ".edc...............",
    "edc................",
    "dc.................",
]

STAFF = [
    "..................ed",
    ".................edc",
    "................edc.",
    "...............edc..",
    "..............edc...",
    ".............ihg....",
    "............edc.....",
    "...........edc......",
    "..........edc.......",
    ".........edc........",
    "........edc.........",
    ".......edc..........",
    "......edc...........",
    ".....ihg............",
    "....edc.............",
    "...edc..............",
    "..edc...............",
    ".edc................",
    "edc.................",
    "dc..................",
]

RUBBER_HOSE = [
    ".......pnn.....",
    ".....pn...n....",
    "....pn.....n...",
    "....n......n...",
    "....n.....pn...",
    ".....nn..pn....",
    ".......nn......",
    "......pn.nn....",
    ".....pn....n...",
    "....pn.....n...",
    "...pn.....pn...",
    "..pn....ppn....",
    ".5n...pnn......",
    ".43..pn........",
]

BULLWHIP = [
    "...........cbb.....",
    ".........cb...b....",
    "........c......b...",
    ".......c........b..",
    "......c.........b..",
    ".....c.........b...",
    "....c........bb....",
    "...dc.....bbb......",
    "..edc.....b........",
    ".edc.......b.......",
    "edc.........b......",
    "dc...........b.....",
]

AKLYS = [
    "..............45.",
    ".............ed45",
    "............eddc4",
    "...........eddcc.",
    "..........eddcb..",
    ".........eddcb...",
    "........eddcb....",
    ".......edcb......",
    "......edc........",
    ".....edc.........",
    "....edc..........",
    "...bdc...........",
    "..b.c............",
    ".b..b............",
    "..bb.............",
]

FLAIL = [
    "..........5.....",
    ".........565.5..",
    ".......5.54465..",
    "........54443...",
    ".......5.433.4..",
    ".........4.3....",
    "........3.......",
    ".......3........",
    "......4.........",
    ".....ed.........",
    "....edc.........",
    "...edc..........",
    "..edc...........",
    ".edc............",
    "edc.............",
    "dc..............",
]

MORNING_STAR = [
    "...........5.......",
    ".........5.5.5.....",
    "..........565......",
    "........55566543...",
    "..........66543....",
    ".........566543....",
    "........4.5443.4...",
    "..........4433.....",
    ".........ed4.3.....",
    "........edc........",
    ".......edc.........",
    "......edc..........",
    ".....edc...........",
    "....edc............",
    "...edc.............",
    "..edc..............",
    ".edc...............",
    "edc................",
    "dc.................",
]

WAR_HAMMER = [
    "...........5W.....",
    "..........56644...",
    ".........566443...",
    "........566443....",
    ".........4443.....",
    "........ed43......",
    ".......edc........",
    "......edc.........",
    ".....edc..........",
    "....edc...........",
    "...edc............",
    "..edc.............",
    ".edc..............",
    "edc...............",
    "dc................",
]

BATTLE_AXE = [
    "......56..........56....",
    ".....5446........5446...",
    "....54444W6....54444W...",
    "....544444456.544444W...",
    ".....3444444664444443...",
    "......33444466444433....",
    ".......334..ed.3333.....",
    "...........edc..........",
    "..........edc...........",
    ".........edc............",
    "........edc.............",
    ".......edc..............",
    "......edc...............",
    ".....edc................",
    "....edc.................",
    "...edc..................",
    "..edc...................",
    ".edc....................",
    "edc.....................",
    "dc......................",
]

SLING = [
    "....bc...........",
    "...b..c..........",
    "..b....c.........",
    "..b.....c........",
    "...b.....c.......",
    "....b....dcb.....",
    ".....bdddcb.b....",
    "......bcb....b...",
    "..............b..",
    "...............b.",
    "...............b.",
]

CROSSBOW = [
    "................54W.",
    "......e........5d43.",
    ".....edc......5dc...",
    ".....dc.d....5dc....",
    "......c..d..5dc.....",
    "..........d5dc......",
    "...........edc......",
    "..........eddcW.....",
    ".........edc...W....",
    "........edc.....W...",
    ".......edc.......W..",
    "......edc.........c.",
    ".....edc...........d",
    "....edc.............",
    "...edc..............",
    "..edc...............",
    ".bdc................",
    "bbc.................",
]

BOOMERANG = [
    ".........eddc....",
    "........eddcb....",
    ".......eddcb.....",
    "......eddcb......",
    ".....eddcb.......",
    "....eddcb........",
    "...eddcb.........",
    "..eddcb..........",
    "..eddddddddddc...",
    "...cccccccccccb..",
]

SHURIKEN = [
    ".....6.....",
    ".....65....",
    "....654....",
    "....543....",
    "6654323433.",
    ".5543234432",
    "....432....",
    "....43.....",
    ".....43....",
    ".....3.....",
]

DART = [
    ".........W",
    "........64",
    ".......643",
    "......dc..",
    ".....dc...",
    "..s.dc....",
    "...sc.....",
    "..tts.....",
    ".t..t.....",
    "t.........",
]

WORM_TOOTH = [
    "......VV.",
    ".....VVU.",
    "....VVUT.",
    "...VVUT..",
    "..VVUT...",
    ".VVUT....",
    ".VUT.....",
    "VUT......",
    "UT.......",
]

CRYSKNIFE = [
    "..........WV",
    ".........WVU",
    "........WVUT",
    ".......WVUT.",
    "......WVUT..",
    ".....WVUT...",
    "....WVUT....",
    "...TVUT.....",
    "...ST.......",
    "..TS........",
    ".TS.........",
    "TS..........",
]

SCALPEL = [
    ".......W",
    "......64",
    ".....54.",
    "....43..",
    "...54...",
    "..43....",
    ".54.....",
    "43......",
]

KNIFE = [
    ".........6W",
    "........665",
    ".......6654",
    "......6654.",
    ".....6654..",
    "....5543...",
    "...ed43....",
    "..edc......",
    ".edc.......",
    "edc........",
    "dc.........",
]

STILETTO = [
    "...........W",
    "..........64",
    ".........64.",
    "........64..",
    ".......64...",
    "...43.643...",
    "....4443....",
    ".....43.....",
    "....1.4.....",
    "...210......",
    "..210.......",
    ".44.........",
    ".3..........",
]

ATHAME = [
    "...........W",
    "..........65",
    ".........654",
    "........6543",
    ".......6543.",
    "......6543..",
    "..i.i6543...",
    "...ihi43....",
    "....ihi.....",
    "...210h.....",
    "..210..i....",
    ".210........",
    "i1..........",
    "h...........",
]

LANCE = [
    "........................64",
    ".......................654",
    "......................6543",
    ".....................6543.",
    "....................6543..",
    "...................6543...",
    "..................6543....",
    ".................6543.....",
    "................6543......",
    "...............6543.......",
    "..............6543........",
    ".............65433........",
    "............654332........",
    "...........65433..........",
    "..........ed4.............",
    ".........edc..............",
    "........edc...............",
    ".......edc................",
    "......edc.................",
    ".....edc..................",
]


def _named(rows):
    return lambda: place(grid(rows))


def arrows(head="iron", fletch=("u", "t", "s"), wood="e", bolt=False):
    rows = ARROWS
    sub = {"t": fletch[1], "u": fletch[0], "s": fletch[2], "e": wood}
    if head == "crude":
        sub.update({"5": "3", "6": "4", "W": "4", "4": "2"})
    elif head == "silver":
        sub.update({"5": "6", "6": "W", "3": "5", "4": "6"})
    elif head == "runed":
        sub.update({"5": "E", "6": "F", "4": "D", "3": "C"})
    out = ["".join(sub.get(ch, ch) for ch in r) for r in rows]
    s = grid(out)
    if bolt:
        s = grid([
            "............54",
            "...........5643",
            "..........d..3.",
            ".........dc....",
            "........dc.....",
            ".......dc......",
            "...5..dc.......",
            "...45dc........",
            "....4c.........",
            "...4.4.........",
            "..4............",
        ])
    return place(s)


def ya():
    return place(grid([
        "......................5W",
        ".....................5643",
        "....................o..3.",
        "...................on....",
        "..................on.....",
        ".................on......",
        "................pn.......",
        "...............on........",
        "..............on.........",
        ".............on..........",
        "............on...........",
        "...........pn............",
        "..........on.............",
        ".........on..............",
        "........on...............",
        ".....uton................",
        "....ut.t.................",
        "...ut.us.................",
        "..t..s...................",
    ]))


# --- the sheet ------------------------------------------------------------------------

def _sword_family():
    return {
        "short sword": lambda: _hand(SHORT_SWORD),
        "runed short sword": lambda: sword(15, "runed", 3, "runed", "runed", 4, 2, rune=True),
        "crude short sword": lambda: sword(14, "crude", 4, "crude", "dark", 4, 2, notch=True),
        "broad short sword": lambda: sword(14, "iron", 4, "iron", "leather", 4, 3),
        "curved sword": lambda: sword(19, "iron", 3, "gold", "leather", 5, 2, curve=4),
        "silver saber": lambda: sword(20, "silver", 3, "gold", "dark", 5, 2, curve=2),
        "broadsword": lambda: sword(19, "iron", 4, "iron", "leather", 5, 3),
        "runed broadsword": lambda: sword(20, "runed", 4, "runed", "runed", 5, 3, rune=True),
        "long sword": lambda: _hand(LONG_SWORD),
        "two-handed sword": lambda: sword(22, "iron", 4, "iron", "dark", 7, 4),
        "samurai sword": lambda: sword(20, "iron", 3, "gold", "black", 6, 1, curve=2, pommel_metal="black"),
        "long samurai sword": lambda: sword(23, "iron", 3, "gold", "black", 7, 1, curve=1, pommel_metal="black"),
    }


def _daggers():
    return {
        "dagger": lambda: _hand(DAGGER),
        "runed dagger": lambda: sword(10, "runed", 3, "runed", "runed", 3, 2, rune=True),
        "crude dagger": lambda: sword(9, "crude", 3, "crude", "dark", 3, 1, notch=True),
        "silver dagger": lambda: sword(10, "silver", 3, "iron", "dark", 3, 2),
        "athame": _named(ATHAME),
        "scalpel": _named(SCALPEL),
        "knife": _named(KNIFE),
        "stiletto": _named(STILETTO),
        "worm tooth": _named(WORM_TOOTH),
        "crysknife": _named(CRYSKNIFE),
    }


def _spears():
    return {
        "spear": lambda: spear(),
        "runed spear": lambda: spear("runed", ("p", "o"), 8),
        "crude spear": lambda: spear("crude", ("c", "b"), 6, barbs=True),
        "stout spear": lambda: spear("iron", ("d", "c"), 7, wide=True),
        "silver spear": lambda: spear("silver", ("e", "d"), 8),
        "throwing spear": lambda: spear("iron", ("e", "d"), 5, thin=True),
        "trident": trident,
        "lance": _named(LANCE),
    }


def _blunt():
    return {
        "mace": lambda: _hand(MACE),
        "silver mace": lambda: _hand(MACE).recoloured({"stone": ("stone", 1)}),
        "morning star": _named(MORNING_STAR),
        "war hammer": _named(WAR_HAMMER),
        "club": _named(CLUB),
        "rubber hose": _named(RUBBER_HOSE),
        "staff": _named(STAFF),
        "thonged club": _named(AKLYS),
        "flail": _named(FLAIL),
        "bullwhip": _named(BULLWHIP),
        "axe": lambda: _hand(AXE),
        "double-headed axe": _named(BATTLE_AXE),
        "broad pick": lambda: pick(broad=True),
    }


def _missiles():
    return {
        "arrow": lambda: arrows(),
        "runed arrow": lambda: arrows("runed", ("q", "p", "o")),
        "crude arrow": lambda: arrows("crude", ("c", "b", "a"), "c"),
        "silver arrow": lambda: arrows("silver", ("6", "5", "4")),
        "bamboo arrow": ya,
        "crossbow bolt": lambda: arrows(bolt=True),
        "dart": _named(DART),
        "throwing star": _named(SHURIKEN),
        "boomerang": _named(BOOMERANG),
    }


def _bows():
    def recol(rows, sub):
        return place(grid(["".join(sub.get(ch, ch) for ch in r) for r in rows]))
    return {
        "bow": lambda: _hand(BOW),
        "runed bow": lambda: recol(BOW, {"e": "q", "d": "p", "c": "o", "W": "F"}),
        "crude bow": lambda: recol(BOW, {"e": "c", "d": "b", "c": "a", "W": "4"}),
        "long bow": lambda: place(grid(BOW[:12] + BOW[9:])),
        "sling": _named(SLING),
        "crossbow": _named(CROSSBOW),
    }


def _polearms():
    return {k: (lambda rows=rows: pole(rows)) for k, rows in POLEHEADS.items()}


def makers():
    out = {}
    for fam in (_sword_family, _daggers, _spears, _blunt, _missiles, _bows, _polearms):
        out.update(fam())
    return out


def sprites(tiles):
    make = makers()
    cache, out = {}, {}
    for t in tiles:
        if t.oclass != "weapon":
            continue
        a = look(t)
        if a not in make:
            continue
        if a not in cache:
            cache[a] = make[a]()
        out[t.key] = cache[a]
    return out
