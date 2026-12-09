"""Hand-drawn creatures as material grids (figure.py), and the frames they
move in.

Each SHAPES entry is one creature's drawing: a grid (or two -- the second
its other frame, for wings and flickers), its breath line and whether it
floats. The drawings are of bodies, not colours: kinds/monsters.py
paints the early monsters with them in their own materials, and the
class plans (classes.py) use the same drawings as the body of a whole
class -- a wolf is the dog drawing in grey, larger -- so the generated
monsters share their hand-drawn kin's line.

Side views face left. A grid's bottom row stands on the ground line
(FOOT) and it is centred, unless it floats.

    draw(shape, mats, frame=0, extra=(), dx=0, lift=0)
"""

from figure import scaled, stretched
from sprite import TILE

FOOT = 29

S = {}


def shape(name, rows, hip=None, alt=None, float_=0):
    """Register a drawing. `hip`: rows above it (grid rows) breathe in
    frame 1; `alt`: a second grid for frame 1 instead; `float_`: pixels
    above the ground it hovers (it bobs a pixel in frame 1)."""
    S[name] = {"rows": rows, "hip": hip, "alt": alt, "float": float_}


def origin(rows, float_=0, dx=0, lift=0):
    w = max(len(r) for r in rows)
    return (TILE - w) // 2 + dx, FOOT + 1 - len(rows) - float_ - lift


def fit(name, scale):
    """The largest factor up to `scale` at which drawing `name` still fits
    the tile with room for its outline (and its float)."""
    d = S[name]
    if scale < 1:
        return scale
    w = max(len(r) for r in d["rows"])
    h = len(d["rows"])
    room_w, room_h = TILE - 2, FOOT - d["float"]
    return max(1.0 if scale >= 1 else scale, min(scale, room_w / w, room_h / h))


GAIT = {}     # drawing -> how it moves (motion.GAITS); legs unless named here
for _g, _names in (("slime", "blob jelly pudding cube"),
                   ("serpent", "snake cobra naga naga_hatchling worm worm_tail baby_worm sea_serpent eel centipede"),
                   ("rooted", "lichen mold mushroom fungus_tendrils trapper mimic piercer"),
                   ("upright", "kobold gnome dwarf hobbit orc goblin giant umber_hulk golem ape hunched zruty "
                               "squid ghost wraith")):
    for _n in _names.split():
        GAIT[_n] = _g


def gait_of(name):
    d = S[name]
    if name in GAIT:
        return GAIT[name]
    if d["alt"]:
        return "wings"
    if d["float"]:
        return "float"
    return "legs"


def draw(name, mats, frame=0, extra=(), dx=0, lift=0, flip=False, finish=None, scale=1.0, box=None, size=None):
    """Creature `name` in materials `mats`, as a motion.Body (its still
    is .still(), its frames .anim()). `extra`: more layers, each (rows,
    x, y) relative to the drawing's top left, drawn over it (or under it
    when the tuple has a fourth item "under"). `finish(m, ox, oy)` may
    touch the material map up. `scale` draws it larger, as far as the
    tile allows (fit), extras and all; `box` (w, h), when given, is the
    most it may fill (kit.BOX of its size): a drawing larger than that is
    drawn smaller; a tiny or small one (`size` 0 or 1) grows to fill its
    box (kit.fill). `frame` is kept for the callers' sake; the frames are
    the Body's."""
    import kit
    from kit import Mat
    from motion import Body, paint as mpaint
    d = S[name]
    f = fit(name, scale)
    fx = f
    if box is not None:
        w = max(len(r) for r in d["rows"]) + 2
        h = len(d["rows"]) + 2 + d["float"]
        f = min(f, box[0] / w, box[1] / h) if (w * f > box[0] or h * f > box[1]) else f
        fx = f
        if size in (0, 1):
            fx, f = kit.fill(w, h, size)
        elif scale > 1 and box[0] >= TILE - 2:
            # above human size a body grows in width and bulk, not height
            fx = max(f, min(scale * 1.15, box[0] / w))
            f = max(f, min(scale, (box[1] - 2 - d["float"]) / len(d["rows"])))
    base = stretched(d["rows"], fx, f)
    ox, oy = origin(base, d["float"], dx, lift)
    layers = [(stretched(e[0], fx, f), int(e[1] * fx + 0.5), int(e[2] * f + 0.5), e[3] if len(e) > 3 else None)
              for e in extra]

    def compose(rows):
        m = Mat()
        for rws, x, y, where in layers:
            if where == "under":
                mpaint(m, rws, ox + x, oy + y)
        mpaint(m, rows, ox, oy, flip)
        for rws, x, y, where in layers:
            if where != "under":
                mpaint(m, rws, ox + x, oy + y)
        if finish:
            finish(m, ox, oy)
        return m
    alt = compose(stretched(d["alt"], fx, f)) if d["alt"] else None
    hip = oy + int(d["hip"] * f + 0.5) if d["hip"] is not None else None
    return Body(compose(base), mats, hip=hip, alt=alt, gait=gait_of(name))


