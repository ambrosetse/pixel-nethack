"""The early monsters, one by one: which drawing (creatures.py or
outfits.py), in what materials, with what in hand. DRAW maps a monster's
name to a function of the frame.

Look-alikes NetHack tells apart stay apart: the kobold ranks differ in
size, colour and what they carry; the jackal and coyote are different
drawings; a gnome leader has a cape and a ruler's crown is gold.
"""

from creatures import draw
from outfits import BEARD, CAPE, HOLY, MACE, SKULL_CAP, SWORD, dress

# --- held things and headgear for the small folk (relative to the drawing) ---

SMALL_STAFF = [
    ".G.",
    "GrG",
    ".W.",
    ".w.",
    ".w.",
    ".w.",
    ".u.",
    ".u.",
    ".u.",
    ".u.",
    ".u.",
    ".u.",
]
SMALL_CROWN = [
    "a.A.a",
    "aAAAc",
    "cGcGc",
]
FEATHERS = [
    "D.d",
    "Dd.",
    ".d.",
]
SMALL_AXE = [
    ".MMm",
    "MMWn",
    "MMwn",
    ".nw.",
    "..w.",
    "..u.",
    "..u.",
    "..u.",
]
MATTOCK = [
    "nMMMMMm",
    "n..W..m",
    "...w...",
    "...w...",
    "...u...",
    "...u...",
    "...u...",
    "...u...",
]
SCIMITAR = [
    "...M",
    "..Mn",
    ".Mn.",
    ".Mn.",
    "Mn..",
    "Mn..",
    "Mn..",
    "aAc.",
    ".u..",
]
SHORT_CLUB = [
    ".WW.",
    "WWwu",
    "Wwwu",
    ".wu.",
    ".wu.",
    ".u..",
    ".u..",
]
SPEAR = [
    ".M.",
    "MMn",
    ".M.",
    ".W.",
    ".w.",
    ".w.",
    ".w.",
    ".w.",
    ".u.",
    ".u.",
    ".u.",
    ".u.",
    ".u.",
    ".u.",
    ".u.",
]
CAPELET = [
    "aAAAAAAc",
    "aAc..cAc",
    "aAc..cac",
    "ac....cc",
]
DOTS_YELLOW = [
    "r......G......",
    "....G.....r...",
    "..............",
    "r..........G..",
]
DRIPS = [
    "..............",
    "..............",
    "..............",
    "..............",
    "..............",
    "..............",
    "..............",
    "..............",
    "...G.....G....",
    "...r..G..r....",
    "......r.......",
]
FLAMES = [
    "..G...r..G....",
    ".Gr..GG..rG...",
    ".rr..Gr..rr.G.",
]
BUBBLES = [
    "*.......",
    "........",
    "...*....",
]

# --- materials ---------------------------------------------------------------


def m(body, level, **more):
    d = {"body": (body, level)}
    d.update(more)
    return d


RED_EYE = ("blood", 3)
GLOW_EYE = ("gold", 3)


def creature(shape, mats, extra=(), **kw):
    return lambda frame: draw(shape, mats, frame, extra, **kw)


DRAW = {
    "newt": creature("newt", m("gold", 2, accent=("fire", 4))),
    "sewer rat": creature("rat", m("earth", 2, accent=("skin", 2), eye=RED_EYE)),
    "giant rat": creature("big_rat", m("earth", 3, accent=("skin", 2))),
    "jackal": creature("jackal", m("earth", 4, accent=("earth", 5))),
    "coyote": creature("coyote", m("earth", 3, accent=("stone", 5))),
    "little dog": creature("dog", m("stone", 5, accent=("stone", 6))),
    "kitten": creature("kitten", m("stone", 5, accent=("skin", 3), eye=("moss", 3))),
    "pony": creature("pony", m("earth", 3, hair=("earth", 1), accent=("stone", 2))),
    "grid bug": creature("grid_bug", m("magic", 3, accent2=("magic", 2), eye=("water", 5))),
    "giant ant": creature("ant", m("earth", 2, accent2=("earth", 1))),
    "giant beetle": creature("beetle", m("stone", 1, accent2=("stone", 1), eye=("blood", 3))),
    "acid blob": creature("blob", m("moss", 3), [(BUBBLES, 5, 1)]),
    "lichen": creature("lichen", m("moss", 4, accent=("moss", 3))),
    "brown mold": creature("mold", m("earth", 3, accent=("earth", 4))),
    "yellow mold": creature("mold", m("gold", 2, accent=("gold", 3), glow=("gold", 2)),
                            [(DOTS_YELLOW, 3, -3)]),
    "green mold": creature("mold", m("moss", 2, accent=("moss", 3), glow=("moss", 3)), [(DRIPS, 3, 0)]),
    "red mold": creature("mold", m("blood", 2, accent=("fire", 3), glow=("fire", 3)), [(FLAMES, 3, -2)]),
    "bat": creature("bat", m("earth", 2, eye=RED_EYE)),
    "floating eye": creature("eye", m("water", 2, accent=("water", 4), glow=("water", 4))),
    "yellow light": creature("light", {"glow": ("gold", 2)}),
    "homunculus": creature("imp_winged", m("moss", 2, accent=("moss", 1), eye=RED_EYE)),
    "kobold": creature("kobold", m("earth", 3, top=("earth", 1), accent=("earth", 1), eye=("gold", 3))),
    "large kobold": creature("kobold", m("blood", 2, top=("earth", 2), accent=("stone", 3), eye=("gold", 3)),
                             [(SHORT_CLUB, -2, 7)], lift=0),
    "kobold leader": creature("kobold", m("magic", 2, top=("blood", 1), accent=("gold", 2), eye=("gold", 3),
                                          glow=("blood", 3)),
                              [(SMALL_CROWN, 3, -2), (SMALL_AXE, -3, 6)]),
    "kobold shaman": creature("kobold", m("water", 3, top=("earth", 2), accent=("earth", 4), eye=("gold", 3),
                                          accent2=("blood", 2), glow=("water", 5)),
                              [(FEATHERS, 4, -2), (SMALL_STAFF, -2, 2)]),
    "gnome": creature("gnome", m("earth", 2, accent=("earth", 2), top=("earth", 3), bottom=("earth", 1),
                                 feet=("earth", 1), hair=("stone", 5))),
    "gnome leader": creature("gnome", m("water", 2, accent=("water", 2), top=("water", 3), bottom=("earth", 1),
                                        feet=("earth", 1), hair=("stone", 5)),
                             [(CAPELET, 2, 11, "under")]),
    "dwarf": creature("dwarf", m("blood", 2, top=("blood", 2), bottom=("earth", 2), feet=("earth", 1),
                                 hair=("earth", 1), accent=("earth", 2)),
                      [(MATTOCK, -4, 6)]),
    "hobbit": creature("hobbit", m("moss", 2, top=("moss", 2), bottom=("earth", 3), hair=("earth", 2),
                                   accent=("gold", 2))),
    "hill orc": creature("orc", m("moss", 3, hair=("ink", 0), top=("gold", 1), bottom=("earth", 1),
                                  feet=("earth", 0), accent=("earth", 2), eye=("blood", 3)),
                         [(SCIMITAR, -3, 9)]),
    "hobgoblin": creature("orc", m("earth", 4, hair=("blood", 1), top=("earth", 2), bottom=("stone", 2),
                                   feet=("earth", 0), accent=("stone", 3), eye=("gold", 3)),
                          [(SHORT_CLUB, -2, 11)]),
    "goblin": creature("goblin", m("stone", 4, hair=("ink", 0), top=("stone", 2), bottom=("earth", 1),
                                   feet=("earth", 0), accent=("earth", 2), eye=("blood", 3)),
                       [(SPEAR[3:], -2, 3)]),
}

