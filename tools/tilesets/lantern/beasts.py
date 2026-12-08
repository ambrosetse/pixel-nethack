"""More hand-drawn bodies (creatures.py's shape registry), for the classes
the early monsters do not cover. Each is the body of a class plan
(classes.py): drawn once, worn by every monster of the class in its own
colour, size and features."""

from creatures import shape

# --- insects, spiders, small crawlers ------------------------------------------

shape("bee", [
    "....dDd..dDd.....",
    "...dDDDddDDDd....",
    "....dDDDDDDd.....",
    "..BB..dd.........",
    ".BkBbvaBBaabBb...",
    ".BBBbaBBaaBBabv..",
    "..vbvaBbaaBbabvbv",
    "...v..vvaavvav...",
    "..v..v..v.v......",
], float_=6, alt=[
    ".................",
    ".................",
    "..ddDDdddDDDdd...",
    "..BBdDDDDDDDd....",
    ".BkBbvaBBaabBb...",
    ".BBBbaBBaaBBabv..",
    "..vbvaBbaaBbabvbv",
    "...v..vvaavvav...",
    "..v..v..v.v......",
])

shape("spider", [
    "..v.........v....",
    ".v.v..bBb..v.v...",
    "v...vbBBBbv...v..",
    "v..vbBBBBbbv..v..",
    "..v.BBBBBbbbv.v..",
    ".v..vBBBBbbv..v..",
    "v..v.bekebv....v.",
    "v.v.vvbbbvvv...v.",
    "..v.v.....v.v..v.",
    ".v.v.......v.v...",
], hip=6)

shape("centipede", [
    ".d.d........................",
    "..bBb.......................",
    ".bBkBb..bBb..bBb..bBb..bBb..",
    ".bBBbbvbBBbvbBBbvbBBbvbBBbv.",
    "..vbbvvvbbvvvbbvvvbbvvvbbvv.",
    "..d.d.d.d.d.d.d.d.d.d.d.d.d.",
    ".d.d.d.d.d.d.d.d.d.d.d.d.d..",
], hip=4)

shape("scorpion", [
    ".................bBb...",
    "................bBbbv..",
    "...............aBv.....",
    "...............Bbv.....",
    "...............Bbv.....",
    "..BB..........bBbv.....",
    ".BbbB....bBBbBBbv......",
    "..vBbbbBBBBBBbbbv......",
    "...vbBBBBBBBbbbbv......",
    ".BbbBbkBkBbbbbbv.......",
    "..vvvbbbbbbbbvv........",
    "..d.d.d.d.d.d.d........",
    ".d.d.d.d.d.d.d.........",
], hip=9)

shape("xan", [
    "dDd.........dDd",
    ".dDd.......dDd.",
    "..ddd.bBb.ddd..",
    "....dbBBBbd....",
    ".....BkBkb.....",
    "....vBBBbbv....",
    "....vbBbbbv....",
    "...v.vbbbv.v...",
    "..v...vav...v..",
    ".......a.......",
    ".......A.......",
], float_=5, alt=[
    "...............",
    "...............",
    "dDdd..bBb..ddDd",
    "..dddbBBBbddd..",
    ".....BkBkb.....",
    "....vBBBbbv....",
    "....vbBbbbv....",
    "...v.vbbbv.v...",
    "..v...vav...v..",
    ".......a.......",
    ".......A.......",
])

# --- blobs, jellies, puddings, cubes -------------------------------------------

shape("cube", [
    "....BBBBBBBBBBBBBBb...",
    "...BBBBBBBBBBBBBBbbv..",
    "..BBBBBBBBBBBBBBbbbvv.",
    ".BBBBBBBBBBBBBBbbbvvV.",
    ".bbbbbbbbbbbbbbbbvvvV.",
    ".bB*BbbbbbbbbbbbbvvvV.",
    ".bBBbbbbbbaabbbbbvvvV.",
    ".bBbbbbbbaaaabbbbvvvV.",
    ".bBbbbbbbbaabbbbbvvvV.",
    ".bbbbbbbbbbbbbbbbvvvV.",
    ".bbbbbbbbbbbbbbbbvvvV.",
    ".bbbbbbbbbbbbbbbbvvvV.",
    ".bbbbbbbbbbbbbbbbvvV..",
    ".bbbbbbbbbbbbbbbbvV...",
    ".vvvvvvvvvvvvvvvvV....",
], hip=4)