# --- small things on the ground ----------------------------------------------

shape("newt", [
    "...bBb..............",
    "..bBBBbv.........vv.",
    ".BkBbbbbbbbbbbbbbbvv",
    "BBbbbaaabbbbbbbbv...",
    ".vvaaaaavvbbbvv.....",
    "...v..v....v..v.....",
], hip=4)

shape("rat", [
    ".....bb.................",
    "....bBBv...BBBBbb.......",
    "...BBBBbbBBBBBBBbbv.....",
    "..BBkBBbBBBBBBBbbbbv....",
    ".BBBBBbBBBBBbbbbbbbbv...",
    "*BBBbbbbbbbbbbbbbbbbvv..",
    ".aaavvbbbbbbbbbbbbvvv.v.",
    "...vv..vv.....vv.vv....v",
    "...v...v.......v..v...vv",
], hip=7)

shape("big_rat", [
    "......bb...................",
    ".....bBBv....BBBBbbb.......",
    "....BBBBbbBBBBBBBBBbbv.....",
    "...BBBBBbBBBBBBBBBbbbbv....",
    "..BBkBBbBBBBBBBBBbbbbbbv...",
    ".BBBBBbBBBBBBBBBbbbbbbbbv..",
    "*BBBBbbbBBBbbbbbbbbbbbbbv..",
    ".aaabbbbbbbbbbbbbbbbbbvvv..",
    "..aavvbbbbbbbbbbbbbvvv..vv.",
    "....vv..vv.....vv..vv....v.",
    "....vv..v.......v..vv....vv",
], hip=8)

shape("grid_bug", [
    "..d.....d..",
    "...d...d...",
    "..dBBBBBd..",
    "ddBkBBkBbdd",
    "..BBBbBBb..",
    "ddBBbbbbvdd",
    "..BbbbbVv..",
    ".d.vvvvv.d.",
    "d.........d",
], hip=6)

shape("ant", [
    "..d.d..................",
    "...d.d.................",
    "..bBBv....BBb...BBBBb..",
    ".BkBBbv..BBbbv.BBBBbbv.",
    ".BBBbbvvBBbbbvBBBbbbbbv",
    "..vbbv..vbbbv.vbbbbbbv.",
    "..d..d..d..d..d..dvv...",
    ".d..d..d..d..d..d......",
    "d..d..d..d...d...d.....",
], hip=5)

shape("beetle", [
    "...d...........................",
    "..d.d..........................",
    "..dd....BBBBBBBbbbb............",
    "..d...BBBBBBBBBBbbbbbv.........",
    ".bBbvBBBBBBBBbBBbbbbbbv........",
    "bBkbvBBBBBBBbbBbbbbbbbbv.......",
    "BBBbvBBBBBBbbbbbbbbbbbbbv......",
    ".vbbvbbbbbbbbvbbbbbbbbbvv......",
    "..vv.vbbbbbbbvbbbbbbbvvv.......",
    "...d..vvvvvvvvvvvvvvvv.........",
    "..d..d...d...d...d...d.........",
    ".d..d...d...d...d...d..........",
], hip=9)

