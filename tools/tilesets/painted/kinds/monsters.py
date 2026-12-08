"""Every monster of NetHack, one picture each (its male and female tiles
share it), from the facts in monsters.h: its class picks a body plan,
its colour paints it, its size scales it, and its attacks and name add
the marks that tell it from its classmates (a flame for fire, a crown for
a ruler, a staff for a caster). The iconic monster of each class has its
own hand-set design in DESIGNS. Each picture has a second, breathing
frame for the map animator's idle motion.

Pictures face left, as map_animator.gd expects.
"""

import creature as cr
import monsters_h
from canvas import circle, ellipse, segment
from creature import (BONE, GOLD, LEATHER, SKIN, STEEL, WHITE, Beast, Look,
                      Pen, color, tone)
from paint import new

INVISIBLE = "invisible monster, nogender"


def mark_of(m):
    if m.attacks_with("AD_FIRE"):
        return "flame"
    if m.attacks_with("AD_COLD"):
        return "frost"
    if m.attacks_with("AD_ELEC"):
        return "spark"
    return None


def ruler(m):
    n = m.name.lower()
    return any(w in n for w in ("king", "ruler", "monarch", "tyrant", "queen", "kaptain", "lord ", "prince")) \
        or "M2_PRINCE" in m.flags




# --- humanoid classes -----------------------------------------------------------

RACE_SKIN = {"elf": (236, 214, 190), "orc": (126, 150, 84), "dwarf": (214, 160, 120), "gnome": (200, 150, 110),
             "kobold": (170, 96, 60), "human": SKIN, "giant": (210, 160, 126), "hobbit": (230, 182, 140)}

