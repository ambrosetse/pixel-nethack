#!/usr/bin/env python3
"""Tests for the Lantern creature generators under tools/tilesets/lantern/.

    python3 -m unittest discover -s tools -p "test_*.py"
"""

import importlib.util
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
LANTERN = os.path.join(HERE, "tilesets", "lantern")
sys.path.insert(0, LANTERN)
sys.path.insert(0, os.path.join(HERE, "tilesets"))

import anim  # noqa: E402
import cast  # noqa: E402
import classes  # noqa: E402
import creatures  # noqa: E402
import kit  # noqa: E402
import menagerie  # noqa: E402
import motion  # noqa: E402
import lantern  # noqa: E402
import monlist  # noqa: E402
import people  # noqa: E402
import palette  # noqa: E402
from figure import breathe, colour_of, figure, paint  # noqa: E402
from palette import c  # noqa: E402
from sprite import TILE, Sprite  # noqa: E402


def kind(name):
    spec = importlib.util.spec_from_file_location("test_lantern_kind_" + name,
                                                  os.path.join(LANTERN, "kinds", name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


TILES = lantern.nethack_tiles()
SHEET_NAMES = ("heroes", "monsters", "monsters2", "bestiary", "bestiary2", "bestiary3")
_MODS = {name: kind(name) for name in SHEET_NAMES}
SHEETS = {name: mod.sprites(TILES) for name, mod in _MODS.items()}
VARIANTS = {}
for _name in ("monsters", "monsters2"):
    VARIANTS.update({k: [anim.of(v) for v in vs] for k, vs in _MODS[_name].variants(TILES).items()})
ANIMS = {}
for _drawn in SHEETS.values():
    ANIMS.update({k: anim.of(v) for k, v in _drawn.items()})
ALL = {k: a.frames for k, a in ANIMS.items()}
HAND_SHEETS = {**SHEETS["monsters"], **SHEETS["monsters2"]}
BESTIARY = {**SHEETS["bestiary"], **SHEETS["bestiary2"], **SHEETS["bestiary3"]}
MONS = monlist.by_tile_key(TILES)


def key_of(name):
    """A monster's first tile key ("werejackal#2" -> "werejackal,male#2")."""
    if "," in name:
        return name
    if "#" in name:
        base, n = name.split("#")
        return "%s,male#%s" % (base, n)
    return name if "," in name else name + ",male"


def pictures(name):
    """A monster's still and its variants' stills, as pixel tuples."""
    k = key_of(name)
    return [tuple(ALL[k][0].px)] + [tuple(v.frames[0].px) for v in VARIANTS.get(k, [])]


def first(key):
    return tuple(ALL[key][0].px)


class MaterialGrids(unittest.TestCase):
    def test_letters_are_steps_of_a_material(self):
        mats = {"body": ("earth", 3)}
        self.assertEqual(colour_of("b", mats), c("earth", 3))
        self.assertEqual(colour_of("B", mats), c("earth", 4))
        self.assertEqual(colour_of("v", mats), c("earth", 2))
        self.assertEqual(colour_of("k", {}), palette.INK)
        self.assertEqual(colour_of("*", {}), palette.WHITE)
        with self.assertRaises(KeyError):
            colour_of("b", {})
        with self.assertRaises(KeyError):
            colour_of("?", mats)

    def test_paint_flip_and_breath(self):
        s = paint(Sprite(4, 4), ["bv", "b."], {"body": ("moss", 2)}, 1, 1)
        self.assertEqual(s.get(1, 1), c("moss", 2))
        self.assertEqual(s.get(2, 1), c("moss", 1))
        self.assertIsNone(s.get(2, 2))
        f = paint(Sprite(4, 4), ["bv"], {"body": ("moss", 2)}, 0, 0, flip=True)
        self.assertEqual((f.get(0, 0), f.get(1, 0)), (c("moss", 1), c("moss", 2)))
        tall = paint(Sprite(3, 5), ["b", "b", "b", "b"], {"body": ("moss", 2)}, 1, 0)
        b = breathe(tall, 2)
        self.assertIsNone(b.get(1, 0), "the top settles one row")
        self.assertEqual(b.get(1, 3), c("moss", 2), "the feet stay")

    def test_figure_is_outlined_tile(self):
        s = figure([(["bb", "bb"], 10, 10)], {"body": ("water", 3)})
        self.assertEqual((s.w, s.h), (TILE, TILE))
        self.assertEqual(s.get(12, 10), palette.darkest(c("water", 3)), "selective outline")


class Heroes(unittest.TestCase):
    def test_every_role_and_gender_animated(self):
        heroes = [t for t in TILES if t.kind == "hero"]
        self.assertEqual(len(heroes), 26)
        for t in heroes:
            a = ANIMS[t.key]
            self.assertEqual(len(a.frames), 4, t.key)
            self.assertEqual(len(a.ms), 4, t.key)
            self.assertEqual(len({tuple(f.px) for f in a.frames}), 4, "%s: every idle frame moves" % t.key)
            for name in anim.ACTIONS:
                lo, hi = anim.RULES[name]
                self.assertTrue(lo <= len(a.actions[name]) <= hi, (t.key, name))
            self.assertNotEqual(a.actions["attack"][0].px, a.frames[0].px, t.key)
            self.assertNotEqual(a.actions["hurt"][0].px, a.frames[0].px, t.key)
            self.assertEqual(len({tuple(f.px) for f in a.actions["death"]}), 3, t.key)

    def test_heroes_fill_more_of_the_cell(self):
        """Bigger than v0.6.0's 16 x 24 body, inside a human's box."""
        import kit
        for t in TILES:
            if t.kind != "hero":
                continue
            s = ANIMS[t.key].frames[0]
            x0, y0, x1, y1 = kit.extent(s)
            self.assertGreaterEqual(y1 - y0, 26, t.key)
            self.assertTrue(kit.fits(s, 2), t.key)
            a = ANIMS[t.key]
            for f in a.frames + [g for fs in a.actions.values() for g in fs]:
                self.assertLessEqual(kit.extent(f)[3], kit.FOOT + 2, "%s: nothing below the ground" % t.key)
            self.assertGreater(len(s.opaque()), 260, t.key)

    def test_the_dead_lie_on_the_ground(self):
        import kit
        for t in TILES:
            if t.kind == "hero":
                last = ANIMS[t.key].actions["death"][-1]
                x0, y0, x1, y1 = kit.extent(last)
                self.assertEqual(y1 - 1, kit.FOOT + 1, t.key)
                self.assertGreater(x1 - x0, y1 - y0, "%s lies down" % t.key)

    def test_roles_and_genders_differ(self):
        pics = {first(t.key) for t in TILES if t.kind == "hero"}
        self.assertEqual(len(pics), 26, "every role and gender is a picture of its own")

    def test_stands_on_the_ground(self):
        s = people.hero_still("valkyrie", "female")
        self.assertEqual(max(y for _, y in s.opaque()), creatures.FOOT + 1, "feet on the ground line, outlined")


class Menagerie(unittest.TestCase):
    """The common monsters drawn one by one (spec R1, AC-3.1)."""

    def test_about_sixty_drawn_by_hand(self):
        self.assertGreaterEqual(len(cast.HAND), 55)
        self.assertEqual(len(set(cast.HAND)), len(cast.HAND))
        names = {cast.base(t) for t in TILES if t.kind == "monster"}
        self.assertFalse(set(cast.HAND) - names, "every hand-drawn monster is a NetHack monster")
        for t in TILES:
            if t.kind == "monster" and cast.base(t) in cast.HAND:
                self.assertIn(t.key, HAND_SHEETS)
                self.assertNotIn(t.key, BESTIARY)

    def test_fits_its_size_and_stands_on_the_ground(self):
        """R3: inside the box of its NetHack size; feet on the ground line
        unless it flies or floats."""
        for name in cast.HAND:
            k = key_of(name)
            mon = MONS[k]
            for s in [ALL[k][0]] + [v.frames[0] for v in VARIANTS.get(k, [])]:
                self.assertTrue(kit.fits(s, mon.size), "%s does not fit BOX[%d]: %r" % (name, mon.size, kit.extent(s)))
                if not (mon.has("M1_FLY") or name in ("yellow light", "floating eye")):
                    self.assertEqual(kit.extent(s)[3] - 1, kit.FOOT + 1, "%s stands on the ground" % name)
            xs = [x for x, _ in ALL[k][0].opaque()]
            ys = [y for _, y in ALL[k][0].opaque()]
            self.assertGreaterEqual(max(max(xs) - min(xs), max(ys) - min(ys)), 10, "%s is a speck" % name)

    def test_tiny_stays_small_large_fills_the_cell(self):
        for name in cast.HAND:
            k = key_of(name)
            x0, y0, x1, y1 = kit.extent(ALL[k][0])
            if MONS[k].size == 0:
                self.assertLessEqual(max(x1 - x0, y1 - y0), kit.BOX[0][0], name)
            if MONS[k].size >= 3:
                self.assertGreaterEqual(x1 - x0, 24, "%s fills most of the cell" % name)

    def test_variants(self):
        """R10b: two or three variants each, with frames and actions of their own."""
        for name in cast.HAND:
            k = key_of(name)
            vs = VARIANTS.get(k, [])
            self.assertTrue(2 <= len(vs) <= 3, "%s has %d variants" % (name, len(vs)))
            pics = pictures(name)
            self.assertEqual(len(set(pics)), len(pics), "%s: every variant is a picture of its own" % name)
            for v in vs:
                self.assertEqual(len(v.frames), 4, name)
                self.assertEqual(sorted(v.actions), sorted(anim.ACTIONS), name)
                self.assertNotEqual(v.frames[0].px, v.frames[1].px, name)
            other = k.replace(",male", ",female")
            if other in ALL:
                self.assertEqual([tuple(v.frames[0].px) for v in VARIANTS[other]], pics[1:],
                                 "%s: both genders share the variants" % name)

    def test_no_two_share_a_silhouette(self):
        """R4: the check fails on two hand-drawn monsters (variants
        included) with one silhouette, and none do."""
        drawn = {k: [ALL[k][0].packed()] for k in HAND_SHEETS}
        variants = {k: [v.frames[0].packed() for v in vs] for k, vs in VARIANTS.items()}
        self.assertEqual(lantern.silhouette_problems(TILES, drawn, variants), [])
        twin = dict(drawn)
        twin["coyote,male"] = [ALL["jackal,male"][0].recoloured({"leather": "ash"}).packed()]
        self.assertIn("coyote and jackal share a silhouette", lantern.silhouette_problems(TILES, twin, {}))

    def test_no_smaller_than_v060(self):
        """R3: no tiny or small monster, nor any of its variants, fills less
        of its cell than it did in v0.6.0 (v060_monster_areas.txt)."""
        old = {}
        with open(os.path.join(LANTERN, "v060_monster_areas.txt"), encoding="utf-8") as f:
            for line in f:
                if not line.startswith("#"):
                    key, area = line.rstrip("\n").split("\t")
                    old[key] = int(area)
        self.assertEqual(len(old), sum(1 for k, m in MONS.items() if m.size <= 1 and k.endswith(",male")))
        for key, area in old.items():
            for s in [ALL[key][0]] + [v.frames[0] for v in VARIANTS.get(key, [])]:
                self.assertGreaterEqual(len(s.opaque()), area, "%s is smaller than in v0.6.0" % key)
        for size in (0, 1):
            keys = [k for k in old if MONS[k].size == size]
            now = sum(len(ALL[k][0].opaque()) for k in keys) / len(keys)
            self.assertGreater(now, sum(old[k] for k in keys) / len(keys) * 1.15, "size %d grows" % size)
        hero = len(ALL["valkyrie,female"][0].opaque())
        for k in old:
            self.assertLess(len(ALL[k][0].opaque()), hero, "%s stays smaller than a human" % k)

    def test_variants_keep_their_colour(self):
        """R10b: no variant takes the NetHack colour of another monster of
        its class (a white pony for the white unicorn); the check catches one."""
        drawn = {k: [ALL[k][0].packed()] for k in HAND_SHEETS}
        variants = {k: [v.frames[0].packed() for v in vs] for k, vs in VARIANTS.items()}
        self.assertEqual(lantern.variant_colour_problems(TILES, drawn, variants), [])
        self.assertEqual(lantern.colour_name(ALL["pony,male"][0].packed()), "CLR_BROWN")
        white = dict(variants)
        white["pony,male"] = [ALL["pony,male"][0].recoloured({"leather": "linen"}).packed()]
        problems = lantern.variant_colour_problems(TILES, drawn, white)
        self.assertTrue(any(p.startswith("pony variant 1 reads as") for p in problems), problems)

    def test_own_motion(self):
        """Wings beat, tails and slimes move, floaters bob: the idle frames
        are not one picture."""
        for name in cast.HAND:
            frames = ALL[key_of(name)]
            self.assertGreaterEqual(len({tuple(f.px) for f in frames}), 3, "%s idles in at least 3 poses" % name)
        bat = ALL["bat,male"]
        self.assertGreater(len(bat[0].opaque() ^ bat[1].opaque()), 20, "the bat's wings beat")
        eye = ALL["floating eye,male"]
        self.assertNotEqual(kit.extent(eye[0])[1], kit.extent(eye[1])[1], "the floating eye bobs")
        horse = ANIMS["horse,male"]
        self.assertEqual(len(horse.actions["walk"]), 4, "the horse walks a four-beat cycle")


class ClassPlans(unittest.TestCase):
    def test_every_class_has_a_plan(self):
        missing = {m.cls for m in monlist.read()} - set(classes.PLANS)
        self.assertFalse(missing)

    def test_every_colour_is_known(self):
        for m in monlist.read():
            ramp, level = classes.colour(m)
            self.assertIn(ramp, palette.RAMPS, m.name)

    def test_every_monster_animated(self):
        """R6-R8: a 4-frame idle with its times, and walk, attack, hurt and
        death within anim.RULES, for every monster."""
        for t in TILES:
            if t.kind != "monster":
                continue
            a = ANIMS.get(t.key)
            self.assertIsNotNone(a, t.key)
            self.assertEqual(len(a.frames), 4, t.key)
            self.assertEqual(len(a.ms), 4, t.key)
            self.assertNotEqual(a.frames[0].px, a.frames[1].px, t.key)
            self.assertEqual((a.frames[0].w, a.frames[0].h), (TILE, TILE))
            for name in anim.ACTIONS:
                lo, hi = anim.RULES[name]
                self.assertTrue(lo <= len(a.actions.get(name, ())) <= hi, (t.key, name))
            for f in a.frames + [f for v in a.actions.values() for f in v]:
                self.assertLessEqual(kit.extent(f)[3] - 1, kit.FOOT + 1, "%s: nothing below the ground" % t.key)

    def test_class_bodies_are_kit_lit(self):
        """R2: a class plan is a kit body: lit, rim-lit and outlined by the
        kit, in the kit's ramps."""
        b = classes.body_of(MONS["wolf,male"])
        self.assertIsInstance(b, motion.Body)
        self.assertEqual(b.still().px, kit.render(b.mat, motion.kit_mats(b.mats, b.mat, b.defaults)).px)
        kit_ramps = set(palette.KIT) | {"ink", "white"}
        for k in ("wolf,male", "red dragon,male", "Kop Sergeant,male", "lich,male"):
            used = {palette.ramp_of(p)[0] for p in ALL[k][0].px if p is not None}
            self.assertTrue(used <= kit_ramps, "%s uses %s" % (k, sorted(used - kit_ramps)))

    def test_no_two_monsters_share_pixels(self):
        tiles = [t for t in TILES if t.kind in ("monster", "hero")]
        drawn = {k: [v[0].packed()] for k, v in ALL.items()}
        self.assertEqual(lantern.picture_problems(tiles, drawn), [])

    def test_size_reads(self):
        """Bigger NetHack sizes cover more of the tile, and the biggest
        monsters more than a human."""
        mons = monlist.by_tile_key(TILES)
        area = {}
        for key, mon in mons.items():
            if key.endswith(",male"):
                area.setdefault(mon.size, []).append(len(ALL[key][0].opaque()))
        means = [sum(v) / len(v) for _, v in sorted(area.items())]
        self.assertEqual(means, sorted(means), "mean area rises with size")
        self.assertGreater(means[-1], means[2] * 1.4, "gigantic reads well above human size")
        hero = len(ALL["valkyrie,female"][0].opaque())
        big = ("giant", "mastodon", "mumak", "red dragon", "umber hulk", "kraken", "titan")
        areas = [len(ALL[name + ",male"][0].opaque()) for name in big]
        for name, a in zip(big, areas):
            self.assertGreater(a, hero, "%s is bigger than a hero" % name)
        self.assertGreater(sum(areas) / len(areas), hero * 1.2, "the biggest read well above a hero")

    def test_own_bodies(self):
        """Monsters of different classes do not wear one silhouette."""
        def outline_of(key):
            return ALL[key][0].opaque()
        for a, b in (("umber hulk", "xorn"), ("zruty", "troll"), ("baby long worm", "long worm tail"),
                     ("minotaur", "troll"), ("zruty", "umber hulk"),
                     ("zruty", "troll"), ("zruty", "owlbear"), ("zruty", "bugbear"), ("zruty", "ape"),
                     ("zruty", "sasquatch"), ("zruty", "minotaur"), ("zruty", "ogre")):
            diff = outline_of(a + ",male") ^ outline_of(b + ",male")
            self.assertGreater(len(diff), 120, "%s and %s share a silhouette" % (a, b))

    def test_genders_of_a_monster_alike(self):
        self.assertEqual(first("jackal,male"), first("jackal,female"))
        self.assertEqual(first("red dragon,male"), first("red dragon,female"))

    def test_look_alikes_nethack_tells_apart(self):
        pairs = [("jackal", "werejackal"), ("coyote", "jackal"), ("werejackal", "werejackal,male#2"),
                 ("kobold", "large kobold"), ("large kobold", "kobold leader"), ("kobold leader", "kobold shaman"),
                 ("baby red dragon", "red dragon"), ("Keystone Kop", "Kop Sergeant"),
                 ("Kop Sergeant", "Kop Lieutenant"), ("Kop Lieutenant", "Kop Kaptain"),
                 ("gnome", "gnome leader"), ("watchman", "watch captain")]
        pairs += [("sewer rat", "wererat"), ("giant rat", "wererat"), ("horse", "white unicorn"),
                  ("white unicorn", "gray unicorn"), ("gray unicorn", "black unicorn"), ("dog", "little dog"),
                  ("kitten", "housecat"), ("gnome leader", "gnome ruler"), ("soldier", "sergeant"),
                  ("watchman", "soldier")]
        for a, b in pairs:
            self.assertFalse(set(pictures(a)) & set(pictures(b)), "%s and %s, variants included" % (a, b))
        dragons = [m.name for m in monlist.read() if m.cls == "S_DRAGON"]
        self.assertEqual(len({first(n + ",male") for n in dragons}), len(dragons), "every dragon colour its own")

    def test_monsters_and_tiles_pair_by_name(self):
        pairs = monlist.by_tile_key(TILES)
        self.assertEqual(pairs["werejackal,male#2"].cls, "S_HUMAN")
        self.assertEqual(pairs["werejackal,male"].cls, "S_DOG")
        self.assertNotIn("invisible monster, nogender", pairs)
        self.assertIn("invisible monster, nogender", BESTIARY)

    def test_palette_only(self):
        for key, a in ANIMS.items():
            for f in a.frames + [f for v in a.actions.values() for f in v]:
                self.assertTrue(all(palette.in_palette(p) for p in f.packed()), key)

    def test_deterministic(self):
        again = classes.anim_monster(MONS["red dragon,male"])
        self.assertEqual([f.px for f in again.frames], [f.px for f in ALL["red dragon,male"]])
        self.assertEqual(menagerie.critter_body("bat").still().px, ALL["bat,male"][0].px)


if __name__ == "__main__":
    unittest.main()