shape("blob", [
    "......bbBBb.....",
    "....bBBBBBBbb...",
    "...bB*BBBBBbbv..",
    "..bBBBkBBBkbbbv.",
    "..BBBBBBBBBbbbv.",
    ".bBBBBBbbbbbbbvv",
    ".bBBbbbbbbbbbbvv",
    "..vvbbbbbbbbvvv.",
    "....vvvvvvvvv...",
], hip=4)

# --- molds and lichens: low growths ------------------------------------------

shape("lichen", [
    "....a..........a....",
    "...aBa...a....aBa...",
    "..BBbBa.aBa..aBbB...",
    ".BBbbBbaBbBa.BbbbB..",
    "BBbBBbbbBbbBBbBbbbv.",
    "BbbbBbbvbbbbbbbbBbbv",
    ".vbbbbvvvbbvvbbbbvv.",
    "..vvvvv..vvv.vvvv...",
], hip=3)

shape("mold", [
    "......a..a..a.......",
    "....a.BaBBaBa.a.....",
    "...aBBBBBBBBBBBa....",
    "..aBBBBbBBBBBbbba...",
    ".aBBBbBBBBBbBBbbbv..",
    ".BBbBBBBBbBBBbbbbv..",
    "aBBBBBbBBBBbbbbbbbv.",
    ".BBbbbbbbbbbbbbbbvv.",
    "..vvbbvvbbvvbbvvvv..",
    "...vv..vv..vv..vv...",
], hip=4)

# --- animals -------------------------------------------------------------------

shape("jackal", [
    "..B.b.................",
    ".BBbbv................",
    ".BkBbv................",
    "BBBBbbv......aa.......",
    "*aBBbbBBBBBBbbaaaa....",
    ".aaBbBBBBBBBbbbbbaa...",
    "...vBBBBBBBbbbbbbvaa..",
    "...vbbbbbbbbbbbbbv.a..",
    "....vb.vb....vb.vv....",
    "....vb.vb....vb..v....",
    "....vv..v....v...v....",
    "...vv..vv...vv..vv....",
], hip=8)

shape("coyote", [
    ".BB.bb..................",
    ".BBbbbv.................",
    ".BBkBbv.................",
    "BBBBBbbv................",
    "*aBBBbbBBBBBBBbbb.......",
    ".aaBBbBBBBBBBBbbbbaaa...",
    "...vBBBBBBBBBbbbbbvaaaa.",
    "...vbbbbbbbbbbbbbbv.aaaa",
    "....vb.vb.....vb.vv..aa.",
    "....vb.vb.....vb..v.....",
    "....vb.vb.....vb..v.....",
    "...vv..vv....vv..vv.....",
], hip=8)

shape("dog", [
    "..BB......................",
    ".BBBb.....................",
    "BBkBbv...............b....",
    "BBBBbbv..............bv...",
    "*aBBbbbBBBBBBBBbbbbbbv....",
    ".aaBbbBBBBBBBBBbbbbbbv....",
    "..vvBBBBBBBBBBBbbbbbbv....",
    "...vbbbbbbbbbbbbbbbbbv....",
    "....vbb.vb.....vbb.vb.....",
    "....vb..vb.....vb..vb.....",
    "....vb..vb.....vb..vb.....",
    "...vvv.vvv....vvv.vvv.....",
], hip=8)

shape("kitten", [
    ".B..B.............",
    ".BBBBb............",
    "BBBBBbv...........",
    "BkBBkbv.......bv..",
    "BBBaBbbBBBBBbbbv..",
    ".vaaabBBBBBBbbbv..",
    "...vBBBBBBBbbbbv..",
    "...vbbbbbbbbbbbv..",
    "...vb.vb..vb.vbv..",
    "..vv..vv.vv..vv...",
], hip=7)

