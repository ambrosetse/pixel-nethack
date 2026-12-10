"""The four-legged of the menagerie (menagerie.py): the dogs and jackals,
the cats and the giant beetle as kit grids (critters.py specs), and the
horses, unicorns and centaurs on a posable rig built in kit material
space -- body, neck and head, four legs that swing through a real walk
cycle, a mane and a tail that flick, a horn; a centaur's rider in place
of the neck -- so a horse walks, rears to strike, shies when hit, folds
to its knees and lies down, as itself.

    MAKERS {name: (make(name, variant) -> Body, count)}
"""

from critters import M, S, Spec
from kit import FOOT, Mat
from motion import Body, above_ground, blink, ground
from shapes import ellipse, line, polygon

# --- dogs, cats and the beetle, as grids --------------------------------------------

S["jackal"] = Spec([
    "..S.S.............",
    "..s.s.............",
    "..bbbb............",
    ".bb*bbb...........",
    "bbbebbb...........",
    "kbbbbbbbbbbbbbbb..",
    ".zpbbbbbbbbbbbbbbb",
    "...pbbbbbbbbbbbb.h",
    "....pvvvvvvvvvv..h",
    "....bb.v...v.bb..h",
    "....b..v...v..b..h",
    "....b..v...v..b...",
    "...ff.gg..gg.ff...",
], M(body=("leather", 4), bottom=("leather", 5), skin=("flesh", 3), hair=("leather", 2), feet=("leather", 3)),
    hip=9, vary=[{"mats": {"body": ("leather", 3)}}, {"over": [(["hhhh"], 7, 5)]}])

S["coyote"] = Spec([
    "...s.s..............",
    "...bbbb.............",
    "..bbbbbbhh..........",
    ".bbebbbbhhbbbbbbb...",
    "kbbbbbbhbbbbbbbbbbhh",
    ".zzpbbbbbbbbbbbbbhhh",
    "....pbbbbbbbbbbbb.hh",
    "....pbbbbbbbbbbb....",
    "....bb.bb...bb.bb...",
    "....b...b...b...b...",
    "....b...b...b...b...",
    "...ff..ff..ff..ff...",
], M(body=("umber", 4), bottom=("linen", 4), skin=("flesh", 3), hair=("ash", 3), feet=("umber", 3)),
    hip=8, vary=[{"mats": {"body": ("umber", 3)}}, {"mats": {"hair": ("umber", 2)}, "over": [(["k"], 2, 6)]}])

S["werejackal"] = Spec([
    "..s.s.......h.h.....",
    "..bbbb....hbhbhbh...",
    ".bbbbbb.hbbbbbbbbb..",
    "bbbebbbbbbbbbbbbbbb.",
    "kbbbbbbbbbbbbbbbbbbh",
    ".zzpbbbbbbbbbbbbbb.h",
    "..*.pbbbbbbbbbbbb..h",
    "....bb.bb...bb.bb...",
    "...bb...bb.bb...bb..",
    "...b.....b.b.....b..",
    "..ff....ff.ff...ff..",
], M(body=("leather", 2), bottom=("leather", 3), skin=("flesh", 2), hair=("ash", 2), feet=("leather", 1),
     eye=("crimson", 5)),
    hip=7, vary=[{"mats": {"body": ("umber", 2)}}, {"over": [(["k.k"], 9, 3)]}])

S["little dog"] = Spec([
    "..bb..............",
    ".bbbbb........h...",
    "bbbebb.......hh...",
    "kbbbbbbbbbbbbbh...",
    ".zbbbbbbbbbbbbb...",
    "..ppbbbbbbbbbbb...",
    "...pbbbbbbbbbbb...",
    "...bb.bb..bb.bb...",
    "...bb.bb..bb.bb...",
    "..ff.ff..ff.ff....",
], M(body=("linen", 5), bottom=("linen", 4), skin=("flesh", 3), hair=("linen", 5), feet=("linen", 3),
     accent2=("crimson", 3)),
    hip=7, over=[(["d", "d"], 5, 3)],
    vary=[{"over": [(["hh", "hh"], 8, 3)], "mats": {"hair": ("leather", 3)}},
          {"over": [(["hhh"], 4, 2)], "mats": {"accent2": ("azure", 3), "hair": ("umber", 3)}}])

