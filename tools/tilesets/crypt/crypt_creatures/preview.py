"""The creatures' previews in docs/images, written by `crypt_tiles.py preview`:

    crypt_bestiary.png   one monster of each body plan and the signature
                         monsters, each with its idle, walk, attack, hurt
                         and death frames
    crypt_heroes.png     every role, male then female, every frame
    crypt_paperdoll.png  every role's paperdoll body, bare and in four
                         outfits, composed as the client composes them
"""

import os

from .creatures import COUNTS
from .heroes import ROLES

# One monster of each body plan, and the signature monsters.
SHOWCASE = ["newt", "jackal", "sewer rat", "grid bug", "lichen", "floating eye", "acid blob",
            "kobold", "gnome", "gnome ruler", "dwarf", "hobbit", "hill orc", "soldier ant",
            "killer bee", "giant spider", "cobra", "red naga", "pony", "mumak", "warg",
            "baby red dragon", "red dragon", "Chromatic Dragon", "lich", "arch-lich", "Death",
            "Pestilence", "Famine", "Orcus", "Demogorgon", "Juiblex", "Asmodeus", "balrog",
            "fire vortex", "energy vortex", "xorn", "kraken", "Medusa", "Wizard of Yendor"]

OUTFITS = [
    {},
    {"helmet": "closed helm", "body": "plate", "shield": "large kite", "weapon": "long sword",
     "gloves": "gauntlets", "boots": "iron shoes"},
    {"cloak": "violet cloak", "helmet": "cornuthaum", "weapon": "staff"},
    {"body": "red dragon scales", "cloak": "dark cloak", "weapon": "two-handed axe",
     "boots": "high boots"},
    {"shirt": "Hawaiian shirt", "helmet": "fedora", "weapon": "whip"},
]


def compose(m, pic, Img, hero, outfit, frame):
    """Frame `frame` of hero key `hero` dressed in `outfit` ({slot: family}),
    composed the way the client does (docs/GAME_UI.md, Paperdoll)."""
    pd = m["paperdoll"]
    two_handed = outfit.get("weapon") in pd.get("two_handed", [])
    sets = []
    for layer in pd["order"]:
        if layer == "base":
            sets.append(pd["bodies"][hero])
        elif layer == "cloak_back":
            fam = outfit.get("cloak")
            if fam in pd["layers"].get("cloak_back", {}):
                sets.append(pd["layers"]["cloak_back"][fam])
        elif layer in outfit:
            if layer == "shirt" and ("body" in outfit or "cloak" in outfit):
                continue
            if layer == "shield" and two_handed:
                continue
            sets.append(pd["layers"][layer][outfit[layer]])
    out = Img(32, 32)
    for s in sets:
        n = 0
        for action, count in COUNTS:
            if frame < n + count:
                out = out.over(pic(s[action][frame - n]))
                break
            n += count
    return out


def write(m, pic, Img, write_png, docs, floor):
    import dawnlike
    names = {k.rsplit(",", 1)[0]: k for k, _n, s, _c in dawnlike.nethack_tiles()
             if s == "monsters" and k.endswith(",male")}

    def strip(key):
        cells = [m["tiles"][key]] + m["frames"].get(key, [])
        for a in ("walk", "attack", "hurt", "death"):
            cells += m["actions"].get(key, {}).get(a, [])
        return [floor.over(pic(c)) for c in cells]

    def sheet(name, rows):
        cols = max(len(r) for r in rows)
        w, h = cols * 34, len(rows) * 34
        canvas = Img(w, h, [0x1A1016FF] * (w * h))
        for y, row in enumerate(rows):
            for x, img in enumerate(row):
                canvas = canvas.over(img, x * 34 + 1, y * 34 + 1)
        write_png(os.path.join(docs, name), canvas.w, canvas.h, canvas.px)

    sheet("crypt_bestiary.png", [strip(names[n]) for n in SHOWCASE])
    sheet("crypt_heroes.png", [strip("%s,male" % r) + strip("%s,female" % r) for r in ROLES])
    sheet("crypt_paperdoll.png", [[floor.over(compose(m, pic, Img, "%s,%s" % (r, g), o, 0))
                                   for g in ("male", "female") for o in OUTFITS] for r in ROLES])
    return ["crypt_bestiary.png", "crypt_heroes.png", "crypt_paperdoll.png"]
