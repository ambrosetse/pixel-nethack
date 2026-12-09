"""Hand-drawn people as material grids (figure.py): one body per gender,
16 x 24, and the gear that dresses it -- clothes, headgear, the tool of a
trade -- each drawn as its own grid and placed relative to the body. The
heroes (kinds/heroes.py) are the roles dressed from here; the human
monsters are dressed from the same parts, so a shopkeeper or a watchman
stands beside a hero as one of the same world.

    hero(role, gender, frame)                 # a role's hero
    dress(gender, gear, mats, frame)          # anyone else

`gear` is a list of parts: (rows, x, y) grids relative to the body's top
left, or "robe" / "skirt" for a long or short garment over the legs. CAPE
goes behind the body, as does any part given as (rows, x, y, "under");
everything else over it, in order.
"""

from figure import body, figure

BX, BY = 8, 6           # where the 16 x 24 body grid sits on the tile
HIP = BY + 16           # rows above it breathe

# --- bodies ------------------------------------------------------------------

MALE = [
    "......jhhj......",
    "....jhHHHHhj....",
    "...jHHHHHHHhj...",
    "...hHHHhhhHHh...",
    "...hhSSSSSShh...",
    "...hSSSSSSSsh...",
    "...zSkSSSSkSz...",
    "...zSSSSSSSsz...",
    "....zSSzzSsz....",
    ".....zssssz.....",
    "....ytTTTTty....",
    "...tTTTTTTTty...",
    "..tTyTTTTTtyty..",
    "..tTyTTTTTtyty..",
    "..tTyTTTTttyty..",
    "..SsyaaaaaacSs..",
    "..zz.pPPPppq.zz.",
    ".....pPPqppq....",
    ".....pPq.ppq....",
    ".....pPq.ppq....",
    ".....pPq.ppq....",
    ".....fFg.fFg....",
    "....fFFg.fFFg...",
    "....gggg.gggg...",
]

FEMALE = [
    "......jhhj......",
    "....jhHHHHhj....",
    "...jHHHHHHHhj...",
    "...hHHHhhhHHh...",
    "...hhSSSSSShh...",
    "...hSSSSSSSsh...",
    "...hSkSSSSkSj...",
    "...hSSSSSSSsj...",
    "...hzSSzzSszj...",
    "...hhzssssz.j...",
    "...jhtTTTTtyj...",
    "...tTTTTTTTty...",
    "..tTyTTTTTtyty..",
    "..tTytTTTttyty..",
    "..tTyytTttyyty..",
    "..SsyaaaaaacSs..",
    "..zz.pPPPppq.zz.",
    ".....pPPqppq....",
    ".....pPq.ppq....",
    ".....pPq.ppq....",
    ".....pPq.ppq....",
    ".....fFg.fFg....",
    "....fFFg.fFFg...",
    "....gggg.gggg...",
]

# A long garment from the belt to the ankles, over the legs.
ROBE = [
    ".....pPPPppq....",
    "....pPPPPpppq...",
    "....pPPPpppqq...",
    "....pPPPppqqq...",
    "...pPPPPpppqqq..",
    "...pPPPppppqqq..",
    "...qppppppqqqq..",
]
ROBE_Y = BY + 16

# A short skirt or kilt over the thighs.
SKIRT = [
    "....pPPPPppq....",
    "....pPPPpppqq...",
    "...pPPPppppqq...",
]

# Bare chest: the top is skin.
BARE = {"top": ("skin", 2)}

# --- headgear (drawn over the head, x/y relative to the body grid) -----------

FEDORA = ([
    ".....aAAAAa.....",
    "....aAAAAAAc....",
    "....aAAAAAac....",
    "...cddddddddc...",
    "..cAAAAAAAAAAc..",
], 0, -1)

HORNED = ([
    "..A..........a..",
    "..Aa........ac..",
    "...Aa.MMMm.ac...",
    "....aMMMMMmmc...",
    "....mMMMMMMmn...",
    "...nmmmmmmmmnn..",
], 0, -3)

WINGED = ([
    ".A............A.",
    ".AA..........Aa.",
    "..AA..MMMm..Aa..",
    "...AAMMMMMmmac..",
    "....mMMMMMMmn...",
    "...nmmmmmmmmnn..",
], 0, -3)