# Hand-set humans and humanoids, by name.
PEOPLE = {
    "human": dict(cloth=(150, 120, 90)),
    "elf": dict(skin=RACE_SKIN["elf"], ears="point", build="thin", cloth=(214, 204, 170), hair=(200, 200, 210),
                hair_style="long", weapon="sword", belt=LEATHER),
    "Woodland-elf": dict(skin=RACE_SKIN["elf"], ears="point", build="thin", cloth=(58, 110, 50), hair=(120, 80, 40),
                         hair_style="long", weapon="spear", cloak=(70, 96, 52)),
    "Green-elf": dict(skin=RACE_SKIN["elf"], ears="point", build="thin", cloth=(100, 200, 80), hair=(220, 200, 120),
                      hair_style="long", weapon="bow"),
    "Grey-elf": dict(skin=RACE_SKIN["elf"], ears="point", build="thin", cloth=(150, 150, 156), hair=(236, 236, 236),
                     hair_style="long", weapon="sword", cloak=(110, 110, 120)),
    "elf-noble": dict(skin=RACE_SKIN["elf"], ears="point", build="thin", cloth=(90, 140, 240), hair=(240, 220, 150),
                      hair_style="long", weapon="sword", hat="crown", cloak=(60, 60, 140)),
    "elven monarch": dict(skin=RACE_SKIN["elf"], ears="point", build="thin", cloth=(156, 60, 150), hair=(240, 220, 150),
                          hair_style="long", weapon="sword", hat="crown", cloak=(110, 30, 100), trim=GOLD),
    "doppelganger": dict(cloth=(200, 200, 210), skin=(200, 190, 210), hair_style="none", pattern="stripes",
                         pattern_col=(150, 130, 180), eye_glow=(200, 150, 255)),
    "shopkeeper": dict(cloth=(200, 170, 90), hair=(60, 40, 30), beard=(60, 40, 30), held="pouch", belt=LEATHER,
                       hat="cap", hat_col=(150, 40, 40)),
    "guard": dict(cloth=(60, 80, 170), hat="helmet", weapon="spear", shield=(60, 80, 170), shoulders=STEEL),
    "prisoner": dict(cloth=(170, 160, 140), pattern="stripes", pattern_col=(60, 56, 56), hair_style="wild"),
    "Oracle": dict(robe=True, cloth=(90, 140, 250), robe_col=(90, 140, 250), hair=(230, 230, 230), hair_style="long",
                   held="orb", trim=GOLD),
    "aligned cleric": dict(robe=True, cloth=(230, 228, 220), hat="mitre", weapon="mace", held="symbol", trim=GOLD),
    "high cleric": dict(robe=True, cloth=(240, 240, 236), hat="mitre", hat_col=GOLD, weapon="mace", held="orb",
                        trim=(200, 40, 40), cloak=(160, 30, 40)),
    "soldier": dict(cloth=(120, 120, 110), hat="helmet", weapon="spear", shoulders=STEEL, belt=LEATHER),
    "sergeant": dict(cloth=(170, 50, 40), hat="helmet", weapon="sword", shoulders=STEEL, belt=LEATHER),
    "lieutenant": dict(cloth=(60, 130, 56), hat="plume", weapon="sword", shoulders=STEEL, belt=LEATHER),
    "captain": dict(cloth=(54, 86, 188), hat="plume", pattern_col=GOLD, weapon="sword", shoulders=GOLD, cloak=(150, 30, 40)),
    "watchman": dict(cloth=(140, 140, 136), hat="cap", hat_col=(60, 60, 70), weapon="club", belt=LEATHER),
    "watch captain": dict(cloth=(58, 136, 56), hat="cap", hat_col=(30, 60, 30), weapon="sword", belt=GOLD,
                          shoulders=GOLD),
    "nurse": dict(cloth=(240, 240, 236), hat="cap", hat_col=WHITE, emblem=(200, 50, 50), hair_style="bun",
                  hair=(140, 90, 50)),
    "Medusa": dict(skin=(130, 190, 110), cloth=(80, 160, 70), robe=True, hair=(70, 150, 60), hair_style="wild",
                   eye_glow=(255, 240, 120)),
    "Wizard of Yendor": dict(robe=True, cloth=(200, 90, 210), hat="pointed", hat_col=(120, 40, 140),
                             pattern_col=GOLD, beard=(220, 220, 220), weapon="staff", eye_glow=(255, 80, 80),
                             cloak=(60, 20, 70)),
    "Croesus": dict(cloth=(160, 60, 150), robe=True, hat="crown", held="pouch", trim=GOLD, beard=(120, 80, 50),
                    cloak=(200, 160, 40)),
    "Charon": dict(robe=True, cloth=(60, 56, 64), head="hood", hat_col=(50, 46, 56), weapon="scythe",
                   eye_glow=(250, 240, 200)),
    # Quest leaders and guardians, after their roles.
    "Lord Carnarvon": dict(cloth=(190, 170, 120), hat="fedora", hat_col=(140, 110, 70), beard=(200, 200, 200),
                           hair=(200, 200, 200), held="orb", trim=GOLD),
    "Pelias": dict(bare_chest=True, cloth=(130, 90, 50), hair_style="long", beard=(140, 100, 50), weapon="axe",
                   hat="crown", pattern="fur", pattern_col=(110, 80, 50)),
    "Shaman Karnov": dict(cloth=(120, 86, 50), pattern="fur", pattern_col=(160, 120, 70), hair_style="wild",
                          beard=(80, 50, 30), weapon="staff", held="flame"),
    "Hippocrates": dict(robe=True, cloth=(240, 240, 232), beard=(230, 230, 230), hair=(230, 230, 230),
                        weapon="staff", trim=(60, 150, 70)),
    "King Arthur": dict(cloth=(176, 184, 196), pattern="plates", hat="crown", weapon="sword", shield=(40, 70, 180),
                        beard=(150, 110, 60), cloak=(160, 30, 40)),
    "Grand Master": dict(robe=True, cloth=(60, 56, 70), hair_style="none", beard=(230, 230, 230), held="orb",
                         belt=(230, 200, 60)),
    "Arch Priest": dict(robe=True, cloth=(240, 240, 236), hat="mitre", hat_col=GOLD, held="symbol",
                        weapon="mace", cloak=(110, 30, 120)),
    "Orion": dict(build="hulking", bare_chest=True, cloth=(60, 120, 50), weapon="bow", hair_style="long",
                  hair=(70, 50, 30), beard=(70, 50, 30)),
    "Master of Thieves": dict(cloth=(60, 50, 60), head="hood", hat_col=(120, 40, 120), weapon="dagger",
                              cloak=(50, 40, 50), eye_glow=(250, 220, 120)),
    "Lord Sato": dict(cloth=(150, 30, 40), pattern="plates", hat="kabuto", hat_col=(120, 30, 40), weapon="katana",
                      shoulders=GOLD, cloak=(40, 34, 44)),
    "Twoflower": dict(cloth=(90, 180, 220), pattern="flowers", pattern_col=(240, 110, 150), hat="sunhat",
                      hat_col=(236, 220, 170), held="camera"),
    "Norn": dict(build="hulking", robe=True, cloth=(150, 70, 160), hair=(240, 240, 240), hair_style="long",
                 weapon="staff"),
    "Neferet the Green": dict(robe=True, cloth=(60, 150, 60), hat="pointed", hat_col=(40, 110, 40),
                              pattern_col=GOLD, hair=(20, 20, 20), hair_style="long", weapon="staff", held="orb"),
    "Thoth Amon": dict(robe=True, cloth=(160, 60, 150), hair_style="none", weapon="staff", eye_glow=(255, 80, 60),
                       cloak=(40, 30, 40)),
    "Master Kaen": dict(robe=True, cloth=(210, 120, 40), hair_style="none", belt=(40, 30, 30),
                        eye_glow=(250, 220, 120)),
    "Master Assassin": dict(cloth=(40, 36, 44), head="hood", hat_col=(40, 36, 44), weapon="dagger",
                            cloak=(110, 30, 110)),
    "Ashikaga Takauji": dict(cloth=(40, 40, 50), pattern="plates", hat="kabuto", hat_col=(140, 50, 150),
                             weapon="katana", shoulders=(140, 50, 150)),
    "Dark One": dict(robe=True, cloth=(40, 36, 50), head="hood", hat_col=(30, 26, 36), held="orb",
                     eye_glow=(255, 60, 60), cloak=(20, 16, 24)),
    "Earendil": dict(skin=RACE_SKIN["elf"], ears="point", build="thin", cloth=(80, 120, 220), hair=(240, 230, 190),
                     hair_style="long", weapon="bow", cloak=(40, 80, 50), hat="crown"),
    "Elwing": dict(skin=RACE_SKIN["elf"], ears="point", build="thin", cloth=(230, 230, 240), hair=(240, 230, 190),
                   hair_style="long", weapon="sword", cloak=(80, 120, 220), hat="crown"),
    "student": dict(cloth=(200, 180, 130), hat="fedora", hat_col=(170, 140, 90), weapon="pick"),
    "chieftain": dict(bare_chest=True, cloth=(120, 90, 60), hair_style="long", hair=(160, 100, 40), weapon="axe",
                      pattern="fur", pattern_col=(150, 110, 70), horns=BONE),
    "neanderthal": dict(cloth=(140, 100, 60), pattern="fur", pattern_col=(110, 80, 50), hair_style="wild",
                        beard=(70, 46, 30), weapon="club", build="stocky"),
    "High-elf": dict(skin=RACE_SKIN["elf"], ears="point", build="thin", cloth=(230, 230, 236), hair=(240, 230, 190),
                     hair_style="long", weapon="sword", shield=(80, 120, 220)),
    "attendant": dict(cloth=(236, 236, 230), trim=(60, 150, 70), weapon="staff", held="pouch", hair_style="bun"),
    "page": dict(cloth=(60, 80, 170), trim=GOLD, hat="cap", hat_col=(150, 30, 40), weapon="dagger"),
    "abbot": dict(robe=True, cloth=(150, 110, 70), hair_style="none", belt=(220, 210, 180), beard=(200, 200, 200)),
    "acolyte": dict(robe=True, cloth=(230, 228, 220), hair_style="short", held="symbol"),
    "hunter": dict(cloth=(80, 110, 60), hat="hood", hat_col=(70, 100, 50), weapon="bow"),
    "thug": dict(cloth=(80, 70, 70), belt=LEATHER, weapon="club", hair_style="none", build="stocky"),
    "ninja": dict(cloth=(36, 34, 44), head="hood", hat_col=(36, 34, 44), weapon="katana", eye_glow=(240, 240, 240)),
    "roshi": dict(cloth=(56, 54, 66), legs=(40, 38, 48), belt=(170, 40, 40), hair=(30, 26, 30),
                  hair_style="topknot", weapon="katana"),
    "guide": dict(cloth=(240, 170, 80), pattern="flowers", pattern_col=(60, 140, 200), hat="sunhat",
                  hat_col=(200, 190, 150)),
    "warrior": dict(cloth=(176, 184, 196), pattern="plates", hat="winged", weapon="sword", shield=(150, 40, 40),
                    hair=(240, 210, 110), hair_style="braids"),
    "apprentice": dict(robe=True, cloth=(70, 90, 180), hat="pointed", hat_col=(50, 70, 150), weapon="wand"),
    # Were-creatures in human form show a hint of the beast.
    "wererat": dict(cloth=(110, 80, 50), hair_style="wild", hair=(90, 70, 60), eye_glow=(250, 200, 80),
                    tail=(150, 110, 100)),
    "werejackal": dict(cloth=(170, 50, 40), hair_style="wild", hair=(150, 110, 60), eye_glow=(250, 200, 80),
                       ears="point"),
    "werewolf": dict(cloth=(220, 120, 40), hair_style="wild", hair=(120, 120, 120), eye_glow=(250, 200, 80),
                     ears="point", beard=(120, 120, 120)),
    # S_HUMANOID
    "hobbit": dict(skin=RACE_SKIN["hobbit"], build="stocky", cloth=(60, 130, 56), hair_style="wild",
                   hair=(140, 90, 40), boots=RACE_SKIN["hobbit"], weapon="dagger", ears="point"),
    "dwarf": dict(skin=RACE_SKIN["dwarf"], build="stocky", cloth=(170, 50, 40), beard=(150, 80, 40),
                  hat="helmet", weapon="pick"),
    "bugbear": dict(fur=(150, 100, 50), head="dog", build="hulking", cloth=(110, 80, 50), weapon="club",
                    ears="none"),
    "dwarf leader": dict(skin=RACE_SKIN["dwarf"], build="stocky", cloth=(60, 90, 190), beard=(170, 160, 150),
                         hat="horned", weapon="axe", shoulders=STEEL),
    "dwarf ruler": dict(skin=RACE_SKIN["dwarf"], build="stocky", cloth=(156, 60, 150), beard=(220, 220, 220),
                        hat="crown", weapon="axe", cloak=(150, 30, 40)),
    "mind flayer": dict(skin=(200, 120, 200), head="flayer", robe=True, cloth=(120, 40, 120), ears="none",
                        hair_style="none", eye_iris=(250, 250, 250)),
    "master mind flayer": dict(skin=(230, 130, 220), head="flayer", robe=True, cloth=(80, 20, 90), ears="none",
                               hair_style="none", eye_glow=(255, 240, 255), cloak=(40, 10, 50), trim=GOLD),
}


