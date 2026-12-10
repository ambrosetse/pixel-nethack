"""The heroes: every role in both genders, pack-chibi like the pack's own
Archeologist, each in its starting kit so the role reads at 32 px, and
the plain bodies the paperdoll dresses (dolls.py).

    hero_look(role, gender)   the hero tile: body + starting kit
    body_look(role, gender)   the paperdoll body: underclothes only
    quest_look(name)          a quest leader, nemesis or guardian, drawn
                              as a hero of their role with a difference

The kit is given by paperdoll family (the same families the paperdoll's
layers draw), so a hero tile and a hero dressed by the paperdoll in the
same kit look the same.
"""

from .rig import Look

ROLES = ("archeologist", "barbarian", "cave dweller", "healer", "knight", "monk", "cleric",
         "ranger", "rogue", "samurai", "tourist", "valkyrie", "wizard")

# role -> gender -> body (underclothes, hair, skin)
BODIES = {
    "archeologist": {"male": dict(hair="rust", top="sand", bottom="khaki"),
                     "female": dict(hair="rust", hair_style="long", top="sand", bottom="khaki")},
    "barbarian": {"male": dict(hair="black", hair_style="wild", bare=True, bottom="leather",
                               beard=True, extras={"mantle"}, extra="brown"),
                  "female": dict(hair="orange", hair_style="wild", top="leather",
                                 bottom="leather", bare=True, extras={"mantle"}, extra="brown")},
    "cave dweller": {"male": dict(hair="brown", hair_style="wild", beard=True, top="rust",
                                  bottom="rust", extras={"fur"}),
                     "female": dict(hair="brown", hair_style="long", top="rust", bottom="rust",
                                    extras={"fur"})},
    "healer": {"male": dict(hair="brown", top="white", bottom="green"),
               "female": dict(hair="gold", hair_style="bun", top="white", bottom="green")},
    "knight": {"male": dict(hair="gold", top="blue", bottom="leather"),
               "female": dict(hair="gold", hair_style="long", top="blue", bottom="leather")},
    "monk": {"male": dict(hair_style="bald", top="orange", bottom="orange"),
             "female": dict(hair="black", hair_style="bun", top="orange", bottom="orange")},
    "cleric": {"male": dict(hair="steel", top="khaki", bottom="khaki", beard=True),
               "female": dict(hair="steel", hair_style="long", top="khaki", bottom="khaki")},
    "ranger": {"male": dict(hair="rust", top="green", bottom="leather"),
               "female": dict(hair="gold", hair_style="long", top="green", bottom="leather")},
    "rogue": {"male": dict(hair="black", top="black", bottom="black"),
              "female": dict(hair="red", hair_style="long", top="black", bottom="black")},
    "samurai": {"male": dict(hair="black", hair_style="topknot", top="red", bottom="black",
                             extras={"mantle"}, extra="black"),
                "female": dict(hair="black", hair_style="bun", top="red", bottom="black",
                               extras={"mantle"}, extra="black")},
    "tourist": {"male": dict(hair="gold", top="white", bottom="sand", extras={"camera"}),
                "female": dict(hair="gold", hair_style="long", top="white", bottom="sand",
                               extras={"camera"})},
    "valkyrie": {"male": dict(hair="gold", hair_style="long", top="ice", bottom="leather",
                              beard=True),
                 "female": dict(hair="gold", hair_style="long", top="ice", bottom="leather")},
    "wizard": {"male": dict(hair="white", top="blue", bottom="blue", robe=True, beard=True),
               "female": dict(hair="white", hair_style="long", top="blue", bottom="blue",
                              robe=True)},
}

# Each role's starting kit, by paperdoll family (the hero tile wears it).
KITS = {
    "archeologist": {"weapon": "whip", "body": "leather", "helmet": "fedora"},
    "barbarian": {"weapon": "two-handed sword"},
    "cave dweller": {"weapon": "club", "body": "leather"},
    "healer": {"weapon": "dagger", "gloves": "gloves"},
    "knight": {"weapon": "long sword", "body": "plate", "helmet": "closed helm",
               "shield": "large kite", "gloves": "gauntlets"},
    "monk": {"gloves": "gloves", "cloak": "robe"},
    "cleric": {"weapon": "mace", "cloak": "robe", "shield": "small round"},
    "ranger": {"weapon": "bow", "cloak": "green cloak"},
    "rogue": {"weapon": "short sword", "body": "leather"},
    "samurai": {"weapon": "curved sword"},
    "tourist": {"shirt": "Hawaiian shirt"},
    "valkyrie": {"weapon": "spear", "shield": "small round", "helmet": "horned helm"},
    "wizard": {"weapon": "staff", "cloak": "violet cloak", "helmet": "cornuthaum"},
}


def body_look(role, gender):
    kw = dict(BODIES[role][gender])
    kw.setdefault("feet", "cloth")
    return Look(**kw)


def hero_look(role, gender):
    return body_look(role, gender).but(outfit=dict(KITS[role]))