shape("cat", [
    ".B...B..................",
    ".BB.BBb.................",
    "BBBBBbbv................",
    "BkBBBkbv...........bv...",
    "BBBaBBbv............bv..",
    ".BaaabbBBBBBBBBbbbbbbv..",
    "..vvvBBBBBBBBBBBbbbbbvv.",
    "....vBBBBBBBBBbbbbbbvv..",
    "....vbbbbbbbbbbbbbbbv...",
    "....vbb.vb......vbb.vb..",
    "....vb..vb......vb..vb..",
    "...vvv.vvv.....vvv.vvv..",
], hip=9)

shape("pony", [
    "...hh..................",
    "..hBBb.................",
    ".hBBBbv................",
    ".BBkBbbh...............",
    "BBBBBbbhh..............",
    "BBaBbbbbhh.............",
    ".aa.vbbbbBBBBBBBBbb....",
    ".....vbBBBBBBBBBbbbbhh.",
    "......BBBBBBBBBbbbbbvhh",
    "......vbbbbbbbbbbbbv.hh",
    "......vbb.vb...vbb.vb.h",
    "......vb..vb...vb..vb..",
    "......vb..vb...vb..vb..",
    "......vb..vb...vb..vb..",
    ".....aaa.aaa..aaa.aaa..",
], hip=10)

shape("horse", [
    "....hh.......................",
    "...hBBb......................",
    "..hBBBbv.....................",
    "..BBkBbbh....................",
    ".BBBBBbbhh...................",
    "BBBBBbbbbhh..................",
    "BBaBbbbbbbhh.................",
    ".aa.vbbbbbBBBBBBBBBBbbb......",
    ".....vbbBBBBBBBBBBBBbbbbbhh..",
    "......BBBBBBBBBBBBBBbbbbbvhh.",
    "......vbbbbbbbbbbbbbbbbbv.hh.",
    "......vbb.vb......vbb.vb..hh.",
    "......vb..vb......vb..vb...h.",
    "......vb..vb......vb..vb.....",
    "......vb..vb......vb..vb.....",
    "......vb..vb......vb..vb.....",
    ".....aaa.aaa.....aaa.aaa.....",
], hip=11)

# --- flyers ----------------------------------------------------------------------

shape("bat", [
    "Bb...............bv",
    "BBb.............bbv",
    "BBBb..b...b....bbbv",
    ".BBbb.bbBbb...bbbv.",
    ".BBBbbbkbkbbbbbbbv.",
    "..BbbbBBbbbbbbbbv..",
    "..vbv.vbbbv.vbbv...",
    "...v...vbv....v....",
    "........v..........",
], float_=10, alt=[
    "...................",
    "...................",
    "......b...b........",
    ".....bbBbbbb.......",
    "..BBbbbkbkbbbbbbv..",
    ".BBBBBBBbbbbbbbbbv.",
    "BBBbbbbvbbbvbbbbbbv",
    "BBb.v...vbv....v.bv",
    "Bv......v.......vv.",
])

shape("eye", [
    "....vbbbbbv....",
    "..vbBBBBBbbbv..",
    ".vBB*BBBBBBbbv.",
    ".bBBBaaaaaBbbb.",
    "vBBBaGGGGraBbbv",
    "bBBaGGkkkGraBbb",
    "bBBaGGkkkrraBbv",
    "bBBaGrrrrriaBbv",
    "vBbbairrriabbbv",
    ".bbbbaaaaabbbv.",
    ".vbbbbbbbbbbbv.",
    "..vvbbbbbbbvv..",
    "....vvvvvvv....",
], float_=6)

shape("light", [
    "......G......",
    "..G...G...G..",
    "...G.GGG.G...",
    "....GG*GG....",
    ".GGGG***GGGG.",
    "....GG*GG....",
    "...G.GGG.G...",
    "..G...G...G..",
    "......G......",
], float_=9, alt=[
    ".............",
    "......G......",
    "...G..G..G...",
    "....GrGrG....",
    "..GGG***GGG..",
    "....GrGrG....",
    "...G..G..G...",
    "......G......",
    ".............",
])