def person(m):
    if m.name in PEOPLE:
        return Look(**PEOPLE[m.name])
    return Look(cloth=color(m.color))


def gnome(m):
    col = color(m.color)
    kw = dict(skin=RACE_SKIN["gnome"], build="stocky", cloth=col, hat="pointed", hat_col=tone(col, 0.85),
              beard=(220, 220, 214), hair=(220, 220, 214), weapon="pick" if m.name == "gnome" else "dagger")
    if m.name == "gnome ruler":
        kw.update(hat="crown", weapon="staff", cloak=(150, 30, 40))
    if m.name == "gnome leader":
        kw.update(weapon="axe")
    if m.name == "gnomish wizard":
        kw.update(weapon="wand", robe=True, pattern_col=GOLD)
    return Look(**kw)


def kobold(m):
    col = color(m.color)
    kw = dict(skin=RACE_SKIN["kobold"], head="kobold", cloth=tone(col, 0.9), ears="none", hair_style="none",
              build="normal" if m.name != "kobold" else "thin", weapon="spear")
    if m.name == "large kobold":
        kw.update(weapon="club", build="stocky")
    if m.name == "kobold leader":
        kw.update(hat="crown", weapon="sword")
    if m.name == "kobold shaman":
        kw.update(weapon="staff", robe=True, held="orb")
    return Look(**kw)


def orc(m):
    col = color(m.color)
    kw = dict(skin=RACE_SKIN["orc"], head="orc", ears="point", cloth=col, hair=(40, 34, 30), hair_style="wild",
              weapon="axe", tusks=True)
    n = m.name
    if n == "goblin":
        kw.update(build="thin", weapon="dagger", skin=(140, 160, 96), hair_style="none")
    elif n == "hobgoblin":
        kw.update(build="stocky", weapon="club", skin=(170, 120, 70))
    elif n == "hill orc":
        kw.update(weapon="club", shield=(110, 80, 50))
    elif n == "Mordor orc":
        kw.update(weapon="sword", shield=(40, 40, 60), hat="helmet", hat_col=(80, 80, 90))
    elif n == "Uruk-hai":
        kw.update(weapon="sword", shield=(40, 36, 40), hat="helmet", hat_col=(60, 60, 70), build="hulking",
                  skin=(90, 100, 70))
    elif n == "orc shaman":
        kw.update(weapon="staff", robe=True, hair_style="none", held="orb")
    elif n == "orc-captain":
        kw.update(weapon="axe", hat="horned", shoulders=STEEL, cloak=(120, 30, 40))
    elif n == "Goblin King":
        kw.update(hat="crown", weapon="sword", build="stocky", cloak=(120, 30, 120), skin=(140, 160, 96))
    return Look(**kw)


def imp(m):
    col = color(m.color)
    n = m.name
    kw = dict(skin=col, cloth=tone(col, 0.8), bare_chest=True, hair_style="none", ears="point",
              horns=(60, 40, 40), tail=tone(col, 0.85), wings=(tone(col, 0.8), "bat"), eye_glow=(255, 220, 90),
              build="thin")
    if n == "manes":
        kw.update(wings=None, horns=None, head="skull", skin=(190, 90, 80), build="stocky")
    elif n == "homunculus":
        kw.update(horns=None, eye_glow=(255, 80, 80))
    elif n == "lemure":
        kw.update(wings=None, horns=None, ghostly=0.6, robe_col=col, eye_glow=(255, 160, 60))
    elif n == "quasit":
        kw.update(horns=None, ears="long", wings=None)
    elif n == "tengu":
        kw.update(head="bird", horns=None, tail=None, wings=(col, "feather"), cloth=(170, 50, 40), bare_chest=False,
                  ears="none")
    return Look(**kw)


def leprechaun(m):
    return Look(skin=(236, 190, 150), build="stocky", cloth=(56, 140, 56), hat="sunhat", hat_col=(40, 110, 40),
                beard=(200, 90, 40), hair=(200, 90, 40), held="pouch", belt=(30, 30, 30), ears="point")


def nymph(m):
    col = color(m.color)
    hair = {"wood nymph": (120, 170, 60), "water nymph": (90, 160, 230), "mountain nymph": (160, 110, 60)}[m.name]
    return Look(skin=(236, 206, 180), build="thin", robe=True, cloth=col, hair=hair, hair_style="long",
                ears="point", held="orb" if m.name == "water nymph" else None)


def giant(m):
    col = color(m.color)
    n = m.name
    kw = dict(skin=RACE_SKIN["giant"], build="hulking", cloth=col, hair=(120, 80, 40), beard=(120, 80, 40),
              hair_style="wild", weapon="club", pattern="fur", pattern_col=tone(col, 0.7))
    if n == "stone giant":
        kw.update(skin=(170, 166, 160), cloth=(110, 108, 104), weapon=None, hair_style="none", beard=None,
                  pattern="plates", pattern_col=(90, 88, 86), shoulders=(150, 146, 140))
    elif n == "hill giant":
        kw.update(weapon="club", hair_style="short", beard=None)
    elif n == "fire giant":
        kw.update(skin=(200, 120, 80), hair=(240, 120, 40), beard=(240, 120, 40), weapon="sword", mark="flame")
    elif n == "frost giant":
        kw.update(skin=(190, 210, 230), hair=(240, 240, 250), beard=(240, 240, 250), weapon="axe", mark="frost",
                  hat="horned")
    elif n == "ettin":
        kw.update(head="ettin", weapon="club", hair_style="none", beard=None)
    elif n == "storm giant":
        kw.update(weapon="spear", mark="spark", hair=(230, 230, 236), beard=(230, 230, 236))
    elif n == "titan":
        kw.update(robe=True, weapon="staff", hat="crown", beard=(240, 240, 240), hair=(240, 240, 240), pattern=None)
    elif n == "minotaur":
        kw.update(head="bull", fur=(110, 70, 40), horns=BONE, hair_style="none", beard=None, weapon="axe",
                  bare_chest=True)
    elif n == "Cyclops":
        kw.update(head="cyclops", hair_style="wild", hair=(70, 50, 34), beard=(70, 50, 34), weapon="club",
                  bare_chest=True, cloth=(120, 90, 60))
    elif n == "Lord Surtur":
        kw.update(skin=(170, 80, 60), hair=(255, 140, 40), beard=(255, 140, 40), weapon="sword", mark="flame",
                  hat="crown")
    return Look(**kw)


