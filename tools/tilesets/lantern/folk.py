"""The small folk of the menagerie (menagerie.py): kobolds, gnomes, the
hobbit and the goblin, each a kit grid at its NetHack size (kit.BOX[1]),
upright, swinging what it carries. They are critters.py specs (its CRIT
letters), registered with critters.S; the weapon or tool is the grid's
metal and wood, which swing() raises on the wind-up and brings down on the
strike.
"""

from critters import M, S, Spec

MAKERS = {}     # the folk are built as critters (menagerie.critter_body)


def swing(name, i, m, spec):
    """What the hand holds (metal and wood) raised on the wind-up and
    brought down across the body on the strike; jerked up when hit."""
    from motion import move_part
    held = {"metal", "wood"}

    def keep(x, y):
        v = m.get(x, y)
        return v is not None and v[0] in held
    if name == "attack":
        return move_part(m, keep, 1, -3) if i == 0 else move_part(m, keep, -2, 2)
    if name == "hurt":
        return move_part(m, keep, 2, -1)
    return m


def folk(rows, mats, gear=(), vary=(), hip=None):
    return Spec(rows, M(**mats), gait="upright", hip=hip if hip is not None else len(rows) - 5, over=gear,
                vary=vary, tweak=swing)


KOBOLD = [
    "..a......a..",
    "..ab....ba..",
    "...bbbbbb...",
    "..bvvbbvvb..",
    ".bbebbbbebb.",
    "kbbbbbbbbbb.",
    ".zzbbbbbbb..",
    "...bbbbbb...",
    "..yyyyyyy...",
    ".bbtttttbb..",
    ".b.aaAaa.b..",
    ".s.ttttt.s..",
    "...pp.pp....",
    "...bb.bb....",
    "...bb.bb....",
    "..Fff.Fff...",
]
LARGE_KOBOLD = [
    "..a........a..",
    "..ab......ba..",
    "...bbbbbbbb...",
    "..bbbbbbbbbb..",
    ".bbebbbbbbebb.",
    "kbbbbbbbbbbbb.",
    "kzzbbbbbbbbb..",
    "..zzbbbbbbb...",
    "...bbbbbbbb...",
    "..ttttttttt...",
    ".bbtttttttbb..",
    "bb.tttatttt.b.",
    "b..ttttttt..b.",
    "s..ttttttt..s.",
    "...ppp.ppp....",
    "...bbb.bbb....",
    "...bb...bb....",
    "...bb...bb....",
    "..fff...fff...",
]
SMALL_CLUB = [".ww.", "wwwu", ".wu.", ".w..", ".w..", ".u..", ".u.."]
HAND_AXE = ["mm.", "mmw", "m.w", "..w", "..w", "..u", "..u"]
SHAMAN_STAFF = [".r.", "rGr", ".w.", ".w.", ".w.", ".w.", ".w.", ".w.", ".u.", ".u.", ".u.", ".u."]
CROWN = ["a.A.a", "aAAAc"]
FEATHERS = ["d.D", "dD.", ".d."]
SPEAR_SHORT = ["w", "w", "w", "u", "u"]

S["kobold"] = folk(KOBOLD, dict(body=("leather", 3), top=("umber", 2), accent=("brass", 2), skin=("leather", 4),
                                bottom=("umber", 1), feet=("umber", 1), wood=("leather", 2), eye=("brass", 5)),
                   gear=[(SPEAR_SHORT, 0, 8)],
                   vary=[{"mats": {"body": ("leather", 2)}},
                         {"over": [(["j.j", ".j."], 4, 3)], "mats": {"hair": ("crimson", 2)}}])
S["large kobold"] = folk(LARGE_KOBOLD, dict(body=("crimson", 3), top=("leather", 2), accent=("ash", 4),
                                            skin=("crimson", 4), bottom=("ash", 2), feet=("ash", 1),
                                            wood=("leather", 3), eye=("brass", 5)),
                         gear=[(SMALL_CLUB, -2, 7)],
                         vary=[{"mats": {"body": ("crimson", 2)}}, {"over": [(["k", ".k"], 9, 4)]}])
S["kobold leader"] = folk(KOBOLD, dict(body=("violet", 3), top=("crimson", 2), accent=("brass", 4),
                                       skin=("violet", 4), bottom=("crimson", 1), feet=("ash", 1),
                                       metal=("steel", 4), wood=("leather", 3), cloth=("crimson", 3),
                                       eye=("brass", 5)),
                          gear=[(CROWN, 4, -2), (HAND_AXE, -2, 7), (["oooo", "o..o"], 4, 9)],
                          vary=[{"mats": {"top": ("azure", 2), "bottom": ("azure", 1)}},
                                {"mats": {"accent": ("linen", 5)}}])
S["kobold shaman"] = folk(KOBOLD, dict(body=("azure", 3), top=("leather", 2), accent=("leather", 4),
                                       skin=("azure", 4), bottom=("leather", 1), feet=("leather", 1),
                                       accent2=("crimson", 3), glow=("azure", 5), wood=("leather", 3),
                                       eye=("brass", 5)),
                          gear=[(FEATHERS, 5, -3), (SHAMAN_STAFF, -1, 2)],
                          vary=[{"mats": {"accent2": ("forest", 4)}}, {"mats": {"glow": ("saffron", 5)}}])