shape("jelly", [
    ".....bBBBBBb.....",
    "...bBB*BBBBBbb...",
    "..bBBBBBBBBBbbv..",
    ".bBBBBBBBBBBbbbv.",
    ".bBBBaBBBBaBbbbv.",
    "bBBBBBBBBBBBbbbbv",
    "bBBBBBBBBBbbbbbbv",
    ".vbbbbbbbbbbbbvv.",
    "..vbvbvbvbvbvbv..",
    "..b.v.b.v.b.v.b..",
    "..v.b.v.b.v.b.v..",
    "..b...b...v...b..",
], hip=7)

shape("pudding", [
    ".......bBBBb.........",
    ".....bBBBBBBbbb......",
    "...bBB*BBBBBBbbbv....",
    "..bBBBBBBBBBBBbbbv...",
    ".bBBBaBBBBBaBBbbbbv..",
    ".bBBBBBBBBBBBbbbbbv..",
    "bBBBBBBBBBBBbbbbbbbv.",
    "bBBBBBBBbbbbbbbbbbbvv",
    "vbbbbbbbbbbbbbbbbbvvv",
    ".vvbbbvvbbbbvvbbvvvv.",
    "..vv.v..vvvv..vv.....",
], hip=6)

# --- fungi ---------------------------------------------------------------------

shape("mushroom", [
    "......bBBBBb......",
    "....bBBaBBBBbb....",
    "..bBBBBBBBaBBbbv..",
    ".bBBaBBBBBBBBbbbv.",
    "bBBBBBBBBaBBbbbbbv",
    "vvbbbbbbbbbbbbbbvv",
    "..vvvvvAAAavvvvv..",
    ".......AAAac......",
    ".......AAAac......",
    "......AAAAacc.....",
    ".....aAAAAaacc....",
], hip=6)

shape("fungus_tendrils", [
    "..a.....a.....a...",
    "...a...a.a...a....",
    "....a.bBBBbba.....",
    "...bBBBBBBBbbbv...",
    "..bBBaBBBBBaBbbv..",
    ".bBBBBBBBBBBBbbbv.",
    ".bBBBBkBBBkBbbbbv.",
    ".vbbbbbbbbbbbbbvv.",
    "a.vvbbbbbbbbbvv..a",
    ".a..vvvvvvvvv...a.",
    "..aa.a.....a..aa..",
], hip=5)

# --- spheres and eyes ----------------------------------------------------------

shape("sphere", [
    ".....bbBBbb.....",
    "...bBBBBBBBbb...",
    "..bBB**BBBBBbv..",
    ".bBB*BBBBBBBbbv.",
    ".bBBBBBBBBBbbbv.",
    "bBBBBBBBBBBbbbbv",
    "bBBBBBBBBBbbbbbv",
    "bBBBBBBBbbbbbbbv",
    "bBBBBBbbbbbbbbvv",
    ".bbbbbbbbbbbbvv.",
    ".vbbbbbbbbbbbvv.",
    "..vvbbbbbbbbvv..",
    "....vvvvvvvv....",
], float_=7)

shape("piercer", [
    "vbbBBBBBBBBBBbbbv",
    ".vbBBBBBBBBBbbbv.",
    "..vbBBBBBBBbbbv..",
    "..vbBkBBBkBbbbv..",
    "...vbBBBBBbbbv...",
    "...vbBBBBbbbbv...",
    "....vbBBBbbbv....",
    "....vbBBbbbbv....",
    ".....vbBbbbv.....",
    ".....vbBbbv......",
    "......vbbbv......",
    "......vbbv.......",
    ".......vbv.......",
    ".......vv........",
], float_=4)

# --- quadrupeds -----------------------------------------------------------------

shape("wolf", [
    "..BB.b.......................",
    ".BBBbbv......................",
    ".BkBBbv......................",
    "BBBBBbbv.....................",
    "*BBBBbbbv....................",
    "aaBBbbbBBBBBBBBBBbbbb........",
    ".aaBBbBBBBBBBBBBBBbbbbaa.....",
    "...vBBBBBBBBBBBBBBbbbbvaaa...",
    "...vBBBBBBBBBBBBBbbbbbv.aaaa.",
    "...vbbbbbbbbbbbbbbbbbbv..aaaa",
    "....vbb.vb.......vbb.vb...aa.",
    "....vbb.vb.......vbb.vb......",
    "....vb..vb.......vb..vb......",
    "....vb..vb.......vb..vb......",
    "...vvv.vvv......vvv.vvv......",
], hip=10)