def ogre(m):
    col = color(m.color)
    kw = dict(skin=(170, 150, 90), build="hulking", cloth=col, hair_style="none", weapon="club", tusks=True,
              pattern="fur", pattern_col=tone(col, 0.7), ears="point")
    if m.name == "ogre leader":
        kw.update(hat="helmet", weapon="axe")
    if m.name == "ogre tyrant":
        kw.update(hat="crown", weapon="axe", cloak=(120, 30, 120))
    return Look(**kw)


def troll(m):
    col = color(m.color)
    skin = {"troll": (120, 110, 70), "ice troll": (200, 220, 240), "rock troll": (110, 140, 150),
            "water troll": (70, 110, 170), "Olog-hai": (90, 70, 100)}[m.name]
    kw = dict(skin=skin, build="hulking", cloth=tone(col, 0.7), hair=(60, 60, 50), hair_style="wild", ears="long",
              tusks=True, weapon=None if m.name == "troll" else "club", eye_glow=(255, 200, 80))
    if m.name == "ice troll":
        kw.update(mark="frost")
    if m.name == "Olog-hai":
        kw.update(weapon="sword", hat="helmet", shoulders=STEEL)
    return Look(**kw)


def yeti(m):
    col = color(m.color)
    n = m.name
    kw = dict(fur=col, skin=col, head="ape", build="hulking", cloth=col, bare_chest=True, hair_style="none",
              ears="round")
    if n == "monkey":
        kw.update(build="thin", tail=col, fur=(150, 110, 70), skin=(150, 110, 70))
    elif n == "ape":
        kw.update(fur=(96, 70, 50), skin=(96, 70, 50))
    elif n == "owlbear":
        kw.update(head="bird", fur=(186, 150, 104), skin=(186, 150, 104), ears="none", eye_glow=(250, 200, 70))
    elif n == "yeti":
        kw.update(fur=(236, 236, 240), mark="frost", eye_glow=(120, 200, 255))
    elif n == "carnivorous ape":
        kw.update(eye_glow=(255, 80, 60), tusks=True)
    elif n == "sasquatch":
        kw.update(fur=(110, 90, 70))
    return Look(**kw)


def kop(m):
    col = color(m.color)
    kw = dict(cloth=(50, 70, 170), hat="kop", hat_col=(40, 50, 120), weapon="club", belt=(30, 30, 30),
              emblem=GOLD)
    if m.name == "Kop Sergeant":
        kw.update(beard=(60, 40, 30), belt=GOLD, pattern="stripes", pattern_col=(230, 220, 120))
    if m.name == "Kop Lieutenant":
        kw.update(cloth=(50, 150, 160), trim=GOLD, shoulders=GOLD, weapon="whip")
    if m.name == "Kop Kaptain":
        kw.update(cloth=col, shoulders=GOLD, trim=GOLD, cloak=(170, 40, 40), weapon="sword")
    return Look(**kw)


def angel(m):
    col = color(m.color)
    n = m.name
    kw = dict(skin=(240, 220, 200), robe=True, cloth=col, wings=(WHITE, "feather"), hair=(240, 220, 140),
              hair_style="long", weapon="sword", eye_glow=None)
    if n == "Aleax":
        kw.update(cloth=(232, 202, 64), weapon="sword", shield=(232, 202, 64))
    elif n == "Angel":
        kw.update(cloth=WHITE, weapon="sword", trim=GOLD)
    elif n == "Archon":
        kw.update(cloth=(156, 60, 150), hat="crown", weapon="sword", shield=GOLD, trim=GOLD)
    return Look(**kw)


DEMONS = {
    "water demon": dict(skin=(60, 100, 190), horns=BONE, weapon="trident", tail=(60, 100, 190)),
    "amorous demon": dict(skin=(190, 150, 170), hair=(40, 30, 40), hair_style="long", wings=((90, 40, 70), "bat"),
                          tail=(150, 90, 120), horns=(80, 40, 50), robe=True, cloth=(150, 40, 80)),
    "horned devil": dict(skin=(140, 90, 50), horns=BONE, tail=(140, 90, 50), weapon="trident"),
    "erinys": dict(skin=(220, 170, 150), cloth=(170, 40, 40), robe=True, wings=((60, 40, 40), "feather"),
                   hair=(30, 30, 30), hair_style="wild", weapon="sword"),
    "barbed devil": dict(skin=(184, 60, 40), horns=BONE, tail=(184, 60, 40), pattern="plates", pattern_col=BONE),
    "marilith": dict(skin=(200, 70, 60), hair=(30, 30, 30), hair_style="long", weapon="sword", tail=(200, 70, 60),
                     ghostly=0.5, robe_col=(170, 50, 40)),
    "vrock": dict(skin=(70, 130, 60), head="bird", wings=((50, 100, 40), "feather")),
    "hezrou": dict(skin=(70, 130, 60), head="ape", build="hulking", ears="none"),
    "bone devil": dict(skin=BONE, head="skull", tail=BONE, pattern="bones"),
    "ice devil": dict(skin=(220, 230, 240), head="insect", tail=(220, 230, 240), mark="frost"),
    "nalfeshnee": dict(skin=(170, 60, 50), head="bull", build="hulking", wings=((120, 40, 40), "feather"), horns=None),
    "pit fiend": dict(skin=(170, 40, 40), horns=BONE, wings=((100, 20, 20), "bat"), tail=(170, 40, 40),
                      build="hulking", weapon="mace"),
    "sandestin": dict(skin=(150, 150, 150), ghostly=0.5, robe_col=(150, 150, 150), eye_glow=(250, 240, 200)),
    "balrog": dict(skin=(150, 40, 30), horns=BONE, wings=((80, 20, 20), "bat"), build="hulking", weapon="whip",
                   mark="flame"),
    "Juiblex": None,
    "Yeenoghu": dict(skin=(156, 120, 70), head="dog", build="hulking", weapon="mace", hat="crown"),
    "Orcus": dict(skin=(120, 80, 120), head="bull", horns=BONE, wings=((60, 30, 60), "bat"), weapon="wand",
                  build="hulking", hat="crown"),
    "Geryon": dict(skin=(200, 150, 120), horns=BONE, wings=((100, 40, 40), "feather"), tail=(156, 60, 150),
                   build="hulking", ghostly=0.5, robe_col=(156, 60, 150), hat="crown"),
    "Dispater": dict(skin=(200, 160, 140), horns=BONE, cloth=(60, 50, 70), weapon="staff", hat="crown",
                     cloak=(110, 30, 110)),
    "Baalzebub": dict(skin=(60, 50, 40), head="insect", wings=((210, 230, 240), "insect"), hat="crown"),
    "Asmodeus": dict(skin=(190, 60, 50), horns=BONE, cloth=(60, 30, 40), weapon="staff", hat="crown",
                     cloak=(40, 20, 30), mark="frost"),
    "Demogorgon": dict(head="ettin", skin=(110, 140, 90), tail=(110, 140, 90), build="hulking", hat="crown"),
    "Death": dict(robe=True, cloth=(30, 26, 34), head="skull", weapon="scythe", eye_glow=(200, 220, 255),
                  cloak=(20, 18, 24)),
    "Pestilence": dict(robe=True, cloth=(110, 120, 60), head="skull", weapon="staff", eye_glow=(180, 255, 80),
                       cloak=(70, 80, 40)),
    "Famine": dict(robe=True, cloth=(130, 110, 80), head="skull", weapon="scythe", eye_glow=(255, 180, 80),
                   build="thin", cloak=(80, 70, 50)),
    "mail daemon": dict(skin=(92, 140, 250), horns=BONE, wings=((60, 90, 200), "bat"), held="pouch", hat="cap",
                        hat_col=(40, 40, 120)),
    "djinni": dict(skin=(232, 202, 64), ghostly=0.6, robe_col=(232, 202, 64), hat="turban", hat_col=(240, 240, 236),
                   beard=(40, 30, 30), bare_chest=True),
    "Minion of Huhetotl": dict(skin=(230, 128, 40), head="demon", horns=BONE, wings=((140, 60, 20), "bat"),
                               weapon="axe", mark="flame", build="hulking"),
    "Nalzok": dict(skin=(230, 128, 40), horns=BONE, wings=((140, 60, 20), "bat"), weapon="sword", mark="flame",
                   build="hulking", hat="crown"),
}


