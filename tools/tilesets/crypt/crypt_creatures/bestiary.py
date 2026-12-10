"""What each NetHack monster looks like in Crypt: a humanoid Look for the
rig (rig.py), or a body plan (plans.py) with its colours, size and a few
features. The class (S_DOG, S_ORC...) picks the template; NetHack's colour
for the monster colours it; its size scales a plan; and a feature list
per monster (a horn, a crown, flames, three heads...) tells apart the ones
a template alone would draw alike.

The signature monsters are drawn one by one: the Gnomish Mines' gnomes,
dwarves and hobbits and the early monsters (newts, jackals, rats, grid
bugs, lichens, kobolds, floating eyes...), the soldier ants, every dragon,
the liches, the Riders and the major demons.

    d = design(mon)      # monlist.Mon -> Design
"""

from . import style
from .rig import Look

SCALE = {0: 0.62, 1: 0.78, 2: 0.9, 3: 1.0, 4: 1.0, 5: 1.0}


class Design:
    """kind "rig": look. kind "plan": plan name, mats, scale, features."""

    def __init__(self, kind, look=None, plan=None, mats=None, scale=1.0, features=(),
                 note=""):
        self.kind, self.look, self.plan = kind, look, plan
        self.mats = dict(mats or {})
        self.scale = scale
        self.features = list(features)
        self.note = note


def colour(mon):
    return style.NETHACK.get(mon.color, "steel")


def P(plan, body, accent="bone", scale=1.0, features=(), note="", **mats):
    m = {"body": body, "accent": accent}
    m.update(mats)
    return Design("plan", plan=plan, mats=m, scale=scale, features=features, note=note)


def R(note="", **kw):
    return Design("rig", look=Look(**kw), note=note)


# --- humans and their kin -----------------------------------------------------

def _elf(top, **kw):
    kw.setdefault("ears", "pointed")
    kw.setdefault("hair", "gold")
    kw.setdefault("hair_style", "long")
    return R(top=top, bottom=kw.pop("bottom", "green"), **kw)


HUMANS = {
    "human": dict(top="khaki", hair="rust"),
    "wererat": dict(top="leather", hair="brown", hair_style="wild", eyes="red", bottom="cloth"),
    "werejackal": dict(top="rust", hair="black", hair_style="wild", eyes="red", bottom="cloth"),
    "werewolf": dict(top="steel", hair="cloth", hair_style="wild", eyes="red", bottom="leather"),
    "doppelganger": dict(top="magenta", bottom="ash", hair="ash", face="ash", eyes="dark"),
    "guard": dict(top="steel", outfit={"helmet": "closed helm", "body": "bronze plate",
                                       "weapon": "spear"}),
    "prisoner": dict(top="sand", bottom="sand", hair="brown", hair_style="wild", beard=True,
                     extras={"chains"}),
    "Oracle": dict(top="blue", bottom="blue", robe=True, hair="white", hair_style="long",
                   extras={"halo"}, outfit={"weapon": "staff"}),
    "soldier": dict(top="green", bottom="leather", outfit={"helmet": "open helm", "body": "mail",
                                                           "weapon": "spear"}),
    "sergeant": dict(top="red", bottom="leather", outfit={"helmet": "iron cap", "body": "crude mail",
                                                          "weapon": "axe", "shield": "small round"}),
    "nurse": dict(top="white", bottom="white", robe=True, hair="gold", hair_style="bun",
                  extras={"redcross"}),
    "lieutenant": dict(top="green", bottom="leather", outfit={"helmet": "iron cap", "body": "plate",
                                                              "weapon": "long sword",
                                                              "cloak": "green cloak"}),
    "captain": dict(top="blue", bottom="leather", outfit={"helmet": "horned helm", "body": "plate",
                                                          "weapon": "long sword",
                                                          "cloak": "blue cloak"}),
    "watchman": dict(top="green", bottom="leather", outfit={"helmet": "iron cap", "weapon": "club"}),
    "watch captain": dict(top="lime", bottom="leather", outfit={"helmet": "hard hat",
                                                                "weapon": "long sword",
                                                                "shield": "small round"}),
    "Medusa": dict(top="green", bottom="green", robe=True, face="moss", hair="lime",
                   hair_style="wild", eyes="red", extras={"snakehair"}),
    "Wizard of Yendor": dict(top="violet", bottom="violet", robe=True, hair="white", beard=True,
                             eyes="red", outfit={"helmet": "cornuthaum", "weapon": "staff",
                                                 "cloak": "violet cloak"}),
    "Croesus": dict(top="gold", bottom="orange", robe=True, hair="white", beard=True,
                    extras={"crown"}, outfit={"weapon": "mace"}),
    "Charon": dict(head="hood", hair="black", top="black", bottom="black", robe=True, eyes="red",
                   outfit={"weapon": "staff"}),
    "elf": dict(top="green", ears="pointed", hair="gold", hair_style="long", bottom="green"),
    "Woodland-elf": dict(top="green", ears="pointed", hair="rust", bottom="leather",
                         outfit={"cloak": "green cloak", "weapon": "bow"}),
    "Green-elf": dict(top="lime", ears="pointed", hair="gold", bottom="green",
                      outfit={"weapon": "short sword"}),
    "Grey-elf": dict(top="steel", ears="pointed", hair="silver", hair_style="long",
                     bottom="steel", outfit={"cloak": "grey cloak", "weapon": "long sword"}),
    "elf-noble": dict(top="blue", ears="pointed", hair="gold", hair_style="long", bottom="blue",
                      outfit={"body": "mithril", "weapon": "long sword", "cloak": "blue cloak"}),
    "elven monarch": dict(top="magenta", ears="pointed", hair="gold", hair_style="long",
                          bottom="magenta", extras={"crown"},
                          outfit={"body": "mithril", "cloak": "violet cloak",
                                  "weapon": "long sword"}),
    "High-elf": dict(top="white", ears="pointed", hair="silver", hair_style="long",
                     bottom="steel", outfit={"body": "mithril", "weapon": "long sword"}),
}