GREAT_HELM = ([
    "......aAa.......",
    ".......a........",
    ".....MMMMm......",
    "....MMMMMMmn....",
    "...mMMMMMMmmn...",
    "...mMMMMMMmmn...",
    "...mMkkkkkkmn...",
    "...mMMMmMMmmn...",
    "...mMMMmMmmmn...",
    "....nMMmMmmn....",
], 0, -2)

WIZARD_HAT = ([
    "............a...",
    "...........Aa...",
    "..........AAc...",
    ".........AAac...",
    "........AAAac...",
    ".......AAAAac...",
    "......AAAAAac...",
    ".....AdAAAAac...",
    "....AAAdAAaacc..",
    "..cAAAAAAAAAAac.",
], 0, -6)

HOOD = ([
    ".....aAAAa......",
    "....aAAAAAac....",
    "...aAAAAAAAac...",
    "...AAa....aac...",
    "..aAa......ac...",
    "..aAa......ac...",
    "..aAa......ac...",
    "..aAc......cc...",
    "...ac......c....",
], 0, -1)

STRAW_HAT = ([
    "......aAAa......",
    ".....aAAAAa.....",
    ".....dddddd.....",
    ".AAAAAAAAAAAAAc.",
    "..cccccccccccc..",
], 0, -1)

TOPKNOT = ([
    ".......hH.......",
    "......jhHh......",
    ".......jh.......",
], 0, -3)

SKULL_CAP = ([
    "......aAAa......",
    "....aAAAAAAa....",
    "...aAAAAAAAAc...",
    "...aaaaaaaaac...",
], 0, -1)

HEADBAND = ([
    "...aAAAAAAAAc..c",
    "..............cc",
], 0, 3)

# --- held things (x/y relative to the body grid) -----------------------------

SWORD = ([
    "..M.",
    ".MMn",
    ".Mm.",
    ".Mm.",
    ".Mm.",
    ".Mm.",
    ".Mm.",
    ".Mm.",
    "AAAc",
    ".w..",
    ".u..",
], -1, 7)

KATANA = ([
    "M...",
    "Mm..",
    ".Mm.",
    ".Mm.",
    ".Mm.",
    ".Mm.",
    ".Mm.",
    "..Mm",
    ".aAc",
    "..dx",
    "..dx",
], -1, 6)

AXE = ([
    "..MMm.",
    ".MMMmn",
    "MMMWmn",
    "MMMwmn",
    ".MmWn.",
    "...w..",
    "...w..",
    "...w..",
    "...u..",
    "...w..",
    "...u..",
    "...u..",
], -4, 6)

CLUB = ([
    ".WWw.",
    "WWWwu",
    "WWwwu",
    "wWwwu",
    ".Wwu.",
    ".Wwu.",
    "..wu.",
    "..wu.",
    "..u..",
], -2, 8)

PICK = ([
    "..nMMMm...",
    ".n..W..mn.",
    "n...w...n.",
    "....w.....",
    "....w.....",
    "....w.....",
    "....u.....",
    "....u.....",
], -4, 8)

STAFF = ([
    ".rG.",
    "rGGi",
    ".ri.",
    ".W..",
    ".w..",
    ".w..",
    ".w..",
    ".w..",
    ".w..",
    ".w..",
    ".u..",
    ".w..",
    ".u..",
    ".u..",
    ".u..",
    ".u..",
    ".u..",
], -1, 5)

SNAKE_STAFF = ([
    ".dd.",
    "dDx.",
    ".W..",
    ".wd.",
    "dw..",
    ".wd.",
    "dw..",
    ".wd.",
    "dw..",
    ".w..",
    ".u..",
    ".u..",
    ".u..",
    ".u..",
], -1, 8)

MACE = ([
    ".M.M.",
    "MMMmn",
    ".Mmn.",
    "MmmnM",
    "..w..",
    "..w..",
    "..u..",
    "..u..",
], -2, 10)

BOW = ([
    "..Ww",
    ".W.*",
    "W..*",
    "W..*",
    "w..*",
    "w..*",
    "w..*",
    "u..*",
    ".u.*",
    "..uu",
], -2, 8)

DAGGER = ([
    ".M",
    "Mm",
    "Mm",
    "aA",
    ".u",
], 0, 13)

CAMERA = ([
    ".kk..",
    "MMMMn",
    "MkGMn",
    "MMMmn",
], 11, 13)

