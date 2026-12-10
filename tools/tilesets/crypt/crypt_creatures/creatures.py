"""Crypt's creatures wired into crypt_tiles.py's build: every monster and
hero tile the packs do not draw gets a pack-style picture, its idle loop
and its walk, attack, hurt and death frames (rig.FRAMES, and the action
contract in docs/GAME_UI.md); every role gets a paperdoll body, and every
gear family a layer.

    store = add(b, Img)        # after the pack's own creatures are placed
    store.sheets()             # [(file name, [32 px Img, ...]), ...]

The pictures go on sheets of their own (crypt_creatures*.png, 32 px
cells, at most MAX_ROWS rows each). Until the map is written, a cell on
them is ["creatures", n]; resolve() turns it into [sheet, col, row] once
the map's sheet list is known.

Like the pack's creatures, every picture is drawn facing right and
mirrored, as the map expects art facing left.
"""

import importlib.util
import os
from collections import OrderedDict, namedtuple

from pack_style import delta_e

from . import animate, bestiary, dolls, features, plans, style
from .heroes import ROLES, hero_look

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
COLS = 16
MAX_ROWS = 80
PER_SHEET = COLS * MAX_ROWS
SHEET_NAME = "crypt_creatures%s.png"
TAG = "creatures"

Tile = namedtuple("Tile", "key name section")