# --- per-class designs --------------------------------------------------------

def design(mon):
    n, cls, c = mon.name, mon.cls, colour(mon)
    f = SPECIAL.get(n)
    if f is not None:
        d = f(mon)
        if d is not None:
            return d
    fn = CLASSES.get(cls)
    if fn is None:
        raise SystemExit("no Crypt design for %s (%s)" % (n, cls))
    return fn(mon, c)


def _scale(mon, base=0):
    return GROWTH.get(mon.name, SCALE[max(0, min(5, mon.size + base))])


# Pets and steeds that grow up: each stage a size step bigger than the last,
# not only NetHack's size class, which several stages share.
GROWTH = {"little dog": 0.68, "dog": 0.84, "large dog": 1.0,
          "kitten": 0.62, "housecat": 0.8, "large cat": 1.0,
          "pony": 0.74, "horse": 0.88, "warhorse": 1.0}


def ants(mon, c):
    if "bee" in mon.name:
        return P("bee", c, accent="black", accent2="glass", scale=_scale(mon, 1),
                 features=["crown"] if mon.name == "queen bee" else [])
    if "beetle" in mon.name:
        return P("beetle", "black", accent="black", scale=1.0)
    return P("ant", c, accent="ember" if "fire" in mon.name else "black",
             scale=_scale(mon, 1), features=["flames"] if "fire" in mon.name else [])


def blobs(mon, c):
    if "cube" in mon.name:
        return P("cube", "teal", accent="bone")
    return P("blob", c, accent="white" if c == "lime" or c == "green" else "steel",
             scale=_scale(mon, 1))


def cockatrices(mon, c):
    return P("cockatrice", c, accent="orange", accent2="red", scale=_scale(mon, 1),
             features=["flames"] if mon.name == "pyrolisk" else [])


def dogs(mon, c):
    feats = []
    if "hell" in mon.name:
        feats.append("flames")
    if "winter" in mon.name:
        feats.append("frost")
    if mon.name.startswith("were"):
        feats += ["redeye", "claws", "tall"]
    if mon.name == "fox":
        c = "orange"
    return P("dog", c, accent="sand" if c not in ("white", "sand") else "steel",
             scale=_scale(mon, 1), features=feats)


def eyes(mon, c):
    if mon.name == "gas spore":
        return P("spore", "steel", accent="ash")
    if mon.name == "floating eye":
        return P("eye", "blue", accent="blue", scale=0.9)
    if mon.name == "beholder":
        return P("beholder", "magenta", accent="red", scale=1.0)
    feats = {"flaming sphere": ["flames"], "freezing sphere": ["frost"],
             "shocking sphere": ["sparks"]}.get(mon.name, [])
    return P("sphere", c, accent={"red": "fire", "white": "ice"}.get(c, "gold"), scale=0.85,
             features=feats)


def felines(mon, c):
    return P("cat", c, accent="sand" if c not in ("white",) else "steel",
             scale=_scale(mon, 1),
             features=["spots"] if mon.name in ("jaguar", "lynx", "tiger") else
             (["tentacles"] if mon.name == "displacer beast" else []))


def gremlins(mon, c):
    if mon.name == "gremlin":
        return R(size="small", face="green", hair="green", hair_style="none", ears="big",
                 top="green", bottom="green", eyes="red", extras={"tail"})
    return R(face="stone", hair="stone", head="blank", top="stone", bottom="stone",
             feet="stone", eyes="red", bare=True, skin="stone",
             extras={"horns", "batwings"} if "winged" in mon.name else {"horns"},
             wing="night", extra="stone", size="large" if "winged" in mon.name else "normal")


def humanoids(mon, c):
    n = mon.name
    if n == "hobbit":
        return R(size="small", top="green", bottom="leather", hair="rust", feet="skin",
                 outfit={"weapon": "dagger"}, note="hobbit with an elven mithril and a dagger")
    if n.startswith("dwarf"):
        kit = {"helmet": "hard hat" if n == "dwarf" else "horned helm",
               "weapon": "pick-axe" if n == "dwarf" else "two-handed axe" if n == "dwarf ruler"
               else "axe"}
        if n != "dwarf":
            kit["body"] = "mail" if n == "dwarf leader" else "plate"
        if n == "dwarf ruler":
            kit["cloak"] = "dark cloak"
        return R(size="small", top="red" if n == "dwarf" else c, bottom="leather", hair="rust",
                 beard=True, extras={"crown"} if n == "dwarf ruler" else set(), outfit=kit)
    if n == "bugbear":
        return R(head="beast", hair="rust", face="sand", top="leather", bottom="leather",
                 outfit={"weapon": "mace"})
    master = n.startswith("master")
    return R(head="tentacle", face="magenta", hair_style="bald", top=c, bottom=c, robe=True,
             size="large" if master else "normal", eyes="red" if master else "pale",
             extras={"mantle", "crown"} if master else set(), extra="black")