shape("bigcat", [
    ".B...B........................",
    ".BB.BBb.......................",
    "BBBBBbbv......................",
    "BkBBBkbv......................",
    "BBBBBBbbv.....................",
    "BBaaBBbbBBBBBBBBBBBbbbbb......",
    ".aaaabBBBBBBBBBBBBBBbbbbbv....",
    "...vvBBBBBBBBBBBBBBbbbbbbvb...",
    "....vBBBBBBBBBBBBBbbbbbbbv.bv.",
    "....vbbbbbbbbbbbbbbbbbbbbv..bv",
    "....vbb.vbb.......vbb.vbb...bv",
    "....vbb.vb........vbb.vb...bv.",
    "....vb..vb........vb..vb......",
    "...vvvv.vvv......vvvv.vvv.....",
], hip=10)

shape("beast", [
    "..a..........................",
    "..aa..bb.....................",
    "...aBBBBb....................",
    "..BBBBBBbv....BBBBBBBbbb.....",
    ".BkBBBBbbBBBBBBBBBBBBBbbbb...",
    "BBBBBBBbBBBBBBBBBBBBBBbbbbv..",
    "BBBBBBbbBBBBBBBBBBBBBbbbbbbv.",
    "*aBBBbbbBBBBBBBBBBBBbbbbbbbv.",
    ".aaBbbbbBBBBBBBBBBBbbbbbbbbvb",
    "...vbbbbbbbbbbbbbbbbbbbbbbbv.",
    "....vbbbbbbbbbbbbbbbbbbbbvv..",
    "....vbbb.vbb.....vbbb.vbb....",
    "....vbbb.vbb.....vbbb.vbb....",
    "....vbb..vbb.....vbb..vbb....",
    "...vvvv.vvvv....vvvv.vvvv....",
], hip=10)

shape("elephant", [
    "........bBBBBb...............",
    "...bBBBBBBBBBBBBBBBBbbbb.....",
    "..bBBBBBBBBBBBBBBBBBBBbbbv...",
    ".bBBkBBbBBBBBBBBBBBBBBbbbbv..",
    ".BBBBBbBBBBBBBBBBBBBBbbbbbbv.",
    "aABBBbbBBBBBBBBBBBBBbbbbbbbv.",
    "aaBBbbbBBBBBBBBBBBBbbbbbbbbvb",
    ".BBbbvbBBBBBBBBBBBbbbbbbbbbv.",
    ".Bbv..vbbbbbbbbbbbbbbbbbbbbv.",
    ".Bbv...vbbbbbbbbbbbbbbbbbbv..",
    ".bbv...vbbbb.vbbb..vbbbb.vbbv",
    "..bv...vbbbb.vbbb..vbbbb.vbbv",
    "..vv...vbbbb.vbbb..vbbbb.vbbv",
    "......vvvvvv.vvvv..vvvvv.vvvv",
], hip=9)

shape("centaur", [
    "....jhhj..............",
    "...hSSSSh.............",
    "...hSkSkh.............",
    "...hSSSSj.............",
    "....zSsz..............",
    "..tTTTTTty............",
    ".STTTTTTtys...........",
    ".STTTTTttys...........",
    ".s.aaaaac.z...........",
    "...BBBBBBBBBBBBBbbb...",
    "...BBBBBBBBBBBBBbbbbhh",
    "...bbbbbbbbbbbbbbbbv.h",
    "...vbb.vb....vbb.vb..h",
    "...vb..vb....vb..vb...",
    "...vb..vb....vb..vb...",
    "...vb..vb....vb..vb...",
    "..vvv.vvv...vvv.vvv...",
], hip=9)

# --- reptiles, snakes, fish ------------------------------------------------------

shape("lizard", [
    "....bBBb.................",
    "..bBBBBbbv...............",
    ".BBkBBbbbbbBBBBbbbb......",
    "BBBBBbbbBBBBBBBBbbbbbv...",
    "*aaabbbbbbbbbbbbbbbbbbvvv",
    ".vaaaaavbbbbbbbbbbbvv...v",
    "...vb.vb.....vb.vb.......",
    "..vv..vv....vv..vv.......",
], hip=5)

