"""The hero: one hand-set design per role, in a male and a female
version, each with a second, breathing frame for the idle animation.
Every role carries what it is known by (the archeologist's hat and pick,
the valkyrie's winged helm, the wizard's pointed hat and staff), so the
hero is told apart from the people of the dungeon at a glance."""

import creature as cr
from creature import BONE, GOLD, LEATHER, STEEL, WHITE, Look, Pen
from paint import new

SCALE = 0.9

ROLES = {
    "archeologist": dict(cloth=(196, 170, 116), legs=(120, 96, 64), hat="fedora", hat_col=(130, 96, 60),
                         weapon="pick", belt=LEATHER, held="pouch"),
    "barbarian": dict(bare_chest=True, cloth=(110, 80, 50), skin=(220, 168, 126), hair=(70, 46, 30),
                      hair_style="long", weapon="axe", pattern="fur", pattern_col=(150, 110, 70), build="hulking",
                      belt=LEATHER),
    "cave dweller": dict(cloth=(150, 106, 62), pattern="fur", pattern_col=(110, 76, 44), hair_style="wild",
                         hair=(60, 40, 26), weapon="club", boots=(110, 80, 50)),
    "healer": dict(robe=True, cloth=(240, 240, 234), trim=(60, 150, 70), weapon="staff", held="pouch",
                   emblem=(60, 150, 70)),
    "knight": dict(cloth=(176, 184, 196), legs=(150, 158, 170), pattern="plates", hat="plume",
                   pattern_col=(200, 40, 40), weapon="lance", shield=(50, 80, 180), boots=(120, 126, 136),
                   shoulders=STEEL),
    "monk": dict(robe=True, cloth=(226, 130, 40), belt=(70, 40, 30), hair_style="none", boots=(150, 100, 60)),
    "cleric": dict(robe=True, cloth=(236, 232, 222), hat="mitre", hat_col=(236, 232, 222), weapon="mace",
                   held="symbol", trim=GOLD),
    "ranger": dict(cloth=(70, 110, 56), hat="hood", hat_col=(60, 96, 48), cloak=(56, 86, 44), weapon="bow",
                   belt=LEATHER),
    "rogue": dict(cloth=(70, 56, 60), legs=(50, 42, 46), hat="hood", hat_col=(50, 40, 46), weapon="dagger",
                  belt=(30, 26, 28), cloak=(40, 34, 38)),
    "samurai": dict(cloth=(170, 40, 40), legs=(50, 40, 50), pattern="plates", hat="kabuto", hat_col=(50, 44, 54),
                    weapon="katana", shoulders=(170, 40, 40)),
    "tourist": dict(cloth=(80, 190, 220), legs=(220, 200, 150), pattern="flowers", pattern_col=(240, 100, 140),
                    hat="sunhat", hat_col=(236, 222, 170), held="camera", boots=(240, 240, 240)),
    "valkyrie": dict(cloth=(176, 184, 196), legs=(90, 110, 170), pattern="plates", hat="winged",
                     hair=(240, 208, 110), hair_style="braids", weapon="sword", shield=(170, 50, 40),
                     shoulders=STEEL),
    "wizard": dict(robe=True, cloth=(60, 80, 180), hat="pointed", hat_col=(50, 66, 160), pattern_col=GOLD,
                   weapon="staff", cloak=(40, 46, 110)),
}

# What changes in the female version of each role.
FEMALE = {
    "archeologist": dict(hair_style="long", hair=(120, 70, 40)),
    "barbarian": dict(hair_style="braids", hair=(200, 120, 50), build="normal", bare_chest=False,
                      cloth=(150, 104, 60)),
    "cave dweller": dict(hair_style="long", hair=(90, 56, 30)),
    "healer": dict(hair_style="bun", hair=(150, 96, 50)),
    "knight": dict(hair_style="long", hair=(200, 160, 80), pattern_col=(60, 120, 220)),
    "monk": dict(hair_style="topknot", hair=(40, 30, 30)),
    "cleric": dict(hair_style="long", hair=(70, 46, 30), hat=None, hat_col=None, cloak=(140, 30, 40)),
    "ranger": dict(hair_style="long", hair=(170, 110, 50)),
    "rogue": dict(hair_style="long", hair=(30, 26, 30)),
    "samurai": dict(hair_style="long", hair=(30, 26, 30), cloth=(60, 50, 120), shoulders=(60, 50, 120)),
    "tourist": dict(hair_style="long", hair=(200, 160, 90), cloth=(240, 170, 60), pattern_col=(60, 140, 220)),
    "valkyrie": dict(hair=(250, 230, 160)),
    "wizard": dict(hair_style="long", hair=(160, 160, 170), cloth=(130, 50, 150), hat_col=(110, 40, 130),
                   cloak=(70, 30, 90)),
}

MALE = {
    "archeologist": dict(beard=None),
    "barbarian": dict(beard=(70, 46, 30)),
    "cave dweller": dict(beard=(60, 40, 26)),
    "healer": dict(hair_style="short", hair=(150, 150, 150)),
    "monk": dict(),
    "valkyrie": dict(hair_style="short", beard=(230, 196, 100)),
    "wizard": dict(beard=(220, 220, 220), hair=(220, 220, 220)),
}


def look(role, gender):
    kw = dict(ROLES[role])
    kw.update((FEMALE if gender == "female" else MALE).get(role, {}))
    return Look(**kw)


def draw_hero(role, gender):
    c = new()
    cr.humanoid(Pen(c, SCALE), look(role, gender))
    return c


def sprites(tiles):
    out = {}
    for t in tiles:
        if t.kind != "hero":
            continue
        role, gender = t.name.rsplit(",", 1)
        c = draw_hero(role, gender)
        out[t.key] = [c, cr.breathe(c)]
    return out