def imps(mon, c):
    n = mon.name
    base = dict(size="small", face=c, skin=c, bare=True, bottom=c, top=c, hair_style="none",
                eyes="red")
    if n == "manes":
        return R(hover=True, extras={"rags"}, **base)
    if n == "homunculus":
        return R(extras={"batwings"}, wing="green", ears="pointed", **base)
    if n == "imp":
        return R(extras={"horns", "tail"}, extra="red", **base)
    if n == "lemure":
        return R(hover=True, **base)
    if n == "quasit":
        return R(extras={"horns", "batwings", "tail"}, wing="blue", extra="blue", **base)
    return R(size="small", head="bird", face="cyan", accent="gold", hair_style="none",
             top="cyan", bottom="cyan", extras={"wings"}, wing="cyan")


def jellies(mon, c):
    return P("jelly", c, accent="white" if c != "white" else "steel", scale=0.9,
             features=["spots"] if "spotted" in mon.name else [])


def kobolds(mon, c):
    n = mon.name
    kit = {"weapon": "spear" if n == "kobold" else "short sword" if n == "large kobold"
           else "wand" if "shaman" in n else "mace"}
    return R(size="small", head="snout", face=c, skin=c, hair_style="none", top="leather",
             bottom="leather", eyes="red", extras={"tail"} | ({"crown"} if "leader" in n else set()),
             extra=c, outfit=kit)


def leprechauns(mon, c):
    return R(size="small", top="green", bottom="green", hair="orange", beard=True,
             outfit={"helmet": "hat"}, colours_hat="green", extras={"goldbag"})


def mimics(mon, c):
    n = mon.name
    scale = {"small mimic": 0.7, "large mimic": 0.85, "giant mimic": 1.0}[n]
    return P("mimic", "wood" if n != "giant mimic" else "leather", accent="bone", metal="steel",
             scale=scale, features=["teeth"] if n == "giant mimic" else [])


def nymphs(mon, c):
    hair = {"wood nymph": "green", "water nymph": "blue", "mountain nymph": "rust"}[mon.name]
    return R(top=c, bottom=c, robe=True, hair=hair, hair_style="long", face="skin",
             extras={"flower"})


def orcs(mon, c):
    n = mon.name
    face = "moss"
    size = "small" if n in ("goblin",) else "normal"
    kit = {"weapon": "axe" if n in ("orc", "hill orc", "goblin") else "curved sword"}
    if n in ("Mordor orc", "Uruk-hai", "orc-captain"):
        kit["helmet"] = "iron cap"
        kit["shield"] = "Uruk-hai" if n == "Uruk-hai" else "orcish"
    if n == "orc-captain":
        kit["body"] = "crude mail"
    if n == "orc shaman":
        return R(head="orc", face=face, ears="pointed", top="blue", bottom="blue", robe=True,
                 hair_style="bald", outfit={"weapon": "wand"})
    extras = {"crown"} if n == "Goblin King" else set()
    return R(size=size, head="orc", face=face, ears="pointed", top=c, bottom="leather",
             hair="black", hair_style="short" if n != "hill orc" else "wild", extras=extras,
             outfit=kit)


def piercers(mon, c):
    return P("piercer", c, accent="steel" if c != "steel" else "white", scale=_scale(mon, 1))


def quadrupeds(mon, c):
    n = mon.name
    if n in ("mumak", "mastodon", "titanothere"):
        if n == "titanothere":
            return P("ox", c, accent="sand", features=["horn"])
        return P("elephant", c, accent="white", features=["tusks"])
    if n == "leocrotta":
        return P("horse", "white", accent="steel", features=["teeth"])
    if n == "baluchitherium":
        return P("ox", c, accent="steel", features=["tall"])
    return P("ox", c, accent="leather" if c != "leather" else "sand", scale=_scale(mon, 1),
             features=["wumpus"] if n == "wumpus" else [])


def rodents(mon, c):
    n = mon.name
    feats = {"rabid rat": ["redeye", "teeth"], "wererat": ["redeye", "claws"],
             "rock mole": ["claws"]}.get(n, [])
    body = {"rabid rat": "rot", "wererat": "black"}.get(n, c)
    return P("rodent", body, accent="sand", scale=1.0 if n == "wererat" else _scale(mon, 2),
             features=feats)


def spiders(mon, c):
    n = mon.name
    if n == "centipede":
        return P("centipede", c, accent="black", scale=0.9)
    if n in ("scorpion", "Scorpius"):
        return P("scorpion", c, accent="black", features=["crown"] if n == "Scorpius" else [])
    return P("spider", c, accent="red" if n == "giant spider" else "black", scale=_scale(mon, 1))


def trappers(mon, c):
    return P("trapper", c, accent="black", scale=0.9 if mon.name == "lurker above" else 1.0)


def unicorns(mon, c):
    n = mon.name
    feats = ["horn"] if "unicorn" in n else []
    if n == "warhorse":
        feats.append("barding")
    return P("horse", c, accent="black" if c in ("white", "steel") else "sand",
             scale=_scale(mon, 1), features=feats)


