"""The pack's chibi humanoid, built from parts so one rig draws every hero,
every humanoid monster and the paperdoll: a big head (6 rows and a seam,
8 across) on a 6-wide torso and short legs, feet on row 14, facing right
as the pack's characters do (style.py).

    look = Look(skin="skin", hair="rust", top="khaki", outfit={"helmet": "fedora"})
    canvas = draw(look, POSES["stand"])
    canvas.render(look.mats())

A Look says what the figure is: its size, head, hair, clothes, gear by
paperdoll slot and family (the same families map.json's paperdoll uses)
and extras (wings, a tail, horns, a crown...). A pose says where its
parts are: the upper body's lift and lean, the legs, the front arm,
whether it blinks, kneels or lies. FRAMES is the paperdoll's poses, by
action, in the order docs/GAME_UI.md gives them.
"""

from . import style
from .paint import Canvas

F = style.FEET


COLOURED = ("skin", "hair", "top", "bottom", "feet", "belt", "wing", "extra", "face", "accent")


class Look:
    def __init__(self, **kw):
        self.size = "normal"          # small, normal, large
        self.head = "human"           # human skull snout orc beast bird bull tentacle cyclops
        #                               blank wrapped hood insect
        self.hair_style = "short"     # short long bald bun topknot wild none
        self.beard = False
        self.ears = None              # pointed, big, None
        self.eyes = "pale"            # pale red dark
        self.robe = False             # a skirt over the legs
        self.hover = False            # no legs: the robe tapers
        self.bare = False             # no top: skin torso
        self.outfit = {}              # {slot: family}
        self.extras = set()
        self.colours = {}             # material -> ramp name
        self.underclothes = True
        for k, v in kw.items():
            if k in COLOURED:
                self.colours[k] = v
            else:
                setattr(self, k, v)

    def mats(self):
        m = {"skin": "skin", "hair": "rust", "top": "khaki", "bottom": "leather",
             "feet": "leather", "belt": "leather", "wing": "night", "extra": "bone",
             "face": None}
        m.update(self.colours)
        if m["face"] is None:
            m["face"] = m["skin"]
        return m

    def but(self, **kw):
        """A copy with some fields changed (outfit and extras copied)."""
        out = Look()
        out.__dict__.update({k: (dict(v) if isinstance(v, dict) else set(v) if isinstance(v, set)
                                 else v) for k, v in self.__dict__.items()})
        for k, v in kw.items():
            if k in COLOURED:
                out.colours[k] = v
            else:
                setattr(out, k, v)
        return out


SIZES = {
    # head rows, torso rows (belt included), leg rows, torso width
    "small": (6, 3, 2, 5),
    "normal": (6, 4, 3, 6),
    "large": (5, 5, 4, 8),
}


def pose(**kw):
    p = {"bob": 0, "lean": 0, "legs": "stand", "arm": "down", "sway": False, "blink": False,
         "kneel": False, "lying": False, "dim": 0, "flash": False, "held": True, "wing": 0}
    p.update(kw)
    return p


POSES = {
    "stand": pose(),
    "sway": pose(sway=True, wing=1),
    "rise": pose(bob=-1),
    "rise_sway": pose(bob=-1, sway=True, blink=True, wing=1),
    "step_a": pose(legs="step_a", bob=0),
    "pass": pose(legs="stand", bob=-1, wing=1),
    "step_b": pose(legs="step_b", bob=0),
    "windup": pose(arm="up", lean=-1, wing=1),
    "strike": pose(arm="forward", lean=1),
    "hurt": pose(arm="up", lean=-1, flash=True, blink=True),
    "kneel": pose(kneel=True, arm="down", blink=True),
    "lying": pose(lying=True, held=False, blink=True),
    "remains": pose(lying=True, held=False, blink=True, dim=1),
}

ACTIONS = (("idle", 4), ("walk", 4), ("attack", 2), ("hurt", 1), ("death", 3))
FRAMES = (["stand", "sway", "rise", "rise_sway"] + ["step_a", "pass", "step_b", "pass"]
          + ["windup", "strike"] + ["hurt"] + ["kneel", "lying", "remains"])


class Geo:
    """Where the parts are, for a size and a pose."""

    def __init__(self, look, p):
        hh, th, lh, tw = SIZES[look.size]
        self.hh, self.th, self.lh, self.tw = hh, th, lh, tw
        drop = (lh - 1) if p["kneel"] else 0
        self.legs_top = F - lh + 1
        up = p["bob"] + drop
        self.lean = p["lean"]
        self.tt = self.legs_top - th + up            # torso top
        self.tx0 = 4 if tw <= 6 else 3
        self.tx0 += self.lean
        self.tx1 = self.tx0 + tw - 1
        self.seam = self.tt - 1
        self.hy0 = self.seam - hh
        self.hx0 = 3 + self.lean + (1 if tw == 5 else 0) - (1 if look.size == "large" else 0)
        self.hw = style.HEAD_W
        self.hx1 = self.hx0 + self.hw - 1
        self.hy1 = self.hy0 + hh - 1
        self.belt = self.tt + th - 1
        # hands
        sway = 1 if p["sway"] else 0
        self.back_hand = (self.tx0 - 2, self.belt - sway)
        arm = p["arm"]
        fx = self.tx1 + 2
        if arm == "up":
            self.front_arm = [(fx, self.tt), (fx + 1, self.tt - 1)]
            self.front_hand = (fx + 1, self.tt - 2)
            self.weapon = (fx + 1, self.tt - 2, "up")
        elif arm == "forward":
            self.front_arm = [(fx, self.tt + 1), (fx + 1, self.tt + 1)]
            self.front_hand = (fx + 2, self.tt + 1)
            self.weapon = (fx + 2, self.tt + 1, "fwd")
        else:
            self.front_arm = [(fx, y) for y in range(self.tt, self.belt - sway)]
            self.front_hand = (fx, self.belt - sway)
            self.weapon = (fx + 1, self.belt - sway + 1, "up")
        self.p = p