# Quest leaders, nemeses and guardians: (role, gender, changes)
QUEST = {
    "Lord Carnarvon": ("archeologist", "male", dict(hair="white", beard=True)),
    "Pelias": ("barbarian", "male", dict(extras={"crown"}, outfit={"weapon": "two-handed axe",
                                                                   "cloak": "dark cloak"})),
    "Shaman Karnov": ("cave dweller", "male", dict(hair="white", outfit={"weapon": "staff"})),
    "Earendil": ("ranger", "male", dict(ears="pointed", hair="silver", extras={"crown"})),
    "Elwing": ("ranger", "female", dict(ears="pointed", hair="white", extras={"crown", "wings"},
                                        wing="white")),
    "Hippocrates": ("healer", "male", dict(hair="white", beard=True, outfit={"weapon": "staff"})),
    "King Arthur": ("knight", "male", dict(extras={"crown"}, beard=True,
                                           outfit={"weapon": "long sword", "body": "plate",
                                                   "shield": "large kite", "helmet": "open helm",
                                                   "cloak": "blue cloak"})),
    "Grand Master": ("monk", "male", dict(beard=True, hair="white", hair_style="bald")),
    "Arch Priest": ("cleric", "male", dict(extras={"crown"}, hair="white")),
    "Orion": ("ranger", "male", dict(size="large", extras={"stars"})),
    "Master of Thieves": ("rogue", "male", dict(extras={"crown"},
                                                outfit={"weapon": "dagger", "cloak": "dark cloak"})),
    "Lord Sato": ("samurai", "male", dict(outfit={"weapon": "curved sword", "body": "plate",
                                                  "helmet": "horned helm"})),
    "Twoflower": ("tourist", "male", dict(outfit={"shirt": "Hawaiian shirt", "helmet": "hat"})),
    "Norn": ("valkyrie", "female", dict(hair="white", extras={"crown"}, robe=True,
                                       outfit={"weapon": "staff", "cloak": "grey cloak"})),
    "Neferet the Green": ("wizard", "female", dict(top="green", bottom="green",
                                                   outfit={"weapon": "staff",
                                                           "cloak": "green cloak"})),
    "Thoth Amon": ("wizard", "male", dict(top="black", bottom="black", eyes="red",
                                          outfit={"weapon": "staff", "cloak": "dark cloak"})),
    "Master Kaen": ("monk", "male", dict(top="black", bottom="black", eyes="red",
                                         extras={"flames"}, outfit={"cloak": "dark cloak"})),
    "Master Assassin": ("rogue", "male", dict(head="hood", hair="black", eyes="red",
                                              outfit={"weapon": "dagger"})),
    "Ashikaga Takauji": ("samurai", "male", dict(top="black", eyes="red",
                                                 outfit={"weapon": "two-handed sword",
                                                         "body": "plate"})),
    "Dark One": ("wizard", "male", dict(head="hood", hair="black", top="black",
                                        bottom="black", eyes="red",
                                        outfit={"weapon": "staff", "cloak": "dark cloak"})),
    "student": ("archeologist", "male", dict(hair="brown", outfit={"weapon": "pick-axe"})),
    "chieftain": ("barbarian", "male", dict(extras={"fur"}, outfit={"weapon": "axe"})),
    "neanderthal": ("cave dweller", "male", dict(hair="black")),
    "High-elf": None,
    "attendant": ("healer", "female", dict(hair="black", hair_style="long",
                                           extras={"redcross"}, outfit={"cloak": "apron"})),
    "page": ("knight", "male", dict(size="small", outfit={"weapon": "short sword",
                                                           "body": "leather", "helmet": "iron cap",
                                                           "shield": "small round"})),
    "abbot": ("monk", "male", dict(hair="steel", hair_style="none", beard=False, top="brown",
                                   bottom="brown", outfit={"cloak": "brown cloak",
                                                           "weapon": "staff"})),
    "acolyte": ("cleric", "male", dict(beard=False, hair="brown")),
    "hunter": ("ranger", "male", dict(outfit={"weapon": "bow", "helmet": "hat"})),
    "thug": ("rogue", "male", dict(hair_style="bald", outfit={"weapon": "club"})),
    "ninja": ("samurai", "male", dict(head="hood", hair="black", top="black",
                                      outfit={"weapon": "short sword"})),
    "roshi": ("samurai", "male", dict(hair="white", beard=True, top="blue",
                                      outfit={"weapon": "curved sword"})),
    "guide": ("tourist", "male", dict(hair="brown", outfit={"helmet": "hat",
                                                            "shirt": "T-shirt"})),
    "warrior": ("valkyrie", "female", dict(outfit={"weapon": "long sword", "body": "mail",
                                                   "helmet": "open helm"})),
    "apprentice": ("wizard", "male", dict(beard=False, hair="brown",
                                          outfit={"weapon": "staff", "cloak": "blue cloak"})),
}


def quest_look(name):
    q = QUEST.get(name)
    if q is None:
        return None
    role, gender, changes = q
    changes = dict(changes)
    outfit = dict(KITS[role])
    outfit.update(changes.pop("outfit", {}))
    extras = set(changes.pop("extras", set())) | set(BODIES[role][gender].get("extras", set()))
    return hero_look(role, gender).but(outfit=outfit, extras=extras, **changes)