def _monlist():
    """Lantern's reader of monsters.h (facts only: names, classes, sizes,
    colours), loaded by path so no Lantern module shadows Crypt's."""
    path = os.path.join(TOOLS, "tilesets", "lantern", "monlist.py")
    spec = importlib.util.spec_from_file_location("crypt_monlist", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Store:
    """The creature sheets' cells, each picture once."""

    def __init__(self, Img):
        self.Img = Img
        self.imgs, self.index = [], {}

    def cell(self, px16):
        img = self.Img(16, 16, px16).mirrored().scaled(2)
        k = img.key()
        if k not in self.index:
            self.index[k] = len(self.imgs)
            self.imgs.append(img)
        return [TAG, self.index[k]]

    def sheets(self):
        out = []
        for s in range(0, max(1, len(self.imgs)), PER_SHEET):
            n = s // PER_SHEET
            out.append((SHEET_NAME % ("" if n == 0 else str(n + 1)), self.imgs[s:s + PER_SHEET]))
        return out


def resolve(obj, base):
    """`obj` with every ["creatures", n] cell made [base + sheet, col, row]."""
    if isinstance(obj, list):
        if len(obj) == 2 and obj[0] == TAG:
            n = obj[1]
            return [base + n // PER_SHEET, n % COLS, (n % PER_SHEET) // COLS]
        return [resolve(v, base) for v in obj]
    if isinstance(obj, dict):
        return {k: resolve(v, base) for k, v in obj.items()}
    return obj


# --- drawing one creature -------------------------------------------------------

def plan_canvas(d):
    c = plans.canvas(d.plan)
    legs = plans.P[d.plan]["legs"]
    if d.scale != 1:
        _x0, _y0, _x1, y1 = c.bbox()
        c = animate.resized(c, d.scale)
        if legs is not None:
            legs = int(y1 + 1 - (y1 + 1 - legs) * d.scale)
    features.apply(c, d.features)
    return c, legs


def frames_of(d):
    """{action: [16 px pixel lists]} for design `d`."""
    if d.kind == "plan":
        c, legs = plan_canvas(d)
        fr = animate.plan_frames(c, plans.P[d.plan]["gait"], legs)
        mats = d.mats
    else:
        fr = animate.rig_frames(d.look)
        mats = d.look.mats()
    return {a: [cv.render(mats, flash=fl) for cv, fl in v] for a, v in fr.items()}


def _hero_design(role, gender):
    return bestiary.Design("rig", look=hero_look(role, gender), note="%s in the starting kit" % role)


def _invisible():
    return bestiary.P("invisible", "white", accent="white", note="a dotted outline")


# --- the build ------------------------------------------------------------------

class Result:
    def __init__(self):
        self.drawn = OrderedDict()      # tile key -> note
        self.pack = set()
        self.copies = []                # (creature, the one it is drawn exactly like)


def add(b, Img, tiles=None):
    """Draw every monster and hero tile `b` (crypt_tiles.Builder) has no
    picture for; set b.paperdoll. Returns the Store of the new cells."""
    import dawnlike
    if tiles is None:
        tiles = [Tile(k, n, s) for k, n, s, _c in dawnlike.nethack_tiles()]
    mons = _monlist().by_tile_key(tiles)
    store = Store(Img)
    taken = {}
    # The pack's own creature stills, so no new picture copies one.
    pack_keys = [t.key for t in tiles if t.section == "monsters" and t.key in b.tiles]
    for img in b.cells:
        taken.setdefault(img.key(), "a pack picture")
    res = Result()
    res.pack = set(pack_keys)
    done = {}
    for t in tiles:
        if t.section != "monsters" or t.key in b.tiles:
            continue
        base = t.name.rsplit(",", 1)[0]
        role = base if base in ROLES else None
        # both genders of a monster share a picture; each hero gender has its own
        who = t.key if role is not None else base + t.key[len(t.name):]
        if who not in done:
            if role is not None:
                d = _hero_design(role, t.name.rsplit(",", 1)[1])
            elif t.key in mons:
                d = bestiary.design(mons[t.key])
            else:
                d = _invisible()
            fr = frames_of(d)
            still = Img(16, 16, fr["idle"][0]).mirrored().scaled(2).key()
            if still in taken:
                res.copies.append((who, taken[still]))
            taken.setdefault(still, who)
            done[who] = (fr, d.note or (d.plan if d.kind == "plan" else "humanoid"))
        fr, note = done[who]
        cells = {a: [store.cell(px) for px in v] for a, v in fr.items()}
        b.tiles[t.key] = cells["idle"][0]
        b.frames[t.key] = cells["idle"][1:]
        b.frame_ms[t.key] = list(style.IDLE_MS)
        b.actions[t.key] = {a: cells[a] for a in ("walk", "attack", "hurt", "death")}
        b.notes[t.key] = "pack style: " + note
        if hasattr(b, "drawn"):
            b.drawn.add(t.key)
        res.drawn[t.key] = note
    # The paperdoll: bodies and layers on the creature sheets.
    sets = {}
    for key, frames in dolls.bodies().items():
        sets[key] = _set([store.cell(px) for px in frames], ms=True)
    lay = {}
    for layer, fams in dolls.layers().items():
        lay[layer] = {fam: _set([store.cell(px) for px in frames]) for fam, frames in fams.items()}
    b.paperdoll = {"bodies": sets, "layers": lay}
    b.creatures = res
    return store


def _set(cells, ms=False):
    out, i = {}, 0
    for action, n in (("idle", 4), ("walk", 4), ("attack", 2), ("hurt", 1), ("death", 3)):
        out[action] = cells[i:i + n]
        i += n
    if ms:
        out["frame_ms"] = list(style.IDLE_MS)
    return out


def coverage(b, tiles=None):
    """{NetHack class: [pack art, pack style, Lantern]} over the monster and
    hero tiles, and the same for "hero"."""
    import dawnlike
    if tiles is None:
        tiles = [Tile(k, n, s) for k, n, s, _c in dawnlike.nethack_tiles()]
    mons = _monlist().by_tile_key(tiles)
    res = getattr(b, "creatures", None)
    out = OrderedDict()
    for t in tiles:
        if t.section != "monsters":
            continue
        base = t.name.rsplit(",", 1)[0]
        cls = "hero" if base in ROLES else (mons[t.key].cls if t.key in mons else "invisible")
        n = out.setdefault(cls, [0, 0, 0])
        if res is not None and t.key in res.drawn:
            n[1] += 1
        elif t.key in b.tiles:
            n[0] += 1
        else:
            n[2] += 1
    return out


# --- checks and the report ------------------------------------------------------

COUNTS = (("idle", 4), ("walk", 4), ("attack", 2), ("hurt", 1), ("death", 3))


def stills(b, tiles=None):
    """{creature: (class, 32 px still)} for every monster and hero with a
    Crypt picture: one per monster, one per hero gender."""
    import dawnlike
    if tiles is None:
        tiles = [Tile(k, n, s) for k, n, s, _c in dawnlike.nethack_tiles()]
    mons = _monlist().by_tile_key(tiles)
    out = OrderedDict()
    for t in tiles:
        cell = b.tiles.get(t.key)
        if t.section != "monsters" or cell is None:
            continue
        base = t.name.rsplit(",", 1)[0]
        if base in ROLES:
            who, cls = t.key, "hero"
        elif t.key.endswith(",female") or "#" in t.key:
            continue
        else:
            who, cls = base, (mons[t.key].cls if t.key in mons else "invisible")
        if cell[0] == TAG:
            img = b.store.imgs[cell[1]]
        elif cell[0] == 0:
            img = b.cells[cell[1] + cell[2] * COLS]
        else:
            continue
        out.setdefault(who, (cls, img))
    return out


def _size(img):
    xs = [i % img.w for i, p in enumerate(img.px) if p & 255]
    ys = [i // img.w for i, p in enumerate(img.px) if p & 255]
    return (max(xs) - min(xs) + 1) + (max(ys) - min(ys) + 1) if xs else 0


# Two creatures can be told apart when at least TOLD_APART_PIXELS of their
# 16 px source pixels differ in shape, or in colour by at least
# TOLD_APART_DELTA_E (CIE L*a*b*). Stricter than the objects' rule in
# crypt_tiles.py: a creature is read in motion and beside its kin, and
# markings one tone apart or two greys a ramp step apart do not tell them.
TOLD_APART_DELTA_E = 20
TOLD_APART_PIXELS = 18


def told_apart(a, c, _seen={}):
    differ = 0
    for y in range(0, a.h, 2):
        for x in range(0, a.w, 2):
            p, q = a.get(x, y), c.get(x, y)
            if not (p & 255 or q & 255):
                continue
            if (p & 255) != (q & 255):
                differ += 1
            elif p != q:
                if (p, q) not in _seen:
                    _seen[(p, q)] = delta_e(p, q) >= TOLD_APART_DELTA_E
                differ += _seen[(p, q)]
    return differ >= TOLD_APART_PIXELS


def alike(b):
    """Creatures a player could take for one another: two of one class, or
    two of one silhouette in any class, that told_apart() cannot tell
    apart; and a grown pet or steed not drawn a size step bigger than its
    young. Pairs that are both the pack's own pictures are the pack's
    choice and are left alone."""
    out = []
    pics = stills(b)
    groups = {}
    for who, (cls, img) in pics.items():
        groups.setdefault(("class", cls), []).append((who, img))
        groups.setdefault(("shape", tuple(bool(p & 255) for p in img.px)), []).append((who, img))
    seen = set()
    for items in groups.values():
        for i, (one, a) in enumerate(items):
            for other, c in items[i + 1:]:
                # a role's two genders may share a build, as the pack's own do
                if one.split(",")[0] == other.split(",")[0]:
                    continue
                if _is_pack(b, one) and _is_pack(b, other):
                    continue
                if (one, other) not in seen and not told_apart(a, c):
                    seen.add((one, other))
                    out.append("%s and %s look alike" % (one, other))
    for chain in GROWS:
        for young, grown in zip(chain, chain[1:]):
            if _size(pics[grown][1]) < _size(pics[young][1]) + 2 * STEP:
                out.append("%s is not drawn a size step bigger than %s" % (grown, young))
    return out


def _is_pack(b, who):
    return who not in b.creatures.drawn and who + ",male" not in b.creatures.drawn


# Growth chains: each stage at least STEP source pixels taller or wider.
GROWS = [("little dog", "dog", "large dog"), ("kitten", "housecat", "large cat"),
         ("pony", "horse", "warhorse")]
STEP = 2


def problems(b, m):
    """What is wrong with the creatures in builder `b` and map `m`."""
    out = []
    for who, other in getattr(b, "creatures", Result()).copies:
        out.append("%s is drawn exactly like %s" % (who, other))
    out += alike(b)
    for n, img in enumerate(b.store.imgs):
        if img.blank():
            out.append("%s cell %d is blank" % (SHEET_NAME % "", n))
    for cls, (_pack, _new, lantern) in coverage(b).items():
        if lantern:
            out.append("%d %s tiles fall back to Lantern" % (lantern, cls))
    for key in getattr(b, "creatures", Result()).drawn:
        if len(b.frames.get(key, [])) + 1 != 4:
            out.append("%s: no 4-frame idle" % key)
        for action in ("walk", "attack", "hurt", "death"):
            if not b.actions.get(key, {}).get(action):
                out.append("%s has no %s frames" % (key, action))
    pd = m.get("paperdoll", {})
    for role in ROLES:
        for gender in ("male", "female"):
            if "%s,%s" % (role, gender) not in pd.get("bodies", {}):
                out.append("no paperdoll body for %s,%s" % (role, gender))
    for slot, fams in pd.get("families", {}).items():
        for fam in sorted(set(fams.values())):
            if fam and fam not in pd.get("layers", {}).get(slot, {}):
                out.append("paperdoll family %s/%s has no layer" % (slot, fam))
    sets = list(pd.get("bodies", {}).items()) + [
        ("%s/%s" % (layer, fam), s) for layer, fams in pd.get("layers", {}).items()
        for fam, s in fams.items()]
    for name, s in sets:
        for action, n in COUNTS:
            if len(s.get(action, [])) != n:
                out.append("paperdoll %s: %s has %d frames, not %d"
                           % (name, action, len(s.get(action, [])), n))
    return out


def print_coverage(b):
    print("creatures by class: pack art, pack style, Lantern")
    total = [0, 0, 0]
    for cls, n in coverage(b).items():
        print("  %-14s %4d %4d %4d" % (cls, n[0], n[1], n[2]))
        total = [a + c for a, c in zip(total, n)]
    print("  %-14s %4d %4d %4d" % ("all", total[0], total[1], total[2]))