LANCE = ([
    "..M.",
    "..M.",
    ".MMn",
    ".WW.",
    ".Ww.",
    ".Ww.",
    ".Ww.",
    "MMMn",
    ".Wu.",
    ".wu.",
    ".wu.",
    ".wu.",
    ".wu.",
], -1, 3)

# On the left arm (the viewer's right).
ROUND_SHIELD = ([
    "..dDDd..",
    ".dDAADdx",
    "dDAAAadx",
    "dDAAaadx",
    "dDAaaadx",
    ".ddaadxx",
    "..xxxx..",
], 11, 11)

KITE_SHIELD = ([
    "MMMMMMn",
    "MDDADdn",
    "MDDADdn",
    "MAAAAan",
    "nDDaddn",
    ".nDaddn",
    "..ndn..",
    "...n...",
], 11, 11)

HOLY = ([
    ".A.",
    "AAc",
    ".c.",
], 7, 11)

STETHOSCOPE = ([
    "m...m",
    ".m.m.",
    "..m..",
    "..M..",
], 6, 10)

BEARD = ([
    "..hHHHHHHh..",
    "..hHHhhHHh..",
    "...hHhhhh...",
    "....jhhj....",
    ".....jj.....",
], 2, 8)

LONG_BEARD = ([
    "..hHHHHHHh..",
    "..hHHhhHHh..",
    "...hHhhhh...",
    "...hHhhhj...",
    "....hhhj....",
    "....jhhj....",
    ".....jj.....",
], 2, 8)

BRAID = ([
    "hh",
    "Hj",
    "hh",
    "Hj",
    "hh",
    "jj",
], 13, 8)

FUR_TRIM = ([
    "....aAAAAac.....",
    "...aAaAAaAac....",
], 0, 10)

SASH = ([
    "......aA",
    ".....aA.",
    "....aA..",
    "...aA...",
    "..aA....",
    ".aAc....",
], 4, 10)

PAULDRONS = ([
    "..mMMm....mMmn..",
    "..nmmn....nmmn..",
], 0, 10)

CAPE = ([
    "..aAAAAAAAAAAc..",
    ".aAAc......cAcc.",
    ".aAc........cc..",
    ".aAc........cc..",
    ".aAc........cc..",
    ".aAc........cc..",
    ".aac........cc..",
    ".aac........cc..",
    ".cc..........c..",
], 0, 10)

FLOWERS = ([
    "......",
    ".D....",
    "......",
    "...D..",
    ".D....",
], 5, 10)

MASK = ([
    "...kkkkkkkkkk...",
], 0, 6)


def _layers(gender, gear):
    """The layer list: cape behind, then body, then gear in order."""
    layers = []
    for part in gear:
        if part is CAPE or (isinstance(part, tuple) and len(part) > 3 and part[3] == "under"):
            layers.append((part[0], BX + part[1], BY + part[2]))
    layers.append((FEMALE if gender == "female" else MALE, BX, BY))
    for part in gear:
        if part is CAPE or (isinstance(part, tuple) and len(part) > 3):
            continue
        if part == "robe":
            layers.append((ROBE, BX, ROBE_Y))
        elif part == "skirt":
            layers.append((SKIRT, BX, ROBE_Y))
        else:
            rows, x, y = part[:3]
            layers.append((rows, BX + x, BY + y))
    return layers


# --- the roles ---------------------------------------------------------------
# Each role: materials, then the gear for male and female (the same list
# when it is not given twice).

def _role(mats, male, female=None, female_mats=None):
    return {"mats": mats, "male": male, "female": female if female is not None else male,
            "female_mats": female_mats}


