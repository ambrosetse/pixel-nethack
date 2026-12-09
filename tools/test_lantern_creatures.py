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
import early  # noqa: E402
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
SHEETS = {name: kind(name).sprites(TILES) for name in ("heroes", "monsters", "bestiary")}
ANIMS = {k: anim.of(v) for k, v in SHEETS["heroes"].items()}
ALL = {}
for _drawn in SHEETS.values():
    ALL.update({k: anim.of(v).frames for k, v in _drawn.items()})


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


class EarlyMonsters(unittest.TestCase):
    def test_hand_list_is_drawn_by_hand(self):
        self.assertEqual(set(early.DRAW), set(cast.HAND))
        names = {cast.base(t) for t in TILES if t.kind == "monster"}
        self.assertFalse(set(cast.HAND) - names, "every hand-drawn monster is a NetHack monster")
        for t in TILES:
            if t.kind == "monster" and cast.base(t) in cast.HAND:
                self.assertIn(t.key, SHEETS["monsters"])
                self.assertNotIn(t.key, SHEETS["bestiary"])

    def test_readable_size(self):
        """A readable silhouette at 1x: no early monster is a speck."""
        for name, draw in early.DRAW.items():
            s = draw(0)
            xs = [x for x, _ in s.opaque()]
            ys = [y for _, y in s.opaque()]
            self.assertGreaterEqual(max(max(xs) - min(xs), max(ys) - min(ys)), 10, name)


class ClassPlans(unittest.TestCase):
    def test_every_class_has_a_plan(self):
        missing = {m.cls for m in monlist.read()} - set(classes.PLANS)
        self.assertFalse(missing)

    def test_every_colour_is_known(self):
        for m in monlist.read():
            ramp, level = classes.colour(m)
            self.assertIn(ramp, palette.RAMPS, m.name)

    def test_every_monster_drawn_with_two_frames(self):
        for t in TILES:
            if t.kind != "monster":
                continue
            frames = ALL.get(t.key)
            self.assertIsNotNone(frames, t.key)
            self.assertEqual(len(frames), 2, t.key)
            self.assertNotEqual(frames[0].px, frames[1].px, t.key)
            self.assertEqual((frames[0].w, frames[0].h), (TILE, TILE))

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
        human = len(ALL["watchman,male"][0].opaque())
        for name in ("giant", "mastodon", "mumak", "red dragon", "umber hulk", "kraken", "titan"):
            self.assertGreater(len(ALL[name + ",male"][0].opaque()), human * 1.2, name)
        hero = len(ALL["valkyrie,female"][0].opaque())
        self.assertGreater(hero, human, "a hero fills more of the cell than a human monster not yet redrawn")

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
        for a, b in pairs:
            ka = a if "," in a else a + ",male"
            kb = b if "," in b else b + ",male"
            self.assertNotEqual(first(ka), first(kb), "%s and %s" % (a, b))
        dragons = [m.name for m in monlist.read() if m.cls == "S_DRAGON"]
        self.assertEqual(len({first(n + ",male") for n in dragons}), len(dragons), "every dragon colour its own")

    def test_monsters_and_tiles_pair_by_name(self):
        pairs = monlist.by_tile_key(TILES)
        self.assertEqual(pairs["werejackal,male#2"].cls, "S_HUMAN")
        self.assertEqual(pairs["werejackal,male"].cls, "S_DOG")
        self.assertNotIn("invisible monster, nogender", pairs)
        self.assertIn("invisible monster, nogender", SHEETS["bestiary"])

    def test_palette_only(self):
        for key, frames in ALL.items():
            for f in frames:
                self.assertTrue(all(palette.in_palette(p) for p in f.packed()), key)

    def test_deterministic(self):
        again = kind("bestiary").sprites(TILES)
        self.assertEqual([f.px for f in again["red dragon,male"]], [f.px for f in ALL["red dragon,male"]])


if __name__ == "__main__":
    unittest.main()