shape("imp_winged", [
    ".Aa.......aA.",
    "AAac.b.b.caAA",
    "AAAcbBBbbcaAA",
    ".AacBkBkbcaA.",
    "..ccBBBbbcc..",
    "....vBBbv....",
    "...vBBbbbv...",
    "..bvBBbbbvb..",
    "....Bbbbv....",
    "....Bb.bv....",
    "...vv..vv....",
], hip=5, float_=3)

# --- small folk ------------------------------------------------------------------
# Front views, a big head on a short body; `t`/`p`/`f` dress them.

shape("kobold", [
    "..B.....B...",
    "..BBbbbbBv..",
    ".BBBBBBbbv..",
    "BeBBBeBbbv..",
    "BBBBBBbbbv..",
    "*a*aBbbbv...",
    ".vaaabbv....",
    "...tTTTty...",
    "..tTTTTTty..",
    ".BtTTTTtyvb.",
    ".BtTTTTtyvb.",
    ".v.aaaaac.v.",
    "...bBb.bbv..",
    "...bB..bv...",
    "...bB..bv...",
    "..vvv.vvv...",
], hip=11)

shape("gnome", [
    ".....A......",
    "....AAc.....",
    "....AAc.....",
    "...AAAac....",
    "...AAAac....",
    "..AAAAAacc..",
    ".cAAAAAAAac.",
    "..SSkSSkSs..",
    "..SSSSzSSs..",
    "..HHHSSHHh..",
    "..HHHHHHhj..",
    ".TtHHHHhjyt.",
    ".STTTHhjtys.",
    ".s.aaaaac.z.",
    "...pPp.pq...",
    "...pP..pq...",
    "..fff.fff...",
], hip=13)

shape("dwarf", [
    "....MMMm.....",
    "...MMMMmmn...",
    "..MMMMMMmmn..",
    ".nmmmmmmmmnn.",
    "..SkSSSkSs...",
    "..SSSSzSSs...",
    ".HHHSSSHHhj..",
    ".HHHHHHHHhj..",
    "TTHHHHHHhjyt.",
    "TTTHHHHhjyyt.",
    "STTTHHhjtyyts",
    "SsTTThjttyyzs",
    ".s.aaaAaac.z.",
    "...pPPppq....",
    "...pPp.pq....",
    "...pPp.pq....",
    "..fFFf.ffg...",
    "..gggg.ggg...",
], hip=13)

shape("hobbit", [
    "...jhHhj....",
    "..hHHHHhj...",
    ".hHHhHHhhj..",
    ".hSSSSSShj..",
    ".hSkSSkSsj..",
    "..SSSSSSs...",
    "...zSSzs....",
    "..tTaTTty...",
    ".tTTaTTtty..",
    ".tTTaTTtyt..",
    ".STTaTTtyz..",
    ".s.pPPpq.z..",
    "...pP.pq....",
    "...pP.pq....",
    "...sS.sz....",
    "..sSSsSzz...",
], hip=11)

shape("orc", [
    "....jhhhj.....",
    "...hBBBBbj....",
    ".B.BBBBBBbv.b.",
    ".BBBeBBBeBbbb.",
    "..BBBBBBBbbv..",
    "..BBBvvvBbbv..",
    "..B*BvBv*bv...",
    "...vbbbbbv....",
    "..tTTMMTTty...",
    ".tTTTMMTTtty..",
    "BtTTTTTTttyyb.",
    "BbTTTTTTttyyv.",
    "BbTTTTTtttyyv.",
    "Bb.aaaaaaac.v.",
    "v..pPPPppq..v.",
    "...pPPqppq....",
    "...pPq.ppq....",
    "...pPq.ppq....",
    "..fFFg.fFFg...",
    "..gggg.gggg...",
], hip=14)

shape("goblin", [
    "..B.....B...",
    "..BBjhhjBb..",
    "...BBBBBbv..",
    "..BeBBBebv..",
    "..BBBBBbbv..",
    "...B*vv*v...",
    "...vbbbbv...",
    "..tTTTTty...",
    ".BtTTTTtyv..",
    ".BtTTTTtyv..",
    ".v.aaaac.v..",
    "...pP.pq....",
    "...pP.pq....",
    "..fff.fff...",
], hip=10)
