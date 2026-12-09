"""The class plans: every monster without a hand-drawn sprite of its own,
drawn from the body of its NetHack class (creatures.py, beasts.py,
outfits.py) in its NetHack colour, at a size its own size picks, with the
features its facts give it -- wings when it flies, flames when it burns,
a crown when it rules.

    plan(mon, frame, bump=0) -> Sprite

`mon` is a monlist.Mon. `bump` > 0 gives the same monster a different
pattern of markings: kinds/bestiary.py raises it for a monster that
would otherwise share another's pixels.
"""

import beasts  # noqa: F401  registers the bodies with creatures.py
import kit
from creatures import draw
from outfits import (AXE, BEARD, BOW, BRAID, CAPE, CLUB, DAGGER, FEDORA, FLOWERS, FUR_TRIM,
                     GREAT_HELM, HEADBAND, HOLY, HOOD, HORNED, KATANA, KITE_SHIELD, LANCE,
                     LONG_BEARD, MACE, MASK, PAULDRONS, PICK, ROUND_SHIELD, SASH, SKULL_CAP,
                     SNAKE_STAFF, STAFF, STETHOSCOPE, STRAW_HAT, SWORD, TOPKNOT, WINGED, WIZARD_HAT,
                     dress)
from early import (CAPELET, FEATHERS, MOUSTACHE, PLUME_HELM, SCIMITAR, SHORT_CLUB, SMALL_AXE,
                   SMALL_CROWN, SMALL_STAFF, WATCH_HELM, WATCH_SPEAR)
from sprite import hashi

# --- NetHack's colours in the palette ------------------------------------------

ALIAS = {"HI_DOMESTIC": "CLR_WHITE", "HI_LORD": "CLR_MAGENTA", "HI_ZAP": "CLR_BRIGHT_BLUE",
         "HI_GOLD": "CLR_YELLOW", "HI_PAPER": "CLR_WHITE", "HI_LEATHER": "CLR_BROWN",
         "HI_WOOD": "CLR_BROWN", "HI_METAL": "CLR_CYAN", "HI_OVERLORD": "CLR_BRIGHT_MAGENTA",
         "DRAGON_SILVER": "CLR_BRIGHT_CYAN", "NO_COLOR": "CLR_GRAY"}
COLOURS = {
    "CLR_BLACK": ("stone", 1), "CLR_RED": ("blood", 2), "CLR_GREEN": ("moss", 2),
    "CLR_BROWN": ("earth", 3), "CLR_BLUE": ("water", 2), "CLR_MAGENTA": ("magic", 2),
    "CLR_CYAN": ("water", 4), "CLR_GRAY": ("stone", 4), "CLR_ORANGE": ("fire", 3),
    "CLR_BRIGHT_GREEN": ("moss", 3), "CLR_YELLOW": ("gold", 2), "CLR_BRIGHT_BLUE": ("water", 3),
    "CLR_BRIGHT_MAGENTA": ("magic", 3), "CLR_BRIGHT_CYAN": ("water", 5), "CLR_WHITE": ("stone", 5),
}


def colour(mon):
    return COLOURS[ALIAS.get(mon.color, mon.color)]


def mats(mon, **more):
    d = {"body": colour(mon)}
    d.update(more)
    return d


def burns(mon):
    return mon.attacks_with("AD_FIRE")


def freezes(mon):
    return mon.attacks_with("AD_COLD")


def shocks(mon):
    return mon.attacks_with("AD_ELEC")


def element_glow(mon, default=None):
    if burns(mon):
        return ("fire", 4)
    if freezes(mon):
        return ("water", 5)
    if shocks(mon):
        return ("gold", 3)
    return default


def rules(mon):
    return mon.has("M2_LORD") or mon.has("M2_PRINCE")