shape("crocodile", [
    "....................................",
    ".....BbB............................",
    "...BBBkBbBBBBbBBbBBbBBbBBb..........",
    "*BBBBBBbBBBBBBBBBBBBBBBBBbbbbb......",
    "*aBBBBbbBBBBBBBBBBBBBBBbbbbbbbbvvv..",
    "aaaaavbbbbbbbbbbbbbbbbbbbbbbbbbbvvvv",
    "..vvv.vbb..vbb..........vbb.vbb.....",
    "......vvv..vvv..........vvv.vvv.....",
], hip=5)

shape("snake", [
    "..bBBb..............",
    ".bBkBbv.............",
    "*BBBBbv.............",
    "..vbbbv.............",
    "...vBbv.............",
    "...vBbbv............",
    "....vBbbv....bBBb...",
    ".....vBbbbBBBBbbbbv.",
    "...bBBBBbbbbbbvvbbv.",
    "..bBBbbbbbbvvv..vbbv",
    "..vbbbbbvvvvvvvvbbbv",
    "...vvbbbbbbbbbbbbvv.",
    ".....vvvvvvvvvvvv...",
], hip=6)

shape("cobra", [
    ".bBBBBb.............",
    "bBBkBkBb............",
    "BaBBBBBbv...........",
    "BaaBBBbbv...........",
    ".aaBBbbv............",
    "..vBbbv.............",
    "...vBbbv............",
    "....vBbbv....bBBb...",
    ".....vBbbbBBBBbbbbv.",
    "...bBBBBbbbbbbvvbbv.",
    "..bBBbbbbbbvvv..vbbv",
    "..vbbbbbvvvvvvvvbbbv",
    "...vvbbbbbbbbbbbbvv.",
    ".....vvvvvvvvvvvv...",
], hip=7)

shape("naga", [
    "....jhhj.............",
    "...hBBBBh............",
    "...hBkBkh............",
    "...hBBBBj............",
    "....vBbv.............",
    "...BBBBBbv...........",
    "..BBaaaaBbv..........",
    "..BBaaaabbv..........",
    "...vBaabbv...........",
    "....vBbbbv...........",
    ".....vBbbbv....bBBb..",
    "......vBbbbBBBBbbbbv.",
    "....bBBBBbbbbbbvvbbv.",
    "...bBBbbbbbbvvv..vbbv",
    "...vbbbbbvvvvvvvvbbbv",
    "....vvbbbbbbbbbbbbvv.",
    "......vvvvvvvvvvvv...",
], hip=9)

shape("fish", [
    "..........bb.........",
    "......bBBBBbb........",
    "....bBBBBBBBbbv...bv.",
    "..bBkBBBBBBBbbbvbbv..",
    ".BBBBBBBBBBbbbbbbbv..",
    "*aaBBBBBBBbbbbbbbbv..",
    ".aaaaabbbbbbbbbvvbbv.",
    "...vvaaaaabbbvv...bv.",
    ".......vvvvv.........",
], float_=3)

shape("eel", [
    ".bBBb.......................",
    "bBkBbv......................",
    "BBBBbbv.......bBBb..........",
    "*aBbbbbv....bBBBBbbv.....bv.",
    ".aavbbbbvbbBBbbbbbbbbvbbbv..",
    "....vbbbbbbbbbvvvvbbbbbbv...",
    ".....vvbbbbbvv....vvvvvv....",
    ".......vvvvv................",
], float_=2)

shape("squid", [
    "......bBBBb......",
    ".....bBBBBbb.....",
    "....bBBBBBbbv....",
    "....BBBBBBbbv....",
    "....BBBBBbbbv....",
    "...bBkBBBkbbbv...",
    "...bBBBBBbbbbv...",
    "..vbbbbbbbbbbvv..",
    ".vb.vb.vbv.bv.bv.",
    "vb..vb.vbv.bv..bv",
    "b..vb..vb.v.bv..b",
    "b..b..vb...v.b..b",
    ".v.b..b.....b.v..",
], hip=8)

shape("jellyfish", [
    "....bBBBBb....",
    "..bBB*BBBBbb..",
    ".bBBBBBBBBbbv.",
    ".BBBBBBBBbbbv.",
    ".vbvbvbvbvbvv.",
    "..a.a.a.a.a...",
    "..a..a.a..a...",
    "...a.a..a.a...",
    "..a..a..a..a..",
    "..a...a.a...a.",
], float_=4)

# --- birds and the winged --------------------------------------------------------