def vortices(mon, c):
    n = mon.name
    if n == "fog cloud":
        return P("cloud", "steel", accent="white", scale=0.9)
    acc = {"dust vortex": "sand", "ice vortex": "white", "energy vortex": "gold",
           "steam vortex": "steel", "fire vortex": "fire"}[n]
    feats = {"energy vortex": ["sparks"], "ice vortex": ["frost"]}.get(n, [])
    return P("vortex", c, accent=acc, features=feats)


def worms(mon, c):
    baby = mon.name.startswith("baby")
    return P("worm", c, accent="red", scale=0.75 if baby else 1.0,
             features=[] if baby else ["teeth"])


def xans(mon, c):
    if mon.name == "grid bug":
        return P("grid bug", "magenta", accent="violet")
    return P("xan", c, accent="black", accent2="glass")


def lights(mon, c):
    return P("light", c, accent="gold" if c == "gold" else "violet", scale=0.95)


def zruty(mon, c):
    return R(size="large", head="beast", hair="rust", face="sand", bare=True, skin="rust",
             top="rust", bottom="rust", extras={"fur"})


def angels(mon, c):
    n = mon.name
    if n == "couatl":
        return P("snake", "green", accent="gold", accent2="lime", features=["wings"])
    if n == "ki-rin":
        return P("horse", "gold", accent="orange", accent2="gold", features=["horn", "wings"])
    kit = {"Aleax": {"weapon": "long sword"}, "Angel": {"weapon": "long sword", "body": "mithril"},
           "Archon": {"weapon": "long sword", "body": "plate", "shield": "mirror"}}[n]
    extras = {"wings", "halo"} | ({"crown"} if n == "Archon" else set())
    return R(top=c, bottom=c, robe=n != "Archon", hair="gold", hair_style="long", wing="white",
             extras=extras, outfit=kit)


def bats(mon, c):
    if mon.name == "raven":
        return P("bird", "black", accent="gold", accent2="black")
    return P("bat", c, accent="bone", accent2=c, scale=_scale(mon, 2),
             features=["redeye"] if mon.name == "vampire bat" else [])


def centaurs(mon, c):
    hair = {"plains centaur": "rust", "forest centaur": "black", "mountain centaur": "brown"}[mon.name]
    body = {"forest centaur": "leather", "mountain centaur": "stone"}.get(mon.name, "rust")
    return P("centaur", body, accent="black", hair=hair, top=c,
             features=["bow"] if mon.name != "mountain centaur" else ["horns"])


DRAGON_COLOURS = {"gray": "iron", "gold": "gold", "silver": "silver", "shimmering": "pink",
                  "red": "red", "white": "white", "orange": "orange", "black": "black",
                  "blue": "blue", "green": "green", "yellow": "yellow"}
DRAGON_BELLY = {"gray": "stone", "gold": "orange", "silver": "cyan", "shimmering": "glass",
                "red": "gold", "white": "ice", "orange": "gold", "black": "steel", "blue": "ice",
                "green": "lime", "yellow": "white"}


def dragons(mon, c):
    n = mon.name
    if n == "Chromatic Dragon":
        return P("dragon", "magenta", accent="gold", accent2="red", features=["chromatic", "crown"])
    if n == "Ixoth":
        return P("dragon", "red", accent="gold", accent2="ember", features=["crown", "flames"])
    hue = n.replace("baby ", "").replace(" dragon", "")
    body = DRAGON_COLOURS[hue]
    belly = DRAGON_BELLY[hue]
    wing = {"silver": "cyan", "black": "night"}.get(hue, body)
    if n.startswith("baby"):
        return P("baby dragon", "cyan" if hue == "silver" else body, accent=belly, accent2=wing, scale=0.9,
                 features=["shimmer"] if hue == "silver" else [])
    feats = {"red": ["flames"], "white": ["frost"], "blue": ["sparks"], "shimmering": ["shimmer"],
             "silver": ["shimmer"]}.get(hue, [])
    return P("dragon", body, accent=belly, accent2=wing, features=feats)


def elementals(mon, c):
    n = mon.name
    if n == "stalker":
        return R(face="glass", skin="glass", top="glass", bottom="glass", feet="glass",
                 hair_style="none", head="blank", eyes="dark", bare=True)
    if n == "air elemental":
        return P("cloud", "cyan", accent="white")
    if n == "fire elemental":
        return P("flame", "gold", accent="fire")
    if n == "water elemental":
        return P("wave", "blue", accent="ice")
    return R(size="large", head="blank", face="stone", skin="stone", top="stone", bottom="stone",
             feet="stone", bare=True, hair_style="none", eyes="dark", extras={"rocks"})


def fungi(mon, c):
    n = mon.name
    if n == "lichen":
        return P("lichen", "lime", accent="moss", note="lichen")
    if n == "shrieker":
        return P("mushroom", "magenta", accent="sand")
    if n == "violet fungus":
        return P("fungus", "violet", accent="pink")
    return P("mold", c, accent={"rust": "sand", "gold": "white", "green": "lime",
                                "red": "fire"}.get(c, "white"))


