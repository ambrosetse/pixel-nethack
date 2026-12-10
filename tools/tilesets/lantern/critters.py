"""The small creatures of the menagerie (menagerie.py), each drawn one by
one as a kit material grid at its NetHack size (kit.BOX), facing left,
with the frames only it has: a bee's and a bat's wing beat, a rat's tail
flick, an ant's antennae, the floating eye's lid, a mold's puff of spores.

Grids are in CRIT letters: kit.LEGEND, with the body as its own slot --

    body b B v V (base, lit, shaded, deep)   belly / second coat p P q
    markings h H j    skin s S z   horns, claws, beaks a A c
    accent2 d D x     glow r G i   eye e   ink k   white *
    feet f F g        weapons m M n (metal) and w W u (wood)

Drawn flat: the kit lights them (form light, rim, outline). Hand steps are
for what the light cannot know -- a stripe, a belly, a far leg.

    spec(name) -> Spec       the drawing, its gait, materials and variants
"""

from kit import LEGEND

CRIT = dict(LEGEND)
CRIT.update({"b": ("body", 0), "B": ("body", 1), "v": ("body", -1), "V": ("body", -2)})


class Spec:
    """One creature's drawing.

    rows     the grid (CRIT letters); `alt` its other wing beat
    gait     motion.GAITS key; `lift` pixels it hovers; `hip` grid row
             above which it breathes (None: none)
    mats     {slot: (ramp, level)}
    vary     its variants: [{"mats": {...}, "over": [(rows, x, y)],
             "under": [...]}]; markings, coat shade, scars or gear
    tweak    motion tweak(name, i, mat, spec) for its own motion, or None
    """

    def __init__(self, rows, mats, gait="legs", hip=None, alt=None, lift=0, vary=(), tweak=None, ms=None,
                 over=()):
        self.rows, self.mats, self.gait, self.hip, self.alt = rows, mats, gait, hip, alt
        self.lift, self.vary, self.tweak, self.ms, self.over = lift, list(vary), tweak, ms, list(over)


S = {}


def spec(name):
    return S[name]


def M(**kw):
    """Materials: eye ink and white glints unless given."""
    d = {"eye": ("ash", 0)}
    d.update(kw)
    return d


# --- tiny things (kit.BOX[0]: 12 x 11 inside the outline) -----------------------

S["newt"] = Spec([
    "..bbb........",
    ".bbbbb.......",
    "be*bbhbbb....",
    "kbbbbbbbbhbbb",
    ".qqqqqqqbb..b",
    ".f..g..f..g..",
], M(body=("brass", 3), bottom=("saffron", 4), hair=("saffron", 3), feet=("brass", 2)), hip=4,
    vary=[{"mats": {"hair": ("crimson", 3)}},
          {"mats": {"body": ("brass", 2), "bottom": ("saffron", 3)}, "over": [(["h.h"], 6, 1)]}])

S["gecko"] = Spec([
    "...........b",
    "..bbb.....bb",
    ".bbbbbb..bb.",
    "bebbhbbhbbb.",
    "kbbbbbbbbb..",
    ".fpppppppf..",
    "f.f....f.f..",
], M(body=("forest", 3), bottom=("forest", 4), hair=("forest", 1), feet=("forest", 4)), hip=5,
    vary=[{"mats": {"body": ("forest", 2), "hair": ("brass", 3)}},
          {"over": [(["h..h..h"], 2, 2)]}])

S["sewer rat"] = Spec([
    "....S.......",
    "...ss.......",
    "..sbbbbbb...",
    ".be*bbbbbbb.",
    "kbbbbbbbbbb.",
    ".zpppvvvvvvs",
    "..g.f..g.f.s",
    "..........s.",
    "...........s",
], M(body=("leather", 3), bottom=("leather", 4), skin=("flesh", 4), feet=("flesh", 3), eye=("crimson", 4)),
    hip=6, vary=[{"mats": {"body": ("leather", 2), "bottom": ("leather", 3)}},
                 {"over": [(["hh"], 6, 3), (["h"], 8, 4)], "mats": {"hair": ("leather", 2)}}])