def demon(m):
    d = dict(DEMONS.get(m.name) or {})
    col = color(m.color)
    d.setdefault("skin", col)
    d.setdefault("cloth", tone(d["skin"], 0.75))
    d.setdefault("bare_chest", not d.get("robe"))
    d.setdefault("hair_style", "none")
    d.setdefault("ears", "point")
    d.setdefault("eye_glow", (255, 210, 80))
    return Look(**d)


def vampire(m):
    col = color(m.color)
    kw = dict(skin=(220, 214, 220), cloth=(40, 30, 40), cloak=tone(col, 0.7), hair=(30, 26, 30), eye_glow=(255, 60, 60),
              trim=(170, 30, 40), tusks=True)
    if m.name == "vampire leader":
        kw.update(weapon="sword")
    if m.name == "vampire mage":
        kw.update(weapon="staff", robe=True)
    if m.name == "Vlad the Impaler":
        kw.update(hat="crown", weapon="spear", beard=(30, 26, 30))
    return Look(**kw)


def lich(m):
    col = color(m.color)
    kw = dict(robe=True, cloth=col, head="skull", skin=BONE, eye_glow=(120, 220, 255), weapon="staff", hair_style="none")
    if m.name == "demilich":
        kw.update(eye_glow=(255, 80, 60))
    if m.name == "master lich":
        kw.update(hat="crown", eye_glow=(200, 120, 255))
    if m.name == "arch-lich":
        kw.update(hat="crown", eye_glow=(255, 255, 200), cloth=(50, 30, 70), cloak=(20, 14, 26), weapon=None,
                  held="orb", mark="spark", trim=GOLD)
    return Look(**kw)


def mummy(m):
    race = m.name.split()[0]
    col = color(m.color)
    build = {"kobold": "thin", "gnome": "stocky", "dwarf": "stocky", "ettin": "hulking", "giant": "hulking"}.get(race, "normal")
    wrap = mix_tone(BONE, col, 0.25)
    if race == "orc":
        wrap = mix_tone(BONE, RACE_SKIN["orc"], 0.45)
        build = "stocky"
    elif race == "elf":
        build = "thin"
    return Look(skin=wrap, cloth=wrap, legs=wrap, boots=tone(wrap, 0.8), head="ettin" if race == "ettin" else "mummy",
                hair_style="none", ears="point" if race in ("orc", "elf") else "none", build=build,
                pattern="bandage", eye_glow=(250, 220, 120), tusks=race == "orc")


def zombie(m):
    race = m.name.split()[0]
    col = color(m.color)
    if m.name == "skeleton":
        return Look(skin=BONE, cloth=BONE, legs=BONE, boots=BONE, head="skull", bare_chest=True, pattern="bones",
                    weapon="sword", shield=(110, 80, 50), hair_style="none", ears="none", build="thin")
    if m.name == "ghoul":
        return Look(skin=(120, 130, 110), cloth=(60, 56, 64), head="skull", hair_style="none", build="thin",
                    eye_glow=(200, 255, 120))
    build = {"kobold": "thin", "gnome": "stocky", "dwarf": "stocky", "ettin": "hulking", "giant": "hulking"}.get(race, "normal")
    skin = (130, 160, 110)
    if race == "elf":
        build = "thin"
    elif race == "orc":
        build = "stocky"
        skin = (110, 140, 70)
    return Look(skin=skin, cloth=tone(col, 0.7), head="ettin" if race == "ettin" else "human", hair_style="wild",
                hair=(70, 60, 50), build=build, ears="point" if race in ("elf", "orc") else "round",
                eye_glow=(220, 240, 140), pattern="bandage", pattern_col=(110, 100, 80), tusks=race == "orc")