def gnomes(mon, c):
    n = mon.name
    kit = {"weapon": {"gnome": "crossbow", "gnome leader": "axe", "gnomish wizard": "wand",
                      "gnome ruler": "mace"}[n]}
    hat = {"gnome": "rust", "gnome leader": "blue", "gnomish wizard": "ice", "gnome ruler": "magenta"}[n]
    extras = {"cone"} if n != "gnome ruler" else {"crown"}
    return R(size="small", top=c, bottom="leather", hair="white", beard=n != "gnomish wizard",
             ears="big", extras=extras, extra=hat, robe=n == "gnomish wizard", outfit=kit)


def giants(mon, c):
    n = mon.name
    skin = {"stone giant": "stone", "frost giant": "ice", "fire giant": "skin",
            "storm giant": "skin", "titan": "skin"}.get(n, "skin")
    look = dict(size="large", top=c, bottom="leather", hair={"fire giant": "orange",
                "frost giant": "white", "stone giant": "stone"}.get(n, "rust"), beard=True,
                face=skin, skin=skin, outfit={"weapon": "club"})
    if n == "minotaur":
        return R(size="large", head="bull", face="rust", hair="rust", bare=True, skin="rust",
                 top="rust", bottom="leather", extra="bone", outfit={"weapon": "two-handed axe"})
    if n == "Cyclops":
        return R(size="large", head="cyclops", face="skin", top="steel", bottom="leather",
                 hair_style="bald", outfit={"weapon": "club"})
    if n == "ettin":
        look["extras"] = {"twohead"}
    if n == "titan":
        look["extras"] = {"crown"}
        look["outfit"] = {"weapon": "long sword", "body": "plate"}
    if n == "Lord Surtur":
        look.update(top="red", hair="fire", extras={"crown", "flames"},
                    outfit={"weapon": "two-handed sword", "body": "bronze plate"})
    if n == "storm giant":
        look["extras"] = {"sparks"}
    return R(**look)


def jabberwocks(mon, c):
    return P("dragon", "orange" if mon.name == "jabberwock" else "pink", accent="gold",
             accent2="leather", features=["whiskers"])


def kops(mon, c):
    n = mon.name
    rank = {"Keystone Kop": set(), "Kop Sergeant": {"stripe"},
            "Kop Lieutenant": {"stripe", "badge", "mantle"},
            "Kop Kaptain": {"stripe", "badge", "crown", "mantle"}}[n]
    size = "large" if n == "Kop Kaptain" else ("small" if n == "Keystone Kop" else "normal")
    return R(size=size, top=c, bottom="blue", hair="rust", extras={"kophat"} | rank, extra="gold",
             outfit={"weapon": "club" if n != "Kop Kaptain" else "long sword"})


def liches(mon, c):
    n = mon.name
    robe = {"lich": "rust", "demilich": "red", "master lich": "magenta", "arch-lich": "violet"}[n]
    extras = {"crown"} if n in ("master lich", "arch-lich") else set()
    if n == "arch-lich":
        extras |= {"halo"}
    return R(head="skull", face="bone", top=robe, bottom=robe, robe=True, hover=n == "demilich",
             eyes="red", extras=extras | {"mantle"}, extra="gold",
             outfit={"weapon": "staff", "cloak": "dark cloak"})


def mummies(mon, c):
    race = mon.name.split()[0]
    size = {"kobold": "small", "gnome": "small", "dwarf": "small", "ettin": "large",
            "giant": "large"}.get(race, "normal")
    # Each race keeps what shows through its wrappings: its build, its ears,
    # its beard, its hat, and the tint of its bandages.
    wraps = {"kobold": "sand", "gnome": "khaki", "dwarf": "bone", "orc": "ash", "elf": "paper",
             "human": "bone", "ettin": "stone", "giant": "sand"}[race]
    extras = {"ettin": {"twohead"}, "gnome": {"cone"}, "kobold": {"tail"}}.get(race, set())
    return R(size=size, head="orc" if race == "orc" else "wrapped", face=wraps, top=wraps,
             bottom=wraps, feet=wraps, skin=wraps, hair_style="none", hair=wraps,
             eyes="red" if race in ("giant", "ettin", "orc") else "dark",
             ears="pointed" if race in ("elf", "kobold") else None, beard=race == "dwarf",
             outfit={"cloak": "mummy wrapping"}, extras=extras)


def nagas(mon, c):
    hue = {"red": "red", "black": "black", "golden": "gold", "guardian": "green"}[mon.name.split()[0]]
    small = "hatchling" in mon.name
    return P("naga", hue, accent="sand" if hue != "gold" else "orange",
             skin={"red": "skin", "black": "ash", "gold": "gold", "green": "lime"}[hue],
             hair="black", scale=0.75 if small else 1.0,
             features=["crown"] if mon.name == "golden naga" else [])


def ogres(mon, c):
    n = mon.name
    return R(size="large", face="clay", skin="clay", bare=True, top="clay", bottom="leather",
             hair="black", hair_style="wild", eyes="red" if n != "ogre" else "pale",
             extras={"crown"} if n == "ogre tyrant" else ({"fur"} if n == "ogre leader" else set()),
             outfit={"ogre": {"weapon": "club"},
                     "ogre leader": {"weapon": "axe", "helmet": "iron cap"},
                     "ogre tyrant": {"weapon": "two-handed axe", "cloak": "dark cloak"}}[n])