S["giant rat"] = Spec([
    "..sss.......",
    ".sbbsbbbbb..",
    ".bbbbbbbbbbb",
    "bebbbbbbbbbb",
    "kbbbbbbbbbbb",
    "zzpbbbbbbbbb",
    ".pppbbbbbbbb",
    "..ff.f.ff.fs",
    "..........ss",
], M(body=("umber", 3), bottom=("umber", 4), skin=("flesh", 4), feet=("flesh", 3), eye=("ash", 0)), hip=7,
    vary=[{"mats": {"body": ("umber", 2)}, "over": [(["*"], 3, 3)]},
          {"over": [(["jj.", ".jj"], 6, 2)], "mats": {"hair": ("umber", 1)}}])

S["wererat"] = Spec([
    "..ss......",
    ".sbbs.....",
    ".bbbbbb...",
    "bebbbbb...",
    "kbbbbbbb..",
    ".zbbbbbb..",
    ".sspbbbbb.",
    ".sspbbbbb.",
    "..ppbbbbbs",
    "...bbb.bbs",
    "..fff.ffs.",
], M(body=("leather", 2), bottom=("leather", 3), skin=("flesh", 3), feet=("flesh", 2), eye=("crimson", 5)),
    gait="upright", hip=8,
    vary=[{"mats": {"body": ("ash", 3), "bottom": ("ash", 4)}},
          {"over": [(["jjj"], 3, 5)], "mats": {"hair": ("crimson", 1)}}])

S["grid bug"] = Spec([
    "..d.....d..",
    "...d...d...",
    "..bbbbbbb..",
    "ddbebbbebdd",
    "..bbbhbbb..",
    "ddbbbbbbbdd",
    "..bbbbbbb..",
    ".d.......d.",
    "d.........d",
], M(body=("violet", 3), accent2=("violet", 2), hair=("violet", 4), eye=("azure", 5)), hip=6,
    vary=[{"mats": {"body": ("violet", 2), "hair": ("azure", 4)}},
          {"over": [(["hhh"], 4, 6)]}])

S["giant ant"] = Spec([
    "d..d........",
    "d.d.........",
    ".d.d........",
    ".bbb.bb..bb.",
    "be*bbbbbbbbb",
    "cbbbbbbbbbbb",
    "..g.fg..vvv.",
    ".g.f..g.....",
    "g..f...g....",
], M(body=("umber", 2), accent=("umber", 1), accent2=("umber", 1), feet=("umber", 1), eye=("ash", 0)), hip=6,
    vary=[{"mats": {"body": ("umber", 3)}}, {"over": [(["hh"], 9, 4)], "mats": {"hair": ("saffron", 2)}}])

S["soldier ant"] = Spec([
    "d..d........",
    ".dd.......bb",
    ".bbb.bb..bbb",
    "bebbbbbbbbbb",
    "aabbbbbbbbb.",
    "a.f.ff..bba.",
    ".f.f..f...a.",
    "f..f...f....",
], M(body=("azure", 2), accent=("steel", 4), accent2=("azure", 1), feet=("azure", 1), eye=("crimson", 4)),
    hip=5, vary=[{"mats": {"body": ("azure", 1)}}, {"over": [(["*"], 2, 2), (["hh"], 9, 2)],
                                                     "mats": {"hair": ("azure", 4)}}])

S["fire ant"] = Spec([
    ".d.d....r...",
    "..d.d..rGr..",
    ".bbbb.bbrbb.",
    "bebbbbbbbbbb",
    "abbbbbbbbbbb",
    ".f.f.f.bbbb.",
    "f.f.f.f.....",
], M(body=("crimson", 3), accent=("crimson", 1), accent2=("crimson", 1), feet=("crimson", 1),
     glow=("saffron", 4), eye=("brass", 4)), hip=4,
    vary=[{"mats": {"glow": ("brass", 4)}}, {"mats": {"body": ("crimson", 2), "hair": ("crimson", 1)}, "over": [(["h"], 9, 3)]}])

