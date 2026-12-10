"""Rings, amulets, potions, scrolls, spellbooks and wands: the appearance
families, each one shape varied only by its appearance word.

  rings       a band in the ring's material and build; a gem word sets a
              stone of its own colour and cut in it
  amulets     a chain and a pendant of the shape the word names, each in
              its own stone
  potions     a flask of one of four shapes; the word gives the liquid's
              colour and its look (swirly, bubbly, smoky, cloudy, fizzy,
              effervescent, milky, murky, clear)
  scrolls     a rolled parchment; the label's letters are written on it
              as marks, so every label reads differently; "stamped" is a
              sealed letter and "unlabeled" a blank sheet
  spellbooks  a closed book; colour words colour the cover, other words
              give it its surface (ragged, mottled, plaid, checkered...);
              each takes a binding (bands, corners, a strap, a frame)
  wands       a rod in the wand's material, or of the shape its word
              names, with a surface and a tip of its own

Rings, amulets, potions, spellbooks and wands are shuffled in every game,
so each appearance differs from the rest of its family in more than a
shade: tools/test_lantern_objects.py holds every pair to a count of
pixels a player can tell apart at 1x.

Nothing here sees what the object really is, so two objects NetHack shows
alike can only be drawn alike, and an unidentified one gives nothing away.
"""

from items import bright_spot, bubbles, glint, hold_for, lay, pair, polished, stacked
from kit import LEGEND, Mat
from palette import c, span
from shapes import disc, ellipse, polygon, rect
from sprite import Sprite
from wares import COLOURS, grid, look, place, seed


def _lv(name, level):
    n = span(name)
    return c(name, max(0, min(n - 1, level)))


# --- rings ------------------------------------------------------------------------------

# Each ring word: its band (ramp, level, thickness, surface) and its stone
# (ramp, level, cut, marking) or None. Rings are shuffled in every game, so
# no two differ only by a shade: each differs from every other in its
# band's metal or build, or in its stone's colour and cut.
RINGS = {
    "wooden": (("umber", 3, "thick", "grain"), None),
    "granite": (("stone", 3, "thick", "speckle"), None),
    "clay": (("saffron", 2, "thick", "dents"), None),
    "coral": (("crimson", 4, "thick", "knobs"), None),
    "ivory": (("linen", 4, "thick", None), None),
    "jade": (("forest", 3, "thick", "notch"), None),
    "bronze": (("brass", 2, "mid", "signet"), None),
    "iron": (("stone", 2, "thin", None), None),
    "steel": (("azure", 2, "mid", "ridge"), None),
    "silver": (("steel", 4, "mid", "glint"), None),
    "gold": (("brass", 3, "mid", "glint"), None),
    "brass": (("brass", 2, "mid", "grooves"), None),
    "copper": (("saffron", 2, "mid", "verdigris"), None),
    "twisted": (("stone", 4, "mid", "twist"), None),
    "wire": (("steel", 3, "thin", "coil"), None),
    "shiny": (("azure", 4, "mid", "rays"), None),
    "engagement": (("brass", 4, "thin", None), ("white", 0, "solitaire", None)),
    "ruby": (("brass", 3, "mid", None), ("crimson", 3, "square", None)),
    "sapphire": (("steel", 4, "mid", None), ("azure", 2, "round", None)),
    "emerald": (("brass", 3, "mid", None), ("forest", 3, "oblong", None)),
    "agate": (("steel", 4, "mid", None), ("saffron", 3, "oval", "stripes")),
    "topaz": (("steel", 4, "mid", None), ("brass", 4, "marquise", None)),
    "tiger eye": (("brass", 3, "mid", None), ("umber", 3, "dome", "eye")),
    "black onyx": (("steel", 4, "mid", None), ("ash", 1, "flat", "line")),
    "moonstone": (("steel", 4, "mid", None), ("azure", 5, "dome", "glow")),
    "opal": (("brass", 3, "mid", None), ("flesh", 4, "round", "flecks")),
    "pearl": (("brass", 4, "thin", None), ("linen", 5, "sphere", None)),
    "diamond": (("steel", 5, "mid", None), ("white", 0, "big", "rays")),
}

THICK = {"thin": 2.0, "mid": 3.0, "thick": 4.2}
RCX, RCY, RRX, RRY = 16.0, 19.0, 11.0, 6.5


def ring_map(word):
    """(material map, mats) of a ring: the band seen from above at a
    slant, its surface, and the stone set at the far side."""
    (br, bl, thick, surface), stone = RINGS[word]
    m = Mat()
    t = THICK[thick]
    outer = ellipse(RCX, RCY, RRX, RRY)
    inner = ellipse(RCX, RCY, RRX - t, max(1.0, RRY - t * 0.7))
    band = outer - inner
    pts = sorted(band)
    for x, y in pts:
        far = y + 0.5 < RCY and (x, y + 1) in inner
        m.set(x, y, ("band", -1 if far else 0))
    mats = {"band": (br, bl), "fleck": ("forest", 3)}
    top = int(RCY - RRY)

    def mark(x, y, v):
        if (x, y) in band:
            m.set(x, y, v)
    if surface == "grain":
        for x, y in pts:
            if (x + 2 * y) % 5 == 0:
                mark(x, y, ("band", -2))
    elif surface == "speckle":
        mats["fleck"] = ("linen", 5)
        for x, y in pts:
            if (x * 7 + y * 3) % 5 == 0:
                mark(x, y, ("fleck", 0) if (x + y) % 2 else ("band", -2))
    elif surface == "dents":
        for x, y in pts:
            if (x * 5 + y * 11) % 9 == 0:
                mark(x, y, ("band", -2))
    elif surface == "knobs":
        for x in range(int(RCX - RRX) + 2, int(RCX + RRX) - 1, 3):
            for y in (top, top + 1):
                m.set(x, y - 1, ("band", 1))
            for y in range(int(RCY + RRY) - 2, int(RCY + RRY)):
                mark(x, y, ("band", -2))
    elif surface == "notch":
        for x, y in pts:
            if x in (8, 13, 19, 24):
                mark(x, y, ("band", -2))
    elif surface == "signet":
        for y in range(top - 3, top + 3):
            for x in range(11, 22):
                edge = x in (11, 21) or y in (top - 3, top + 2)
                m.set(x, y, ("band", -1 if edge else 1))
        for x, y in ((16, top - 1), (15, top), (17, top), (16, top + 1)):
            m.set(x, y, ("band", -2))
    elif surface == "ridge":
        for x, y in pts:
            k = (x + 0.5 - RCX) / RRX
            if abs(((y + 0.5 - RCY) / RRY) ** 2 + k * k - 0.8) < 0.1:
                m.set(x, y, ("white", 0) if x < RCX else ("band", 2))
    elif surface == "glint":
        for x, y in ((7, 17), (7, 16), (8, 15)):
            mark(x, y, ("white", 0))
    elif surface == "grooves":
        for x, y in pts:
            if x % 3 == 0:
                mark(x, y, ("band", -2))
    elif surface == "verdigris":
        for x, y in pts:
            if (x * 3 + y * 5) % 7 == 0:
                mark(x, y, ("fleck", 0))
    elif surface == "twist":
        for x, y in pts:
            if (x + y) % 3 == 0:
                mark(x, y, ("band", -2))
            elif (x + y) % 3 == 1:
                mark(x, y, ("band", 2))
    elif surface == "coil":
        for x, y in pts:
            if x % 2 == 0:
                mark(x, y, ("band", 2))
    elif surface == "rays":
        for x, y in ((3, 12), (4, 13), (28, 12), (27, 13), (16, top - 4), (16, top - 3), (5, 25), (27, 25)):
            m.set(x, y, ("white", 0))
    if stone:
        _stone(m, mats, *stone)
    return m, mats