ROLES = {
    "archeologist": _role(
        {"hair": ("earth", 2), "top": ("earth", 4), "bottom": ("earth", 3), "feet": ("earth", 1),
         "accent": ("earth", 3), "accent2": ("earth", 1)},
        [FEDORA, PICK]),
    "barbarian": _role(
        dict(BARE, hair=("earth", 1), bottom=("earth", 2), feet=("earth", 1), accent=("earth", 2),
             metal=("stone", 4)),
        [AXE, "skirt", FUR_TRIM],
        female=[AXE, "skirt", FUR_TRIM],
        female_mats={"top": ("blood", 1)}),
    "cave dweller": _role(
        {"hair": ("earth", 0), "top": ("earth", 3), "bottom": ("earth", 2), "feet": ("earth", 1),
         "accent": ("earth", 4)},
        [CLUB, "skirt", FUR_TRIM]),
    "healer": _role(
        {"hair": ("earth", 4), "top": ("stone", 5), "bottom": ("stone", 5), "feet": ("earth", 2),
         "accent": ("moss", 3), "accent2": ("moss", 3), "metal": ("stone", 3)},
        [SNAKE_STAFF, "robe", STETHOSCOPE]),
    "knight": _role(
        {"hair": ("gold", 2), "top": ("stone", 4), "bottom": ("stone", 3), "feet": ("stone", 2),
         "accent": ("blood", 2), "accent2": ("gold", 2), "metal": ("stone", 4)},
        [GREAT_HELM, LANCE, KITE_SHIELD, PAULDRONS]),
    "monk": _role(
        {"hair": ("skin", 2), "top": ("fire", 3), "bottom": ("fire", 3), "feet": ("earth", 2),
         "accent": ("gold", 2)},
        ["robe", SASH]),
    "cleric": _role(
        {"hair": ("stone", 2), "top": ("magic", 2), "bottom": ("magic", 2), "feet": ("earth", 1),
         "accent": ("gold", 2), "metal": ("stone", 4)},
        [MACE, "robe", HOLY]),
    "ranger": _role(
        {"hair": ("earth", 4), "top": ("moss", 2), "bottom": ("earth", 2), "feet": ("earth", 1),
         "accent": ("moss", 2), "wood": ("earth", 3)},
        [HOOD, BOW, CAPE]),
    "rogue": _role(
        {"hair": ("blood", 1), "top": ("stone", 2), "bottom": ("stone", 1), "feet": ("earth", 1),
         "accent": ("stone", 2), "metal": ("stone", 5)},
        [HOOD, MASK, DAGGER]),
    "samurai": _role(
        {"hair": ("ink", 0), "top": ("water", 2), "bottom": ("water", 1), "feet": ("stone", 1),
         "accent": ("gold", 2), "accent2": ("blood", 1), "metal": ("stone", 5)},
        [TOPKNOT, KATANA, PAULDRONS]),
    "tourist": _role(
        {"hair": ("gold", 2), "top": ("fire", 3), "bottom": ("water", 3), "feet": ("stone", 4),
         "accent": ("gold", 3), "accent2": ("moss", 4), "metal": ("stone", 2)},
        [STRAW_HAT, CAMERA, FLOWERS]),
    "valkyrie": _role(
        {"hair": ("gold", 2), "top": ("water", 3), "bottom": ("stone", 3), "feet": ("earth", 2),
         "accent": ("stone", 5), "accent2": ("water", 2), "metal": ("stone", 4)},
        [WINGED, SWORD, ROUND_SHIELD, BRAID]),
    "wizard": _role(
        {"hair": ("stone", 5), "top": ("magic", 2), "bottom": ("magic", 2), "feet": ("earth", 1),
         "accent": ("magic", 2), "accent2": ("gold", 2), "glow": ("water", 4)},
        [WIZARD_HAT, STAFF, "robe", LONG_BEARD],
        female=[WIZARD_HAT, STAFF, "robe"],
        female_mats={"hair": ("blood", 1)}),
}

# The female body's own hair, where the role does not set it.
FEMALE_HAIR = {"archeologist": ("earth", 3), "knight": ("gold", 3), "samurai": ("ink", 0),
               "ranger": ("blood", 2), "monk": ("ink", 0)}


def hero(role, gender, frame=0):
    r = ROLES[role]
    mats = dict(r["mats"])
    if gender == "female":
        if role in FEMALE_HAIR:
            mats["hair"] = FEMALE_HAIR[role]
        mats.update(r["female_mats"] or {})
    gear = r[gender]
    if role == "monk" and gender == "male":
        mats["hair"] = ("skin", 2)
    return figure(_layers(gender, gear), mats, hip=HIP, frame=frame)




def dress(gender, gear, mats, frame=0):
    """A person of `gender` in `gear` with materials `mats`, as a
    motion.Body (`frame` is kept for the callers' sake)."""
    return body(_layers(gender, gear), mats, hip=HIP)