def puddings(mon, c):
    return P("pudding", {"CLR_GRAY": "steel"}.get(mon.color, c), accent="white" if c != "white" else "steel",
             scale=1.0)


def quantmechs(mon, c):
    if mon.name == "genetic engineer":
        return R(top="green", bottom="green", hair="gold", hair_style="bun",
                 outfit={"cloak": "apron", "gloves": "gloves"}, extras={"badge"})
    return R(top="white", bottom=c, hair="black", outfit={"cloak": "apron"},
             extras={"goggles"})


def rustmonsters(mon, c):
    return P("rust monster", c, accent="sand" if mon.name == "rust monster" else "violet")


def snakes(mon, c):
    n = mon.name
    feats = {"cobra": ["hood"], "pit viper": ["stripes"]}.get(n, [])
    accent = "gold" if n == "pit viper" else ("sand" if c != "sand" else "leather")
    if n == "pit viper":
        c = "teal"
    return P("snake", c, accent=accent, scale=1.0 if n == "cobra" else _scale(mon, 1),
             features=feats)


def trolls(mon, c):
    skin = {"troll": "moss", "ice troll": "ice", "rock troll": "stone", "water troll": "teal",
            "Olog-hai": "ash"}[mon.name]
    return R(size="large", head="orc", face=skin, skin=skin, bare=True, top=skin,
             bottom="leather", hair=c, hair_style="wild", eyes="red",
             outfit={"weapon": "club" if mon.name != "Olog-hai" else "two-handed sword"})


def umber(mon, c):
    return R(size="large", head="insect", face="rust", skin="rust", bare=True, top="rust",
             bottom="rust", eyes="pale", hair_style="none")


def vampires(mon, c):
    return R(face="ash", top="black", bottom="black", hair="black", eyes="red",
             extras={"crown"}, outfit={"cloak": "dark cloak", "weapon": "long sword"},
             note="Vlad: crowned vampire in a black cloak")


def wraiths(mon, c):
    n = mon.name
    if n == "barrow wight":
        return R(head="skull", face="ash", top="steel", bottom="steel", eyes="red",
                 outfit={"weapon": "long sword", "helmet": "iron cap"})
    return R(head="hood", hair="black" if n == "wraith" else "magenta", top="black",
             bottom="black", hover=True, eyes="red", extras={"crown"} if n == "Nazgul" else set(),
             outfit={"weapon": "long sword"} if n == "Nazgul" else {})


def xorns(mon, c):
    return P("xorn", "rust", accent="sand")


def yetis(mon, c):
    n = mon.name
    fur = {"monkey": "steel", "ape": "rust", "owlbear": "rust", "yeti": "white",
           "carnivorous ape": "black", "sasquatch": "steel"}[n]
    size = "small" if n == "monkey" else ("large" if n in ("yeti", "sasquatch", "owlbear") else "normal")
    head = "bird" if n == "owlbear" else "beast"
    return R(size=size, head=head, hair=fur, face="sand" if n != "carnivorous ape" else "ash",
             skin=fur, bare=True, top=fur, bottom=fur, feet=fur, accent="gold",
             extras={"tail"} if n == "monkey" else set(), extra=fur)


def zombies(mon, c):
    race = mon.name.split()[0]
    size = {"kobold": "small", "gnome": "small", "dwarf": "small", "ettin": "large",
            "giant": "large"}.get(race, "normal")
    head = {"kobold": "snout", "orc": "orc"}.get(race, "human")
    extras = {"ettin": {"twohead"}, "gnome": {"rags", "cone"}, "kobold": {"rags", "tail"}}
    return R(size=size, head=head, face="rot", skin="rot", top=c, bottom="cloth", hair="cloth",
             hair_style="wild", eyes="red", ears="pointed" if race in ("elf", "orc") else None,
             beard=race == "dwarf", extras=extras.get(race, {"rags"}))


GOLEM = {"straw golem": "straw", "paper golem": "paper", "rope golem": "sand",
         "gold golem": "gold", "leather golem": "leather", "wood golem": "wood",
         "flesh golem": "flesh", "clay golem": "clay", "stone golem": "stone",
         "glass golem": "glass", "iron golem": "iron"}


def golems(mon, c):
    m = GOLEM[mon.name]
    big = mon.name in ("clay golem", "stone golem", "glass golem", "iron golem")
    feats = {"straw golem": {"straws"}, "rope golem": {"ropes"}, "paper golem": {"runes"},
             "flesh golem": {"stitches"}, "stone golem": {"runes", "cone"},
             "iron golem": {"spikes"}, "wood golem": {"flower", "horns"}}.get(mon.name, set())
    return R(size="large" if big else ("small" if mon.name == "rope golem" else "normal"),
             head="blank", face=m, skin=m, bare=True, top=m,
             bottom=m, feet=m, hair_style="none", eyes="dark" if m != "iron" else "red",
             extras=feats | ({"chains", "stitches"} if mon.name == "leather golem" else set()),
             outfit={"weapon": "club"} if mon.name == "wood golem" else {})


