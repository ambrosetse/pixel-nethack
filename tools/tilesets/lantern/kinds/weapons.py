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

from items import lay, polished
from kit import Mat
from shapes import disc, line
from sprite import Sprite
from wares import grid, look
from wares import place as _place

def place(s, **kw):
    """wares.place with a weapon's edges drawn in: lit along the side
    facing the light, shaded along the far one, wood grained."""
    return _place(s, edges=True, **kw)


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

# --- drawn to the v0.7.0 standard (items.py) --------------------------------------------
#
# A weapon is laid out along a line on the floor -- `pose` 0 from the
# bottom left up to the top right, 1 the other way, 2 flat -- as parts
# measured along it: a blade, a guard across it, a grip, a pommel, a haft,
# a head. Each part is a run of `w` x `w` squares stepping along the line,
# so a part is as thick on a diagonal as on the flat, and the kit lights
# it as one rounded thing.

POSE_DIR = {0: (1, -1), 1: (-1, -1), 2: (1, 0)}

KIT_METALS = {"iron": ("steel", 4), "runed": ("azure", 4), "crude": ("stone", 3), "silver": ("steel", 5),
          "gold": ("brass", 4), "dark": ("ash", 3), "wood": ("umber", 3), "pale": ("umber", 5),
          "leather": ("leather", 3), "red": ("crimson", 3), "black": ("ash", 2), "bamboo": ("brass", 3),
          "string": ("linen", 4), "feather": ("linen", 4), "redfeather": ("crimson", 3),
          "bone": ("linen", 3)}


class Line:
    """Points along a weapon's line: start (sx, sy), direction (dx, dy),
    and across it (px, py)."""

    def __init__(self, pose, length):
        self.dx, self.dy = POSE_DIR[pose]
        self.px, self.py = (1, 1) if pose == 0 else (-1, 1) if pose == 1 else (0, 1)
        if pose == 2:
            self.sx, self.sy = 16 - length // 2, 18
        elif pose == 0:
            self.sx, self.sy = 16 - length // 2, 16 + length // 2
        else:
            self.sx, self.sy = 16 + length // 2, 16 + length // 2

    def at(self, t, across=0):
        return (self.sx + self.dx * t + self.px * across, self.sy + self.dy * t + self.py * across)


def run(m, line, t0, t1, w, slot, step=lambda t: 0, across=0):
    """A part from t0 to t1 along the line, w pixels thick."""
    for t in range(t0, t1):
        x, y = line.at(t, across)
        for i in range(w):
            for j in range(w):
                m.set(x + i, y + j, (slot, step(t)))


def cross(m, line, t, half, w, slot):
    """A part across the line at t: a guard, a crossbar."""
    for a in range(-half, half + 1):
        x, y = line.at(t, a)
        for i in range(w):
            for j in range(w):
                m.set(x + i, y + j, (slot, 1 if a < 0 else 0))


def kit_sword(pose, blade=15, width=2, guard=3, grip=4, metal="iron", hilt="gold", wrap="leather",
              notch=False, rune=False, curve=0):
    """A sword or dagger: pommel, wrapped grip, guard, blade to a point."""
    n = 1 + grip + 1 + blade
    line = Line(pose, n + width)
    m = Mat()
    run(m, line, 0, 1, width + 1, "hilt")
    run(m, line, 1, 1 + grip, width, "grip", lambda t: -1 if t % 2 else 0)
    cross(m, line, 1 + grip, guard, width, "hilt")
    b0 = 2 + grip
    for t in range(b0, n):
        bend = (curve * (t - b0) * (n - t)) // max(1, (blade * blade) // 2) if curve else 0
        w = width if t < n - 2 else 1
        x, y = line.at(t, -bend)
        for i in range(w):
            for j in range(w):
                m.set(x + i, y + j, ("blade", 0))
        if (pose != 2 and t < n - 2) or (pose == 2 and t < n - 2):
            # the fuller: a darker groove along the middle of the blade
            if t < n - 4 and width >= 2:
                m.set(x + (1 if pose != 1 else 0), y + (1 if pose == 2 else 0), ("blade", -1))
        if rune and (t - b0) % 3 == 1 and t < n - 3:
            m.set(x, y, ("rune", 0))
        if notch and (t - b0) % 4 == 2:
            m.set(x, y, None)
    tip = line.at(n - 1)
    m.set(tip[0], tip[1], ("white", 0))
    mats = {"hilt": KIT_METALS[hilt], "grip": KIT_METALS[wrap], "blade": KIT_METALS[metal], "rune": ("azure", 5)}
    return m, mats