def markings(n, pattern=None):
    """A finish() that marks a body's middle tones in pattern `n`."""
    if not n:
        return None

    def finish(m, ox, oy):
        for i, v in enumerate(m.cells):
            if v is None or v[0] in ("ink", "white", "eye"):
                continue
            x, y = i % m.w, i // m.w
            if hashi(x // (1 + n % 2), y // (1 + n // 2 % 2), n, 77) % (3 + n % 3) == 0:
                m.cells[i] = (v[0], v[1] - 1 if hashi(x, y, n) % 2 else v[1] + 1)
    return finish


# How much larger a body is drawn for each NetHack size (MZ_TINY..MZ_GIGANTIC),
# as far as its box (kit.BOX) allows, so a huge monster reads as huge beside a
# hero; a drawing larger than its size's box is drawn smaller.
SIZE_SCALE = {0: 1.0, 1: 1.0, 2: 1.0, 3: 1.25, 4: 1.6, 5: 2.0}
_size = [2]     # the size of the monster draw_monster is drawing


def creature(name, m, frame, bump, extra=(), scale=None, **kw):
    if scale is None:
        scale = SIZE_SCALE[_size[0]]
    return draw(name, m, frame, extra, finish=markings(bump), scale=scale, box=kit.BOX[_size[0]], size=_size[0], **kw)


# --- feature grids --------------------------------------------------------------

FLAME_CREST = [
    "G..r.G",
    "rG.Gri",
    ".rGri.",
]
FROST_CREST = [
    "*..G.*",
    ".G*Gr.",
    "..rr..",
]
SPARKS = [
    "G...G",
    ".G.G.",
    "..*..",
]
TWO_HEADS = [
    "..BB.b....BB.b",
    ".BBBbbv..BBBbbv",
    ".BkBBbv..BkBBbv",
    "BBBBBbbvBBBBBbbv",
    "*BBBBbbv*BBBBbbv",
    "aaBBbbbvaaBBbbbv",
]
HORN = [
    "..*",
    ".*.",
    "a..",
]
SPOTS = [
    "....v...v.....v...",
    "..v.....v...v.....",
    "......v.....v..v..",
]
STRIPES = [
    "...v..v..v..v..v..",
    "...v..v..v..v..v..",
    "....v..v..v..v..v.",
]
COLLAR = [
    "dDDx",
]
TUFTS = [
    "a...a",
    "a...a",
]
MANE_FIRE = [
    "..r.G..",
    ".rGGri.",
    "rGGri..",
]
TENTACLES_BACK = [
    "a.....a",
    ".a...a.",
    "..a.a..",
    "...a...",
]
WINGS_MEMBRANE = [
    "AA......................AA",
    "AAAa..................aAAc",
    ".AAAa................aAAc.",
    ".AAAAa..............aAAcc.",
    "..AAAac............aAAcc..",
    "..AAAAc............aAAcc..",
    "...AAcc............acc....",
    "...Ac................c....",
]
WINGS_FEATHER = [
    "*AA....................AA*",
    "*AAAa................aAAA*",
    ".*AAAa..............aAAA*.",
    ".*AAAAa............aAAAA*.",
    "..*AAAa............aAAA*..",
    "..*AAAc............cAAA*..",
    "...*Ac..............cA*...",
    "....A................A....",
]
HALO = [
    ".GGGG.",
    "G....G",
    ".GGGG.",
]
HORNS = [
    "A..........A",
    "Aa........aA",
    ".Aa......aA.",
]
TAIL = [
    ".....a",
    "....aA",
    "a..a..",
    ".aa...",
]
CROWN = [
    "a.a.A.a.a",
    "aAAAAAAAc",
    "cGcAcGcAc",
]
POINTY_EARS = [
    "s..........s",
    "ss........ss",
]
TENTACLE_FACE = [
    "..dDdDdd..",
    "..d.d.dx..",
    "..d.dx.x..",
    "...d..x...",
]
SKULL = [
    "...***S***..",
    "..**********",
    "..*kk**kk***",
    "..*kk**kk**S",
    "..****k*****",
    "...**kkk**S.",
    "....*k*k*S..",
]
FANGS = [
    "*..*",
]
BANDAGE = [
    "SSzSSzSS",
    "zSSzSSzS",
]
LAB_COAT = ([
    "....*TTTTTt*....",
    "...*TTTTTTTt*...",
    "..**TTTTTTTt**..",
    "..**TTTTTTtt**..",
    "..**TTTTTTtt**..",
    "...*aaaaaaac*...",
    "....**...*......",
    "....**...*......",
], 0, 10)
KOP_HAT = ([
    ".....aAAa.......",
    "....aAAAAac.....",
    "....aAAAAac.....",
    "...aAAGAAAac....",
    "..caaaaaaaacc...",
], 0, -2)
BADGE = ([
    "G",
], 6, 11)
CROWN_P = ([
    "...a.a.A.a.a....",
    "...aAAAAAAAc....",
    "...cGcAcGcAc....",
], 0, -2)
HALO_P = ([
    "....GGGGGG......",
    "...G......G.....",
    "....GGGGGG......",
], 0, -5)
SCYTHE = ([
    "MMMMMMn.",
    "....nMMn",
    "......Wn",
    "......w.",
    ".....w..",
    ".....w..",
    "....w...",
    "....w...",
    "...u....",
    "...u....",
    "..u.....",
    "..u.....",
], -6, 3)
SNAKE_HAIR = ([
    "..d.d..d.d.d....",
    ".dD.Dd.dD.Dd.d..",
    ".dd..dddd..dd...",
], 0, -1)
HIGH_COLLAR = ([
    "..cA........Ac..",
    "..cAA......AAc..",
    "...cAA....AAc...",
], 0, 7)
FUR_HAT = ([
    "....aAAAAac.....",
    "...aAAAAAAac....",
    "...cccccccc.....",
], 0, -1)

BOW_SMALL = [
    ".Ww",
    "W.*",
    "W.*",
    "w.*",
    "w.*",
    ".uu",
]
CIRCLET_P = ([
    "...aAAGAAAc.....",
], 0, 3)


# --- class plans ------------------------------------------------------------------

PLANS = {}


def plan(*classes):
    def reg(fn):
        for c in classes:
            PLANS[c] = fn
        return fn
    return reg


@plan("S_ANT")
def ants(mon, frame, bump):
    m = mats(mon, accent2=(colour(mon)[0], colour(mon)[1] - 1), eye=("blood", 3))
    if mon.has("M1_FLY"):
        m.update(accent=("ink", 0), accent2=("water", 5))
        if "queen" in mon.name:
            m["body"] = ("magic", 3)
            return creature("bee", m, frame, bump, [(SMALL_CROWN, 1, 0)])
        return creature("bee", m, frame, bump)
    extra = [(FLAME_CREST, 12, 0)] if burns(mon) else []
    if "soldier" in mon.name:
        extra.append((["M.M", ".M."], -1, 5))
    return creature("ant", m, frame, bump, extra)


@plan("S_BLOB")
def blobs(mon, frame, bump):
    if mon.size >= 3:
        return creature("cube", mats(mon, accent=("stone", 3)), frame, bump)
    return creature("jelly" if mon.size >= 1 else "blob", mats(mon, accent=("ink", 0)), frame, bump)


@plan("S_COCKATRICE")
def cockatrices(mon, frame, bump):
    m = mats(mon, accent=("fire", 3), accent2=("blood", 2), eye=("blood", 3))
    extra = [(FLAME_CREST, 1, -3)] if burns(mon) else []
    if mon.size == 0:
        return creature("bird", m, frame, bump, extra)
    return creature("cockatrice", m, frame, bump, extra)


@plan("S_DOG")
def dogs(mon, frame, bump):
    body, level = colour(mon)
    m = mats(mon, accent=(body, level + 1), eye=("ink", 0))
    extra = []
    if mon.name.startswith("were"):
        m["eye"] = ("blood", 3)
        m["body"] = (body, level - 1)
    if burns(mon):
        m["eye"] = ("gold", 3)
        m["glow"] = ("fire", 4)
    if freezes(mon):
        m["accent"] = ("water", 5)
    if mon.size <= 1:
        shp = "jackal"
        if burns(mon):
            extra.append((MANE_FIRE, 4, 0))
    elif mon.size == 2 and mon.name != "large dog":
        shp = "dog"
        if mon.name == "dog":
            extra.append((COLLAR, 2, 6))
        if burns(mon):
            extra.append((MANE_FIRE, 5, 1))
    else:
        shp = "wolf"
        if mon.name == "large dog":
            extra.append((COLLAR, 2, 7))
        if mon.name == "Cerberus":
            extra.append((TWO_HEADS, 3, -1, "under"))
        if burns(mon):
            extra.append((MANE_FIRE, 6, 2))
    if "fox" in mon.name:
        m["accent"] = ("stone", 6)
    return creature(shp, m, frame, bump, extra)


@plan("S_EYE")
def eyes(mon, frame, bump):
    if mon.name == "beholder":
        stalks = [
            "G.G..G.G",
            "a.a..a.a",
            ".a.aa.a.",
        ]
        return creature("eye", mats(mon, accent=("earth", 4), glow=("blood", 3)), frame, bump,
                        [(stalks, 4, -3)])
    if mon.name == "gas spore":
        return creature("sphere", mats(mon), frame, bump,
                        [([".v.....v.", "....v....", "..v....v."], 3, 5)])
    glow = element_glow(mon, ("water", 4))
    m = {"body": glow, "glow": (glow[0], glow[1] - 1)}
    return creature("sphere", m, frame, bump, [(SPARKS, 5, 4)])


@plan("S_FELINE")
def cats(mon, frame, bump):
    m = mats(mon, accent=("skin", 3), eye=("moss", 3))
    extra = []
    if mon.size <= 1 and mon.name != "large cat":
        shp = "cat"
        if mon.name == "lynx":
            extra.append((TUFTS, 1, -2))
    else:
        shp = "bigcat"
        if mon.name == "jaguar":
            extra.append((SPOTS, 7, 6))
        if mon.name == "tiger":
            m["accent"] = ("stone", 6)
            extra.append((STRIPES, 7, 6))
        if mon.name == "displacer beast":
            extra.append((TENTACLES_BACK, 10, 0))
            m["accent"] = ("water", 3)
    return creature(shp, m, frame, bump, extra)


@plan("S_GREMLIN")
def gremlins(mon, frame, bump):
    m = mats(mon, accent=(colour(mon)[0], colour(mon)[1] - 1), eye=("blood", 3))
    if mon.name == "gremlin":
        return creature("imp_winged", m, frame, bump, [(["e.e"], 5, 3)])
    gear = [(WINGS_MEMBRANE, -5, 0, "under")] if mon.has("M1_FLY") else [(HORNS, 1, -2)]
    return creature("orc", dict(m, skin=colour(mon), top=colour(mon), bottom=colour(mon), feet=colour(mon),
                                hair=colour(mon)), frame, bump, gear)


@plan("S_HUMANOID")
def humanoids(mon, frame, bump):
    name = mon.name
    if name.startswith("dwarf"):
        m = mats(mon, top=colour(mon), bottom=("earth", 2), feet=("earth", 1), hair=("earth", 1),
                 accent=("gold", 2), glow=("blood", 3))
        extra = [(SMALL_CROWN, 4, -3)] if "ruler" in name else [(CAPELET, 2, 9, "under")]
        extra.append((SMALL_AXE, -3, 7))
        return creature("dwarf", m, frame, bump, extra)
    if name == "bugbear":
        return creature("orc", mats(mon, hair=("earth", 1), top=("earth", 1), bottom=("stone", 2),
                                    feet=("earth", 0), accent=("stone", 3), eye=("gold", 3)),
                        frame, bump, [(SHORT_CLUB, -3, 8)])
    if "mind flayer" in name:
        gear = ["robe", (TENTACLE_FACE, 3, 7)]
        if "master" in name:
            gear.append(CAPE)
        return person(mon, frame, bump, gear, top=("magic", 1), bottom=("magic", 1), skin=colour(mon),
                      accent=("magic", 1), accent2=("magic", 4), hair=("magic", 1))
    return creature("hobbit", mats(mon), frame, bump)


@plan("S_IMP")
def imps(mon, frame, bump):
    m = mats(mon, accent=(colour(mon)[0], colour(mon)[1] - 1), eye=("gold", 3))
    if mon.name == "tengu":
        return creature("bird", mats(mon, accent=("fire", 3), eye=("blood", 3)), frame, bump,
                        [(["aa"], 0, 2)])
    if mon.name in ("manes", "lemure"):
        return creature("goblin", dict(m, top=colour(mon), bottom=colour(mon), feet=colour(mon),
                                       hair=colour(mon), accent=colour(mon)), frame, bump)
    return creature("imp_winged", m, frame, bump, [(["a.....a", "a.....a"], 3, -1)] if mon.name == "imp" else [])


@plan("S_JELLY")
def jellies(mon, frame, bump):
    extra = [(SPOTS[:2], -1, 3)] if "spotted" in mon.name else []
    return creature("jelly", mats(mon, accent=("ink", 0)), frame, bump, extra)


@plan("S_KOBOLD")
def kobolds(mon, frame, bump):
    return creature("kobold", mats(mon, top=("earth", 1), accent=("earth", 1), eye=("gold", 3)), frame, bump)


@plan("S_LEPRECHAUN")
def leprechauns(mon, frame, bump):
    m = mats(mon, accent=("moss", 2), top=("moss", 2), bottom=("moss", 1), feet=("earth", 1),
             hair=("fire", 3))
    return creature("gnome", m, frame, bump, [(["GG", "Gr"], 10, 12)])


@plan("S_MIMIC")
def mimics(mon, frame, bump):
    return creature("mimic", {"wood": colour(mon), "metal": ("gold", 2)}, frame, bump)


@plan("S_NYMPH")
def nymphs(mon, frame, bump):
    hair = {"wood": ("moss", 3), "water": ("water", 4), "mountain": ("earth", 4)}[mon.name.split()[0]]
    return person(mon, frame, bump, ["robe", FLOWERS], gender="female", top=colour(mon), bottom=colour(mon),
                  hair=hair, accent=("gold", 2), accent2=("blood", 3))


@plan("S_ORC")
def orcs(mon, frame, bump):
    name = mon.name
    m = mats(mon, body=("moss", 3), hair=("ink", 0), top=colour(mon), bottom=("earth", 1), feet=("earth", 0),
             accent=("earth", 2), eye=("blood", 3), glow=("blood", 3))
    extra = [(SCIMITAR, -3, 9)]
    if "shaman" in name:
        extra = [(SMALL_STAFF, -3, 4), (FEATHERS, 6, -2)]
        m["glow"] = ("water", 5)
    if "captain" in name or "King" in name:
        extra.append((SMALL_CROWN if "King" in name else ["aAAAc"], 5 if "King" in name else 5, -2))
    if name == "Uruk-hai":
        m["body"] = ("moss", 1)
        extra = [(SCIMITAR, -3, 9), ([".MMm", "MMMn", "MMMn", ".nn."], 10, 9)]
    if name == "Mordor orc":
        extra.append(([".A.", "AkA", ".a."], 6, 9))
    if name == "goblin":
        return creature("goblin", m, frame, bump)
    return creature("orc", m, frame, bump, extra)


@plan("S_PIERCER")
def piercers(mon, frame, bump):
    return creature("piercer", mats(mon), frame, bump)


@plan("S_QUADRUPED")
def quadrupeds(mon, frame, bump):
    m = mats(mon, accent=("stone", 6), eye=("ink", 0))
    if mon.name in ("mumak", "mastodon"):
        return creature("mastodon", m, frame, bump)
    extra = []
    if mon.name == "titanothere":
        extra.append(([".A", "AA", "A."], 1, 2))
    if mon.name == "leocrotta":
        m["accent"] = ("stone", 5)
    return creature("beast", m, frame, bump, extra)


@plan("S_RODENT")
def rodents(mon, frame, bump):
    m = mats(mon, accent=("skin", 2))
    if mon.name.startswith("were"):
        m["eye"] = ("blood", 3)
        m["body"] = ("earth", 1)
    if mon.name == "woodchuck":
        m["accent"] = ("earth", 5)
        m["body"] = ("earth", 2)
    if "rabid" in mon.name:
        m["accent"] = ("stone", 6)
        m["eye"] = ("blood", 3)
    return creature("big_rat" if mon.size >= 1 else "rat", m, frame, bump)


@plan("S_SPIDER")
def spiders(mon, frame, bump):
    m = mats(mon, accent2=(colour(mon)[0], colour(mon)[1] - 1), eye=("blood", 3))
    if mon.name == "centipede":
        return creature("centipede", m, frame, bump)
    if "corpi" in mon.name:
        extra = [(SMALL_CROWN, 2, 3)] if mon.name == "Scorpius" else []
        return creature("scorpion", m, frame, bump, extra)
    if mon.size >= 2:
        return creature("spider", m, frame, bump, [(["v.v.v.v.v.v.v"], 2, 10)])
    return creature("spider", m, frame, bump)


@plan("S_TRAPPER")
def trappers(mon, frame, bump):
    return creature("trapper", mats(mon, eye=("gold", 3)), frame, bump)


@plan("S_UNICORN")
def unicorns(mon, frame, bump):
    m = mats(mon, hair=(colour(mon)[0], colour(mon)[1] - 2), accent=("stone", 3))
    extra = []
    if "unicorn" in mon.name:
        m["hair"] = (colour(mon)[0], colour(mon)[1] + 1)
        extra.append((HORN, 0, 0))
    if mon.name == "warhorse":
        extra.append((["DDDDDDDDDDD", "dddddddddddd"], 8, 7))
        m["accent2"] = ("blood", 2)
    return creature("horse", m, frame, bump, extra)


@plan("S_VORTEX")
def vortices(mon, frame, bump):
    glow = element_glow(mon)
    extra = [(FLAME_CREST if burns(mon) else SPARKS, 9, 5)] if glow else []
    return creature("vortex", {"body": colour(mon), "glow": glow or colour(mon)}, frame, bump, extra)


@plan("S_WORM")
def worms(mon, frame, bump):
    m = mats(mon, accent=("blood", 1))
    if mon.size >= 5:
        return creature("worm", m, frame, bump)
    return creature("baby_worm", m, frame, bump)


@plan("S_WORM_TAIL")
def worm_tails(mon, frame, bump):
    return creature("worm_tail", mats(mon), frame, bump)


@plan("S_XAN")
def xans(mon, frame, bump):
    return creature("xan", mats(mon, accent=("stone", 5), accent2=("magic", 4), eye=("gold", 3)), frame, bump)


@plan("S_LIGHT")
def lights(mon, frame, bump):
    if mon.color == "CLR_BLACK":
        return creature("light", {"glow": ("magic", 1)}, frame, bump)
    return creature("light", {"glow": colour(mon)}, frame, bump)


@plan("S_ZRUTY")
def zruties(mon, frame, bump):
    return creature("zruty", mats(mon, accent=("earth", 4), eye=("blood", 3)), frame, bump)


@plan("S_ANGEL")
def angels(mon, frame, bump):
    if mon.name == "couatl":
        return creature("snake", mats(mon, accent=("fire", 3)), frame, bump,
                        [(["AA....AA", "AAa..aAc", ".Ac..cc."], 6, 2)])
    if mon.name == "ki-rin":
        return creature("horse", mats(mon, hair=("fire", 4), accent=("gold", 3)), frame, bump,
                        [(HORN, 0, 0), (["*AAA", "AAAc"], 12, 5)])
    gear = [(WINGS_FEATHER, -5, 6, "under"), HALO_P, SWORD] if mon.has("M1_FLY") else [HALO_P, SWORD, "robe"]
    if mon.name == "Archon":
        gear.append(CROWN_P)
    return person(mon, frame, bump, gear, top=colour(mon), bottom=colour(mon), accent=("stone", 6),
                  hair=("gold", 3), glow=("gold", 3), skin=("skin", 3))


@plan("S_BAT")
def bats(mon, frame, bump):
    if mon.name == "raven":
        return creature("bird", mats(mon, accent=("stone", 3), eye=("blood", 3)), frame, bump, lift=6)
    m = mats(mon, eye=("blood", 3) if "vampire" in mon.name else ("gold", 3))
    return creature("bat", m, frame, bump, lift=2 if mon.size >= 1 else 0)


@plan("S_CENTAUR")
def centaurs(mon, frame, bump):
    m = mats(mon, top=colour(mon), hair=("earth", 1), accent=("earth", 2))
    return creature("centaur", m, frame, bump, [(BOW_SMALL, -2, 2)])


@plan("S_DRAGON")
def dragons(mon, frame, bump):
    body = ("gold", 3) if mon.color == "HI_GOLD" else colour(mon)
    m = {"body": body, "accent": ("fire", 4) if mon.color == "HI_GOLD" else (body[0], body[1] + 1),
         "eye": ("gold", 3)}
    if mon.name.startswith("baby"):
        return creature("baby_dragon", m, frame, bump)
    if mon.color != "HI_GOLD":
        m["accent"] = (body[0], body[1] - 1)
    extra = []
    if mon.name == "Chromatic Dragon":
        m = {"body": ("magic", 2), "accent": ("fire", 3), "eye": ("gold", 3)}
        extra.append((["AaA", "aAa"], 1, 9))
    if mon.name == "Ixoth":
        m["accent"] = ("fire", 3)
        extra.append((SMALL_CROWN, 1, 3))
    if "shimmering" in mon.name:
        extra.append((["*...*...*", "...*...*."], 8, 15))
    return creature("great_dragon", m, frame, bump, extra)


@plan("S_ELEMENTAL")
def elementals(mon, frame, bump):
    name = mon.name
    if name == "air elemental":
        return creature("vortex", {"body": ("water", 5)}, frame, bump)
    if name == "fire elemental":
        return creature("ghost", {"body": ("fire", 4)}, frame, bump, [(FLAME_CREST, 5, -2)])
    if name == "earth elemental":
        return creature("golem", mats(mon), frame, bump)
    if name == "water elemental":
        return creature("pudding", mats(mon), frame, bump)
    return creature("ghost", {"body": ("stone", 5)}, frame, bump, [(["k.k"], 6, 3)])


@plan("S_FUNGUS")
def fungi(mon, frame, bump):
    if mon.name == "shrieker":
        return creature("mushroom", mats(mon, accent=("stone", 5)), frame, bump)
    return creature("fungus_tendrils", mats(mon, accent=("magic", 3)), frame, bump)


@plan("S_GNOME")
def gnomes(mon, frame, bump):
    m = mats(mon, accent=colour(mon), top=(colour(mon)[0], colour(mon)[1] + 1), bottom=("earth", 1),
             feet=("earth", 1), hair=("stone", 5), glow=("water", 5))
    extra = []
    if "wizard" in mon.name:
        extra.append((SMALL_STAFF, -2, 4))
    if "ruler" in mon.name:
        m["accent"] = ("gold", 2)
        extra += [(CAPELET, 2, 11, "under"), (SMALL_CROWN, 3, 3)]
    return creature("gnome", m, frame, bump, extra)


@plan("S_GIANT")
def giants(mon, frame, bump):
    name = mon.name
    body = colour(mon)
    m = {"skin": ("skin", 2), "hair": (body[0], body[1] - 1), "top": body, "bottom": ("earth", 2),
         "feet": ("earth", 1), "accent": ("earth", 1), "glow": ("fire", 4)}
    extra = []
    if name == "minotaur":
        bull = {"skin": ("earth", 3), "hair": ("earth", 1), "top": ("earth", 3), "bottom": ("earth", 1),
                "feet": ("earth", 0), "accent": ("stone", 2), "metal": ("stone", 5)}
        return creature("giant", bull, frame, bump,
                        [(["Mm............mM", ".Mm..........mM.", "..Mm........mM.."], 4, 1),
                         (["zSSSSz", "zkSSkz", ".zzzz."], 9, 8),
                         ([".W.", "WWw", "Wwu", ".w.", ".w.", ".u.", ".u.", ".u.", ".u."], -1, 11)])
    if name == "ettin":
        extra.append((["..jhhj..", ".hSSSSh.", ".hSkSkh.", ".hSSSSh.", "..zssz.."], 16, 1, "under"))
    if name == "Cyclops":
        extra.append((["SSS*kSSSS"], 6, 6))
        m["hair"] = ("stone", 2)
    if name == "stone giant":
        m["skin"] = ("stone", 4)
    if name == "frost giant":
        m["skin"] = ("water", 5)
        m["hair"] = ("stone", 6)
    if name in ("fire giant", "Lord Surtur"):
        m["hair"] = ("fire", 3)
        extra.append((FLAME_CREST, 9, -2))
    if name == "storm giant":
        extra.append((["G.G", ".G.", "G.."], 20, 1))
    if name == "titan":
        extra.insert(0, (WINGS_FEATHER, -1, 11, "under"))
        m["accent"] = ("stone", 6)
    if name == "Lord Surtur":
        extra.append((CROWN, 7, -1))
    if name in ("giant", "hill giant"):
        extra.append(([".WW", "WWw", "Wwu", ".w.", ".w.", ".u.", ".u.", ".u.", ".u."], -1, 12))
    return creature("giant", m, frame, bump, extra)


@plan("S_JABBERWOCK")
def jabberwocks(mon, frame, bump):
    body = colour(mon)
    return creature("dragon", {"body": body, "accent": ("stone", 3), "eye": ("blood", 3)}, frame, bump,
                    [(["a..a", "aa.aa"], 1, -1)] if "vorpal" in mon.name else [(["a..a"], 1, 0)])


@plan("S_KOP")
def kops(mon, frame, bump):
    gear = [KOP_HAT, BADGE]
    rank = {"Keystone Kop": 0, "Kop Sergeant": 1, "Kop Lieutenant": 2, "Kop Kaptain": 3}[mon.name]
    if rank >= 1:
        gear.append(([".GGG." if rank == 1 else "GG.GG", "G...G" if rank >= 2 else "....."], 2, 11))
    if rank >= 2:
        gear.append(MOUSTACHE)
    if rank == 3:
        gear.append(CAPE)
    gear.append(([".W", "Ww", "Ww", "wu", "wu", "u."], 0, 13))
    return person(mon, frame, bump, gear, top=colour(mon), bottom=("water", 1), accent=colour(mon),
                  glow=("gold", 3), hair=("earth", 1))


@plan("S_LICH")
def liches(mon, frame, bump):
    gear = ["robe", (SKULL, 2, 0), STAFF]
    if mon.name in ("master lich", "arch-lich"):
        gear.append(CROWN_P)
    if mon.name == "arch-lich":
        gear.append(CAPE)
    return person(mon, frame, bump, gear, top=colour(mon), bottom=colour(mon), skin=("stone", 5),
                  accent=("gold", 2), glow=("magic", 4), hair=("stone", 1))


RACE_SHAPE = {"kobold": "kobold", "gnome": "gnome", "orc": "orc", "dwarf": "dwarf", "elf": "people",
              "human": "people", "ettin": "giant", "giant": "giant"}


@plan("S_MUMMY")
def mummies(mon, frame, bump):
    race = mon.name.split()[0]
    wrap = ("stone", 5)
    m = {"body": wrap, "skin": wrap, "top": wrap, "bottom": wrap, "feet": ("stone", 4), "hair": wrap,
         "accent": colour(mon), "eye": ("blood", 3), "glow": ("blood", 3), "metal": wrap}
    shp = RACE_SHAPE[race]
    if shp == "people":
        return person(mon, frame, bump, [(["...kk..kk......."], 0, 6), (["....aaaaaaa....."], 0, 15)],
                      **{k: v for k, v in m.items() if k != "body"})
    extra = [(["a.a.a.a.a.a.a"], 0, 2)]
    return creature(shp, m, frame, bump, extra)


@plan("S_NAGA")
def nagas(mon, frame, bump):
    body = colour(mon)
    m = {"body": body, "hair": (body[0], body[1] - 1), "accent": ("gold", 3) if "golden" in mon.name
         else (body[0], body[1] + 1)}
    if "hatchling" in mon.name:
        return creature("naga_hatchling", dict(m, skin=(body[0], body[1] + 1)), frame, bump)
    return creature("naga", m, frame, bump)


@plan("S_OGRE")
def ogres(mon, frame, bump):
    body = colour(mon)
    m = {"body": ("earth", 4), "hair": ("ink", 0), "bottom": body, "eye": ("gold", 3)}
    extra = []
    if mon.name == "ogre tyrant":
        extra.append((SMALL_CROWN, 6, -1))
    if mon.name == "ogre leader":
        extra.append((["aAAc"], 6, 1))
    return creature("hunched", m, frame, bump, extra)


@plan("S_PUDDING")
def puddings(mon, frame, bump):
    return creature("pudding", mats(mon, accent=("ink", 0)), frame, bump)


@plan("S_QUANTMECH")
def mechanics(mon, frame, bump):
    gear = [LAB_COAT]
    if mon.name == "genetic engineer":
        gear.append((["G.", "Gr", "ri"], 12, 13))
    else:
        gear.append((["*kk*", "k**k"], 4, 5))
    return person(mon, frame, bump, gear, top=("stone", 6), bottom=colour(mon), accent=colour(mon),
                  hair=("stone", 4), glow=("moss", 4))


@plan("S_RUSTMONST")
def rust_monsters(mon, frame, bump):
    m = mats(mon, accent2=("fire", 3), eye=("gold", 3))
    return creature("beetle", m, frame, bump, [(["d...d", ".d.d."], 0, -2)])


@plan("S_SNAKE")
def snakes(mon, frame, bump):
    m = mats(mon, accent=(colour(mon)[0], colour(mon)[1] + 1), eye=("gold", 3))
    if mon.name == "cobra":
        return creature("cobra", m, frame, bump)
    if mon.name == "python":
        return creature("snake", m, frame, bump, [(SPOTS[:2], 2, 8)])
    if mon.name == "pit viper":
        return creature("snake", m, frame, bump, [(["a.a"], 1, -1)])
    return creature("snake", m, frame, bump)


@plan("S_TROLL")
def trolls(mon, frame, bump):
    body = colour(mon)
    m = {"body": body, "hair": ("moss", 1), "bottom": ("earth", 2), "eye": ("blood", 3)}
    extra = []
    if mon.name == "Olog-hai":
        extra.append((SMALL_CROWN, 6, 0))
    if mon.name == "rock troll":
        m["hair"] = ("stone", 2)
    return creature("hunched", m, frame, bump, extra)


@plan("S_UMBER")
def umber_hulks(mon, frame, bump):
    return creature("umber_hulk", mats(mon, accent=("stone", 1), eye=("gold", 3)), frame, bump)


@plan("S_VAMPIRE")
def vampires(mon, frame, bump):
    gear = [CAPE, HIGH_COLLAR, (FANGS, 6, 9)]
    if mon.name == "vampire mage":
        gear.append(STAFF)
    if mon.name == "Vlad the Impaler":
        gear += [CROWN_P, MOUSTACHE]
    if mon.name == "vampire leader":
        gear.append(SWORD)
    return person(mon, frame, bump, gear, top=("stone", 1), bottom=("stone", 1), accent=colour(mon),
                  skin=("stone", 5), hair=("ink", 0), eye=("blood", 3), glow=("water", 5))


@plan("S_WRAITH")
def wraiths(mon, frame, bump):
    m = {"accent": colour(mon), "eye": ("blood", 3) if mon.name != "barrow wight" else ("water", 5),
         "skin": ("stone", 2)}
    extra = []
    if mon.name == "Nazgul":
        extra.append((SMALL_CROWN, 6, -2))
    if mon.name == "barrow wight":
        m["accent"] = ("stone", 3)
        extra.append((SMALL_STAFF, -1, 4))
    return creature("wraith", m, frame, bump, extra)


@plan("S_XORN")
def xorns(mon, frame, bump):
    return creature("xorn", mats(mon), frame, bump)


@plan("S_YETI")
def apes(mon, frame, bump):
    m = mats(mon, skin=("skin", 1), eye=("blood", 3) if "carnivorous" in mon.name else ("ink", 0))
    if mon.name == "monkey":
        return creature("kitten", mats(mon, accent=("skin", 2)), frame, bump, [(["....a", "...a.", "..a.."], 12, 0)])
    if mon.name == "owlbear":
        m["skin"] = ("earth", 4)
        return creature("ape", m, frame, bump, [(["aa.aa", ".a.a."], 7, 1)])
    if mon.name == "yeti":
        m["skin"] = ("water", 4)
    if mon.name == "sasquatch":
        m["skin"] = ("earth", 2)
    return creature("ape", m, frame, bump)


@plan("S_ZOMBIE")
def zombies(mon, frame, bump):
    if mon.name == "skeleton":
        return person(mon, frame, bump, [(SKULL, 2, 0), (["....*.*.*.*....."] * 3, 0, 11), SWORD],
                      skin=("stone", 6), top=("stone", 1), bottom=("stone", 5), feet=("stone", 5),
                      hair=("stone", 6), accent=("stone", 4))
    rot = ("moss", 2)
    if mon.name == "ghoul":
        rot = ("stone", 2)
        return person(mon, frame, bump, [(["...rr..rr......."], 0, 6)], skin=rot, top=("stone", 1),
                      bottom=("stone", 1), hair=("stone", 1), glow=("blood", 3), accent=("stone", 1))
    race = mon.name.split()[0]
    shp = RACE_SHAPE[race]
    m = {"body": rot, "skin": rot, "top": colour(mon), "bottom": ("earth", 1), "feet": ("earth", 0),
         "hair": ("stone", 2), "accent": ("earth", 1), "eye": ("blood", 3), "metal": ("stone", 3)}
    if shp == "people":
        return person(mon, frame, bump, [(["....y..y..y....."], 0, 13), (["...rr..rr......."], 0, 6)],
                      **{k: v for k, v in m.items() if k != "body"}, glow=("blood", 3))
    return creature(shp, m, frame, bump, [(["v.v.v"], 3, 10)])


@plan("S_GOLEM")
def golems(mon, frame, bump):
    stuff = {"straw": ("gold", 3), "paper": ("stone", 6), "rope": ("earth", 4), "gold": ("gold", 2),
             "leather": ("earth", 2), "wood": ("earth", 3), "flesh": ("blood", 3), "clay": ("earth", 4),
             "stone": ("stone", 4), "glass": ("water", 5), "iron": ("stone", 3)}[mon.name.split()[0]]
    extra = []
    kind = mon.name.split()[0]
    if kind in ("straw", "rope"):
        extra.append((["a.a.a.a.a", ".a.a.a.a."], 4, 5))
    if kind == "glass":
        extra.append((["*", ".", ".*"], 3, 5))
    if kind == "flesh":
        extra.append((["k.k.k.k"], 5, 7))
    if kind == "iron":
        extra.append((["k.k", "...", "k.k"], 6, 6))
    if kind == "clay":
        extra.append(([".a.", "a.a"], 7, 6))
    if kind == "leather":
        extra.append((["aaaaaaaaaa"], 4, 9))
    if kind == "wood":
        extra.append((["a..a..a"], 5, 8))
    if kind == "paper":
        extra.append((["kkkk", "....", "kkk."], 6, 6))
    return creature("golem", {"body": stuff, "accent": (stuff[0], stuff[1] - 2), "eye": ("fire", 4)},
                    frame, bump, extra)


@plan("S_GHOST")
def ghosts(mon, frame, bump):
    return creature("ghost", {"body": ("stone", 5) if mon.name == "ghost" else ("stone", 2)}, frame, bump)


@plan("S_EEL")
def eels(mon, frame, bump):
    m = mats(mon, accent=("stone", 6), eye=("gold", 3))
    name = mon.name
    if name == "jellyfish":
        return creature("jellyfish", mats(mon, accent=("magic", 3)), frame, bump)
    if name == "kraken":
        return creature("squid", m, frame, bump, scale=1.9)
    if name in ("piranha", "shark"):
        extra = [(["*.*.*"], 1, 6)] if name == "piranha" else [(["..BB", ".BBb", "BBbb"], 9, -3)]
        return creature("fish", m, frame, bump, extra)
    extra = [(SPARKS, 20, 2)] if shocks(mon) else []
    return creature("sea_serpent" if mon.size >= 4 else "eel", m, frame, bump, extra)


@plan("S_LIZARD")
def lizards(mon, frame, bump):
    m = mats(mon, accent=(colour(mon)[0], colour(mon)[1] + 1), eye=("ink", 0))
    if mon.name == "crocodile":
        return creature("crocodile", m, frame, bump)
    if mon.name == "baby crocodile":
        return creature("lizard", m, frame, bump, [(["*.*"], 0, 4)])
    if mon.name == "salamander":
        return creature("lizard", m, frame, bump, [(MANE_FIRE, 8, -2)])
    if mon.name == "chameleon":
        return creature("lizard", mats(mon, accent=("moss", 3)), frame, bump, [(["..a.", ".a.a"], 2, -2)])
    if mon.name == "gecko":
        return creature("newt", m, frame, bump)
    if mon.name == "iguana":
        return creature("lizard", m, frame, bump, [(["a.a.a.a"], 6, 1)])
    return creature("lizard", m, frame, bump)


@plan("S_DEMON")
def demons(mon, frame, bump):
    name = mon.name
    body = colour(mon)
    gear, gender = [], "female" if mon.has("M2_FEMALE") else "male"
    m = {"skin": body, "top": body, "bottom": (body[0], body[1] - 1), "feet": ("stone", 1),
         "hair": ("ink", 0), "accent": ("stone", 2), "accent2": (body[0], body[1] - 1),
         "glow": ("fire", 4), "eye": ("gold", 3)}
    if name in ("Death", "Pestilence", "Famine"):
        horse = {"Death": ("stone", 1), "Pestilence": ("moss", 1), "Famine": ("earth", 1)}[name]
        return person(mon, frame, bump, ["robe", HOOD, (SKULL, 2, 2)] +
                      ([SCYTHE] if name == "Death" else [STAFF]),
                      top=horse, bottom=horse, accent=horse, skin=("stone", 5), hair=("stone", 5))
    if name == "djinni":
        return person(mon, frame, bump, [(["...aAAAAAAAc...."], 0, 15), HEADBAND], skin=("water", 4),
                      top=("water", 4), bottom=("water", 3), hair=("ink", 0), accent=("gold", 2))
    if name == "mail daemon":
        return person(mon, frame, bump, [KOP_HAT, (["*kk*", "*kk*"], 12, 12)], skin=("water", 3),
                      top=("water", 2), bottom=("water", 1), accent=("water", 2), glow=("gold", 3))
    if name == "water demon":
        return creature("imp_winged", {"body": body, "accent": ("water", 1), "eye": ("gold", 3)}, frame, bump,
                        [(["a.....a", "a.....a"], 3, -1)])
    if name in ("amorous demon",):
        gear = [(WINGS_MEMBRANE, -5, 6, "under"), (HORNS, 2, -2)]
        return person(mon, frame, bump, gear, gender=gender, top=("blood", 1), bottom=("blood", 1),
                      skin=("skin", 3), hair=("ink", 0), accent=("blood", 1))
    if name == "Juiblex":
        return creature("pudding", {"body": body, "accent": ("ink", 0)}, frame, bump,
                        [(["e.e.e", ".e.e."], 6, 3), (SMALL_CROWN, 7, -3)])
    if name in ("vrock",):
        return creature("bird", {"body": body, "accent": ("stone", 2), "eye": ("blood", 3)}, frame, bump,
                        [(["AA..AA", "Aa..aA"], 5, 0)])
    if name == "hezrou":
        return creature("hunched", {"body": body, "hair": body, "bottom": ("earth", 1), "eye": ("gold", 3)},
                        frame, bump)
    if name == "marilith":
        return creature("naga", {"body": body, "hair": ("ink", 0), "accent": ("gold", 2)}, frame, bump,
                        [(["M..M", ".MM.", "M..M"], 0, 6)])
    if name == "Geryon":
        return creature("naga", {"body": body, "hair": ("ink", 0), "accent": ("gold", 2)}, frame, bump,
                        [(SMALL_CROWN, 3, -3), (HORNS, -1, -2)])
    big = mon.size >= 3
    gear = [(HORNS, 2, -2)]
    if mon.has("M1_FLY") or name in ("balrog", "pit fiend", "nalfeshnee"):
        gear.insert(0, (WINGS_MEMBRANE, -5, 6, "under"))
    gear.append((TAIL, 12, 14, "under"))
    if rules(mon):
        gear.append(CROWN_P)
    if name == "bone devil":
        m.update(skin=("stone", 5), top=("stone", 5), bottom=("stone", 4))
    if name == "ice devil":
        m.update(skin=("water", 5), top=("water", 5), bottom=("water", 4))
    if name == "barbed devil":
        gear.append((["a.a.a.a.a.a"], 3, 11))
    if name == "erinys":
        gender = "female"
        gear.append(SWORD)
    if name == "balrog":
        gear += [(FLAME_CREST, 5, -4), (["MMMMn", "....M", "....M"], -3, 13)]
    if name == "sandestin":
        gear = [(["*.*.*.*.*.*.*"], 1, 12)]
    if name == "Yeenoghu":
        gear.append(([".nnn.", "nMMMn", ".nnn.", "..w..", "..w..", "..u.."], -3, 9))
    if name == "Orcus":
        gear.append(([".G.", "GkG", ".w.", ".w.", ".w.", ".u.", ".u.", ".u."], -1, 6))
    if name == "Demogorgon":
        gear.append(([".jhhj.....jhhj.", "hSSSSh...hSSSSh"], 0, -2))
    if name == "Baalzebub":
        gear.append((["e.e.e.e"], 4, 6))
    if name in ("Minion of Huhetotl", "Nalzok"):
        gear.append((FLAME_CREST, 5, -4))
    if name == "Nalzok":
        gear.append(SWORD)
    if name == "pit fiend":
        gear.append((["M.M.M", "MMMMn", "..W..", "..w..", "..w..", "..u..", "..u..", "..u.."], -3, 5))
    if name == "Asmodeus":
        gear.append((["*.*", ".*.", "*.*"], 12, 12))
    if name == "Dispater":
        gear.append(STAFF)
    if big:
        m["accent"] = ("stone", 1)
    return person(mon, frame, bump, gear, gender=gender, **m)


# --- people --------------------------------------------------------------------------

ROLE_GEAR = {
    "archeologist": [FEDORA, PICK], "barbarian": [AXE, "skirt", FUR_TRIM],
    "cave dweller": [CLUB, "skirt", FUR_TRIM], "healer": [SNAKE_STAFF, "robe", STETHOSCOPE],
    "knight": [GREAT_HELM, LANCE, KITE_SHIELD, PAULDRONS], "monk": ["robe", SASH],
    "cleric": [MACE, "robe", HOLY], "ranger": [HOOD, BOW, CAPE], "rogue": [HOOD, MASK, DAGGER],
    "samurai": [TOPKNOT, KATANA, PAULDRONS], "tourist": [STRAW_HAT, FLOWERS],
    "valkyrie": [WINGED, SWORD, ROUND_SHIELD, BRAID], "wizard": [WIZARD_HAT, STAFF, "robe"],
}

# Quest leaders, guardians and nemeses: their role, what they add, their clothes.
PEOPLE = {
    "Lord Carnarvon": ("archeologist", [CAPE, MOUSTACHE], ("magic", 2)),
    "student": ("archeologist", [], ("earth", 5)),
    "Pelias": ("barbarian", [CROWN_P, CAPE], ("blood", 2)),
    "chieftain": ("barbarian", [HORNED], ("earth", 2)),
    "Shaman Karnov": ("cave dweller", [([".D.d.", "DdDdx"], 5, -2), LONG_BEARD], ("earth", 2)),
    "neanderthal": ("cave dweller", [BEARD], ("earth", 1)),
    "Hippocrates": ("healer", [LONG_BEARD, CAPE], ("stone", 6)),
    "attendant": ("healer", [], ("water", 4)),
    "King Arthur": ("knight", [CROWN_P, CAPE, BEARD], ("water", 2)),
    "page": ("knight", [], ("blood", 2)),
    "Grand Master": ("monk", [LONG_BEARD], ("stone", 1)),
    "abbot": ("monk", [SKULL_CAP], ("earth", 2)),
    "Arch Priest": ("cleric", [CROWN_P, LONG_BEARD], ("stone", 6)),
    "acolyte": ("cleric", [], ("stone", 4)),
    "Orion": ("ranger", [BEARD], ("magic", 2)),
    "hunter": ("ranger", [], ("earth", 2)),
    "Master of Thieves": ("rogue", [CAPE], ("magic", 1)),
    "thug": ("rogue", [], ("earth", 1)),
    "Lord Sato": ("samurai", [CAPE, BEARD], ("blood", 2)),
    "ninja": ("samurai", [MASK, HOOD], ("stone", 1)),
    "roshi": ("samurai", [LONG_BEARD], ("water", 1)),
    "Twoflower": ("tourist", [(["kk.kk", "k***k"], 3, 5)], ("moss", 3)),
    "guide": ("tourist", [], ("water", 3)),
    "Norn": ("valkyrie", [CAPE, CROWN_P], ("stone", 6)),
    "warrior": ("valkyrie", [], ("blood", 2)),
    "Neferet the Green": ("wizard", [CAPE], ("moss", 2)),
    "apprentice": ("wizard", [], ("water", 2)),
    "Thoth Amon": ("wizard", [CAPE, CROWN_P], ("stone", 1)),
    "Master Kaen": ("monk", [CAPE], ("blood", 1)),
    "Master Assassin": ("rogue", [CAPE, SWORD], ("stone", 0)),
    "Ashikaga Takauji": ("samurai", [CAPE, MOUSTACHE], ("stone", 1)),
    "Dark One": ("wizard", [CAPE, HOOD], ("ink", 0)),
}

HAIRS = [("earth", 1), ("earth", 3), ("gold", 2), ("ink", 0), ("blood", 1), ("stone", 4), ("earth", 4),
         ("fire", 2)]
SKINS = [("skin", 2), ("skin", 1), ("skin", 2), ("skin", 3)]


def person(mon, frame, bump, gear, gender=None, **m):
    """A person of NetHack's monster `mon` in `gear`; `m` sets materials,
    the rest come from the name, so two people differ in hair and skin."""
    if gender is None:
        gender = "female" if mon.has("M2_FEMALE") else "male"
    h = hashi(mon.index, 3) + bump * 7
    d = {"hair": HAIRS[h % len(HAIRS)], "skin": SKINS[(h >> 4) % len(SKINS)], "feet": ("earth", 1),
         "top": colour(mon), "bottom": ("earth", 2), "body": colour(mon)}
    d.update(m)
    if bump:
        d["hair"] = HAIRS[(h + bump) % len(HAIRS)]
        d["feet"] = ("stone", 1 + bump % 4)
    return dress(gender, gear, d, frame)


@plan("S_HUMAN")
def humans(mon, frame, bump):
    name = mon.name
    body = colour(mon)
    if name in PEOPLE:
        role, more, top = PEOPLE[name]
        gear = ROLE_GEAR[role] + more
        return person(mon, frame, bump, gear, top=top, bottom=(top[0], top[1] - 1),
                      accent=("gold", 2) if rules(mon) or CROWN_P in more else ("earth", 2))
    if "elf" in name or name == "elven monarch":
        gear = [(POINTY_EARS, 2, 5), HOOD if name != "elven monarch" else CROWN_P, BOW]
        if name in ("elf-noble", "elven monarch", "High-elf"):
            gear = [(POINTY_EARS, 2, 5), CROWN_P if name == "elven monarch" else CIRCLET_P, CAPE, SWORD]
        return person(mon, frame, bump, gear, top=body, bottom=("earth", 2), accent=(body[0], body[1] - 1),
                      hair={"Grey-elf": ("stone", 5), "Green-elf": ("gold", 2)}.get(name, ("gold", 3)))
    if name in ("Earendil", "Elwing"):
        return person(mon, frame, bump, [(POINTY_EARS, 2, 5), CIRCLET_P, CAPE, BOW],
                      gender="female" if name == "Elwing" else "male", top=("water", 3), accent=("stone", 6),
                      hair=("stone", 6))
    if name == "Medusa":
        return person(mon, frame, bump, ["robe", SNAKE_HAIR], gender="female", top=("moss", 3),
                      bottom=("moss", 2), skin=("moss", 4), hair=("moss", 2), accent2=("moss", 3),
                      eye=("gold", 3))
    if name == "Wizard of Yendor":
        return person(mon, frame, bump, [WIZARD_HAT, STAFF, "robe", LONG_BEARD, CAPE], top=("magic", 1),
                      bottom=("magic", 1), accent=("magic", 3), accent2=("gold", 3), hair=("stone", 6),
                      glow=("blood", 3))
    if name == "Croesus":
        return person(mon, frame, bump, [CROWN_P, CAPE, BEARD, (["GG", "Gr"], 12, 13)], top=("gold", 2),
                      accent=("blood", 2), hair=("stone", 5))
    if name == "Charon":
        return person(mon, frame, bump, ["robe", HOOD, (SKULL, 2, 2), WATCH_SPEAR], top=("stone", 2),
                      bottom=("stone", 2), accent=("stone", 2), skin=("stone", 5), hair=("stone", 5))
    if name in ("soldier", "sergeant", "lieutenant", "captain"):
        rank = ["soldier", "sergeant", "lieutenant", "captain"].index(name)
        gear = [WATCH_HELM if rank < 3 else PLUME_HELM, WATCH_SPEAR if rank < 2 else SWORD]
        if rank >= 1:
            gear.append(PAULDRONS)
        if rank >= 2:
            gear.append(MOUSTACHE)
        if rank == 3:
            gear.append(CAPE)
        return person(mon, frame, bump, gear, top=body, bottom=("stone", 2), accent=("earth", 2),
                      metal=("stone", 4))
    if name == "guard":
        return person(mon, frame, bump, [GREAT_HELM, WATCH_SPEAR, KITE_SHIELD], top=body, bottom=("stone", 2),
                      accent=("gold", 2), accent2=("water", 2))
    if name == "prisoner":
        return person(mon, frame, bump, [(["..k.k.k.k.k.k..."] * 2, 0, 11)], top=("stone", 5),
                      bottom=("stone", 5))
    if name == "nurse":
        return person(mon, frame, bump, ["robe", (["..*..", ".*b*.", "..*.."], 5, -1)], gender="female",
                      top=("stone", 6), bottom=("stone", 6), accent=("blood", 2), body=("blood", 2))
    if name == "high cleric":
        return person(mon, frame, bump, [MACE, "robe", HOLY, CROWN_P, CAPE], top=("stone", 6),
                      bottom=("stone", 6), accent=("gold", 2))
    if name == "doppelganger":
        return person(mon, frame, bump, [(["..*.*.*.*.*.*..."], 0, 13)], top=("magic", 3), bottom=("magic", 2),
                      skin=("magic", 4), hair=("magic", 1))
    if name == "human":
        return person(mon, frame, bump, [], top=("earth", 4), bottom=("earth", 2))
    if name.startswith("were"):
        return person(mon, frame, bump, [(["...rr..rr......."], 0, 6), (["..v.v.v.v.v.v..."], 0, 13)],
                      top=("earth", 2), bottom=("earth", 1), hair=("earth", 1), glow=("blood", 3))
    return person(mon, frame, bump, [], top=body)


def plan_for(mon):
    return PLANS[mon.cls]


def body_of(mon, bump=0):
    """Monster `mon`'s motion.Body from its class plan."""
    _size[0] = mon.size
    try:
        return PLANS[mon.cls](mon, 0, bump)
    finally:
        _size[0] = 2


def draw_monster(mon, frame, bump=0):
    """Frame `frame` of the monster's idle, a Sprite (0 its still)."""
    return body_of(mon, bump).frame(frame)


def anim_monster(mon, bump=0):
    return body_of(mon, bump).anim()


def invisible_body():
    return draw("invisible", {"accent": ("stone", 5)})


def draw_invisible(frame):
    return invisible_body().frame(frame)