def eels(mon, c):
    n = mon.name
    if n == "jellyfish":
        return P("jellyfish", "blue", accent="glass")
    if n == "kraken":
        return P("octopus", "red", accent="ember")
    if n in ("piranha", "shark"):
        return P("fish", c, accent="white", scale=0.75 if n == "piranha" else 1.0,
                 features=["fin", "teeth"] if n == "shark" else ["teeth"])
    if "electric" in n:
        return P("eel", "gold", accent="blue", features=["sparks"])
    return P("eel", c, accent="gold", features=["fin"])


def lizards(mon, c):
    n = mon.name
    if "crocodile" in n:
        return P("crocodile", "moss" if n == "crocodile" else "green", accent="sand",
                 scale=0.8 if "baby" in n else 1.0)
    feats = []
    if n == "salamander":
        feats = ["flames"]
    if n == "chameleon":
        feats = ["chameleon"]
    scale = {"newt": 0.62, "gecko": 0.7, "iguana": 0.85}.get(n, 0.95)
    return P("lizard", c if n != "lizard" else "green", accent="sand" if c != "sand" else "gold",
             scale=scale, features=feats)


def worm_tail(mon, c):
    return P("worm tail", "rust", accent="red")


def ghosts(mon, c):
    return R(head="hood", hair="white", top="white", bottom="white", hover=True, eyes="dark")


DEMONS = {
    "water demon": dict(face="blue", skin="blue", top="blue", bottom="blue", bare=True,
                        extras={"horns", "fins"}, extra="ice", hair_style="none", eyes="red"),
    "amorous demon": dict(face="skin", top="red", bottom="black", hair="black", hair_style="long",
                          extras={"batwings", "horns", "tail"}, wing="red", extra="red"),
    "horned devil": dict(face="rust", skin="rust", bare=True, top="rust", bottom="rust",
                         hair_style="none", extras={"horns", "tail"}, extra="bone", eyes="red",
                         outfit={"weapon": "trident"}),
    "erinys": dict(face="skin", top="red", bottom="red", robe=True, hair="black",
                   hair_style="long", extras={"wings"}, wing="night", eyes="red",
                   outfit={"weapon": "long sword"}),
    "barbed devil": dict(face="red", skin="red", bare=True, top="red", bottom="red",
                         hair_style="none", extras={"horns", "spikes", "tail"}, extra="bone",
                         eyes="pale"),
    "vrock": dict(head="bird", face="red", skin="red", bare=True, top="red", bottom="red",
                  hair_style="none", accent="bone", extras={"wings"}, wing="red"),
    "hezrou": dict(size="large", head="beast", hair="red", face="ember", skin="red", bare=True,
                   top="red", bottom="red", feet="red", eyes="red"),
    "bone devil": dict(head="skull", face="bone", skin="bone", bare=True, top="bone",
                       bottom="steel", extras={"tail", "spikes"}, extra="bone", eyes="red"),
    "ice devil": dict(head="insect", face="white", skin="white", bare=True, top="white",
                      bottom="white", hair_style="none", extras={"tail", "spikes"}, extra="ice",
                      eyes="pale"),
    "nalfeshnee": dict(size="large", head="snout", face="red", skin="red", bare=True, top="red",
                       bottom="red", hair_style="none", extras={"batwings", "horns"}, wing="red",
                       eyes="red", extra="bone"),
    "pit fiend": dict(size="large", face="magenta", skin="magenta", bare=True, top="magenta",
                      bottom="black", hair_style="none", extras={"batwings", "horns", "tail"},
                      wing="night", extra="magenta", eyes="red", outfit={"weapon": "mace"}),
    "sandestin": dict(face="steel", skin="steel", top="steel", bottom="steel", hair="steel",
                      eyes="dark", extras={"shimmer"}),
    "balrog": dict(size="large", face="red", skin="red", bare=True, top="red", bottom="red",
                   hair="fire", hair_style="wild", extras={"batwings", "horns", "flames"},
                   wing="night", extra="bone", eyes="pale", outfit={"weapon": "whip"}),
    "mail daemon": dict(face="blue", skin="blue", top="blue", bottom="blue", hair_style="none",
                        extras={"horns", "wings", "mailbag"}, wing="blue", extra="bone",
                        eyes="red"),
    "djinni": dict(face="gold", skin="gold", top="gold", bottom="gold", bare=True, hover=True,
                   hair_style="none", extras={"turban"}, extra="white", eyes="pale",
                   outfit={"weapon": "curved sword"}),
    "Minion of Huhetotl": dict(size="large", face="red", skin="red", bare=True, top="red",
                               bottom="black", hair_style="none", eyes="pale",
                               extras={"horns", "batwings", "tail", "crown"}, wing="night",
                               extra="bone", outfit={"weapon": "two-handed axe"}),
    "Nalzok": dict(size="large", face="red", skin="red", bare=True, top="red", bottom="black",
                   hair="black", hair_style="wild", eyes="red",
                   extras={"horns", "batwings", "crown", "flames"}, wing="night", extra="bone",
                   outfit={"weapon": "two-handed sword"}),
    # The major demons, each a figure of its own
    "Yeenoghu": dict(size="large", head="snout", face="sand", skin="sand", bare=True, top="sand",
                     bottom="leather", hair="rust", hair_style="wild", eyes="red",
                     extras={"crown", "fur"}, outfit={"weapon": "flail"}),
    "Orcus": dict(size="large", face="black", skin="black", bare=True, top="black",
                  bottom="black", hair_style="none", eyes="red", extra="bone",
                  extras={"ramhorns", "batwings", "crown", "tail"}, wing="night",
                  outfit={"weapon": "wand"}),
    "Dispater": dict(face="skin", top="red", bottom="black", hair="black", eyes="red",
                     extras={"horns", "crown"}, extra="bone",
                     outfit={"body": "plate", "weapon": "staff", "cloak": "dark cloak"}),
    "Baalzebub": dict(head="insect", face="black", skin="black", top="gold", bottom="black",
                      eyes="red", extras={"wings", "crown"}, wing="glass",
                      outfit={"weapon": "staff"}),
    "Asmodeus": dict(face="red", skin="red", top="black", bottom="black", robe=True,
                     hair="black", beard=True, eyes="pale", extras={"horns", "crown"},
                     extra="bone", outfit={"weapon": "staff", "cloak": "dark cloak"}),
    "Demogorgon": dict(size="large", head="beast", hair="teal", face="green", skin="teal",
                       bare=True, top="teal", bottom="teal", eyes="red",
                       extras={"twohead", "tail", "tentacles", "crown"}, extra="teal"),
    # The Riders
    "Death": dict(head="skull", face="bone", top="black", bottom="black", robe=True, hover=True,
                  eyes="red", outfit={"weapon": "scythe", "cloak": "dark cloak"},
                  extras={"cowl"}, hair="black"),
    "Pestilence": dict(head="hood", hair="green", top="green", bottom="moss", robe=True,
                       hover=True, eyes="red", outfit={"weapon": "flail"}, extras={"flies"}),
    "Famine": dict(skin="ash", face="ash", hair="white", hair_style="wild", top="sand",
                   bottom="sand", robe=True, hover=True, eyes="pale",
                   extras={"scales", "rags"}),
}