S["dog"] = Spec([
    "...ss....................",
    "..sbbs...................",
    "..bbbbb..................",
    ".bbbbbbb.................",
    "bbbebbbbb................",
    "kbbbbbbbbbbbbbbbbbbbb..h.",
    ".zzbbbbbbbbbbbbbbbbbbbbh.",
    "...ppbbbbbbbbbbbbbbbbbh..",
    "....ppbbbbbbbbbbbbbbbb...",
    "....pbbbbbbbbbbbbbbbb....",
    "....bbb.bbb....bbb.bbb...",
    "....bb...bb....bb...bb...",
    "....bb...bb....bb...bb...",
    "....bb...bb....bb...bb...",
    "...fff..fff...fff..fff...",
], M(body=("linen", 5), bottom=("linen", 4), skin=("flesh", 3), hair=("linen", 5), feet=("linen", 3),
     accent2=("crimson", 3)),
    hip=10, over=[(["dd", "dd"], 7, 5)],
    vary=[{"over": [(["hhh", "hhhh", "hhh"], 13, 6)], "mats": {"hair": ("umber", 2)}},
          {"over": [(["hh.", "hhh"], 3, 2)], "mats": {"hair": ("ash", 2), "accent2": ("forest", 3)}}])

S["kitten"] = Spec([
    ".s.s..........",
    ".bbbb.......h.",
    "bbebbb......h.",
    "bbbbbb.....h..",
    ".zbbbbbbbbbb..",
    "..pbbbbbbbbb..",
    "..pbbbbbbbb...",
    "..bb.b..b.bb..",
    ".ff.ff.ff.ff..",
], M(body=("linen", 5), bottom=("linen", 4), skin=("flesh", 4), hair=("linen", 4), feet=("linen", 4),
     eye=("forest", 4)),
    hip=6, vary=[{"mats": {"body": ("saffron", 4), "hair": ("saffron", 3)}},
                 {"over": [(["hh"], 6, 4), (["hh"], 9, 5)], "mats": {"hair": ("ash", 2)}}])

S["housecat"] = Spec([
    ".s..s.............",
    ".bbbb..........hh.",
    "bbbbbb.........h..",
    "bebbeb........h...",
    "bbbbbbb......h....",
    ".zzbbbbbbbbbbbb...",
    "...bbhbbhbbhbbbb..",
    "...pbbbbbbbbbbbb..",
    "...pbbbbbbbbbbbb..",
    "...bb.bb...bb.bb..",
    "...bb.bb...bb.bb..",
    "..ff.ff...ff.ff...",
], M(body=("linen", 5), bottom=("linen", 4), skin=("flesh", 4), hair=("linen", 3), feet=("linen", 4),
     eye=("forest", 4)),
    hip=9, vary=[{"over": [(["h.h.h", ".h.h."], 5, 3)], "mats": {"hair": ("leather", 3)}},
                 {"mats": {"body": ("saffron", 4), "hair": ("saffron", 2)}}])

S["giant beetle"] = Spec([
    "..d.d.......................",
    "...d.d......................",
    "..aabbb.....bbbbbbbbbb......",
    ".aabbbbb..bbbbbbbbbbbbbbb...",
    "aabebbbbbbbbbBBbbbbbbbbbbb..",
    "a.bbbbbbbbbbBBbbbbbbbbbbbbb.",
    "..bbbbbbbbbbbbbbbbbbbbbbbbbb",
    "...bbbbbbbbbbbbjbbbbbbbbbbbb",
    "....bbbbbbbbbbjbbbbbbbbbbbb.",
    "....f.f..bbbbbjbbbbbbbbbbb..",
    "...f...f..f.f...f..f..f.....",
    "..f....f.f...f.f....f..f....",
    ".f....f..f...f.f.....f..f...",
], M(body=("ash", 2), hair=("ash", 0), accent=("ash", 4), accent2=("ash", 3), feet=("ash", 1), eye=("crimson", 4)),
    hip=9, vary=[{"mats": {"body": ("ash", 3)}}, {"mats": {"body": ("forest", 1)}, "over": [(["*"], 14, 3)]}])


# --- the horse rig ---------------------------------------------------------------------

HEAD = [
    "....ss.",
    "...bbbb",
    "..bebbb",
    ".bbbbbb",
    "bbbbbb.",
    "zbbb...",
]
RIDER_HEAD = [
    ".hhhh.",
    "hhhhhh",
    "hssssh",
    "sesses",
    "ssssss",
    ".szzs.",
]