def mix_tone(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def wraith(m):
    col = color(m.color)
    kw = dict(ghostly=0.7, robe_col=tone(col, 0.6), cloth=tone(col, 0.6), head="hood", hat_col=tone(col, 0.55),
              eye_glow=(160, 220, 255))
    if m.name == "barrow wight":
        kw.update(ghostly=0.0, robe=True, head="skull", hair_style="none", weapon="sword", hat="crown",
                  eye_glow=(120, 220, 255))
    if m.name == "Nazgul":
        kw.update(eye_glow=(255, 80, 60), hat="crown", weapon="sword")
    return Look(**kw)


def quantmech(m):
    if m.name == "quantum mechanic":
        return Look(cloth=(236, 236, 236), robe=True, held="orb", hair_style="wild", hair=(200, 200, 200),
                    trim=(50, 158, 168))
    return Look(cloth=(58, 136, 56), robe=True, held="symbol", hair_style="none", eye_iris=(60, 200, 60))


def umber(m):
    return Look(skin=(110, 80, 50), head="insect", build="hulking", bare_chest=True, cloth=(90, 66, 40),
                pattern="plates", pattern_col=(80, 60, 40), ears="none", hair_style="none")


def zruty(m):
    return Look(skin=(130, 90, 60), head="ape", build="hulking", bare_chest=True, tusks=True, hair_style="wild",
                hair=(90, 60, 40), eye_glow=(255, 180, 60), ears="long")


def gremlin(m):
    if m.name == "gremlin":
        return Look(skin=(70, 140, 70), bare_chest=True, ears="long", hair_style="none", build="thin",
                    eye_glow=(255, 230, 90), tusks=True)
    col = color(m.color)
    kw = dict(skin=(150, 140, 130), bare_chest=True, horns=(100, 96, 90), head="demon", hair_style="none",
              build="stocky", eye_glow=(255, 120, 60), tail=(150, 140, 130), pattern="plates",
              pattern_col=(110, 104, 100))
    if m.name == "winged gargoyle":
        kw.update(wings=((120, 114, 110), "bat"), skin=(140, 120, 150))
    return Look(**kw)


HUMANOID_CLASSES = {
    "S_HUMAN": person, "S_HUMANOID": person, "S_GNOME": gnome, "S_KOBOLD": kobold, "S_ORC": orc, "S_IMP": imp,
    "S_LEPRECHAUN": leprechaun, "S_NYMPH": nymph, "S_GIANT": giant, "S_OGRE": ogre, "S_TROLL": troll,
    "S_YETI": yeti, "S_KOP": kop, "S_ANGEL": angel, "S_DEMON": demon, "S_VAMPIRE": vampire, "S_LICH": lich,
    "S_MUMMY": mummy, "S_ZOMBIE": zombie, "S_WRAITH": wraith, "S_QUANTMECH": quantmech, "S_UMBER": umber,
    "S_ZRUTY": zruty, "S_GREMLIN": gremlin,
}


# --- animals ---------------------------------------------------------------------

def dog(m):
    col = color(m.color)
    n = m.name
    kw = dict(col=col, belly=tone(col, 1.35), tail="bushy", ears="point", length=15, height=7, leg=12, head_r=6,
              snout=5.5, snout_w=3.0)
    if n in ("little dog", "dog", "large dog"):
        kw.update(col=(214, 196, 170), belly=WHITE, tail="thin", ears="round", marks="spots", mark_col=(110, 80, 50))
        if n == "large dog":
            kw.update(col=(180, 150, 110), length=17, height=8)
    elif n == "fox":
        kw.update(col=(214, 96, 40), belly=WHITE)
    elif n == "coyote":
        kw.update(col=(170, 130, 90), length=14)
    elif n == "werejackal":
        kw.update(col=(84, 62, 44), belly=(150, 120, 90), mane=(46, 34, 26), teeth=True, eye_glow=(255, 220, 90))
    elif n == "dingo":
        kw.update(col=(220, 170, 90), tail="thin")
    elif n == "wolf":
        kw.update(col=(140, 140, 140), length=17, height=8)
    elif n == "werewolf":
        kw.update(col=(86, 84, 92), belly=(150, 150, 156), mane=(50, 48, 56), teeth=True, length=17, height=8,
                  eye_glow=(255, 220, 90))
    elif n == "warg":
        kw.update(col=(60, 56, 70), length=18, height=9, teeth=True, eye_glow=(255, 80, 60))
    elif "winter wolf" in n:
        kw.update(col=(200, 230, 240), belly=WHITE, mark="frost")
    elif "hell hound" in n:
        kw.update(col=(150, 40, 30), belly=(60, 20, 20), mark="flame", eye_glow=(255, 200, 60))
    elif n == "Cerberus":
        kw.update(col=(130, 30, 30), mark="flame", eye_glow=(255, 200, 60), extra_eyes=2, teeth=True, length=18,
                  height=9)
    return Beast(**kw)


def feline(m):
    col = color(m.color)
    n = m.name
    kw = dict(col=col, tail="long", ears="point", length=14, height=6.5, leg=12, head_r=6, snout=2.5, snout_w=2.5)
    if n in ("kitten", "housecat", "large cat"):
        kw.update(col=(220, 150, 80), marks="stripes", mark_col=(170, 100, 50), belly=WHITE)
        if n == "kitten":
            kw.update(length=11, head_r=6.5)
        if n == "large cat":
            kw.update(col=(150, 150, 156), mark_col=(90, 90, 100))
    elif n == "jaguar":
        kw.update(col=(220, 170, 80), marks="rosettes", mark_col=(60, 40, 30), length=17)
    elif n == "lynx":
        kw.update(col=(200, 180, 150), ears="tufts", tail="stub", marks="spots", mark_col=(120, 100, 80))
    elif n == "panther":
        kw.update(col=(50, 46, 60), length=17, eye_glow=(240, 220, 90))
    elif n == "tiger":
        kw.update(col=(230, 140, 40), marks="stripes", mark_col=(40, 30, 30), belly=WHITE, length=18)
    elif n == "displacer beast":
        kw.update(col=(60, 70, 140), tentacles=(70, 80, 160), length=17)
    return Beast(**kw)


def rodent(m):
    col = color(m.color)
    n = m.name
    kw = dict(col=col, tail="long", ears="round", length=12, height=6, leg=8, head_r=5, snout=5, snout_w=2.6,
              teeth=True, body_y=44)
    if n == "giant rat":
        kw.update(length=15, height=7, col=(172, 134, 88))
    elif n == "rabid rat":
        kw.update(eye_glow=(255, 80, 60), col=(150, 138, 120), marks="spots", mark_col=(96, 80, 64), mark="foam")
    elif n == "wererat":
        kw.update(eye_glow=(255, 220, 90), col=(70, 60, 74), mane=(40, 34, 44), length=14, height=7)
    elif n == "rock mole":
        kw.update(col=(110, 106, 110), tail="stub", ears="none", snout=4, teeth=False, belly=(200, 150, 150))
    elif n == "woodchuck":
        kw.update(col=(150, 110, 60), tail="bushy", length=13, height=8, teeth=False)
    elif n == "sewer rat":
        kw.update(col=(104, 84, 70))
    return Beast(**kw)


def quadruped(m):
    col = color(m.color)
    n = m.name
    kw = dict(col=col, length=19, height=10, leg=10, head_r=7, snout=4, snout_w=4, ears="round", tail="tuft",
              hooves=(60, 50, 44))
    if n == "rothe":
        kw.update(col=(110, 80, 50), horns="curl", teeth=True, mane=(80, 56, 36))
    elif n == "mumak":
        kw.update(col=(140, 136, 132), trunk=True, tusks=True, ears="long", length=21, height=12, leg_w=4)
    elif n == "leocrotta":
        kw.update(col=(184, 70, 50), snout=7, teeth=True, mane=(120, 40, 30), hooves=(40, 30, 30))
    elif n == "wumpus":
        kw.update(col=(60, 150, 160), snout=6, teeth=True, ears="long", hooves=None, tail="stub")
    elif n == "titanothere":
        kw.update(col=(130, 126, 120), horns="nose", leg_w=4, length=21, height=11)
    elif n == "baluchitherium":
        kw.update(col=(150, 140, 130), neck=8, leg=14, length=20, height=10, leg_w=3.4)
    elif n == "mastodon":
        kw.update(col=(70, 56, 50), trunk=True, tusks=True, ears="long", length=22, height=13, leg_w=4.5,
                  mane=(60, 46, 40))
    return Beast(**kw)


def unicorn(m):
    col = color(m.color)
    n = m.name
    kw = dict(col=col, length=17, height=8, leg=14, head_r=5, snout=5, snout_w=3, neck=7, ears="point", tail="plume",
              mane=tone(col, 0.7), hooves=(50, 44, 40), body_y=36)
    if "unicorn" in n:
        kw.update(horns="one", horn_col={"white": GOLD, "gray": (230, 220, 200), "black": (200, 60, 60)}[n.split()[0]])
        if n == "white unicorn":
            kw.update(mane=(230, 220, 170))
        if n == "black unicorn":
            kw.update(mane=(30, 26, 34))
    elif n == "pony":
        kw.update(length=13, height=7, leg=10, mane=(230, 210, 170), col=(170, 120, 70))
    elif n == "horse":
        kw.update(col=(150, 100, 60), mane=(50, 36, 30))
    elif n == "warhorse":
        kw.update(col=(90, 60, 40), mane=(30, 24, 20), length=19, height=9, marks="stripes",
                  mark_col=(160, 40, 40))
    return Beast(**kw)


def rust(m):
    if m.name == "rust monster":
        return Beast(col=(170, 100, 50), length=16, height=8, leg=10, head_r=6, snout=3, ears="none", tail="thin",
                     tentacles=(190, 120, 60), marks="spots", mark_col=(110, 60, 30))
    return Beast(col=(70, 100, 200), length=16, height=8, leg=10, head_r=6, snout=3, ears="long", tail="thin",
                 tentacles=(120, 150, 240), eye_glow=(220, 200, 255))


BEAST_CLASSES = {"S_DOG": dog, "S_FELINE": feline, "S_RODENT": rodent, "S_QUADRUPED": quadruped,
                 "S_UNICORN": unicorn, "S_RUSTMONST": rust}


# --- one picture per monster -------------------------------------------------------

def draw_monster(m):
    """A 64 x 64 canvas of monster `m`."""
    c = new()
    s = cr.SIZE_SCALE[m.size]
    cls, n = m.cls, m.name
    col = color(m.color)
    mark = mark_of(m)
    # Bodies that fill their own tile ignore the size scale a little.
    if cls in ("S_VORTEX", "S_LIGHT", "S_ELEMENTAL", "S_TRAPPER", "S_DRAGON", "S_WORM", "S_JABBERWOCK"):
        s = max(s, 0.86)
    if cls in ("S_EYE",):
        s = 0.84
    if cls in ("S_HUMAN", "S_DEMON", "S_ANGEL", "S_VAMPIRE", "S_LICH", "S_WRAITH", "S_KOP", "S_QUANTMECH"):
        s = 0.88 if m.size <= 2 else 0.96
    p = Pen(c, s)
    if cls in HUMANOID_CLASSES:
        look = HUMANOID_CLASSES[cls](m)
        if look.mark is None and mark and cls not in ("S_HUMAN",):
            look.mark = mark
        if ruler(m) and look.hat is None and cls not in ("S_HUMAN", "S_DEMON"):
            look.hat = "crown"
        if n == "Juiblex":
            cr.blob(p, (108, 212, 78), "jelly", spots_col=(60, 120, 40))
            cr.crown(p, 32, 26, 12)
            cr.eyes(p, 24, 38, 14, 2.0, glow_col=(255, 90, 60))
            return c
        cr.humanoid(p, look)
    elif cls in BEAST_CLASSES:
        b = BEAST_CLASSES[cls](m)
        if b.mark is None and mark:
            b.mark = mark
        cr.beast(p, b)
    elif cls == "S_ANT":
        cr.insect(p, col, wing="bee" in n, stripes=(40, 30, 30) if "bee" in n else None, shell=n == "giant beetle",
                  crown_on=n == "queen bee", sting="bee" in n or n == "soldier ant",
                  mark="flame" if n == "fire ant" else None)
        if n == "fire ant":
            p.glow(30, 41, 22, (255, 140, 60), 0.35)
    elif cls == "S_BLOB":
        if n == "gelatinous cube":
            cr.blob(p, (120, 200, 210), "cube")
        else:
            cr.blob(p, col if n != "quivering blob" else (226, 226, 236), "blob")
            if n == "acid blob":
                for x, y in ((18, 54), (46, 52)):
                    p.fill(circle(x, y, 2.0), (180, 255, 90, 0.85))
    elif cls == "S_COCKATRICE":
        cr.cockatrice(p, {"chickatrice": (220, 190, 120), "cockatrice": (232, 202, 64), "pyrolisk": (200, 70, 40)}[n],
                      mark="flame" if n == "pyrolisk" else None)
    elif cls == "S_EYE":
        kind = {"gas spore": "spore", "floating eye": "eye", "freezing sphere": "cold", "flaming sphere": "fire",
                "shocking sphere": "shock", "beholder": "beholder"}[n]
        cr.sphere(p, col if kind != "eye" else (60, 110, 220), kind)
    elif cls == "S_FUNGUS":
        kind = {"lichen": "lichen", "shrieker": "shrieker", "violet fungus": "violet"}.get(n, "mold")
        cr.fungus(p, col, kind)
    elif cls == "S_PUDDING":
        pcol = {"gray ooze": (150, 150, 140), "brown pudding": (130, 90, 50), "green slime": (110, 200, 70),
                "black pudding": (50, 46, 56)}[n]
        cr.blob(p, pcol, "puddle")
        if n == "green slime":
            for x, y in ((14, 50), (50, 48), (34, 40)):
                p.fill(circle(x, y, 1.8), (200, 255, 120, 0.8))
        if n == "brown pudding":
            p.fill(ellipse(40, 50, 4, 2), (90, 60, 30))
    elif cls == "S_JELLY":
        cr.blob(p, col, "jelly", spots_col=(30, 80, 30) if n == "spotted jelly" else None)
        if n == "blue jelly":
            cr.frost_mark(p, 40, 36, 0.7)
    elif cls == "S_MIMIC":
        cr.mimic(p, col)
        if n == "giant mimic":
            cr.crown(p, 32, 20, 12)
        if n == "large mimic":
            p.draw(cr.polyline([(44, 34), (52, 42), (58, 40)], 2.0), col, width=0.9)
    elif cls == "S_PIERCER":
        cr.piercer(p, {"rock piercer": (140, 136, 130), "iron piercer": (110, 150, 170), "glass piercer": (200, 230, 240)}[n])
    elif cls == "S_SPIDER":
        if n == "centipede":
            cr.spider(p, (220, 180, 60), segmented=True)
        elif n in ("scorpion", "Scorpius"):
            cr.spider(p, (180, 60, 40) if n == "scorpion" else (140, 50, 140), legs=8, scorpion=True,
                      crown_on=n == "Scorpius")
        else:
            cr.spider(p, (110, 106, 110) if n == "cave spider" else (120, 50, 120))
    elif cls == "S_TRAPPER":
        cr.trapper(p, (130, 130, 134) if n == "lurker above" else (70, 120, 60))
    elif cls == "S_VORTEX":
        kind = {"fog cloud": "fog", "dust vortex": "dust", "ice vortex": "ice", "energy vortex": "energy",
                "steam vortex": "steam", "fire vortex": "fire"}[n]
        cr.vortex(p, col, kind)
    elif cls == "S_WORM":
        cr.worm(p, (190, 150, 110) if "long" in n else (150, 70, 160), baby="baby" in n)
    elif cls == "S_WORM_TAIL":
        cr.worm(p, (190, 150, 110), tail_only=True)
    elif cls == "S_XAN":
        cr.xan(p, col, grid=n == "grid bug")
    elif cls == "S_LIGHT":
        cr.light(p, col if n == "yellow light" else (110, 60, 160), dark=n == "black light")
    elif cls == "S_BAT":
        if n == "raven":
            cr.bat(p, (50, 48, 64), "bird")
        else:
            cr.bat(p, {"bat": (130, 96, 70), "giant bat": (170, 60, 50), "vampire bat": (50, 44, 60)}[n],
                   eye_glow=(255, 60, 60) if n == "vampire bat" else None)
    elif cls == "S_CENTAUR":
        coat = {"plains centaur": (160, 120, 70), "forest centaur": (100, 80, 50), "mountain centaur": (140, 130, 120)}[n]
        cr.centaur(p, col, coat, weapon={"plains centaur": "bow", "forest centaur": "spear",
                                         "mountain centaur": "club"}[n])
    elif cls == "S_DRAGON":
        baby = n.startswith("baby")
        kind = n.replace("baby ", "").split()[0]
        dmark = {"red": "flame", "white": "frost", "blue": "spark", "black": None, "green": "gas", "yellow": "acid",
                 "orange": "sleep", "shimmering": "shimmer", "silver": "frost", "gold": "flame", "gray": None}.get(kind)
        dcol = {"gray": (140, 140, 140), "gold": (196, 142, 34), "silver": (150, 170, 200), "shimmering": (120, 200, 210),
                "black": (54, 50, 64), "yellow": (242, 228, 96)}.get(kind, col)
        if n == "Chromatic Dragon":
            cr.dragon(p, (156, 60, 150), heads=3, crown_on=True, mark="flame")
        elif n == "Ixoth":
            cr.dragon(p, (170, 40, 30), mark="flame", crown_on=True, horn_col=GOLD)
        else:
            cr.dragon(p, dcol, baby=baby, mark=dmark if not baby else None,
                      belly={"black": (200, 200, 200), "gold": (250, 226, 140), "yellow": (190, 220, 90)}.get(kind),
                      horn_col=GOLD if kind == "gold" else BONE)
            if baby and kind in ("gold", "silver"):
                p.glow(34, 42, 16, (255, 240, 200), 0.3)
                p.fill(circle(28, 38, 1.8), (255, 252, 230, 0.9))
    elif cls == "S_ELEMENTAL":
        kind = {"stalker": "stalker", "air elemental": "air", "fire elemental": "fire", "earth elemental": "earth",
                "water elemental": "water"}[n]
        cr.elemental(p, col if kind != "earth" else (140, 110, 80), kind)
    elif cls == "S_GOLEM":
        kind = n.split()[0]
        gcol = {"straw": (220, 190, 90), "paper": (236, 232, 220), "rope": (200, 176, 120), "gold": (230, 186, 60),
                "leather": (104, 64, 36), "wood": (176, 132, 80), "flesh": (200, 130, 120), "clay": (164, 88, 66),
                "stone": (150, 146, 140), "glass": (180, 230, 240), "iron": (110, 120, 130)}[kind]
        cr.golem(p, gcol, kind)
    elif cls == "S_JABBERWOCK":
        cr.jabberwock(p, (220, 120, 40) if n == "jabberwock" else (150, 60, 150), crown_on=n != "jabberwock")
    elif cls == "S_NAGA":
        ncol = {"red": (184, 48, 40), "black": (60, 56, 70), "golden": (230, 186, 60), "guardian": (58, 136, 56)}[n.split()[0]]
        face = {"red": (220, 150, 120), "black": (120, 110, 120), "golden": (240, 210, 150), "guardian": (180, 210, 150)}[n.split()[0]]
        cr.naga(p, ncol, face, crown_on=n == "golden naga", hatchling="hatchling" in n)
        if n.startswith("red") and "hatchling" not in n:
            cr.flame_mark(p, 12, 22, 0.6)
        if n == "guardian naga":
            p.fill(segment(30, 8, 33, 2, 0.6), GOLD)
    elif cls == "S_SNAKE":
        scol = {"garter snake": (70, 150, 60), "snake": (150, 106, 60), "water moccasin": (76, 60, 56),
                "python": (150, 70, 150), "pit viper": (44, 60, 130), "cobra": (70, 100, 200)}[n]
        cr.snake(p, scol, hood=n == "cobra", belly=(240, 236, 226) if n == "water moccasin" else tone(scol, 1.4),
                 marks={"garter snake": (230, 220, 90), "python": (90, 40, 90), "pit viper": (220, 200, 90),
                        "water moccasin": (150, 60, 50)}.get(n))
    elif cls == "S_EEL":
        kind = {"jellyfish": "jellyfish", "piranha": "fish", "shark": "shark", "giant eel": "eel", "electric eel": "eel",
                "kraken": "kraken"}[n]
        cr.fish(p, {"jellyfish": (120, 150, 240), "piranha": (190, 60, 50), "shark": (140, 150, 160),
                    "giant eel": (60, 140, 140), "electric eel": (90, 130, 240), "kraken": (170, 50, 50)}[n], kind)
        if n == "electric eel":
            cr.spark_mark(p, 40, 30, 0.8)
    elif cls == "S_LIZARD":
        lcol = {"newt": (232, 202, 64), "gecko": (150, 190, 110), "iguana": (90, 160, 140), "baby crocodile": (100, 110, 60),
                "lizard": (60, 120, 50), "chameleon": (170, 110, 190), "crocodile": (80, 96, 50),
                "salamander": (230, 110, 40)}[n]
        length = {"newt": 0.75, "gecko": 0.8, "iguana": 0.95, "baby crocodile": 0.9, "lizard": 0.9, "chameleon": 0.85,
                  "crocodile": 1.25, "salamander": 1.0}[n]
        cr.lizard(p, lcol, length, belly=tone(lcol, 1.35), croc="crocodile" in n, mark=mark,
                  crest=(240, 200, 90) if n == "chameleon" else (50, 90, 70) if n == "iguana" else None,
                  spots={"gecko": (240, 170, 90), "lizard": (230, 210, 120)}.get(n))
    elif cls == "S_GHOST":
        cr.ghost(p, (220, 224, 236) if n == "ghost" else (70, 64, 90), dark=n == "shade")
    elif cls == "S_XORN":
        cr.xorn(p, (140, 110, 80))
    else:
        raise SystemExit("no painted design for %s (%s)" % (n, cls))
    return c


def draw_invisible():
    """The remembered unseen monster: a shimmer where something was."""
    c = new()
    p = Pen(c)
    shape = cr.circle(32, 34, 16)
    p.fill(cr.ring(32, 34, 16, 1.3), (230, 236, 255, 0.55))
    p.fill(shape, (200, 210, 240, 0.12))
    for k in range(5):
        p.fill(cr.segment(22 + k * 5, 24 + (k % 2) * 3, 24 + k * 5, 44 - (k % 2) * 3, 0.7), (230, 236, 255, 0.4))
    cr.eyes(p, 26, 30, 9, 1.6, glow_col=(240, 240, 255))
    return c


def _variant(c, n):
    """Tell two otherwise identical pictures apart: n small gems along the
    lower edge of the creature's shadow."""
    from paint import draw
    for k in range(n):
        draw(c, circle(8 + k * 4, 60, 1.3), (200, 200, 220), shadow=0.0, width=0.6)
    return c


def sprites(tiles):
    mons = monsters_h.by_tile_name()
    out, seen, drawn = {}, {}, {}
    for t in tiles:
        if t.kind != "monster":
            continue
        if t.key == INVISIBLE:
            out[t.key] = _frames(draw_invisible())
            continue
        m = mons[t.key]
        if m.index not in drawn:
            c = draw_monster(m)
            px = tuple(c.packed())
            k = 0
            while px in seen:
                k += 1
                c = _variant(draw_monster(m), k)
                px = tuple(c.packed())
            seen[px] = m.name
            drawn[m.index] = _frames(c)
        out[t.key] = drawn[m.index]
    return out


def _frames(c):
    return [c, cr.breathe(c)]