GNOME = [
    ".....t......",
    "....tt......",
    "....ttt.....",
    "...tttt.....",
    "..ttttttt...",
    ".ttttttttt..",
    "...zzzzzz...",
    "..*essse*s..",
    "..sssSssss..",
    "..hHszzsHh..",
    "..hjhHhjhh..",
    ".oohjhHjhoo.",
    ".s.oohjoo.s.",
    "...oooooo...",
    "...aa*Aaa...",
    "...pp..pp...",
    "...pp..pp...",
    "..Ff...fF...",
]
CAPE = [
    "dddddddddddd",
    "dd........dd",
    "dd........dd",
    "dd........dd",
    "d..........d",
]
PICKAXE = ["mmmmm", "m.w.m", "..w..", "..w..", "..u..", "..u..", "..u.."]
CANDLE = [".r.", ".G.", ".a.", "aaa"]
SCEPTRE = [".G.", "GrG", ".a.", ".a.", ".a.", ".a.", ".c.", ".c."]
GNOME_CROWN = ["a.a.a", "aAAAc", "cGcGc"]

S["gnome"] = folk(GNOME, dict(top=("leather", 4), skin=("flesh", 3), hair=("linen", 5), cloth=("leather", 3),
                              accent=("leather", 1), bottom=("umber", 2), feet=("umber", 1), metal=("steel", 4),
                              wood=("leather", 3), glow=("brass", 5)),
                  gear=[(PICKAXE, -2, 10)],
                  vary=[{"mats": {"top": ("crimson", 3)}},
                        {"mats": {"hair": ("ash", 4)}, "over": [(CANDLE, 9, 8)]}])
GNOME_LEADER = GNOME[:4] + [
    ".tttttttt...",
    "tttttttttttt",
] + GNOME[6:]

S["gnome leader"] = Spec(GNOME_LEADER, M(top=("azure", 3), skin=("flesh", 3), hair=("linen", 5), cloth=("azure", 2),
                                  accent=("brass", 3), bottom=("umber", 2), feet=("umber", 1), accent2=("azure", 1),
                                  metal=("steel", 4), wood=("leather", 3)),
                         gait="upright", hip=13, tweak=swing,
                         over=[(CAPE, 0, 11), (HAND_AXE, -2, 10)],
                         vary=[{"mats": {"accent2": ("crimson", 2)}}, {"mats": {"top": ("azure", 2)}}])
S["gnome ruler"] = Spec(GNOME[3:], M(top=("violet", 3), skin=("flesh", 3), hair=("linen", 5),
                                     cloth=("violet", 2), accent=("brass", 4), bottom=("violet", 1),
                                     feet=("umber", 1), glow=("crimson", 4)),
                        gait="upright", hip=10, tweak=swing,
                        over=[(GNOME_CROWN, 3, -2), (SCEPTRE, 9, 5)],
                        vary=[{"mats": {"cloth": ("crimson", 2), "top": ("crimson", 3)}},
                              {"mats": {"glow": ("azure", 5)}}])

S["hobbit"] = folk([
    "...hhhhh....",
    "..hhhhhhh...",
    ".hhsssssh...",
    ".hsesssesh..",
    "..sssssss...",
    "...szzzs....",
    "....sss.....",
    "..oottoo....",
    ".ootttoooo..",
    ".s.ottto.s..",
    "...ottto....",
    "...pp.pp....",
    "...ss.ss....",
    "..sss.sss...",
], dict(hair=("umber", 3), skin=("flesh", 3), cloth=("forest", 3), top=("brass", 3), bottom=("leather", 3),
        metal=("steel", 5), accent=("brass", 4)),
    gear=[(["m", "m", "m", "m", "a"], 0, 5)],
    vary=[{"mats": {"cloth": ("crimson", 3)}}, {"mats": {"hair": ("brass", 4), "top": ("linen", 4)}}])

S["goblin"] = folk([
    "...bbbbb....",
    "bbbbbbbbbbb.",
    ".bbebbbebb..",
    "..bbbbbbb...",
    "..bkkkkkb...",
    "...bbbbb....",
    "..ttttttt...",
    ".btttttttb..",
    ".b.ttttt.b..",
    ".s.ttttt.s..",
    "...pp.pp....",
    "...bb.bb....",
    "..ff..ff....",
], dict(body=("ash", 4), top=("ash", 2), skin=("ash", 5), bottom=("leather", 1), feet=("leather", 0),
        metal=("steel", 4), wood=("leather", 3), eye=("crimson", 4)),
    gear=[(["M", "m", "w", "w", "w", "u", "u", "u"], 0, 3)],
    vary=[{"mats": {"body": ("forest", 2)}}, {"over": [(["k.k"], 4, 1)], "mats": {"top": ("leather", 2)}}])