S["killer bee"] = Spec([
    ".....rr.....",
    "....rrrr....",
    ".dd..rr.....",
    "bbb.hbhbhb..",
    "bebbhbhbhbbk",
    "bbb.hbhbhb..",
    "..f..f.f....",
], M(body=("brass", 3), hair=("ash", 1), accent2=("ash", 1), feet=("ash", 2), glow=("azure", 5), eye=("ash", 0)),
    gait="wings", lift=6, alt=[
    "............",
    "............",
    ".dd.........",
    "bbb.hbhbhb..",
    "bebbrrrrhbbk",
    "bbb.rrrrhb..",
    "..f..rr.....",
], vary=[{"mats": {"body": ("saffron", 4)}}, {"mats": {"hair": ("umber", 1)}}])

S["bat"] = Spec([
    "bb..s..s..bb",
    "bbb.bbbb.bbb",
    "bbbbebebbbbb",
    ".bbbbbbbbbb.",
    "..bb.bb.bb..",
    "...b..b.b...",
], M(body=("umber", 2), skin=("flesh", 2), eye=("crimson", 4)), gait="wings", lift=10, alt=[
    "....s..s....",
    "....bbbb....",
    "..bbebebbb..",
    ".bbbbbbbbbb.",
    "bbb..bb..bbb",
    "bb........bb",
], vary=[{"mats": {"body": ("umber", 1)}}, {"mats": {"skin": ("crimson", 3)}, "over": [(["z"], 6, 3)]}])

S["garter snake"] = Spec([
    ".bbbb.......",
    "bebbbb......",
    "d.bbbbh.....",
    "...bbbb.hbbb",
    "...bbbbhbbbb",
    "....bbbbbbbb",
], M(body=("forest", 3), hair=("brass", 4), accent2=("crimson", 3), eye=("ash", 0)), gait="serpent",
    vary=[{"mats": {"hair": ("forest", 5)}}, {"mats": {"body": ("forest", 2), "hair": ("crimson", 4)}}])

S["acid blob"] = Spec([
    "....bbbb....",
    "..bbbbbbbb..",
    ".bbb*bbbbbb.",
    "bbbbbbbrbbbb",
    "bbrbbbbbbbbb",
    "bbbbbbbbbrbb",
    ".bbbbbbbbbb.",
    "bb.bbbbbb.bb",
], M(body=("forest", 4), glow=("forest", 5)), gait="slime",
    vary=[{"mats": {"body": ("forest", 3)}}, {"mats": {"glow": ("brass", 5)}, "over": [(["r"], 5, 5)]}])

S["imp"] = Spec([
    ".a......a...",
    ".aa.bb.aa...",
    "..abbbba....",
    "..bebbeb....",
    "..bbbbbb....",
    "...bkkb.....",
    ".bbbbbbbb...",
    "b.bbbbbb.b..",
    "..bbbbbb..h.",
    "..bb..bb.h..",
    ".bb...bbh...",
], M(body=("crimson", 3), accent=("ash", 4), hair=("crimson", 2), eye=("brass", 5)), gait="upright", hip=8,
    vary=[{"mats": {"body": ("crimson", 2)}}, {"mats": {"accent": ("brass", 3), "skin": ("crimson", 1)},
                                               "over": [(["z"], 4, 4)]}])

S["homunculus"] = Spec([
    "a....bb....a",
    "aa..bbbb..aa",
    "aaa.bebe.aaa",
    ".aaabbbbaaa.",
    "..aabbbbaa..",
    "...bbbbbb...",
    "...bbbbbb...",
    "....b..b....",
    "...bb..bb...",
], M(body=("forest", 3), accent=("forest", 1), eye=("crimson", 4)), gait="wings", lift=3, alt=[
    ".....bb.....",
    "....bbbb....",
    "....bebe....",
    "..aabbbbaa..",
    ".aaabbbbaaa.",
    "aaa.bbbb.aaa",
    "aa.bbbbbb.aa",
    "a...b..b...a",
    "...bb..bb...",
], vary=[{"mats": {"body": ("forest", 2), "accent": ("violet", 2)}}, {"over": [(["hh"], 5, 5)],
                                                                       "mats": {"hair": ("forest", 5)}}])