# NetHack's horses and centaurs: rig sizes and features.
#   rx, ry   the body's half length and height; cx, cy its centre
#   leg      leg length is the rest down to FOOT
#   mane, tail: "flow" | "braid" | "spike" | "short"; horn; rider (centaur)
RIGS = {
    "pony": dict(cx=17, cy=20, rx=7, ry=3, mane="short", tail="short"),
    "horse": dict(cx=18, cy=18, rx=9, ry=4, mane="flow", tail="short", saddle=True),
    "white unicorn": dict(cx=18, cy=18, rx=9, ry=4, mane="flow", tail="flow", horn=True),
    "gray unicorn": dict(cx=18, cy=18, rx=9, ry=4, mane="braid", tail="braid", horn=True, low=-2),
    "black unicorn": dict(cx=18, cy=18, rx=9, ry=4, mane="spike", tail="spike", horn=True, low=True),
    "forest centaur": dict(cx=19, cy=20, rx=8, ry=3, mane=None, tail="flow", rider="bow"),
    "plains centaur": dict(cx=19, cy=20, rx=8, ry=3, mane=None, tail="short", rider="spear"),
}
MATS = {
    "pony": M(body=("leather", 3), hair=("leather", 1), skin=("flesh", 2), feet=("ash", 2)),
    "horse": M(body=("umber", 3), hair=("ash", 1), skin=("flesh", 2), feet=("ash", 2), leather=("leather", 2)),
    "white unicorn": M(body=("linen", 5), hair=("linen", 4), skin=("flesh", 4), feet=("brass", 3),
                       accent=("brass", 5)),
    "gray unicorn": M(body=("linen", 3), hair=("ash", 3), skin=("flesh", 3), feet=("ash", 2), accent=("linen", 5)),
    "black unicorn": M(body=("ash", 2), hair=("ash", 0), skin=("crimson", 2), feet=("ash", 1), accent=("steel", 5),
                       eye=("crimson", 5)),
    "forest centaur": M(body=("forest", 2), hair=("leather", 2), skin=("flesh", 3), feet=("ash", 2),
                        top=("forest", 3), wood=("leather", 3), metal=("steel", 4), accent=("leather", 2)),
    "plains centaur": M(body=("leather", 3), hair=("ash", 2), skin=("flesh", 3), feet=("ash", 2),
                        top=("brass", 3), wood=("leather", 3), metal=("steel", 4), accent=("leather", 2)),
}
VARY = {
    "pony": [{"mats": {"body": ("leather", 2), "hair": ("linen", 4)}}, {"spots": True}],
    "horse": [{"mats": {"body": ("umber", 2), "hair": ("ash", 0)}}, {"blaze": True, "mats": {"body": ("leather", 4)}}],
    "white unicorn": [{"mats": {"hair": ("brass", 4)}}, {"mats": {"accent": ("azure", 5), "hair": ("azure", 5)}}],
    "gray unicorn": [{"mats": {"body": ("linen", 3)}, "spots": True}, {"mats": {"hair": ("linen", 5)}}],
    "black unicorn": [{"mats": {"hair": ("crimson", 1)}}, {"scar": True}],
    "forest centaur": [{"mats": {"top": ("leather", 3), "hair": ("brass", 4)}},
                       {"mats": {"body": ("forest", 1)}, "scar": True}],
    "plains centaur": [{"mats": {"body": ("umber", 3), "hair": ("leather", 1)}},
                       {"mats": {"top": ("crimson", 3)}, "spots": True}],
}

# Poses: each leg's foot offset (front near, front far, hind near, hind far) as
# (dx, lift); how far the body sinks (drop) and the front rises (rear);
# the head's (dx, dy); the tail's swing; the eye; kneel / lie for death.
REST = {"feet": [(0, 0)] * 4, "drop": 0, "rear": 0, "head": (0, 0), "tail": 0, "shut": False, "kneel": 0}


def P(**kw):
    p = dict(REST)
    p.update(kw)
    return p


IDLE = [P(), P(drop=1), P(drop=1, shut=True, tail=1), P(head=(0, -1), tail=-1)]
IDLE_MS = [820, 520, 140, 520]
WALK = [P(feet=[(-2, 1), (1, 0), (1, 0), (-2, 1)], drop=0),
        P(feet=[(0, 0), (0, 0), (0, 0), (0, 0)], drop=1, tail=1),
        P(feet=[(1, 0), (-2, 1), (-2, 1), (1, 0)], drop=0),
        P(feet=[(0, 0), (0, 0), (0, 0), (0, 0)], drop=1, tail=-1)]