def _stone(m, mats, ramp_name, lv, cut, mark):
    cx, top = 16, int(RCY - RRY) - 5
    shapes_ = {
        "square": rect(13, top + 1, 20, top + 7),
        "round": disc(16.5, top + 4, 3.6),
        "oblong": rect(11, top + 2, 22, top + 7),
        "oval": ellipse(16.5, top + 4, 5, 3.2),
        "marquise": polygon([(16.5, top - 1), (20.5, top + 4), (16.5, top + 9), (12.5, top + 4)]),
        "dome": ellipse(16.5, top + 5, 5, 3.6),
        "flat": rect(12, top + 2, 21, top + 7),
        "sphere": disc(16.5, top + 4, 4),
        "big": polygon([(12, top), (21, top), (23, top + 3), (16.5, top + 10), (10, top + 3)]),
        "solitaire": polygon([(14, top), (19, top), (20.5, top + 2), (16.5, top + 6), (12.5, top + 2)]),
    }
    shape = shapes_[cut]
    # the setting: claws of the band's metal under the stone
    ys = [y for _, y in shape]
    xs = [x for x, _ in shape]
    for x in (min(xs), max(xs)):
        for y in range(max(ys) - 1, int(RCY - RRY) + 2):
            m.set(x, y, ("band", 1))
    for x, y in sorted(shape):
        m.set(x, y, ("gem", 0))
    mats["gem"] = (ramp_name, lv) if ramp_name != "white" else ("azure", 5)
    if cut in ("big", "square", "marquise", "solitaire"):
        mid = sorted(ys)[len(ys) // 2]
        for x, y in sorted(shape):
            if y == mid:
                m.set(x, y, ("gem", -1))
            elif y < mid and x < cx:
                m.set(x, y, ("gem", 1))
    if mark == "stripes":
        mats["fleck"] = ("linen", 5)
        for x, y in sorted(shape):
            if y % 2 == 0:
                m.set(x, y, ("fleck", 0))
    elif mark == "eye":
        mats["fleck"] = ("brass", 5)
        for x, y in sorted(shape):
            if y == top + 5:
                m.set(x, y, ("fleck", 0))
            elif y == top + 6:
                m.set(x, y, ("gem", -2))
    elif mark == "line":
        mats["fleck"] = ("steel", 4)
        for x in range(13, 21):
            m.set(x, top + 4, ("fleck", 0))
    elif mark == "glow":
        for x, y in ((16, top - 1), (10, top + 3), (23, top + 3), (16, top - 3)):
            m.set(x, y, ("white", 0))
    elif mark == "flecks":
        for (x, y), slot in zip(((15, top + 3), (17, top + 4), (16, top + 6), (14, top + 5)),
                                ("f1", "f2", "f3", "f4")):
            m.set(x, y, (slot, 0))
        mats.update({"f1": ("forest", 5), "f2": ("azure", 5), "f3": ("violet", 4), "f4": ("saffron", 5)})
    elif mark == "rays":
        for x, y in ((16, top - 3), (16, top - 4), (7, top + 1), (8, top + 2), (26, top + 1), (25, top + 2)):
            m.set(x, y, ("white", 0))
    if cut != "flat":
        m.set(min(xs) + 1, min(ys) + 1, ("white", 0))


def ring_laid(word, pose=0):
    """A ring on the tile; `pose` 1 rolled onto its edge, standing with
    its stone to one side (the variant), or None for a pose a ring has
    not got."""
    m, mats = ring_map(word)
    if pose == 1:
        m = m.rotated(False)
    elif pose:
        return None
    return lay(m, mats, ground=27)


def ring(word):
    return ring_laid(word).sprite


def ring_anim(word, pose=0):
    laid = ring_laid(word, pose)
    return glint(laid, ms=hold_for(word)) if laid else None


# --- amulets ----------------------------------------------------------------------------

def _chain(m, cx, bail):
    """A fine chain hanging in a loop from above to the pendant's bail."""
    left = [(cx - 7, 5), (cx - 8, 6), (cx - 8, 7), (cx - 7, 8), (cx - 6, 9), (cx - 5, 10), (cx - 4, 11),
            (cx - 3, 12), (cx - 2, 12), (cx - 1, bail)]
    for i, (x, y) in enumerate(left):
        m.set(x, y, ("chain", 1 if i % 2 else -1))
        m.set(2 * cx - x, y, ("chain", 0 if i % 2 else -1))
    for x in range(cx - 6, cx + 7):
        m.set(x, 4, ("chain", (1 if x < cx else 0) if x % 2 else -1))
    m.set(cx, bail, ("chain", 1))
    m.set(cx, bail + 1, ("chain", 0))


def pendant_mask(word, cx, cy):
    r = 6
    if word == "circular":
        return disc(cx, cy, r) - disc(cx, cy, 2.6)
    if word == "spherical":
        return disc(cx, cy, r)
    if word == "oval":
        return ellipse(cx, cy, 4.6, 7)
    if word == "triangular":
        return polygon([(cx, cy - 7), (cx + 7, cy + 6), (cx - 7, cy + 6)])
    if word == "pyramidal":
        return polygon([(cx, cy - 7), (cx + 7, cy + 4), (cx, cy + 7), (cx - 7, cy + 4)])
    if word == "square":
        return rect(int(cx) - 6, int(cy) - 6, int(cx) + 6, int(cy) + 6)
    if word == "concave":
        return disc(cx, cy, r) - disc(cx + 2.5, cy - 2.5, 3.5)
    if word == "hexagonal":
        return polygon([(cx - 3.5, cy - 6), (cx + 3.5, cy - 6), (cx + 7, cy), (cx + 3.5, cy + 6),
                        (cx - 3.5, cy + 6), (cx - 7, cy)])
    if word == "octagonal":
        return polygon([(cx - 2.5, cy - 6), (cx + 2.5, cy - 6), (cx + 6, cy - 2.5), (cx + 6, cy + 2.5),
                        (cx + 2.5, cy + 6), (cx - 2.5, cy + 6), (cx - 6, cy + 2.5), (cx - 6, cy - 2.5)])
    if word == "perforated":
        m = disc(cx, cy, r + 0.5)
        for dx, dy in ((-2, -2), (2, -2), (-2, 2), (2, 2), (0, 0), (-3, 0), (3, 0)):
            m.discard((int(cx) + dx, int(cy) + dy))
        return m
    if word == "cubical":
        return rect(int(cx) - 5, int(cy) - 5, int(cx) + 6, int(cy) + 6)
    return disc(cx, cy, r)


# Each pendant's material (ramp, level). Amulets are shuffled in every
# game, so shapes that read alike at 1x are also cut from different stone.
PENDANTS = {
    "circular": ("brass", 4), "spherical": ("azure", 4), "oval": ("crimson", 3), "triangular": ("forest", 4),
    "pyramidal": ("flesh", 4), "square": ("umber", 4), "concave": ("violet", 4), "hexagonal": ("saffron", 4),
    "octagonal": ("linen", 4), "perforated": ("umber", 2), "cubical": ("steel", 4),
}


def amulet_map(word):
    m = Mat()
    cx, cy = 16, 21
    _chain(m, cx, 13)
    mats = {"chain": ("brass", 3)}
    if word == "Amulet of Yendor":
        m.fill(disc(cx + 0.5, cy + 0.5, 7), "pendant")
        m.fill(disc(cx + 0.5, cy + 0.5, 3.4), "gem")
        m.set(cx - 1, cy - 2, ("white", 0))
        mats.update({"pendant": ("brass", 4), "gem": ("violet", 3)})
        return m, mats
    mask = pendant_mask(word, cx + 0.5, cy + 0.5)
    m.fill(mask, "pendant")
    mats["pendant"] = PENDANTS.get(word, ("linen", 4))
    xs = [p[0] for p in mask]
    ys = [p[1] for p in mask]
    if word == "cubical":
        for x in range(cx - 5, cx + 6):
            m.set(x, cy - 5, ("pendant", 2))
        for y in range(cy - 5, cy + 6):
            m.set(cx + 5, y, ("pendant", -2))
        m.set(cx, cy, ("pendant", -1))
    if word == "pyramidal":
        for y in range(cy - 7, cy + 7):
            if (cx, y) in mask:
                m.set(cx, y, ("pendant", -2))
    if word in ("spherical", "oval", "octagonal", "hexagonal", "square", "triangular"):
        m.set(min(xs) + 2, min(ys) + 2, ("white", 0))
        m.set(min(xs) + 3, min(ys) + 2, ("white", 0))
    return m, mats


def _coil(m, cx, cy):
    """A chain gathered in a coil beside the pendant at (cx, cy), and the
    run of it to the pendant's bail."""
    i = 0
    for ex, ey, rx, ry in ((cx - 8.5, cy - 4.5, 6.5, 4), (cx - 7.5, cy - 5.5, 4, 2.2)):
        ring_ = ellipse(ex, ey, rx, ry) - ellipse(ex, ey, rx - 1.2, ry - 1.2)
        for x, y in sorted(ring_):
            i += 1
            m.set(x, y, ("chain", (1 if y < ey else -1) if i % 2 else 0))
    for k, (x, y) in enumerate(((cx - 3, cy - 4), (cx - 2, cy - 5), (cx - 1, cy - 6), (cx, cy - 7))):
        m.set(x, y, ("chain", 1 if k % 2 else -1))


def _trail(m, bx, by):
    """A chain run out straight from the bail at (bx, by), up and to the
    right in a slack wave."""
    import math
    for i in range(0, 34):
        t = i / 2.0
        x = bx + t * 0.9
        y = by - t * 0.55 + math.sin(t / 2.2) * 1.6
        m.set(int(round(x)), int(round(y)), ("chain", (1 if i % 4 < 2 else -1)))


def amulet_laid(word, pose=0):
    """An amulet on the tile; `pose` 1 with its chain run out straight
    to one side, 2 with its chain gathered in a coil beside the pendant (the
    variants)."""
    m, mats = amulet_map(word)
    if pose == 1:
        pend = Mat()
        for i, v in enumerate(m.cells):
            if v is not None and v[0] != "chain":
                pend.cells[i] = v
        m = Mat()
        _trail(m, 12, 14)
        m.paste(pend, -4, 0)
    elif pose == 2:
        pend = Mat()
        for i, v in enumerate(m.cells):
            if v is not None and v[0] != "chain":
                pend.cells[i] = v
        m = Mat()
        _coil(m, 20, 21)
        m.paste(pend, 4, 0)
    return lay(m, mats, ground=27)


def amulet(word):
    return amulet_laid(word).sprite


def amulet_anim(word, pose=0):
    laid = amulet_laid(word, pose)
    pend = [p for p in laid.cells("pendant")]
    return glint(laid, spot=bright_spot(laid.sprite, pend) if pend else None, ms=hold_for(word))


# --- potions ----------------------------------------------------------------------------

def _flask(shape):
    """A flask's (body, neck and lip, cork) masks in a 16 x 22 map."""
    if shape == "round":
        body = ellipse(8, 14.5, 7.5, 7)
        neck = rect(6, 3, 10, 9)
        lip = rect(5, 2, 11, 3)
        cork = rect(6, 0, 10, 2)
    elif shape == "vial":
        body = rect(4, 6, 12, 18) | ellipse(8, 17.5, 4, 3.5)
        neck = rect(6, 3, 10, 6)
        lip = rect(5, 2, 11, 3)
        cork = rect(6, 0, 10, 2)
    elif shape == "jar":
        body = ellipse(8, 14.5, 7.5, 6.5) | rect(1, 11, 15, 16)
        neck = rect(3, 5, 13, 8)
        lip = rect(2, 4, 14, 5)
        cork = rect(3, 2, 13, 4)
    else:   # cone
        body = polygon([(5.5, 7), (10.5, 7), (15.5, 21), (0.5, 21)])
        neck = rect(6, 3, 10, 8)
        lip = rect(5, 2, 11, 3)
        cork = rect(6, 0, 10, 2)
    return body, neck | lip, cork


# How full each flask is: the liquid's top row.
SURFACE = {"round": 11, "vial": 9, "jar": 10, "cone": 12}

# Each word's flask. Potions are shuffled in every game, so colours that
# sit close in the palette take different flasks.
POTION_FLASK = {
    "dark green": "vial", "black": "jar", "dark": "cone", "murky": "round",
    "pink": "vial", "yellow": "jar", "golden": "round",
    "puce": "cone", "brown": "jar", "purple-red": "vial", "fizzy": "round",
    "ruby": "round", "emerald": "cone", "bubbly": "round",
    "milky": "jar", "cloudy": "round", "smoky": "vial",
    "cyan": "jar", "sky blue": "cone", "brilliant blue": "vial",
    "magenta": "jar", "swirly": "round", "orange": "cone",
    "effervescent": "vial", "white": "cone", "clear": "round",
}

# The liquid per word: (ramp, base level); "clear" has none.
POTION_LIQUID = {
    "ruby": ("crimson", 3), "pink": ("flesh", 4), "orange": ("saffron", 3), "yellow": ("brass", 4),
    "emerald": ("forest", 3), "dark green": ("forest", 1), "cyan": ("water", 4), "sky blue": ("azure", 4),
    "brilliant blue": ("azure", 3), "magenta": ("violet", 4), "purple-red": ("crimson", 2),
    "puce": ("flesh", 1), "milky": ("linen", 5), "swirly": ("violet", 3), "bubbly": ("forest", 4),
    "smoky": ("ash", 4), "cloudy": ("linen", 4), "effervescent": ("saffron", 4), "black": ("ash", 1),
    "golden": ("brass", 3), "brown": ("umber", 3), "fizzy": ("crimson", 1), "dark": ("violet", 1),
    "white": ("linen", 5), "murky": ("forest", 2), "clear": None,
}

# The marks' colour per word.
FLECK = {"swirly": ("azure", 5), "bubbly": ("forest", 5), "cloudy": ("linen", 5), "milky": ("azure", 5),
         "dark": ("violet", 4), "purple-red": ("violet", 3), "puce": ("violet", 2)}

GLASS = {"glass": ("steel", 4), "air": ("steel", 2), "cork": ("umber", 3), "seal": ("crimson", 3),
         "smoke": ("linen", 3), "silt": ("umber", 1)}


def _marks(word, liquid, air):
    """{(x, y): (slot, step)} drawn over the liquid and the air above it:
    the word's look."""
    out = {}
    if not liquid:
        return out
    xs = sorted({x for x, _ in liquid})
    ys = sorted({y for _, y in liquid})
    x0, x1, y0, y1 = xs[0], xs[-1], ys[0], ys[-1]
    mx, my = (x0 + x1) // 2, (y0 + y1) // 2

    def put(pts, v):
        for p in pts:
            if p in liquid or p in air:
                out[p] = v
    if word == "swirly":
        put([(mx - 2, my), (mx - 2, my - 1), (mx - 1, my - 2), (mx, my - 2), (mx + 1, my - 1), (mx + 1, my),
             (mx, my + 1), (mx - 1, my + 1), (mx + 2, my + 2), (mx + 3, my + 1), (mx - 3, my + 2)], ("fleck", 0))
    elif word in ("bubbly", "fizzy", "effervescent"):
        pts = [(mx - 2, my + 1), (mx + 2, my), (mx, my - 1), (mx + 1, my + 3), (mx - 3, my - 1)]
        if word != "bubbly":
            pts += [(mx - 1, y0 - 1), (mx + 2, y0 - 2), (mx, y0 - 3)]
        if word == "effervescent":
            pts += [(mx - 2, my + 3), (mx + 3, my - 2), (mx + 1, y0 - 4)]
        for p in pts:
            if p in liquid or p in air:
                out[p] = ("white", 0) if word != "bubbly" else ("fleck", 0)
                q = (p[0] + 1, p[1])
                if word == "bubbly" and q in liquid:
                    out[q] = ("fleck", -1)
    elif word == "smoky":
        put([(x, y) for x, y in air if (x + 2 * y) % 4 == 0], ("smoke", 0))
    elif word == "cloudy":
        put([(x, y) for x, y in liquid if (x // 2 + y) % 3 == 0 and y < y1 - 1], ("fleck", 0))
    elif word == "murky":
        put([(x, y) for x, y in liquid if y >= y1 - 2 or (x * 3 + y) % 5 == 0], ("silt", 0))
    elif word == "milky":
        put([(mx - 2, my - 1), (mx - 1, my - 1), (mx, my), (mx + 1, my), (mx + 2, my - 1)], ("fleck", 0))
    elif word == "golden":
        put([(mx - 3, my), (mx + 1, my - 2), (mx + 3, my + 1), (mx - 1, my + 3), (mx, my)], ("white", 0))
    elif word in ("dark", "purple-red", "puce"):
        put([(mx - 2, my), (mx + 2, my + 1), (mx, my + 3), (mx + 1, my - 2), (mx - 3, my + 2)], ("fleck", 0))
    elif word == "brilliant blue":
        put([(mx + 1, my), (mx - 2, my + 2)], ("white", 0))
    return out


def _lying(pts):
    """Flask points (16 x 22, cork up) turned to lie on the flask's side,
    cork to the right: 22 x 16."""
    return {(21 - y, x) for x, y in pts}


def _refraction(liquid):
    """{(x, y): hand step} of the light bent through a flask's liquid: a
    lit streak a pixel in from its left wall, where the glass's curve
    gathers the light, and a caustic -- a bright pool -- on the bottom
    in from the right, where the focused light lands."""
    if len(liquid) < 6:
        return {}
    out = {}
    rows = {}
    for x, y in liquid:
        rows.setdefault(y, []).append(x)
    ys = sorted(rows)
    for y in ys[1:-1]:
        x0 = min(rows[y])
        if (x0 + 1, y) in liquid:
            out[(x0 + 1, y)] = 2
    bottom = ys[-1] if len(rows[ys[-1]]) >= 3 else ys[-2]
    xs = sorted(rows[bottom])
    for x in xs[len(xs) // 2:len(xs) // 2 + 2]:
        out[(x, bottom)] = 2
    return out


def potion_map(word, lying=False):
    """(material map, mats) of a potion: its flask by POTION_FLASK, the
    liquid by POTION_LIQUID, the marks by _marks(). `lying`: the flask on
    its side, the liquid settled along it."""
    shape = POTION_FLASK.get(word, "round")
    body, neck, cork = _flask(shape)
    m = Mat()
    ox, oy = 8, 6
    full = len({p for p in body if p[1] >= SURFACE[shape]})
    if lying:
        body, neck, cork = _lying(body), _lying(neck), _lying(cork)
        ox, oy = 5, 10
    inside = {p for p in body if all((p[0] + dx, p[1] + dy) in body for dx, dy in ((1, 0), (-1, 0), (0, 1)))}
    wall = body - inside
    surface = SURFACE[shape]
    if lying:
        # the same liquid, settled: the row whose depth holds about as much
        surface = min(range(0, 17), key=lambda r: abs(len([p for p in body if p[1] >= r]) - full))
    liquid = {p for p in inside if p[1] >= surface} if POTION_LIQUID.get(word) else set()
    air = inside - liquid
    for p in sorted(cork):
        m.set(p[0] + ox, p[1] + oy, ("seal" if shape == "jar" else "cork", 0))
    for p in sorted(neck | wall):
        m.set(p[0] + ox, p[1] + oy, ("glass", 0))
    for p in sorted(air):
        m.set(p[0] + ox, p[1] + oy, ("air", 0))
    for p in sorted(liquid):
        m.set(p[0] + ox, p[1] + oy, ("liquid", 1 if p[1] == surface else 0))
    for (x, y), step in _refraction(liquid).items():
        m.set(x + ox, y + oy, ("liquid", step))
    for (x, y), v in _marks(word, liquid, air).items():
        m.set(x + ox, y + oy, v)
    # the glass's glints: the bulb's lit shoulder and the neck
    if lying:
        top = min(y for _, y in inside)
        bx = min(x for x, y in inside if y == top) + 1
        for x, y in ((bx, top), (bx + 1, top), (bx + 2, top)):
            if (x, y) in inside:
                m.set(x + ox, y + oy, ("white", 0))
        nx, ny = 21 - 4, 6
    else:
        bx = min(x for x, y in body if y == surface + 1) + 1
        for x, y in ((bx, surface + 1), (bx, surface + 2), (bx + 1, surface)):
            if (x, y) in inside:
                m.set(x + ox, y + oy, ("white", 0))
        nx, ny = 6, 4
    m.set(nx + ox, ny + oy, ("white", 0))
    mats = dict(GLASS)
    mats["liquid"] = POTION_LIQUID.get(word) or ("steel", 1)
    if word == "clear":
        mats["air"] = ("azure", 3)
    mats["fleck"] = FLECK.get(word, ("linen", 5))
    return m, mats


def potion_laid(word, pose=0):
    """A potion laid on the tile; `pose` 0 upright, 1 lying on its side,
    2 two of it side by side (the variants)."""
    m, mats = potion_map(word, lying=pose == 1)
    laid = lay(m, mats)
    if pose == 2:
        return pair(laid)
    return laid


def potion(word):
    return potion_laid(word).sprite


def potion_anim(word, pose=0):
    """A potion with its bubble (a glint for the clear one)."""
    laid = potion_laid(word, pose)
    if word == "clear":
        return glint(laid, ms=hold_for(word))
    return bubbles(laid, "liquid", ms=hold_for(word))


# --- scrolls ----------------------------------------------------------------------------

def _letter_marks(ch):
    """A letter as a 2x3 mark: a stable pattern of its code."""
    n = (ord(ch) * 37 + 11) % 63 + 1
    return [(i % 2, i // 2) for i in range(6) if n >> i & 1]


SEALS = [("crimson", 3), ("violet", 3), ("azure", 3), ("forest", 3), ("brass", 3)]


def scroll_map(word):
    """(material map, mats) of a scroll: a sheet of parchment between two
    rolls, its label written on it as letter marks, and a wax seal."""
    m = Mat()
    x0, y0, w, h = 3, 9, 26, 15
    # the sheet, a little narrower than the rolls
    m.fill(rect(x0 + 4, y0 + 2, x0 + w - 4, y0 + h - 2), "paper")
    for y in range(y0 + 2, y0 + h - 2):
        m.set(x0 + 4, y, ("paper", 1))
    # the rolls at either end: cylinders seen side on
    for rx in (x0, x0 + w - 4):
        for y in range(y0, y0 + h):
            for x in range(rx, rx + 4):
                end = y in (y0, y0 + h - 1)
                m.set(x, y, ("roll", -1 if end else (1 if x == rx else 0)))
        m.set(rx + 1, y0 + 1, ("roll", 2))
    mats = {"paper": ("linen", 4), "roll": ("flesh", 4), "label": ("umber", 1), "seal": SEALS[0]}
    if word == "unlabeled":
        return m, mats
    letters = [ch for ch in word.upper() if ch.isalnum() or ch == " "]
    x, y = x0 + 6, y0 + 3
    for ch in letters:
        if ch == " ":
            x += 2
            continue
        if x > x0 + w - 8:
            x, y = x0 + 6, y + 4
        if y > y0 + h - 6:
            break
        for dx, dy in _letter_marks(ch):
            m.set(x + dx, y + dy, ("label", 0))
        x += 3
    mats["seal"] = SEALS[seed(word) % len(SEALS)]
    sx, sy = x0 + w - 8, y0 + h - 5
    for dx, dy in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (1, 2), (1, -1)):
        m.set(sx + dx, sy + dy, ("seal", 1 if dx + dy < 1 else 0))
    return m, mats


def scroll_laid(word, pose=0):
    """A scroll on the tile; `pose` 1 is the scroll lying the other way
    across the tile, 2 lying aslant (the variants)."""
    m, mats = scroll_map(word)
    if pose == 1:
        m = m.rotated(False)
    elif pose == 2:
        m = _aslant(m)
    return lay(m, mats)


def _aslant(m):
    """The map tipped: each column moved up a row every five columns."""
    out = Mat(m.w, m.h)
    for y in range(m.h):
        for x in range(m.w):
            v = m.cells[y * m.w + x]
            if v is not None:
                out.set(x, y - x // 5 + 3, v)
    return out


def scroll(word):
    return scroll_laid(word).sprite


ENVELOPE = [
    "pppppppppppppppppppp",
    "pPPqqppppppppppqqPPp",
    "pPPPPqqppppppqqPPPPp",
    "pPPPPPPqqppqqPPPPPPp",
    "pPPPPPPPPqqPPPPPPPPp",
    "pPPPPPPPPPPPPPPPPPPp",
    "pPPPPPPPPPPPPPPPPPPp",
    "pPPPPPPPPPPPPPPddPPp",
    "pPPPPPPPPPPPPPdDDdPp",
    "pPPPPPPPPPPPPPPddPPp",
    "pPPPPPPPPPPPPPPPPPPp",
    "qqqqqqqqqqqqqqqqqqqq",
]


def mail_map():
    m = Mat().paint(ENVELOPE, 6, 10, legend=dict(LEGEND, **{"p": ("paper", 0), "P": ("paper", 1),
                                                              "q": ("paper", -1), "d": ("seal", 0),
                                                              "D": ("seal", 1)}))
    return m, {"paper": ("linen", 4), "seal": ("crimson", 3)}


def mail(pose=0):
    """The stamped scroll, a sealed letter; `pose` 1 lying the other way
    across the tile, 2 two letters in a pile (the variants)."""
    m, mats = mail_map()
    if pose == 1:
        m = m.rotated(False)
    laid = lay(m, mats)
    return (stacked(laid) if pose == 2 else laid).sprite


# --- spellbooks -------------------------------------------------------------------------

BOOK_COLOURS = dict(COLOURS)
BOOK_COLOURS.update({
    "parchment": ("skin", 3), "vellum": ("skin", 2), "ragged": ("earth", 3), "dog eared": ("earth", 4),
    "mottled": ("moss", 2), "stained": ("earth", 3), "cloth": ("water", 2), "leathery": ("earth", 2),
    "velvet": ("blood", 1), "plaid": ("blood", 2), "wrinkled": ("skin", 2), "dusty": ("stone", 4),
    "glittering": ("magic", 2), "shining": ("water", 4), "dull": ("stone", 3), "thin": ("fire", 2),
    "thick": ("earth", 1), "checkered": ("stone", 5), "plain": ("stone", 5), "paperback": ("water", 3),
    "papyrus": ("gold", 2), "white": ("stone", 6), "pink": ("skin", 3), "red": ("blood", 2),
    "turquoise": ("water", 4), "cyan": ("water", 5), "light blue": ("water", 4),
    "bronze": ("earth", 4), "copper": ("fire", 2), "silver": ("stone", 5), "gold": ("gold", 3),
})
BOOK_COLOURS.update({"pink": ("blood", 3), "violet": ("magic", 1), "shining": ("fire", 4)})

# Each book's binding: 0 gilt bands, 1 corner fittings, 2 a clasped strap,
# 3 a gilt frame. Spellbooks are shuffled in every game, so books whose
# covers sit close in the palette take different bindings.
BINDINGS = {
    "parchment": 0, "pink": 2, "magenta": 1, "violet": 2, "yellow": 0, "gold": 3, "leathery": 2,
    "thick": 1, "silver": 3, "turquoise": 1, "shining": 0, "dog eared": 0, "light brown": 2,
    "vellum": 1, "wrinkled": 2, "purple": 1, "glittering": 2, "ragged": 1, "stained": 2,
    "dark brown": 3, "orange": 3, "light green": 2, "dark green": 1, "bronze": 3, "tan": 0,
}

EMBLEMS = [
    [(0, -2), (-1, -1), (0, -1), (1, -1), (-2, 0), (-1, 0), (1, 0), (2, 0), (-1, 1), (0, 1), (1, 1), (0, 2)],  # star
    [(0, -2), (-1, -1), (1, -1), (-2, 0), (2, 0), (-1, 1), (1, 1), (0, 2)],                                     # diamond
    [(0, -2), (0, -1), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (0, 1), (0, 2)],                               # cross
    [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)],                                     # ring
    [(-2, 0), (-1, -1), (0, -1), (1, -1), (2, 0), (-1, 1), (0, 1), (1, 1), (0, 0)],                             # eye
]


def book_map(word):
    """(material map, mats) of a closed spellbook seen from above at a
    slant: the cover and spine, the pages' edges below and to the right,
    the cover's colour and surface by its word, and an emblem and a
    binding (bands, corner fittings, a clasped strap, a frame)."""
    from items import kit_colour
    br, bl = kit_colour(*BOOK_COLOURS.get(word, ("magic", 2)))
    m = Mat()
    x0, y0, x1, y1 = 3, 4, 25, 23
    pages = 1 if word == "thin" else 3 if word == "thick" else 2
    for y in range(y0 + 2, y1 + pages):
        for k in range(pages):
            m.set(x1 + k, y, ("page", 0 if y % 2 else -1))
    for x in range(x0 + 2, x1 + pages):
        for k in range(pages):
            m.set(x, y1 + k, ("page", 0 if x % 2 else -1))
    m.fill(rect(x0, y0, x1, y1), "cover")
    for y in range(y0, y1):
        m.set(x0, y, ("cover", -1))
        m.set(x0 + 1, y, ("cover", 1))
        m.set(x0 + 2, y, ("cover", -1 if y % 4 == 0 else 0))
    mats = {"cover": (br, bl), "page": ("linen", 4), "ink": ("brass", 4)}
    inner = [(x, y) for y in range(y0 + 2, y1 - 1) for x in range(x0 + 4, x1 - 1)]
    if word == "plaid":
        for x, y in inner:
            if x % 5 == 0 or y % 5 == 0:
                m.set(x, y, ("mark", 0))
        mats["mark"] = ("forest", 1)
    if word == "checkered":
        for x, y in inner:
            if (x // 3 + y // 3) % 2:
                m.set(x, y, ("mark", 0))
        mats["mark"] = ("ash", 2)
    if word in ("mottled", "stained", "dusty"):
        for x, y in inner:
            if (x * 7 + y * 3 + seed(word)) % 9 == 0:
                m.set(x, y, ("mark", 0) if word == "dusty" else ("cover", -2))
                if word == "stained":
                    m.set(x + 1, y, ("cover", -2))
        mats["mark"] = ("linen", 4)
    if word in ("ragged", "dog eared", "wrinkled"):
        for x, y in ((x1 - 1, y0), (x1 - 2, y0), (x1 - 1, y0 + 1)):
            m.set(x, y, None)
        m.set(x1 - 2, y0 + 1, ("page", 1))
        m.set(x1 - 1, y0 + 2, ("page", 0))
        if word == "ragged":
            for x in (8, 13, 19):
                m.set(x, y1 - 1, None)
                m.set(x + 1, y1 - 1, None)
        if word == "wrinkled":
            for x, y in ((8, 8), (9, 9), (12, 14), (13, 15), (17, 10), (18, 11), (20, 18)):
                m.set(x, y, ("cover", -2))
    if word in ("glittering", "shining"):
        for x, y in ((8, 7), (17, 9), (12, 15), (21, 18), (7, 20), (22, 7)):
            m.set(x, y, ("white", 0))
    if word == "papyrus":
        for x, y in inner:
            if y % 2 == 0:
                m.set(x, y, ("cover", -2))
    if word not in ("plain", "paperback", "thin", "papyrus", "dull", "checkered", "plaid"):
        h = seed(word)
        if br == "brass":
            mats["ink"] = ("umber", 1)
        cx, cy = 15, 13
        for dx, dy in EMBLEMS[h % len(EMBLEMS)]:
            m.set(cx + dx, cy + dy, ("ink", 0))
        band = BINDINGS.get(word, (h >> 4) % 4)
        if band == 0:
            for x in range(x0 + 3, x1):
                m.set(x, y0 + 3, ("ink", 0))
                m.set(x, y1 - 4, ("ink", 0))
        elif band == 1:
            for x, y in ((x1 - 1, y0), (x1 - 2, y0), (x1 - 3, y0), (x1 - 1, y0 + 1), (x1 - 1, y0 + 2),
                         (x1 - 1, y1 - 1), (x1 - 2, y1 - 1), (x1 - 3, y1 - 1), (x1 - 1, y1 - 2), (x1 - 1, y1 - 3)):
                m.set(x, y, ("ink", 0))
        elif band == 2:
            m.fill(rect(19, 11, x1 + 3, 16), "strap")
            m.fill(rect(20, 12, 23, 15), "ink")
            mats["strap"] = ("umber", 1)
        else:
            for x in range(x0 + 4, x1 - 1):
                m.set(x, y0 + 2, ("ink", 0))
                m.set(x, y1 - 2, ("ink", 0))
            for y in range(y0 + 2, y1 - 1):
                m.set(x0 + 4, y, ("ink", 0))
                m.set(x1 - 2, y, ("ink", 0))
    if word == "paperback":
        for x in range(8, 21):
            m.set(x, 8, ("white", 0))
            m.set(x, 10, ("cover", 2))
        for x in range(9, 18):
            m.set(x, 17, ("mark", 0))
        mats["mark"] = ("crimson", 3)
    return m, mats


def book_laid(word, pose=0):
    """A spellbook on the tile; `pose` 1 lying the other way round (the
    variant), or None."""
    m, mats = book_map(word)
    if pose == 1:
        m = m.rotated(False)
    elif pose:
        return None
    return lay(m, mats)


def spellbook(word):
    return book_laid(word).sprite


# --- wands ------------------------------------------------------------------------------

# Each wand word: (ramp, level, surface, tip, length, bend). Wands are
# shuffled in every game, so each differs from the rest in colour and in a
# mark visible at 1x: a surface (grain, ribs, veins, bands, runes...) or a
# tip (knob, star, gem, fork, bulb...).
WANDS = {
    "glass": ("azure", 5, "hollow", "bulb", 20, 0),
    "crystal": ("violet", 5, "facets", "point", 20, 0),
    "balsa": ("umber", 5, None, "cut", 20, 0),
    "maple": ("umber", 4, "knots", "cap", 20, 0),
    "pine": ("brass", 2, "grain", "cut", 20, 0),
    "redwood": ("crimson", 2, "grain", "cap", 20, 0),
    "oak": ("umber", 2, "bark", "acorn", 20, 0),
    "ebony": ("ash", 1, None, "goldcaps", 20, 0),
    "marble": ("linen", 4, "veins", "cut", 20, 0),
    "tin": ("stone", 4, "ribs", "cut", 20, 0),
    "brass": ("brass", 4, None, "knob", 20, 0),
    "copper": ("saffron", 2, "verdigris", "knob", 20, 0),
    "silver": ("steel", 4, "polish", "star", 20, 0),
    "platinum": ("steel", 5, "polish", "bluegem", 20, 0),
    "iridium": ("violet", 3, "iridescent", "point", 20, 0),
    "zinc": ("azure", 3, "spiral", "cut", 20, 0),
    "aluminum": ("azure", 4, None, "ring", 20, 0),
    "uranium": ("forest", 4, "glow", "point", 20, 0),
    "iron": ("stone", 2, "rust", "cap", 20, 0),
    "steel": ("azure", 2, "polish", "point", 20, 0),
    "hexagonal": ("violet", 2, "facets", "cut", 20, 0),
    "short": ("umber", 3, None, "goldcaps", 14, 0),
    "runed": ("violet", 1, "runes", "point", 20, 0),
    "long": ("stone", 1, "goldbands", "point", 24, 0),
    "curved": ("flesh", 4, None, "point", 20, 1),
    "forked": ("umber", 4, None, "fork", 20, 0),
    "spiked": ("crimson", 1, "spikes", "point", 20, 0),
    "jeweled": ("brass", 3, "gems", "redgem", 20, 0),
}

WAND_FLECKS = {"veins": ("stone", 3), "verdigris": ("forest", 3), "glow": ("forest", 5), "rust": ("umber", 2),
               "runes": ("azure", 5), "goldbands": ("brass", 4), "gems": ("azure", 4), "iridescent": ("azure", 4)}


def wand_map(word):
    """(material map, mats) of a wand: a rod three pixels thick lying from
    the bottom left up to the right, its surface, its tip, a grip band."""
    wr, wl, surface, tip, length, bend = WANDS[word]
    m = Mat()
    x0, y0 = 16 - length // 2, 16 + length // 2
    pts = [(x0 + k, y0 - k + ((k * (length - k)) // 30 if bend else 0)) for k in range(length)]
    for x, y in pts:
        for dx, dy in ((0, 0), (1, 0), (1, 1), (2, 1), (0, 1)):
            m.set(x + dx, y + dy, ("rod", 0))
    mats = {"rod": (wr, wl), "fleck": WAND_FLECKS.get(surface, ("linen", 5)), "cap": ("brass", 4),
            "tipgem": ("azure", 4)}
    for i, (x, y) in enumerate(pts):
        if surface == "hollow":
            m.set(x + 1, y, ("white", 0) if i % 4 == 0 else ("rod", -2))
        elif surface == "facets" and i % 2:
            m.set(x, y + 1, ("rod", -2))
            m.set(x + 1, y, ("white", 0) if i % 4 == 1 else ("rod", 1))
        elif surface == "knots" and i % 5 == 2:
            for dx, dy in ((1, 0), (1, 1), (0, 1)):
                m.set(x + dx, y + dy, ("rod", -3))
        elif surface == "grain" and i % 3 == 1:
            m.set(x + 1, y, ("rod", -2))
        elif surface == "bark" and i % 2:
            m.set(x, y, ("rod", -1))
            m.set(x + 2, y + 1, ("rod", -2))
        elif surface == "veins" and i % 3 == 0:
            m.set(x + 1, y + (i % 2), ("fleck", 0))
        elif surface == "ribs" and i % 2 == 0:
            for dx, dy in ((0, 0), (1, 0), (1, 1), (2, 1), (0, 1)):
                m.set(x + dx, y + dy, ("rod", -2))
        elif surface in ("verdigris", "rust") and i % 4 == 1:
            m.set(x + 1, y, ("fleck", 0))
            m.set(x + 1, y + 1, ("fleck", -1))
        elif surface == "polish" and 3 < i < length - 3:
            m.set(x, y, ("white", 0) if i % 3 else ("rod", 2))
        elif surface == "iridescent" and (i // 2) % 2:
            m.set(x + 1, y, ("fleck", 0))
            m.set(x + 1, y + 1, ("fleck", -1))
        elif surface == "spiral" and i % 3 == 0:
            m.set(x, y + 1, ("rod", -2))
            m.set(x + 2, y + 1, ("rod", 2))
        elif surface == "glow" and i % 4 == 0:
            m.set(x - 1, y - 1, ("fleck", 0))
            m.set(x + 3, y + 2, ("fleck", -1))
        elif surface == "runes" and i % 3 == 1 and 2 < i < length - 2:
            m.set(x + 1, y, ("fleck", 0))
        elif surface == "goldbands" and i % 6 == 3:
            for dx, dy in ((0, 0), (1, 0), (1, 1), (2, 1), (0, 1)):
                m.set(x + dx, y + dy, ("fleck", 0))
        elif surface == "spikes" and i % 4 == 2 and i > 2:
            m.set(x - 1, y - 1, ("rod", 2))
            m.set(x + 3, y + 2, ("rod", -1))
        elif surface == "gems" and i % 5 == 3:
            m.set(x + 1, y, ("fleck", 0))
    tx, ty = pts[-1]
    bx, by = pts[0]
    if tip == "bulb":
        for dx, dy in ((1, -1), (2, -1), (2, -2), (3, -1), (1, -2), (3, -2), (2, -3)):
            m.set(tx + dx, ty + dy, ("tipgem", 0))
        m.set(tx + 1, ty - 2, ("white", 0))
    elif tip == "point":
        m.set(tx + 2, ty - 1, ("white", 0))
        m.set(tx + 1, ty - 1, ("rod", 1))
    elif tip == "cap":
        for dx, dy in ((1, 0), (1, 1), (2, 1), (0, 0), (2, 0)):
            m.set(tx + dx, ty + dy, ("rod", -2))
    elif tip == "acorn":
        mats["tipgem"] = ("forest", 3)
        for dx, dy in ((1, -1), (2, -1), (2, -2), (3, -2), (1, -2), (3, -3)):
            m.set(tx + dx, ty + dy, ("tipgem", 0))
    elif tip in ("goldcaps", "knob"):
        for px, py in ((tx, ty), (bx, by)) if tip == "goldcaps" else ((tx, ty),):
            for dx, dy in ((0, 0), (1, 0), (1, 1), (2, 1), (0, 1)):
                m.set(px + dx, py + dy, ("cap", 0))
        if tip == "knob":
            for dx, dy in ((1, -1), (2, -1), (2, -2), (3, -1), (1, -2), (3, -2)):
                m.set(tx + dx, ty + dy, ("rod", 1))
    elif tip == "star":
        for dx, dy in ((2, -2), (1, -2), (3, -2), (2, -1), (2, -3)):
            m.set(tx + dx, ty + dy, ("white", 0))
    elif tip in ("bluegem", "redgem"):
        mats["tipgem"] = ("azure", 4) if tip == "bluegem" else ("crimson", 3)
        for dx, dy in ((1, -1), (2, -1), (2, -2), (1, -2), (3, -2), (2, -3)):
            m.set(tx + dx, ty + dy, ("tipgem", 0))
        m.set(tx + 1, ty - 2, ("white", 0))
    elif tip == "ring":
        for dx, dy in ((1, -2), (2, -3), (3, -2), (2, -1), (0, -1), (3, -1), (1, -3), (3, -3)):
            m.set(tx + dx, ty + dy, ("rod", -1))
    elif tip == "fork":
        for dx, dy in ((0, -1), (-1, -2), (-1, -3), (-1, -4), (2, 0), (3, -1), (4, -1), (5, -1)):
            m.set(tx + dx, ty + dy, ("rod", 0))
    # a grip band near the butt, on every wand but the capped ones
    if tip != "goldcaps" and surface != "goldbands":
        gx, gy = pts[3]
        mats["grip"] = ("ash", 2) if wr == "brass" else ("brass", 3)
        for dx, dy in ((0, 0), (1, 0), (1, 1), (2, 1), (0, 1)):
            m.set(gx + dx, gy + dy, ("grip", 0))
    return m, mats


def wand_laid(word, pose=0):
    """A wand on the tile; `pose` 1 lies the other way, 2 nearly level
    (the variants)."""
    m, mats = wand_map(word)
    if pose == 1:
        m = m.flipped()
    elif pose == 2:
        m = _levelled(m)
    return lay(polished(m, mats, every=True), mats)


def _levelled(m):
    """A diagonal wand laid flatter: every other column dropped back a row."""
    box = m.bbox()
    out = Mat(m.w, m.h)
    for y in range(m.h):
        for x in range(m.w):
            v = m.cells[y * m.w + x]
            if v is not None:
                out.set(x, y + (x - box[0]) // 2, v)
    return out


def wand(word):
    return wand_laid(word).sprite


def wand_anim(word, pose=0):
    laid = wand_laid(word, pose)
    s = laid.sprite
    tip = max(s.opaque(), key=lambda p: (p[0] - p[1], -p[1])) if pose != 1 else \
        min(s.opaque(), key=lambda p: (p[0] + p[1], p[1]))
    return glint(laid, spot=tip, ms=hold_for(word))


# --- the sheet --------------------------------------------------------------------------

# Families with their variants (two more poses of the same appearance) and
# their sparkle: word -> Anim of a pose.
ANIMATED = {"ring": ring_anim, "amulet": amulet_anim, "potion": potion_anim, "wand": wand_anim}
POSED = {"scroll": scroll_laid, "spellbook": book_laid}
POSES = (1, 2)


def _still(oclass, a):
    if oclass == "scroll" and a == "stamped":
        return mail()
    return {"ring": ring, "amulet": amulet, "potion": potion, "scroll": scroll,
            "spellbook": spellbook, "wand": wand}[oclass](a)


def _pic(oclass, a, pose=0):
    if oclass in ANIMATED:
        return ANIMATED[oclass](a, pose)
    if oclass == "scroll" and a == "stamped":
        return mail(pose)
    if oclass in POSED:
        laid = POSED[oclass](a, pose)
        return laid.sprite if laid else None
    return _still(oclass, a) if pose == 0 else None


def _each(tiles, pose):
    cache, out = {}, {}
    for t in tiles:
        if t.oclass not in ("ring", "amulet", "potion", "scroll", "spellbook", "wand"):
            continue
        k = (t.oclass, look(t))
        if k not in cache:
            cache[k] = _pic(t.oclass, k[1], pose)
        if cache[k] is not None:
            out[t.key] = cache[k]
    return out


def sprites(tiles):
    return _each(tiles, 0)


def variants(tiles):
    """The other poses of rings, amulets, potions, wands and scrolls, each
    animated like its tile; by appearance, so look-alikes share them."""
    per = [_each(tiles, p) for p in POSES]
    out = {k: [d[k] for d in per if k in d] for k in per[0]}
    return {k: v for k, v in out.items() if v}