S["leprechaun"] = Spec([
    "...ttttt...",
    "...taaat...",
    ".ttttttttt.",
    "...sssss...",
    "...esses...",
    "..hhsssh...",
    "..hhhhhh...",
    ".ttthhttt..",
    ".stttttts..",
    "..pp..pp...",
    ".ff...ff...",
], M(top=("forest", 3), accent=("brass", 4), skin=("flesh", 3), hair=("saffron", 3), bottom=("forest", 2),
     feet=("leather", 1)), gait="upright", hip=8,
    vary=[{"mats": {"top": ("forest", 2), "hair": ("crimson", 3)}},
          {"over": [(["a"], 5, 8)], "mats": {"bottom": ("leather", 2)}}])


# --- small things (kit.BOX[1]: 20 x 20) --------------------------------------------

S["giant bat"] = Spec([
    "b..................b",
    "bb.......s..s.....bb",
    "bbv......bbbb....vbb",
    "bbbv....bbbbbb..vbbb",
    ".bbbvvbbbebbebbvbbb.",
    "..bbbbbbbbbbbbbbbb..",
    "...bbb.bbbbbb.bbb...",
    "....b...bbbb...b....",
    ".........b.b........",
], M(body=("crimson", 2), skin=("flesh", 2), eye=("brass", 5)), gait="wings", lift=10, alt=[
    ".........s..s.......",
    ".........bbbb.......",
    "........bbbbbb......",
    "......bbbebbebb.....",
    "....bbbbbbbbbbbbb...",
    "..bbbbbvbbbbvbbbbb..",
    ".bbbv...bbbb...vbbb.",
    "bbv......bb......vbb",
    "b........b.b.......b",
], vary=[{"mats": {"body": ("crimson", 1)}}, {"over": [(["kk"], 2, 2)], "mats": {"skin": ("ash", 4)}}])

S["snake"] = Spec([
    "..bbb...............",
    ".bbbbb..............",
    "bebbbbb.............",
    "kbbbbbb.............",
    ".d.bbbb.............",
    "d...bbbh............",
    ".....bbbh...........",
    ".....bbbbhb..bbbbb..",
    "......bbbbbbbbhbbbbb",
    "....bbbbbhbbbbb..hbb",
    "...bbhbbbbbbbb...bbb",
    "....bbbbbbbb....bbb.",
    "................bb..",
], M(body=("leather", 3), hair=("umber", 1), accent2=("crimson", 3), eye=("brass", 4)), gait="serpent",
    vary=[{"mats": {"body": ("leather", 2), "hair": ("leather", 4)}}, {"mats": {"hair": ("ash", 1)},
                                                                       "over": [(["h", "h"], 9, 8)]}])

S["lichen"] = Spec([
    "....h.......h.......",
    "...hBh..h..hBh..h...",
    "..bBBbbbhbBBbbbbbh..",
    ".bBBhbbbbbBbbhbbbbv.",
    "bBbbbb*bbhbbbb*bbbbv",
    ".bbhbbbbbbbbbbbhbbv.",
    "vbbbbbbbbbbbbbbbbbvv",
    ".v.v.v.vv.v.v.vv.v.v",
], M(body=("forest", 4), hair=("forest", 5)), gait="rooted",
    vary=[{"mats": {"body": ("forest", 3), "hair": ("brass", 4)}}, {"mats": {"hair": ("linen", 4)}}])