shape("bird", [
    "..bBb..............",
    ".bBkBb.............",
    "aaBBBbv............",
    "..vBBbbBBBBbb......",
    "...BBBBBBBBbbbv....",
    "...vBBBBBBbbbbbvv..",
    "....vbbbbbbbbbbvvvv",
    ".....vbbbbbbbv...vv",
    ".......aa.aa.......",
    "......a.a.a.a......",
], hip=5)

shape("cockatrice", [
    "...dd..............",
    "..dBBb.............",
    ".bBkBbv............",
    "aaBBBbv.......b..b.",
    "..vBBbbBBBBbbbbvbv.",
    "...BBBBBBBBbbbbbv..",
    "...vBBBBBBbbbbbbv..",
    "....vbbbbbbbbbbv...",
    ".....vbbbbbbbv.....",
    ".......aa.aa.......",
    "......a.a.a.a......",
], hip=6)

# --- dragons -----------------------------------------------------------------------

shape("baby_dragon", [
    "..a.a...................",
    ".bBBBb..................",
    "bBkBBbv.....aA..........",
    "BBBBBbbv...aAAa.........",
    "*aBBbbbv..aAAAac........",
    ".aavBBbbbBBAAAcc........",
    "....vBBBBBBBbbbbbb......",
    "....vBBBBBBBbbbbbbbv....",
    "....vbaaaaaabbbbbbbbv...",
    ".....vb.vb....vb.vbbbvv.",
    ".....vb.vb....vb.vb..vvb",
    "....vvv.vvv..vvv.vvv....",
], hip=9)

shape("dragon", [
    ".......................AAa....",
    "..a.a.................AAAac...",
    ".bBBBb...............AAAAac...",
    "bBkBBbv....AAa......AAAAaac...",
    "BBBBBbbv..AAAAa....AAAAAac....",
    "*aBBbbbv.AAAAAAa..AAAAAacc....",
    ".aavBBbbbAAAAAAAaAAAAAacc.....",
    "....vBBbbbBBAAAAAAAAAacc......",
    ".....vBBBBBBBBBBbbbbbbb.......",
    ".....vBBBBBBBBBBBbbbbbbbv.....",
    ".....vBaaaaaaBBBbbbbbbbbbv....",
    ".....vbaaaaaabbbbbbbbbbbbbv...",
    "......vbaaaaabbbbbbbbbbbbbbv..",
    "......vbb.vbb.......vbb.vbbvbv",
    "......vbb.vbb.......vbb.vbb..b",
    "......vbb.vbb.......vbb.vbb..b",
    ".....vvvv.vvv......vvvv.vvv.vv",
], hip=12)

# --- big folk ------------------------------------------------------------------------

shape("big", [
    ".......jhhhhj.......",
    ".....jhHHHHHHhj.....",
    "....hHHHHHHHHHhj....",
    "....hSSSSSSSSSsh....",
    "....hSSkSSSSkSsh....",
    "....zSSSSSSSSSsz....",
    "....zSSSSzzSSSsz....",
    ".....zSSSSSSSsz.....",
    "......zzssssz.......",
    "...ytTTTTTTTTTtty...",
    "..tTTTTTTTTTTTTtty..",
    ".tTTyTTTTTTTTTtytty.",
    ".tTTyTTTTTTTTTtytty.",
    ".tTTyTTTTTTTTttytty.",
    ".tTTyTTTTTTTttyytty.",
    ".SSsyTTTTTTtttyyzsz.",
    ".SSz.aaaaaaaaaac.zz.",
    ".zz..pPPPPpppppq....",
    ".....pPPPPqpppqq....",
    ".....pPPPq.pppqq....",
    ".....pPPPq.pppqq....",
    ".....pPPPq.pppqq....",
    ".....pPPPq.pppqq....",
    "....fFFFFg.fFFFg....",
    "....fFFFFg.fFFFgg...",
    "....ggggg..gggggg...",
], hip=17)