def kit_axe(pose, double=False):
    n = 20
    line = Line(pose, n)
    m = Mat()
    run(m, line, 0, n - 1, 2, "haft", lambda t: 1 if t % 5 == 0 else 0)
    run(m, line, n - 1, n, 2, "haft", lambda t: -1)
    # the head: a bearded blade on one side (both, double), the edge bright
    for side in ((-1, 1) if double else (-1,)):
        for a in range(1, 7):
            lo, hi = n - 8 + max(0, (3 - a)) // 2, n - 1 + min(0, 6 - a - 3)
            for t in range(lo - (a // 2), hi + (a // 3)):
                x, y = line.at(t, side * (a + 1))
                m.set(x, y, ("head", 1 if a == 6 else 0))
                m.set(x + 1, y, ("head", 1 if a == 6 else 0))
    run(m, line, n - 6, n - 3, 3, "socket")
    return m, {"haft": KIT_METALS["wood"], "head": KIT_METALS["iron"], "socket": ("steel", 2)}


def kit_mace(pose):
    n = 20
    line = Line(pose, n)
    m = Mat()
    run(m, line, 0, 2, 3, "grip")
    run(m, line, 2, n - 5, 2, "haft")
    hx, hy = line.at(n - 3)
    m.fill(disc(hx + 1, hy + 1, 3.6), "head")
    for a in range(-1, 2):
        for b in range(-1, 2):
            if a or b:
                m.set(hx + 1 + 4 * a, hy + 1 + 4 * b, ("head", 1))
    return m, {"grip": KIT_METALS["leather"], "haft": ("steel", 3), "head": KIT_METALS["iron"]}


def kit_club(pose):
    n = 21
    line = Line(pose, n)
    m = Mat()
    run(m, line, 0, 6, 2, "haft", lambda t: -1 if t % 3 == 0 else 0)
    run(m, line, 6, 13, 3, "haft")
    run(m, line, 13, n, 4, "haft", lambda t: -1 if t % 4 == 1 else 0)
    return m, {"haft": KIT_METALS["wood"]}


def kit_staff(pose):
    n = 25
    line = Line(pose, n)
    m = Mat()
    run(m, line, 0, n, 2, "haft", lambda t: 1 if t in (6, 7, 18, 19) else 0)
    for t in (5, 8, 17, 20):
        run(m, line, t, t + 1, 2, "band")
    return m, {"haft": KIT_METALS["pale"], "band": KIT_METALS["iron"]}


def kit_spear(pose):
    n = 25
    line = Line(pose, n)
    m = Mat()
    run(m, line, 0, n - 7, 2, "haft")
    run(m, line, n - 8, n - 6, 3, "socket")
    for t in range(n - 6, n):
        half = (2, 3, 3, 2, 1, 0)[t - (n - 6)]
        for a in range(-half, half + 1):
            x, y = line.at(t, a)
            m.set(x + 1, y, ("head", 1 if a < 0 else 0))
    return m, {"haft": KIT_METALS["wood"], "socket": ("steel", 2), "head": KIT_METALS["iron"]}


def kit_lance(pose):
    """A lance: a grip, the cone of its hand guard, a long pale haft, a
    narrow point."""
    n = 24
    line = Line(pose, n)
    m = Mat()
    run(m, line, 0, 5, 2, "grip")
    for t in range(5, 10):
        half = (3, 3, 2, 2, 1)[t - 5]
        for a in range(-half, half + 1):
            x, y = line.at(t, a)
            m.set(x + 1, y, ("guard", 1 if a < 0 else 0))
            m.set(x, y, ("guard", 1 if a < 0 else 0))
    run(m, line, 10, n - 5, 2, "haft")
    for t in range(n - 5, n):
        half = (1, 1, 1, 0, 0)[t - (n - 5)]
        for a in range(-half, half + 1):
            x, y = line.at(t, a)
            m.set(x, y, ("head", 1 if a < 0 else 0))
            m.set(x + 1, y, ("head", 1 if a < 0 else 0))
    return m, {"grip": KIT_METALS["leather"], "guard": ("steel", 3), "haft": KIT_METALS["pale"],
               "head": KIT_METALS["iron"]}


def kit_sling(pose):
    """A sling: two cords and the leather pouch between them, a loop at
    one end."""
    n = 22
    line = Line(pose, n)
    m = Mat()
    run(m, line, 2, 8, 1, "cord")
    run(m, line, 15, n, 1, "cord")
    for t in range(8, 15):
        half = (1, 2, 3, 3, 3, 2, 1)[t - 8]
        for a in range(-half, half + 1):
            x, y = line.at(t, a)
            m.set(x, y, ("pouch", 1 if a < 0 else (-1 if a == half else 0)))
            m.set(x + 1, y, ("pouch", 0))
    for a in (-1, 1):
        for t in (0, 1, 2):
            x, y = line.at(t, a if t != 1 else a * 2)
            m.set(x, y, ("cord", 0))
    return m, {"cord": ("linen", 3), "pouch": KIT_METALS["leather"]}


def kit_arrow(pose, bolt=False, metal="iron", fletch="feather", shaft="wood"):
    n = 18 if bolt else 23
    line = Line(pose, n)
    m = Mat()
    run(m, line, 0, n - 3, 1, "shaft")
    for t in range(0, 5 if not bolt else 3):
        for a in (-1, 1):
            x, y = line.at(t + (1 if a > 0 else 0), a * (2 if t > 1 else 1))
            m.set(x, y, ("fletch", 0 if a < 0 else -1))
    for t in range(n - 3, n):
        half = (1, 1, 0)[t - (n - 3)] if not bolt else (1, 0, 0)[t - (n - 3)]
        for a in range(-half, half + 1):
            x, y = line.at(t, a)
            m.set(x, y, ("head", 1 if a < 0 else 0))
    return m, {"shaft": KIT_METALS[shaft], "fletch": KIT_METALS[fletch], "head": KIT_METALS[metal]}


def kit_bow(pose, wood="wood"):
    """A bow strung, lying on its back: the stave an arc, the string a line."""
    m = Mat()
    pts = []
    for k in range(-11, 12):
        bend = 6 - (k * k) // 20
        pts.append((k, bend))
    for k, b in pts:
        if pose == 2:
            x, y = 16 + k, 21 - b
        else:
            x, y = 16 + k - b if pose == 0 else 16 + k + b, 16 - k - b if pose == 0 else 16 + k - b
        m.set(x, y, ("stave", 1 if abs(k) < 3 else 0))
        m.set(x + 1, y, ("stave", -1 if abs(k) < 3 else 0))
        if abs(k) < 2:
            m.set(x, y + 1, ("grip", 0))
            m.set(x + 1, y + 1, ("grip", 0))
    for k in range(-10, 11):
        if pose == 2:
            m.set(16 + k, 21, ("string", 0))
        elif pose == 0:
            m.set(16 + k, 16 - k, ("string", 0))
        else:
            m.set(16 + k, 16 + k, ("string", 0))
    return m, {"stave": KIT_METALS[wood], "grip": KIT_METALS["leather"], "string": KIT_METALS["string"]}


def _whip_out():
    """The lash run out from the grip in a long slack wave."""
    import math
    pts = []
    for i in range(44):
        x = 8 + i * 0.5
        y = 22 - i * 0.28 + math.sin(i / 5.0) * 2.2
        p = (int(round(x)), int(round(y)))
        if p not in pts:
            pts.append(p)
    return pts


def kit_whip(pose):
    """A bullwhip coiled (`pose` 0), coiled the other way (1), or with its
    lash run out (2)."""
    m = Mat()
    pts = _whip_out() if pose == 2 else [(8, 23), (9, 22), (10, 21), (11, 20), (12, 20), (14, 21), (16, 22), (18, 22), (20, 21), (22, 19),
           (23, 17), (23, 15), (22, 13), (20, 12), (18, 12), (16, 13), (15, 15), (16, 17), (18, 18), (21, 18)]
    for i, (x, y) in enumerate(pts):
        m.set(x, y, ("lash", 0))
        if i < 12:
            m.set(x, y + 1, ("lash", -1))
    for x, y in ((5, 25), (6, 25), (6, 24), (7, 24), (7, 23), (8, 24)):
        m.set(x, y, ("grip", 0))
    if pose == 1:
        m = m.flipped()
    return m, {"lash": KIT_METALS["leather"], "grip": ("umber", 2)}


# appearance -> (maker, keyword arguments)
KIT_WEAPONS = {
    "long sword": (kit_sword, dict(blade=17, width=2, guard=3, grip=4)),
    "short sword": (kit_sword, dict(blade=13, width=2, guard=2, grip=3)),
    "dagger": (kit_sword, dict(blade=9, width=2, guard=2, grip=3, hilt="iron")),
    "runed dagger": (kit_sword, dict(blade=10, width=2, guard=2, grip=3, metal="runed", hilt="runed", rune=True)),
    "crude dagger": (kit_sword, dict(blade=9, width=2, guard=1, grip=3, metal="crude", hilt="crude",
                                     wrap="dark", notch=True)),
    "runed short sword": (kit_sword, dict(blade=16, width=2, guard=2, grip=3, metal="runed", hilt="runed",
                                          rune=True)),
    "crude short sword": (kit_sword, dict(blade=15, width=3, guard=2, grip=3, metal="crude", hilt="crude",
                                          wrap="dark", notch=True)),
    "broadsword": (kit_sword, dict(blade=14, width=3, guard=3, grip=4, hilt="iron")),
    "two-handed sword": (kit_sword, dict(blade=16, width=3, guard=4, grip=5, hilt="iron", wrap="dark")),
    "samurai sword": (kit_sword, dict(blade=15, width=2, guard=1, grip=5, hilt="gold", wrap="black", curve=1)),
    "long samurai sword": (kit_sword, dict(blade=17, width=2, guard=1, grip=5, hilt="gold", wrap="red",
                                           curve=1)),
    "curved sword": (kit_sword, dict(blade=15, width=2, guard=3, grip=4, curve=4)),
    "scalpel": (kit_sword, dict(blade=6, width=1, guard=0, grip=6, hilt="silver", wrap="iron", metal="silver")),
    "knife": (kit_sword, dict(blade=7, width=2, guard=0, grip=4, hilt="wood", wrap="wood")),
    "axe": (kit_axe, {}),
    "double-headed axe": (kit_axe, dict(double=True)),
    "mace": (kit_mace, {}),
    "club": (kit_club, {}),
    "staff": (kit_staff, {}),
    "spear": (kit_spear, {}),
    "lance": (kit_lance, {}),
    "sling": (kit_sling, {}),
    "arrow": (kit_arrow, {}),
    "runed arrow": (kit_arrow, dict(metal="runed", fletch="redfeather", shaft="pale")),
    "crude arrow": (kit_arrow, dict(metal="crude", fletch="leather")),
    "crossbow bolt": (kit_arrow, dict(bolt=True)),
    "bamboo arrow": (kit_arrow, dict(shaft="bamboo", fletch="redfeather")),
    "bow": (kit_bow, {}),
    "long bow": (kit_bow, dict(wood="bamboo")),
    "bullwhip": (kit_whip, {}),
}


def kit_weapon(word, pose=0):
    """A weapon drawn in the kit lying in `pose` (0 the tile, 1 and 2 the
    variants)."""
    make, kw = KIT_WEAPONS[word]
    m, mats = make(pose, **kw)
    return lay(polished(m, mats), mats).sprite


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
        if a not in make and a not in KIT_WEAPONS:
            continue
        if a not in cache:
            cache[a] = kit_weapon(a) if a in KIT_WEAPONS else make[a]()
        out[t.key] = cache[a]
    return out


def variants(tiles):
    """The kit's weapons lying the other way and flat; by appearance, so
    look-alikes share them."""
    cache, out = {}, {}
    for t in tiles:
        if t.oclass == "weapon" and look(t) in KIT_WEAPONS:
            a = look(t)
            if a not in cache:
                cache[a] = [kit_weapon(a, 1), kit_weapon(a, 2)]
            out[t.key] = cache[a]
    return out