S["brown mold"] = Spec([
    ".....BBBbbbbb.....",
    "..BBBb*bbbbbb*bv..",
    "bBbbbbbbbbbbbbbbbv",
    ".qqqqqqqqqqqqqqqq.",
    "...Bbbbb*bbbbbv...",
    ".Bbbbbbbbbbbbbbbv.",
    "..qqqqqqqqqqqqqq..",
    "....Bbbbbbbbbv....",
    "...Bbbbbbbbbbbv...",
    "..pppppppppppppp..",
], M(body=("leather", 3), bottom=("leather", 4)), gait="rooted",
    vary=[{"mats": {"body": ("umber", 3)}}, {"over": [(["h.h..h"], 6, 1)], "mats": {"hair": ("linen", 4)}}])

S["yellow mold"] = Spec([
    "..r.....G....r..",
    ".....bb....r....",
    "r...BBbb.bb.....",
    "...BB*bbbbbbb..G",
    ".bB.bbbbbb*bbb..",
    "bBbbbbbbbbbbbbv.",
    "bbbbbbbbbbbbbbbv",
    ".vvbbbbbbbbbbvv.",
], M(body=("brass", 3), glow=("brass", 5)), gait="rooted",
    vary=[{"mats": {"body": ("brass", 4)}}, {"mats": {"glow": ("saffron", 5), "hair": ("brass", 1)},
                                             "over": [(["h", ".h"], 6, 4)]}])

S["green mold"] = Spec([
    "....BBBBbbbb....",
    "..BBB*bbbbbbbb..",
    ".BBbbbbbbb*bbbv.",
    "Bbbbbbbbbbbbbbbv",
    "bbbbbbbbbbbbbbbv",
    "b.bb.bbbbb.bb.bv",
    "b..b..bb.b..b..b",
    "r..r...b.r..r..r",
], M(body=("forest", 3), glow=("forest", 5)), gait="rooted",
    vary=[{"mats": {"body": ("forest", 2)}}, {"over": [(["r..r"], 5, 2)]}])

S["red mold"] = Spec([
    "...r....r.....r.",
    "..rG...rGr...rG.",
    "..BB..BBbb..Bbb.",
    ".BBbb.Bb*bbbbbbv",
    "bBbbbbbbbbbb*bbv",
    "bbbbbbbbbbbbbbbv",
    ".vbbbbbbbbbbbbv.",
], M(body=("crimson", 3), glow=("saffron", 4)), gait="rooted",
    vary=[{"mats": {"body": ("crimson", 2)}}, {"mats": {"glow": ("brass", 5)}}])

S["floating eye"] = Spec([
    "....bbbbbb....",
    "..bbbbbbbbbb..",
    ".bbb******bbb.",
    ".bb********bb.",
    "bb***aaaa***bb",
    "bb**aaaaaa**bb",
    "bb**aakkaa**bb",
    "bb**aakkaa**bb",
    "bb***aaaa***bb",
    ".bb********bb.",
    ".bbb******bbb.",
    "..bbbbbbbbbb..",
    "....bbbbbb....",
], M(body=("azure", 2), accent=("azure", 4)), gait="float", lift=4,
    vary=[{"mats": {"accent": ("forest", 4)}}, {"mats": {"body": ("azure", 1), "accent": ("violet", 4)}}])

S["yellow light"] = Spec([
    "......G.......",
    "..G...r...G...",
    "...r.rrr.r....",
    "....rrrrr.....",
    ".G.rrr*rrr.G..",
    "rrrrr***rrrrr.",
    ".G.rrr*rrr.G..",
    "....rrrrr.....",
    "...r.rrr.r....",
    "..G...r...G...",
    "......G.......",
], M(glow=("brass", 4)), gait="wings", lift=5, alt=[
    "..............",
    "....G..G..G...",
    ".....r.r.r....",
    "..G.rrrrr.G...",
    "...rrrrrrr....",
    ".Grrr***rrrG..",
    "...rrrrrrr....",
    "..G.rrrrr.G...",
    ".....r.r.r....",
    "....G..G..G...",
    "..............",
], vary=[{"mats": {"glow": ("brass", 3)}}, {"mats": {"glow": ("saffron", 5)}}])