# --- the body -----------------------------------------------------------------

def _legs(c, look, g, p):
    if look.hover:
        # a robe that tapers to a wisp
        for i, y in enumerate(range(g.legs_top, F + 1)):
            x0, x1 = g.tx0 + i, g.tx1 - (1 if i else 0)
            if p["wing"]:
                x0 += 1 if i == g.lh - 1 else 0
            c.rect(x0, y, max(x0, x1), y, "bottom", lit=False, step=-i // 2)
        return
    if p["kneel"]:
        y = F
        c.rect(g.tx0, y, g.tx0 + 2, y, "bottom", lit=False, step=-1)
        c.rect(g.tx0 + 3, y, g.tx1 + 1, y, "feet")
        return
    lh = g.lh
    if look.robe:
        hem = {"step_a": 1, "step_b": -1}.get(p["legs"], 0)
        for i, y in enumerate(range(g.legs_top, F + 1)):
            x0 = g.tx0 - (1 if i >= lh - 2 else 0)
            x1 = g.tx1 + (1 if i >= lh - 2 else 0)
            if i == lh - 1:
                x0 += max(0, hem)
                x1 += min(0, hem) + 1 if hem else 0
            c.rect(x0, y, x1, y, "bottom", lit=False, step=0 if i < lh - 1 else -1)
            c.put(x0, y, "bottom", 1 if i < lh - 1 else 0)
        # toes under the hem
        c.put(g.tx1, F, "feet", 0)
        c.put(g.tx1 + 1, F, "feet", 1)
        return
    back, front = (g.tx0, g.tx0 + 3) if g.tw <= 6 else (g.tx0 + 1, g.tx0 + 5)
    if look.size == "small":
        back, front = g.tx0, g.tx0 + 3
    if p["legs"] == "step_a":
        back, front = back - 1, front + 1
    elif p["legs"] == "step_b":
        back, front = back + 1, front - 1
    for x, shade in ((back, -1), (front, 0)):
        for y in range(g.legs_top, F + 1):
            mat = "feet" if y == F else "bottom"
            c.put(x, y, mat, shade + (1 if y == g.legs_top else 0))
            c.put(x + 1, y, mat, shade - 1 if y < F else shade)
        if not (look.size == "small"):
            c.put(x + 2, F, "feet", shade)


def _torso(c, look, g, p):
    top = "skin" if look.bare else "top"
    c.rect(g.tx0, g.tt, g.tx1, g.belt - 1, top)
    if look.bare:
        c.put(g.tx0 + 2, g.tt + 1, "skin", -1)
        c.put(g.tx1 - 1, g.tt + 1, "skin", -1)
    belt = "belt" if not look.robe else "bottom"
    c.rect(g.tx0, g.belt, g.tx1, g.belt, belt, lit=False, step=-1)
    if not look.robe:
        c.put((g.tx0 + g.tx1) // 2 + 1, g.belt, "accent", 1)


def _arms(c, look, g, p, back=True, front=True):
    top = "skin" if look.bare else "top"
    bx, by = g.back_hand
    if back:
        for y in range(g.tt, by):
            c.put(bx, y, top, -1)
        c.put(bx, by, "skin", -1)
        for y in range(g.tt, by):
            c.ink(bx + 1, y)
    if front:
        for i, (x, y) in enumerate(g.front_arm):
            c.put(x, y, top, 1 if i == 0 else 0)
        hx, hy = g.front_hand
        c.put(hx, hy, "skin", 1)
        if p["arm"] == "down":
            for y in range(g.tt, hy):
                c.ink(g.tx1 + 1, y)


def _head(c, look, g, p):
    x0, y0, x1, y1 = g.hx0, g.hy0, g.hx1, g.hy1
    face = "face"
    c.rect(x0, y0, x1, y1, face, lit=False)
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        c.clear(x, y)
    # front-lit face, shaded under the chin
    for y in range(y0 + 1, y1):
        c.put(x1, y, face, 1)
    for x in range(x0 + 1, x1):
        c.put(x, y1, face, -1)
    ey = y0 + (3 if g.hh >= 6 else 2)
    eyes = [(x0 + 4, ey), (x1, ey)]
    kind = look.head
    if kind == "skull":
        c.recolour(face, face)
        for x in range(x0 + 2, x1, 2):
            c.ink(x, y1)
        for ex, eyy in eyes:
            c.ink(ex - 1, eyy)
    elif kind == "snout":
        for y in (ey + 1, ey + 2):
            c.put(x1 + 1, y, face, 0)
            c.put(x1 + 2, y, face, 1 if y == ey + 1 else -1)
        c.ink(x1 + 2, ey + 1)
        eyes = [(x1 - 1, ey)]
    elif kind == "bull":
        for y in (ey + 1, ey + 2):
            c.put(x1 + 1, y, face, 0)
        c.ink(x1 + 1, ey + 1)
        eyes = [(x1 - 1, ey)]
        _horns(c, x0, y0, x1, "extra")
    elif kind == "orc":
        c.put(x1 - 1, y1, "#white", 0)
        for x in range(x0 + 3, x1 + 1):
            c.put(x, ey - 1, face, -1)
    elif kind == "beast":
        # fur all round, a bare muzzle in front
        c.rect(x0, y0, x1, y1, "hair", lit=False)
        for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            c.clear(x, y)
        c.rect(x1 - 3, ey, x1, y1 - 1, face, lit=False)
        c.put(x1 + 1, ey + 1, face, 0)
        c.ink(x1 + 1, ey + 1)
        c.put(x0 + 1, y0 - 1, "hair", 0)
        c.put(x1 - 2, y0 - 1, "hair", 0)
        eyes = [(x1 - 3, ey), (x1, ey)]
    elif kind == "bird":
        c.put(x1 + 1, ey + 1, "accent", 0)
        c.put(x1 + 2, ey + 1, "accent", -1)
        c.put(x1 + 1, ey + 2, "accent", -1)
        eyes = [(x1 - 1, ey)]
    elif kind == "tentacle":
        for x in range(x0 + 3, x1 + 1, 2):
            c.put(x, y1 + 1, face, -1)
            c.put(x, y1 + 2, face, -1)
    elif kind == "cyclops":
        eyes = [(x1 - 2, ey)]
        c.put(x1 - 3, ey, "#white", 0)
    elif kind == "insect":
        c.put(x1 + 1, y1 - 1, "#white", 0)
        c.put(x1 + 1, y1, "#white", 0)
        eyes = [(x0 + 4, ey), (x1, ey), (x1 - 1, ey - 1)]
    elif kind == "wrapped":
        for y in range(y0, y1 + 1, 2):
            for x in range(x0, x1 + 1):
                if c.filled(x, y):
                    c.put(x, y, face, -1)
    elif kind == "hood":
        c.rect(x0, y0, x1, y1, "hair", lit=False)
        for x, y in ((x0, y0), (x1, y0), (x0, y1)):
            c.clear(x, y)
        c.put(x1 + 1, y1, "hair", -1)
        for x in range(x0 + 3, x1 + 1):
            for y in range(ey - 1, y1):
                c.put(x, y, "black", -1)
        eyes = [(x0 + 4, ey), (x1 - 1, ey)]
    if kind not in ("skull", "beast", "hood", "blank", "wrapped", "insect", "cyclops"):
        _hair(c, look, g)
    if look.ears and kind not in ("hood",):
        ex = x0 - 1
        c.put(ex, ey - 1, face, 0)
        if look.ears == "pointed":
            c.put(ex - 1, ey - 2, face, 1)
        else:
            c.put(ex, ey, face, -1)
    if look.beard and kind not in ("hood", "skull"):
        for x in range(x0 + 3, x1 + 1):
            c.put(x, y1, "hair", 0)
            c.put(x, y1 - 1, "hair", 1 if x == x1 else 0)
        for x in range(x0 + 4, x1):
            c.put(x, y1 + 1, "hair", -1)
        c.ink(x1 - 1, y1 - 1)
    eye = {"pale": "#eye", "red": "#redeye", "dark": "ink"}[look.eyes]
    for ex, eyy in eyes:
        if p["blink"]:
            c.put(ex, eyy, face, -1)
        else:
            c.set(ex, eyy, (eye, 0) if eye != "ink" else ("ink", 0))
        if kind == "skull" and not p["blink"]:
            c.ink(ex - 1, eyy)


def _hair(c, look, g):
    x0, y0, x1, y1 = g.hx0, g.hy0, g.hx1, g.hy1
    st = look.hair_style
    if st in ("bald", "none"):
        if st == "bald":
            c.put(x0 + 2, y0, "face", 1)
        return
    for x in range(x0 + 1, x1):
        c.put(x, y0, "hair", 1 if x < x0 + 4 else 0)
    for x in range(x0, x1 - 1):
        c.put(x, y0 + 1, "hair", 0)
    for y in range(y0 + 1, y0 + 4):
        c.put(x0, y, "hair", -1)
        c.put(x0 + 1, y, "hair", 0 if y < y0 + 3 else -1)
    if st == "long":
        for y in range(y0 + 3, y1 + 4):
            c.put(x0, y, "hair", -1)
            c.put(x0 + 1, y, "hair", 0 if y <= y1 else -1)
        c.put(x0 - 1, y1 + 1, "hair", -1)
    elif st == "bun":
        c.put(x0 + 1, y0 - 1, "hair", 1)
        c.put(x0 + 2, y0 - 1, "hair", 0)
    elif st == "topknot":
        c.put(x0 + 3, y0 - 1, "hair", 0)
        c.put(x0 + 3, y0 - 2, "hair", 1)
    elif st == "wild":
        for x in range(x0 + 1, x1, 2):
            c.put(x, y0 - 1, "hair", 0)
        c.put(x0 - 1, y0 + 2, "hair", -1)


def _horns(c, x0, y0, x1, mat="extra"):
    c.put(x0 + 1, y0 - 1, mat, 0)
    c.put(x0, y0 - 2, mat, 1)
    c.put(x1 - 1, y0 - 1, mat, 0)
    c.put(x1, y0 - 2, mat, 1)


# --- extras -------------------------------------------------------------------

def _back_extras(c, look, g, p):
    ex = look.extras
    up = p["wing"]
    if "wings" in ex or "batwings" in ex:
        mat = "wing"
        bx = g.tx0 - 2
        top = g.tt - 4 + up
        for i in range(5):
            y = top + i
            for x in range(bx - 3 + (i if i < 2 else 1), bx + 1):
                c.put(x, y, mat, 1 if i == 0 else (0 if x > bx - 2 else -1))
        if "batwings" in ex:
            for x in range(bx - 2, bx + 1, 2):
                c.clear(x, top + 4)
        else:
            c.put(bx - 3, top + 3, mat, -1)
    if "tail" in ex:
        y = g.belt + 1
        c.put(g.tx0 - 1, y, "extra", 0)
        c.put(g.tx0 - 2, y + 1, "extra", 0)
        c.put(g.tx0 - 3, y + 1, "extra", -1)
        c.put(g.tx0 - 4, y, "extra", 1)
    if "twohead" in ex:
        # a second head behind the first, over the near shoulder
        x0, y0 = g.hx0 - 3, g.hy0 + 1
        c.rect(x0, y0, x0 + 5, y0 + 4, "face", lit=False)
        c.clear(x0, y0)
        c.clear(x0, y0 + 4)
        c.put(x0 + 1, y0, "hair", 0)
        c.put(x0 + 2, y0, "hair", 0)
        c.put(x0 + 3, y0 + 2, "#redeye" if look.eyes == "red" else "#eye", 0)
    if "goldbag" in ex or "mailbag" in ex:
        bx, by = g.back_hand
        mat = "gold" if "goldbag" in ex else "leather"
        c.rect(bx - 2, by - 1, bx, by + 1, mat)
        if "mailbag" in ex:
            c.put(bx - 1, by, "white", 1)
    if "scales" in ex:
        bx, by = g.back_hand
        c.line(bx - 1, by - 3, bx - 1, by - 1, "gold", 0)
        c.line(bx - 3, by - 3, bx + 1, by - 3, "gold", 1)
        c.put(bx - 3, by - 2, "gold", -1)
        c.put(bx + 1, by - 2, "gold", -1)
    if "tentacles" in ex:
        for i in range(4):
            c.put(g.tx0 - 2 - i // 2, g.tt + 1 + i, "extra", 0 if i % 2 else -1)


def _torso_extras(c, look, g, p):
    ex = look.extras
    if "fur" in ex:
        for x in range(g.tx0, g.tx1 + 1, 2):
            c.put(x, g.belt, "hair", 0)
        for x in range(g.tx0 + 1, g.tx1 + 1, 2):
            c.put(x, g.tt, "hair", 1)
    if "mantle" in ex:
        for x in range(g.tx0 - 1, g.tx1 + 2):
            c.put(x, g.tt, "extra", 1 if x < g.tx1 else 0)
    mid = (g.tx0 + g.tx1) // 2 + 1
    if "redcross" in ex:
        c.put(mid, g.tt, "red", 0)
        c.put(mid - 1, g.tt + 1, "red", 0)
        c.put(mid, g.tt + 1, "red", 0)
        c.put(mid + 1, g.tt + 1, "red", 0)
        c.put(mid, g.tt + 2, "red", -1)
    if "badge" in ex:
        c.put(g.tx0 + 1, g.tt + 1, "gold", 1)
    if "stripe" in ex:
        x, y = g.front_arm[0]
        c.put(x, y, "gold", 0)
    if "chains" in ex:
        c.put(*g.back_hand, "steel", 0)
        c.put(*g.front_hand, "steel", 1)
        c.put(g.tx0 + 1, F, "steel", 0)
    if "rags" in ex:
        for x in range(g.tx0, g.tx1 + 1, 2):
            c.put(x, g.belt - 1, "top", -2)
        c.clear(g.tx1, g.belt)
    if "straws" in ex:
        c.put(g.tx1 + 3, g.belt - 1, "gold", 1)
        c.put(g.tx0 - 3, g.belt - 1, "gold", 1)
        c.put(g.tx0 + 2, F, "gold", 1)
    if "ropes" in ex:
        for i in range(g.th):
            c.put(g.tx0 + i * 2 % (g.tw), g.tt + i, "rust", -1)
    if "runes" in ex:
        c.put(g.tx0 + 2, g.tt + 1, "ink", 0)
        c.put(g.tx0 + 4, g.tt + 2, "red", 0)
    if "stitches" in ex:
        for x in range(g.tx0, g.tx1 + 1):
            c.ink(x, g.tt + 1) if x % 2 else None
    if "rocks" in ex:
        for y in range(g.tt, g.belt + 1):
            for x in range(g.tx0, g.tx1 + 1):
                if (x // 2 + y) % 3 == 0:
                    c.put(x, y, "face", -1)
    if "spikes" in ex:
        c.put(g.tx0 - 2, g.tt - 1, "extra", 1)
        c.put(g.tx1 + 2, g.tt - 1, "extra", 1)
        c.put(g.tx0 - 3, g.tt + 1, "extra", 0)
    if "camera" in ex:
        for i in range(g.th - 1):
            c.put(g.tx0 + i, g.tt + i, "black", 0)
        c.rect(g.tx1 - 1, g.belt - 1, g.tx1, g.belt, "black", lit=False)
        c.put(g.tx1, g.belt - 1, "#glint", 0)
    if "stars" in ex:
        for x, y in ((g.tx0 + 1, g.tt + 1), (g.tx0 + 4, g.tt + 2), (g.tx1, g.tt)):
            c.put(x, y, "gold", 1)


def _head_extras(c, look, g, p):
    ex = look.extras
    x0, y0, x1, y1 = g.hx0, g.hy0, g.hx1, g.hy1
    ey = y0 + (3 if g.hh >= 6 else 2)
    if "horns" in ex:
        _horns(c, x0, y0, x1)
    if "ramhorns" in ex:
        for dx, dy in ((-1, 1), (-2, 2), (-2, 3), (-1, 4)):
            c.put(x0 + dx, y0 + dy, "extra", 1 if dy == 1 else 0)
        c.put(x1 - 1, y0 - 1, "extra", 1)
        c.put(x1, y0 - 1, "extra", 0)
    if "crown" in ex:
        for x in range(x0 + 1, x1):
            c.put(x, y0, "gold", 1 if x % 2 else 0)
        for x in range(x0 + 1, x1, 2):
            c.put(x, y0 - 1, "gold", 1)
        c.put(x0 + 3, y0, "red", 0)
    if "halo" in ex:
        for x in range(x0 + 2, x1 - 1):
            c.put(x, max(0, y0 - 2), "gold", 1)
    if "cone" in ex:
        rows = [(x0 + 1, x1 - 1, y0), (x0 + 2, x1 - 2, y0 - 1), (x0 + 3, x1 - 3, y0 - 2)]
        for xa, xb, y in rows:
            for x in range(xa, xb + 1):
                c.put(x, y, "extra", 1 if x == xa else 0)
        for x in range(x0 - 1, x1 + 1):
            c.put(x, y0 + 1, "extra", -1)
    if "kophat" in ex:
        for x in range(x0, x1 + 1):
            c.put(x, y0, "blue", 0 if x > x0 + 1 else 1)
            c.put(x, y0 + 1, "black", 0)
        for x in range(x0 + 1, x1):
            c.put(x, y0 - 1, "blue", 1)
        c.put(x1 + 1, y0 + 1, "black", -1)
        c.put(x0 + 4, y0, "gold", 1)
    if "turban" in ex:
        for x in range(x0, x1 + 1):
            c.put(x, y0, "extra", 1 if x < x0 + 3 else 0)
            c.put(x, y0 + 1, "extra", -1 if x % 2 else 0)
        c.put(x0 + 3, y0 - 1, "extra", 1)
        c.put(x0 + 4, y0 - 1, "red", 0)
    if "snakehair" in ex:
        for x, y in ((x0 - 1, y0 + 1), (x0 + 1, y0 - 1), (x0 + 4, y0 - 1), (x1, y0 - 1),
                     (x0 - 1, y0 + 4)):
            c.put(x, y, "lime", 1)
    if "goggles" in ex:
        c.put(x0 + 4, ey, "glass", 1)
        c.put(x1, ey, "glass", 1)
        for x in range(x0, x0 + 4):
            c.put(x, ey, "black", 0)
    if "fins" in ex:
        c.put(x0 - 1, y0 + 2, "extra", 1)
        c.put(x0 - 2, y0 + 1, "extra", 0)
        c.put(x0 + 3, y0 - 1, "extra", 1)
    if "flames" in ex:
        for x in range(x0, x1 + 1, 2):
            c.put(x, y0 - 1, "fire", 1)
        c.put(x0 + 1, y0 - 2, "fire", 0)
        c.put(x1 - 1, y0 - 2, "fire", 0)
    if "cowl" in ex:
        for y in range(y0, y1 + 1):
            c.put(x0 - 1, y, "hair", -1)
        for x in range(x0, x1 + 1):
            c.put(x, y0 - 1, "hair", 0)
        c.put(x0, y0, "hair", 0)
        c.put(x1, y0, "hair", 0)
    if "flies" in ex:
        for x, y in ((x1 + 2, y0), (x0 - 2, y0 + 1), (x1 + 3, y0 + 3), (x0 + 2, y0 - 2)):
            c.put(x, y, "black", 0)
    if "flower" in ex:
        c.put(x0 + 1, y0, "pink", 1)
        c.put(x0 + 2, y0 + 1, "gold", 1)
    if "sparks" in ex:
        for x, y in ((x1 + 2, y0 + 1), (x0 - 2, g.tt + 2), (g.tx1 + 3, g.belt - 2)):
            c.put(x, y, "gold", 1)
    if "shimmer" in ex:
        c.steps(lambda x, y, s: s + (1 if (x + y) % 4 == 0 else 0))


# --- gear ---------------------------------------------------------------------

BODY = {
    # family: (ramp, pattern)
    "plate": ("steel", "plate"), "bronze plate": ("orange", "plate"),
    "crystal plate": ("glass", "plate"), "mail": ("steel", "mail"),
    "crude mail": ("iron", "mail"), "mithril": ("silver", "mail"), "leather": ("leather", "stitch"),
}
DRAGON = {"gray": "steel", "gold": "gold", "silver": "silver", "shimmering": "pink",
          "red": "red", "white": "white", "orange": "orange", "black": "black",
          "blue": "blue", "green": "green", "yellow": "gold"}
CLOAKS = {"cloak": "rust", "green cloak": "green", "brown cloak": "leather",
          "dark cloak": "black", "blue cloak": "blue", "violet cloak": "violet",
          "grey cloak": "steel"}


def _body_armour(c, g, family):
    if family.endswith("dragon scales"):
        ramp, pat = DRAGON[family.split()[0]], "scales"
    else:
        ramp, pat = BODY[family]
    c.rect(g.tx0, g.tt, g.tx1, g.belt - 1, ramp)
    for y in range(g.tt, g.belt):
        for x in range(g.tx0, g.tx1 + 1):
            if pat == "mail" and (x + y) % 2 and y > g.tt:
                c.put(x, y, ramp, -1)
            elif pat == "scales" and (x + 2 * y) % 3 == 0 and y > g.tt:
                c.put(x, y, ramp, -1)
            elif pat == "stitch" and x == (g.tx0 + g.tx1) // 2 + 1 and y > g.tt:
                c.put(x, y, ramp, -2)
    if pat == "plate":
        c.put(g.tx0 + 1, g.tt + 1, ramp, 1)
        c.put(g.tx0 + 2, g.tt + 1, "#glint", 0)
    # shoulders over the arms
    c.put(g.tx0 - 2, g.tt, ramp, 0)
    for x, _y in g.front_arm[:1]:
        c.put(x, _y, ramp, 1)
    if pat == "scales":
        c.put(g.tx0 - 2, g.tt - 1, ramp, 1)


def _shirt(c, g, family):
    if family == "Hawaiian shirt":
        c.rect(g.tx0, g.tt, g.tx1, g.belt - 1, "orange")
        for x, y in ((g.tx0 + 1, g.tt + 1), (g.tx0 + 4, g.tt), (g.tx1, g.tt + 2), (g.tx0 + 2, g.tt + 2)):
            if y < g.belt:
                c.put(x, y, "pink", 1)
        c.put(g.tx0 - 2, g.tt, "orange", 0)
    else:
        c.rect(g.tx0, g.tt, g.tx1, g.belt - 1, "white")
        c.put(g.tx0 - 2, g.tt, "white", 0)
    for x, y in g.front_arm[:1]:
        c.put(x, y, "white" if family != "Hawaiian shirt" else "orange", 1)


def _cloak_back(c, g, family, look):
    ramp = CLOAKS.get(family)
    if ramp is None:
        return
    bottom = F - 1 if not look.hover else F - 1
    for y in range(g.tt, bottom + 1):
        for x in range(g.tx0 - 2, g.tx1 + 2):
            c.put(x, y, ramp, -1 if x > g.tx0 else 0)
    for x in range(g.tx0 - 3, g.tx0 - 1):
        for y in range(g.tt + 1, bottom + 1):
            c.put(x, y, ramp, 0 if x == g.tx0 - 3 else -1)


def _cloak_front(c, g, family, look):
    if family == "robe":
        c.rect(g.tx0, g.tt, g.tx1, g.belt, "red")
        for i, y in enumerate(range(g.belt + 1, F + 1)):
            x0 = g.tx0 - (1 if i >= 1 else 0)
            x1 = g.tx1 + (1 if i >= 1 else 0)
            c.rect(x0, y, x1, y, "red", lit=False, step=0 if y < F else -1)
        c.put(g.tx0 - 2, g.tt, "red", 0)
        c.put(g.tx0 + 2, g.belt, "gold", 0)
        for x, y in g.front_arm[:1]:
            c.put(x, y, "red", 1)
        return
    if family == "apron":
        for y in range(g.tt + 1, min(F, g.belt + 2) + 1):
            for x in range(g.tx0 + 1, g.tx1):
                c.put(x, y, "white", 0 if x > g.tx0 + 1 else 1)
        return
    if family == "mummy wrapping":
        for y in range(g.tt, F):
            for x in range(g.tx0 - 2, g.tx1 + 3):
                v = c.get(x, y)
                if v is not None and v[0] != "ink":
                    c.put(x, y, "bone", 0 if (y + x // 3) % 2 else -1)
        return
    ramp = CLOAKS[family]
    # collar and clasp across the shoulders, the near side wrapped
    for x in range(g.tx0 - 2, g.tx1 + 2):
        c.put(x, g.tt, ramp, 1 if x < g.tx0 + 2 else 0)
    c.put((g.tx0 + g.tx1) // 2, g.tt, "gold", 1)
    for y in range(g.tt + 1, g.back_hand[1]):
        c.put(g.tx0 - 2, y, ramp, 0)
        c.put(g.tx0 - 3, y, ramp, -1)
    c.put(g.tx0 - 3, g.back_hand[1], ramp, -1)


HELMETS = ("open helm", "iron cap", "hard hat", "closed helm", "horned helm", "hat",
           "fedora", "cornuthaum")


def _helmet(c, g, family):
    x0, y0, x1, y1 = g.hx0, g.hy0, g.hx1, g.hy1
    ey = y0 + (3 if g.hh >= 6 else 2)
    if family in ("open helm", "horned helm", "iron cap"):
        ramp = "steel" if family != "iron cap" else "iron"
        for x in range(x0, x1 + 1):
            c.put(x, y0, ramp, 1 if x < x0 + 3 else 0)
            c.put(x, y0 + 1, ramp, -1 if x == x1 else 0)
        c.put(x0, y0 + 2, ramp, -1)
        c.clear(x0, y0) if family == "iron cap" else None
        if family != "iron cap":
            c.put(x0 + 1, y0 + 2, ramp, -1)
            c.put(x1 - 1, y0 + 2, ramp, 0)
            c.put(x1 - 1, ey, ramp, -1)
        if family == "horned helm":
            c.put(x0 + 1, y0 - 1, "bone", 0)
            c.put(x0, y0 - 2, "bone", 1)
            c.put(x1, y0 - 1, "bone", 0)
            c.put(x1 + 1, y0 - 2, "bone", 1)
        c.put(x0 + 2, y0, "#glint", 0)
    elif family == "closed helm":
        c.rect(x0, y0, x1, y1, "steel")
        c.clear(x0, y1)
        c.clear(x1, y1)
        for x in range(x0 + 3, x1 + 1):
            c.ink(x, ey)
        for x in range(x0 + 4, x1, 2):
            c.ink(x, ey + 1)
        c.put(x0 + 2, y0, "#glint", 0)
    elif family == "hard hat":
        for x in range(x0, x1 + 1):
            c.put(x, y0, "gold", 1 if x < x0 + 3 else 0)
            c.put(x, y0 + 1, "gold", -1)
        c.put(x1 + 1, y0 + 1, "gold", -1)
        c.put(x0 + 2, y0 - 1, "gold", 1)
        c.put(x0 + 3, y0 - 1, "gold", 0)
    elif family in ("hat", "fedora"):
        ramp = "leather" if family == "fedora" else "rust"
        for x in range(x0 + 1, x1):
            c.put(x, y0 - 1, ramp, 1 if x < x0 + 4 else 0)
            c.put(x, y0, ramp, 0)
        for x in range(x0 - 1, x1 + 2):
            c.put(x, y0 + 1, ramp, -1)
        if family == "fedora":
            for x in range(x0 + 1, x1):
                c.put(x, y0, "rust", 1)
    elif family == "cornuthaum":
        rows = [(x0 + 1, x1 - 1, y0), (x0 + 2, x1 - 2, y0 - 1), (x0 + 3, x1 - 3, y0 - 2)]
        for xa, xb, y in rows:
            for x in range(xa, xb + 1):
                c.put(x, y, "blue", 0 if x > xa else 1)
        for x in range(x0 - 1, x1 + 2):
            c.put(x, y0 + 1, "blue", -1)
        c.put(x0 + 3, y0, "gold", 1)
        c.put(x0 + 4, y0 - 2, "gold", 1)


SHIELDS = {"small round": ("rust", "boss"), "large kite": ("steel", "kite"),
           "elven": ("green", "leaf"), "Uruk-hai": ("black", "hand"),
           "orcish": ("red", "eye"), "dwarvish": ("iron", "boss"), "mirror": ("silver", "glint")}


def _shield(c, g, family):
    ramp, mark = SHIELDS[family]
    x0 = g.tx0 - 4
    y0 = g.tt
    h = 4 if mark == "kite" else 3
    c.rect(x0, y0, x0 + 2, y0 + h - 1, ramp)
    if mark == "kite":
        c.clear(x0, y0 + h - 1)
        c.clear(x0 + 2, y0 + h - 1)
        c.put(x0 + 1, y0 + h, ramp, -1)
    cx, cy = x0 + 1, y0 + 1
    if mark == "boss":
        c.put(cx, cy, "steel", 1)
    elif mark == "leaf":
        c.put(cx, cy, "lime", 1)
    elif mark == "hand":
        c.put(cx, cy, "white", 0)
    elif mark == "eye":
        c.put(cx, cy, "gold", 1)
    elif mark == "glint":
        c.put(cx, cy, "#glint", 0)
        c.put(cx - 1, cy - 1, "#glint", 0)
    else:
        c.put(cx, cy, "red", 0)


def _gloves(c, g, family):
    ramp = "steel" if family == "gauntlets" else "leather"
    c.put(*g.back_hand, ramp, 0)
    c.put(*g.front_hand, ramp, 1)
    if family == "gauntlets":
        bx, by = g.back_hand
        c.put(bx, by - 1, ramp, -1)


def _boots(c, g, family, look, p):
    if look.hover:
        return
    ramp = {"low shoes": "rust", "iron shoes": "steel", "high boots": "leather"}[family]
    for x in range(0, 16):
        v = c.get(x, F)
        if v is not None and v[0] == "feet":
            c.put(x, F, ramp, v[1])
            if family == "high boots":
                above = c.get(x, F - 1)
                if above is not None and above[0] in ("bottom", "feet"):
                    c.put(x, F - 1, ramp, above[1] + 1)


# Weapons, drawn from the hand outward: each item a segment across the
# shaft (back side, centre, front side); "up" runs to -y with the front
# side to +x, "fwd" to +x with the front side to +y.
WEAPONS = {
    "dagger": [".n.", ".M."],
    "short sword": ["nmn", ".M.", ".m."],
    "long sword": ["nmn", ".M.", ".M.", ".m.", ".*."],
    "two-handed sword": ["nmn", ".M.", ".M.", ".M.", ".m.", ".*."],
    "curved sword": [".n.", ".M.", ".M.", "..m"],
    "axe": [".w.", ".w.", ".wM", ".wm"],
    "two-handed axe": [".w.", ".w.", ".w.", "MwM", "mwm"],
    "mace": [".w.", ".w.", "mMm", ".m."],
    "club": [".w.", ".w.", ".W.", "wW."],
    "hammer": [".w.", ".w.", "mMm", "mmm"],
    "spear": [".w.", ".w.", ".w.", ".w.", ".M.", ".m."],
    "staff": [".w.", ".w.", ".w.", ".w.", ".W.", ".a."],
    "crossbow": ["wmw", ".w.", ".w."],
    "whip": ["u..", ".u.", "..u", ".u."],
    "pick-axe": [".w.", ".w.", ".w.", "Mmn"],
    "unicorn horn": [".o.", ".*.", ".o.", ".*."],
    "lance": [".w.", "mwm", ".m.", ".m.", ".m.", ".M."],
    "bow": None,
    "scythe": [".w.", ".w.", ".w.", ".w.", ".wM", "..M"],
    "trident": [".w.", ".w.", ".w.", "M.M", "MMM"],
    "wand": [".a.", ".*."],
    "flail": [".w.", ".w.", ".n.", "mMm"],
}
_SEG = {"M": ("metal", 1), "m": ("metal", 0), "n": ("metal", -1), "w": ("wood", 0),
        "W": ("wood", 1), "u": ("leather", 0), "a": ("accent", 1), "o": ("#white", 0),
        "*": ("#glint", 0)}


def _weapon(c, family, x, y, direction, mats=None):
    if family == "bow":
        dx = 1 if direction == "up" else 0
        pts = [(1, -2), (2, -1), (2, 0), (2, 1), (1, 2)]
        for px, py in pts:
            if direction == "fwd":
                px, py = px + 1, py
            c.put(x + px - dx, y + py - (1 if direction == "up" else 0), "wood", 0)
        for py in range(-1, 2):
            c.put(x + (0 if direction == "fwd" else 0), y + py - (1 if direction == "up" else 0), "#white", 0)
        return
    segs = WEAPONS[family]
    for i, seg in enumerate(segs, 1):
        for s, ch in zip((-1, 0, 1), seg):
            if ch == ".":
                continue
            mat, step = _SEG[ch]
            if mats and mat in mats:
                mat = mats[mat]
            if direction == "up":
                px, py = x + s, y - i
            elif direction == "fwd":
                px, py = x + i, y + s
            else:            # "ground": lying on the floor beside the body
                px, py = x + i, y + s
            c.put(px, py, mat, step)


# --- composing ----------------------------------------------------------------

ORDER = ("cloak_back", "base", "shirt", "boots", "body", "gloves", "cloak", "shield",
         "helmet", "weapon")


def draw(look, p, only=None, skip=()):
    """The figure in pose `p`, a Canvas. `only` draws one gear layer alone
    on top of the bare body ("cloak_back" for the cloak's back part);
    `skip` leaves gear slots out."""
    if p["lying"]:
        stand = draw(look, dict(p, lying=False, kneel=False, arm="down", held=False, sway=False,
                                bob=0, lean=0, dim=0, flash=False), only, skip)
        c = stand.laid()
        g = Geo(look, POSES["stand"])
        wep = look.outfit.get("weapon")
        if wep and "weapon" not in skip and (only in (None, "weapon")):
            _weapon(c, wep, 1, F, "ground")
        return c.dimmed(p["dim"]) if p["dim"] else c
    g = Geo(look, p)
    c = Canvas()
    out = look.outfit

    def want(slot):
        return slot in out and slot not in skip and (only is None or only == slot)

    if "cloak" in out and "cloak" not in skip and only in (None, "cloak_back"):
        _cloak_back(c, g, out.get("cloak"), look)
    _back_extras(c, look, g, p)
    _arms(c, look, g, p, back=True, front=False)
    _legs(c, look, g, p)
    _torso(c, look, g, p)
    if want("shirt"):
        _shirt(c, g, out["shirt"])
    if want("boots"):
        _boots(c, g, out["boots"], look, p)
    if want("body"):
        _body_armour(c, g, out["body"])
    _arms(c, look, g, p, back=False, front=True)
    _torso_extras(c, look, g, p)
    for x in range(g.tx0, g.tx1 + 1):
        c.ink(x, g.seam)
    _head(c, look, g, p)
    _head_extras(c, look, g, p)
    if want("gloves"):
        _gloves(c, g, out["gloves"])
    if want("cloak"):
        _cloak_front(c, g, out["cloak"], look)
    if want("shield"):
        _shield(c, g, out["shield"])
    if want("helmet"):
        _helmet(c, g, out["helmet"])
    if want("weapon") and p["held"]:
        x, y, d = g.weapon
        _weapon(c, out["weapon"], x, y, d)
        hx, hy = g.front_hand
        c.put(hx, hy, "skin" if "gloves" not in out else
              ("steel" if out.get("gloves") == "gauntlets" else "leather"), 1)
    return c


def body_look(look):
    """The bare figure of `look`: no gear."""
    return look.but(outfit={})