shape("hunched", [
    "............................",
    "......jhhhj.................",
    ".....hBBBBBhj...............",
    "....BBBBBBBBbv..............",
    "....BeBBBeBBbbv.............",
    "....BBBBBBBBbbbv............",
    "....B*vvv*BbbbbbbBBbb.......",
    ".....vbbbbBBBBBBBBBbbbv.....",
    "...bBBBBBBBBBBBBBBbbbbbv....",
    "..bBBBBBBBBBBBBBBBbbbbbbv...",
    "..BBbBBBBBBBBBBBBbbbbbbbbv..",
    "..BBvBBBBBBBBBBBbbbbbbvbbv..",
    "..BBvvBBBBBBBBBbbbbbbvvbbv..",
    "..BbvvpPPPPpppppppqqvvbbv...",
    "..bbv.pPPPPpppppppqq.vbbv...",
    "..Bbv.pPPPq...pppqq..vbv....",
    ".bBbv.bBBBv...bbbbv...vbv...",
    ".bbv..bBBbv...bbbbv...vbbv..",
    ".vv...bBBbv...bbbbv....vv...",
    "......bBBbv...bbbbv.........",
    ".....vbbbbv..vbbbbv.........",
    ".....vvvvvv..vvvvvv.........",
], hip=13)

shape("ape", [
    "......bBBBb.........",
    ".....bBBBBBbv.......",
    "....bBSSSSSbv.......",
    "....bSkSSkSbv.......",
    "....bSSSSSSbv.......",
    ".....SSzzSSv........",
    "...bBBbSSbBBbv......",
    "..bBBBBBBBBBbbv.....",
    ".bBBvBBBBBBBbvbbv...",
    ".BBbvBBBBBBbbvbbv...",
    ".BBbvBBBBBbbbvbbv...",
    ".BBb.bBBBBbbv.bbv...",
    ".SSz.bBBbbbbv.SSz...",
    ".zz..bBBv.bbv.zz....",
    ".....bBBv.bbv.......",
    "....vbbbv.bbbv......",
    "....vvvv..vvvv......",
], hip=12)

shape("golem", [
    ".....BBBBBBbv.....",
    ".....BkBBkbbv.....",
    ".....BBBBBbbv.....",
    ".....vbbbbbvv.....",
    ".BBBBBBBBBBBbbbbv.",
    ".BBBvBBBBBBbbvbbv.",
    ".BBBvBBBBBBbbvbbv.",
    ".BBBvBBBBBbbbvbbv.",
    ".BBBvBBBBBbbbvbbv.",
    ".bbbvbbbbbbbbvbbv.",
    ".BBBvbbbbbbbbvbbv.",
    ".vvv.BBBb.BBbv.vv.",
    ".....BBBb.Bbbv....",
    ".....BBbb.bbbv....",
    ".....BBbb.bbbv....",
    "....vbbbb.bbbbv...",
    "....vvvvv.vvvvv...",
], hip=11)

shape("ghost", [
    ".....bBBBBb.....",
    "....bBBBBBBbb...",
    "...bBBBBBBBBbv..",
    "...BBkkBBkkBbv..",
    "...BBkkBBkkbbv..",
    "...BBBBBBBBbbv..",
    "...BBBBkkBBbbv..",
    "..bBBBBkkBBbbbv.",
    ".bBBBBBBBBBbbbbv",
    ".BBbBBBBBBBbbvbv",
    ".Bb.BBBBBBbbb.bv",
    "....BBBBBBbbbv..",
    "....BBBBBbbbbv..",
    "...bBBBBbbbbbv..",
    "...bBbBbbvbbvv..",
    "...vb.vb.v.vb...",
], float_=4)

shape("wraith", [
    "......aAAAa......",
    ".....aAAAAAac....",
    "....aAAAAAAAac...",
    "....aAk...kAac...",
    "....aAc.e.e.ac...",
    "....aAc.....ac...",
    "...aAAac...cacc..",
    "..aAAAAAaaaaaacc.",
    ".aAAAaAAAAAAAacc.",
    ".aAAcaAAAAAAAacc.",
    ".Sac.aAAAAAAaac..",
    ".zz..aAAAAAAaac..",
    ".....aAAAAAaacc..",
    ".....aAAaAAaac...",
    "......aAc.aAc....",
    "......ac...ac....",
], float_=3)