def demons(mon, c):
    n = mon.name
    if n == "Juiblex":
        return P("pudding", "lime", accent="green", features=["eyes", "crown"], scale=1.0,
                 note="Juiblex: a crowned slime with many eyes")
    if n == "Geryon":
        return P("naga", "rust", accent="sand", skin="skin", hair="black",
                 features=["wings", "horns"], note="Geryon: a winged serpent-man")
    if n == "marilith":
        return P("naga", "red", accent="sand", skin="red", hair="black",
                 features=["arms"], note="marilith: many-armed serpent")
    look = DEMONS.get(n)
    if look is None:
        raise SystemExit("no demon design for %s" % n)
    return R(note=n, **look)


def humans(mon, c):
    n = mon.name
    if n in HUMANS:
        return R(**HUMANS[n])
    from .heroes import quest_look
    look = quest_look(n)
    if look is not None:
        return Design("rig", look=look, note=n)
    raise SystemExit("no human design for %s" % n)


CLASSES = {
    "S_ANT": ants, "S_BLOB": blobs, "S_COCKATRICE": cockatrices, "S_DOG": dogs, "S_EYE": eyes,
    "S_FELINE": felines, "S_GREMLIN": gremlins, "S_HUMANOID": humanoids, "S_IMP": imps,
    "S_JELLY": jellies, "S_KOBOLD": kobolds, "S_LEPRECHAUN": leprechauns, "S_MIMIC": mimics,
    "S_NYMPH": nymphs, "S_ORC": orcs, "S_PIERCER": piercers, "S_QUADRUPED": quadrupeds,
    "S_RODENT": rodents, "S_SPIDER": spiders, "S_TRAPPER": trappers, "S_UNICORN": unicorns,
    "S_VORTEX": vortices, "S_WORM": worms, "S_XAN": xans, "S_LIGHT": lights, "S_ZRUTY": zruty,
    "S_ANGEL": angels, "S_BAT": bats, "S_CENTAUR": centaurs, "S_DRAGON": dragons,
    "S_ELEMENTAL": elementals, "S_FUNGUS": fungi, "S_GNOME": gnomes, "S_GIANT": giants,
    "S_JABBERWOCK": jabberwocks, "S_KOP": kops, "S_LICH": liches, "S_MUMMY": mummies,
    "S_NAGA": nagas, "S_OGRE": ogres, "S_PUDDING": puddings, "S_QUANTMECH": quantmechs,
    "S_RUSTMONST": rustmonsters, "S_SNAKE": snakes, "S_TROLL": trolls, "S_UMBER": umber,
    "S_VAMPIRE": vampires, "S_WRAITH": wraiths, "S_XORN": xorns, "S_YETI": yetis,
    "S_ZOMBIE": zombies, "S_GOLEM": golems, "S_HUMAN": humans, "S_GHOST": ghosts,
    "S_DEMON": demons, "S_EEL": eels, "S_LIZARD": lizards, "S_WORM_TAIL": worm_tail,
}

# Monsters drawn one by one where the class template does not carry them.
SPECIAL = {
    "soldier ant": lambda mon: P("soldier ant", "blue", accent="black", note="soldier ant"),
    "newt": lambda mon: P("newt", "gold", accent="orange", note="newt"),
    "jackal": lambda mon: P("jackal", "rust", accent="sand", note="jackal"),
    "Cerberus": lambda mon: P("dog", "red", accent="black", features=["threeheads", "flames"],
                              note="Cerberus: three heads"),
    "sewer rat": lambda mon: P("rodent", "rust", accent="sand", scale=0.78, features=["tail"]),
}