ATTACK = [P(rear=4, feet=[(-1, 5), (1, 4), (1, 0), (0, 0)], head=(1, -2), tail=1),
          P(rear=-1, feet=[(-3, 0), (-2, 0), (1, 0), (2, 0)], head=(-2, 2), tail=-1)]
HURT = [P(head=(2, -2), shut=True, feet=[(1, 0), (1, 0), (0, 0), (0, 0)], tail=1)]
DEATH = [P(kneel=1, shut=True, head=(0, 2)), P(kneel=2, shut=True, head=(-1, 4), tail=1), "lie"]


def _leg(m, top, foot, slot, step):
    """A leg two wide from `top` to `foot`, a hoof at the bottom."""
    (x0, y0), (x1, y1) = top, foot
    pts = line(x0, y0, x1, y1 - 1)
    for x, y in pts:
        m.set(x, y, (slot, step))
        m.set(x + 1, y, (slot, step - 1))
    m.set(x1, y1, ("feet", 0))
    m.set(x1 + 1, y1, ("feet", -1))


def horse_mat(name, p, vary):
    r = RIGS[name]
    m = Mat()
    cx, cy, rx, ry = r["cx"], r["cy"] + p["drop"], r["rx"], r["ry"]
    kneel = p["kneel"]
    if kneel:
        cy = FOOT - ry - (2 if kneel == 1 else 0)
    rear = p["rear"]
    # legs first (the far pair a shade darker, drawn under the body)
    hipy = cy + ry - 1
    xs = [cx - rx + 2, cx - rx + 4, cx + rx - 4, cx + rx - 2]
    order = [1, 3, 0, 2]
    for i in order:
        fx, lift = p["feet"][i]
        top_y = hipy - (rear if i < 2 else 0)
        if kneel:
            # folded: shins along the ground
            _leg(m, (xs[i], top_y), (xs[i] - 2, FOOT), "body", -1 if i % 2 else 0)
            continue
        _leg(m, (xs[i], top_y), (xs[i] + fx, FOOT - lift), "body", -1 if i % 2 else 0)
    # body: front rises with `rear`
    body = set()
    for x, y in ellipse(cx, cy, rx, ry):
        t = (cx + rx - x) / (2.0 * rx)
        body.add((x, y - int(rear * t + 0.5)))
    m.fill(body, "body")
    m.fill([(x, y) for x, y in body if y >= cy + ry - 1 and abs(x - cx) < rx - 2], "body", -1)
    # tail
    tx, ty = cx + rx, cy - ry + 1
    sw = p["tail"]
    tail = r["tail"]
    if tail == "flow":
        pts = [(tx, ty), (tx + 2, ty + 1), (tx + 3 + sw, ty + 4), (tx + 3 + sw, ty + 8), (tx + 2 + sw, ty + 10)]
    elif tail == "braid":
        pts = [(tx, ty), (tx + 2, ty + 2), (tx + 2 + sw, ty + 7)]
    elif tail == "spike":
        pts = [(tx, ty), (tx + 3, ty - 1 + sw), (tx + 5, ty + sw)]
    else:
        pts = [(tx, ty), (tx + 2, ty + 2 + sw), (tx + 2, ty + 5)]
    for (a, b), (c, d) in zip(pts, pts[1:]):
        for x, y in line(a, b, c, d):
            m.set(x, y, ("hair", 0))
            if tail == "flow":
                m.set(x + 1, y, ("hair", -1))
            elif tail == "braid" and (x + y) % 2:
                m.set(x + 1, y, ("hair", 1))
    hx, hy = p["head"]
    if r.get("rider"):
        _rider(m, r, cx, cy - rear, rx, ry, p, vary)
    else:
        low = 3 if r.get("low") else 0
        # neck
        nx, ny = cx - rx + 1, cy - 1 - rear
        top = (nx - 3 + hx, ny - 8 + low + hy)
        neck = polygon([(nx, ny + 1), (nx + 5, ny - 1), (top[0] + 4, top[1] + 2), (top[0], top[1] + 3)])
        m.fill(neck, "body")
        # mane along the neck's back
        mane = r["mane"]
        if mane:
            for y in range(top[1], ny):
                row = [x for x, yy in neck if yy == y]
                if not row:
                    continue
                x = max(row)
                m.set(x, y, ("hair", 0))
                if mane in ("flow", "braid"):
                    m.set(x + 1, y + (1 if mane == "flow" else 0), ("hair", -1 if (y % 2 or mane == "flow") else 1))
                if mane == "spike" and y % 2:
                    m.set(x + 1, y - 1, ("hair", 0))
        head = HEAD
        if p["shut"]:
            head = [row.replace("e", "b") for row in head]
        m.paint(head, top[0] - 3, top[1] - 1, legend=_LEG)
        if r.get("horn"):
            for i in range(5):
                m.set(top[0] + 1 - i // 2 - (i > 3), top[1] - 2 - i, ("accent", 1 if i % 2 else 0))
    if r.get("saddle") and not kneel:
        sx = cx - 2
        top_y = min(y for x, y in body if x == sx)
        for x in range(sx - 2, sx + 4):
            yy = min(y for xx, y in body if xx == x)
            m.set(x, yy - 1, ("leather", 0))
            m.set(x, yy, ("leather", -1))
        m.set(sx - 2, top_y - 2, ("leather", 1))
        for y in range(top_y + 1, cy + ry + 2):
            m.set(sx + 1, y, ("leather", -1))
    if vary.get("spots"):
        for i, (x, y) in enumerate(sorted(body)):
            if (x * 7 + y * 3) % 11 == 0 and y < cy + ry - 1:
                m.set(x, y, ("body", -2))
    if vary.get("blaze") and not r.get("rider"):
        pass
    if vary.get("scar"):
        for i in range(3):
            m.set(cx - 2 + i, cy - 2 + i, ("skin", -1))
    return m


def _rider(m, r, cx, cy, rx, ry, p, vary):
    """A centaur's upper body over the front of the horse body."""
    hx, hy = p["head"]
    x0 = cx - rx
    top = cy - 13 + max(0, hy)
    torso = [(x, y) for y in range(top + 6, cy) for x in range(x0, x0 + 5 + (y > top + 9))]
    m.fill(torso, "top")
    m.paint(RIDER_HEAD if not p["shut"] else [row.replace("e", "s") for row in RIDER_HEAD],
            x0 - 1 + hx // 2, top, legend=_LEG)
    arm_y = top + 7
    weapon = r["rider"]
    if weapon == "bow":
        # arms out to the bow before the face
        for x, y in line(x0, arm_y, x0 - 3, arm_y + (-2 if p["rear"] else 0)):
            m.set(x, y, ("skin", 0))
        bx = x0 - 4
        for y in range(arm_y - 6, arm_y + 5):
            d = abs(y - (arm_y - 1))
            m.set(bx + (1 if d > 4 else 0), y, ("wood", 0))
        for y in range(arm_y - 5, arm_y + 4):
            m.set(bx + 2, y, ("metal", 1))
    else:
        for x, y in line(x0, arm_y, x0 - 2, arm_y + 1):
            m.set(x, y, ("skin", 0))
        sx = x0 - 3 + (hx if p["rear"] else 0)
        for y in range(arm_y - 9, arm_y + 9):
            m.set(sx, y, ("wood", 0))
        for y in range(arm_y - 12, arm_y - 9):
            m.set(sx, y, ("metal", 1))
            m.set(sx - 1, y + 1, ("metal", 0))
    if vary.get("scar"):
        m.set(x0 + 1, top + 3, ("skin", -2))
        m.set(x0 + 2, top + 4, ("skin", -2))


_LEG = None


def _legend():
    global _LEG
    if _LEG is None:
        from critters import CRIT
        _LEG = CRIT
    return _LEG


class HorseBody(Body):
    """A horse, unicorn or centaur, posed by the rig for every frame."""

    def __init__(self, name, vary):
        _legend()
        self.name, self.vary = name, vary
        mats = dict(MATS[name])
        mats.update(vary.get("mats", {}))
        super().__init__(self.pose(IDLE[0]), mats, gait="legs", ms=IDLE_MS, defaults={})

    def pose(self, p):
        if p == "lie":
            m = horse_mat(self.name, P(kneel=2, shut=True), self.vary)
            return ground(blink(_lie(m)), centre=True)
        return horse_mat(self.name, p, self.vary)

    def poses(self):
        out = {"idle": IDLE, "walk": WALK, "attack": ATTACK, "hurt": HURT, "death": DEATH}
        return {k: [above_ground(self.pose(p)) for p in v] for k, v in out.items()}


def _lie(m):
    """On its side: the legs stretched out level toward the viewer."""
    from motion import squash
    return squash(m, 0.7)


def horse(name, v=0):
    return HorseBody(name, VARY[name][v - 1] if v else {})


MAKERS = {n: (horse, 1 + len(VARY[n])) for n in RIGS}