shape("vortex", [
    "........bBBBbb..........",
    ".....bBBb....bbv........",
    "...bBb..bBBBb..bv.......",
    "..bB..bBb...bbv..bv.....",
    "..B..bB..bBb..bv..v.....",
    ".bB.bB..B*Bb..bv..bv....",
    ".bB.bB..bBbv..bv..bv....",
    "..b..bb..vv..bv..bv.....",
    "..bv..bbv...bbv..bv.....",
    "...bv...vbbbv...bv......",
    "....vbv.......vbv.......",
    "......vbbbbbbbv.........",
    ".........vbv............",
    "..........vb............",
    "...........v............",
], float_=3, alt=[
    ".........bbBBBb.........",
    "........vbb....bBBb.....",
    ".......vb..bBBBb..bBb...",
    ".....vb..vbb...bBb..Bb..",
    ".....v..vb..bBb..Bb..B..",
    "....vb..vb..bB*B..Bb.Bb.",
    "....vb..vb..vbBb..Bb.Bb.",
    ".....vb..vb..vv..bb..b..",
    ".....vb..vbb...vbb..vb..",
    "......vb...vbbbv...vb...",
    ".......vbv.......vbv....",
    ".........vbbbbbbbv......",
    "............vbv.........",
    "............bv..........",
    "............v...........",
])

shape("worm", [
    "....bBBBb..................",
    "..bBBBBBBbv................",
    ".bBaaaaaBbbv...............",
    ".BaacccaaBbv...............",
    ".Bac*kcaaBbv...............",
    ".BaackcaaBbv...............",
    ".vbaaaaaBbbv...............",
    "..vbBBBBbbv................",
    "...vvvvvvvv................",
    "...vBBBBbbv......bBBBb.....",
    "...vbBBBbbv....bBBBBBBbv...",
    "....vvvvvvvv..bBBBBBBBbbv..",
    "....vBBBBbbbvbBvvvvvvBBbbv.",
    ".....vBBBBbbbBBbv...vbBBbv.",
    "......vvvvvvvvvv.....vvvvv.",
    "......vBBBBBBBbv.....vbBbbv",
    ".......vbbbbbbv......vbbbv.",
    "........vvvvvv........vvv..",
], hip=9)

shape("worm_tail", [
    "......bBBBBbbb......",
    "....bBBBBBBBbbbv....",
    "...bBBBBBBBBbbbbv...",
    "..bBBBBBBBBBbbbbbv..",
    "..BBBBBBBBBbbbbbbv..",
    "..vbbbbbbbbbbbbbvv..",
    "...vvbbbbbbbbbvvv...",
    ".....vvvvvvvvvv.....",
], hip=3)

shape("trapper", [
    "......bBBBBBBBBBb.......",
    "...bBBBBBBBBBBBBBBbb....",
    ".bBBBBBBBBBBBBBBBBBbbv..",
    "bBBBBkBBBBBBBBkBBBBbbbv.",
    "BBBBBBBBBBBBBBBBBBbbbbbv",
    "vbbbbbbbbbbbbbbbbbbbbbvv",
    ".vbvbvbvbvbvbvbvbvbvbvv.",
], hip=3)

shape("mimic", [
    "..MMMMMMMMMMMMMMMMn.",
    ".MWWWWWWWWWWWWWWWWun",
    ".MWWWWWWWWWWWWWWwwun",
    ".MWWWWWWWWWWWWWwwwun",
    ".nkkkkkkkkkkkkkkkkkn",
    ".n*k*k*k*k*k*k*k*kkn",
    ".nk*k*k*k*k*k*k*k*kn",
    ".MkkkkkkkkkkkkkkkkMn",
    ".MWWWWWWWMMWWWWwwun",
    ".MWWWWWWWMnWWWwwwun",
    ".MWWWWWWWWWWWWwwwun",
    ".Mwwwwwwwwwwwwwwwunn",
    ".nnnnnnnnnnnnnnnnnn.",
], hip=4)

shape("xorn", [
    "......B.B.B......",
    ".....bBbBbBb.....",
    "....bBBBBBBBb....",
    "...bBkBBkBBkbv...",
    "..bBBBBBBBBBbbv..",
    ".bBBB*k*k*BBbbbv.",
    ".BBBBkkkkkBbbbbv.",
    ".BBBBBBBBBbbbbbv.",
    ".vBBBBBBBbbbbbvv.",
    "..vbbbbbbbbbbvv..",
    "..vb.vbb.vbbv....",
    ".vvv.vvv.vvvv....",
], hip=8)

shape("invisible", [
    "......a.a.a......",
    "....a.......a....",
    "...a.........a...",
    "..a...........a..",
    "..a...........a..",
    "..a...a...a...a..",
    "..a...........a..",
    "...a.........a...",
    "....a.......a....",
    "...a.a.....a.a...",
    "..a...a.a.a...a..",
], float_=4)