# --- people --------------------------------------------------------------------

APRON = ([
    "....aAAAAac.....",
    "....aAAAAac.....",
    "....aAAAAac.....",
    "....aAAAAac.....",
    "....aAAAaac.....",
    "....aAAAaac.....",
    "....aAAAaac.....",
    "....caaaacc.....",
], 0, 13)

MOUSTACHE = ([
    "....jhhhhj....",
], 1, 8)

WATCH_HELM = ([
    ".....mMMm.......",
    "....mMMMMmn.....",
    "...mMMMMMMmn....",
    "..nmmmmmmmmmn...",
], 0, -1)

PLUME_HELM = ([
    ".......aAc......",
    "......aAc.......",
    ".....mMMm.......",
    "....mMMMMmn.....",
    "...mMMMMMMmn....",
    "..nmmmmmmmmmn...",
], 0, -3)

VEIL = ([
    "...dDDDDDDDx....",
    "..dD.......dx...",
    "..dD.......dx...",
    "..dD.......dx...",
    "..dx.......dx...",
    "..dx........x...",
    "...x............",
], 0, 1)

CIRCLET = ([
    "...aAAGAAAc.....",
], 0, 3)

ORB = ([
    ".GG.",
    "G*Gr",
    "GGri",
    ".ri.",
], 12, 12)

WATCH_SPEAR = ([
    ".M.",
    "MMn",
    ".M.",
    ".M.",
    ".W.",
    ".w.",
    ".w.",
    ".w.",
    ".w.",
    ".w.",
    ".u.",
    ".u.",
    ".u.",
    ".u.",
    ".u.",
    ".u.",
    ".u.",
    ".u.",
    ".u.",
], -1, 2)


def person(gender, gear, mats):
    return lambda frame: dress(gender, gear, mats, frame)


DRAW.update({
    "shopkeeper": person("male", [APRON, MOUSTACHE], {
        "hair": ("earth", 1), "top": ("blood", 2), "bottom": ("earth", 2), "feet": ("earth", 1),
        "accent": ("stone", 5)}),
    "watchman": person("male", [WATCH_HELM, WATCH_SPEAR], {
        "hair": ("earth", 2), "top": ("stone", 3), "bottom": ("stone", 2), "feet": ("earth", 1),
        "accent": ("earth", 2), "metal": ("stone", 4)}),
    "watch captain": person("male", [CAPE, PLUME_HELM, SWORD, BEARD], {
        "hair": ("stone", 4), "top": ("moss", 2), "bottom": ("stone", 2), "feet": ("earth", 1),
        "accent": ("gold", 2), "metal": ("stone", 5)}),
    "Oracle": person("female", ["robe", VEIL, CIRCLET, ORB], {
        "hair": ("stone", 5), "top": ("water", 3), "bottom": ("water", 3), "feet": ("earth", 1),
        "accent": ("gold", 2), "accent2": ("water", 5), "glow": ("water", 5)}),
    "aligned cleric": person("male", [MACE, "robe", HOLY, SKULL_CAP], {
        "hair": ("stone", 3), "top": ("stone", 5), "bottom": ("stone", 5), "feet": ("earth", 1),
        "accent": ("gold", 2), "metal": ("stone", 4)}),
})
