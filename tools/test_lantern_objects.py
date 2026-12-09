#!/usr/bin/env python3
"""Tests for the Lantern tileset's objects and effects: the object sheets
(weapons, armour, food, tools, magic, stones), effects, and wares.py.

    python3 -m unittest discover -s tools -p "test_*.py"

These hold NetHack's identification rules (look-alikes are one picture,
other appearances read apart at 1x, a drawer never sees what an object
really is), the hand-drawn grids, and the effects' joins.
"""

import os
import sys
import unittest
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tilesets", "lantern"))

import lantern  # noqa: E402  (puts tools/tilesets on the path)
import dawnlike  # noqa: E402
import wares  # noqa: E402
from sprite import TILE  # noqa: E402

OBJECT_SHEETS = ("weapons", "armour", "food", "tools", "magic", "stones")

# The hand-drawn objects, by tile key, and the grid each is.
HAND_DRAWN = {
    "weapons": {"long sword": "LONG_SWORD", "short sword": "SHORT_SWORD", "dagger": "DAGGER",
                "axe": "AXE", "mace": "MACE", "bow": "BOW"},
    "food": {"apple": "APPLE", "orange": "ORANGE", "pear": "PEAR", "melon": "MELON", "banana": "BANANA",
             "carrot": "CARROT", "egg": "EGG", "food ration": "FOOD_RATION", "cram ration": "CRAM",
             "lembas wafer": "LEMBAS", "tin": "TIN", "corpse": "CORPSE"},
    "tools": {"large box": "LARGE_BOX", "chest": "CHEST", "bag / sack": "BAG", "lamp / oil lamp": "LAMP",
              "brass lantern": "LANTERN", "pick-axe": "PICK_AXE", "key / skeleton key": "KEY"},
    "stones": {"gold piece": "GOLD", "boulder": "BOULDER", "gray / luckstone": "PEBBLE", "rock": "ROCKS"},
}

# Families NetHack shuffles each game: (object class, label) -> the
# appearances in it, or None for the whole class.
SHUFFLED = {
    ("potion", "potions"): None, ("ring", "rings"): None, ("wand", "wands"): None,
    ("amulet", "amulets"): None, ("spellbook", "spellbooks"): None, ("scroll", "scrolls"): None,
    ("armor", "helms"): {"plumed helmet", "etched helmet", "crested helmet", "visored helmet"},
    ("armor", "cloaks"): {"tattered cape", "opera cloak", "ornamental cope", "piece of cloth"},
    ("armor", "gloves"): {"old gloves", "padded gloves", "riding gloves", "fencing gloves"},
    ("armor", "boots"): {"combat boots", "jungle boots", "hiking boots", "mud boots", "buckled boots",
                         "riding boots", "snow boots"},
}
APART = 24
APART_LABELS = 12


def modules():
    return dict(lantern.kind_modules())


class Wares(unittest.TestCase):
    def test_legend_covers_every_ramp(self):
        import palette
        seen = {wares.LEGEND[ch] if isinstance(wares.LEGEND[ch], int) else palette.c(*wares.LEGEND[ch])
                for ch in wares.LEGEND}
        first = {i for name in palette.RAMPS if name not in palette.KIT for i in palette.ramp(name)}
        self.assertEqual(seen, first, "every colour of the first ramps has a character")

    def test_place_stands_on_the_ground_centred(self):
        s = wares.grid(["0123", "4560"])
        t = wares.place(s)
        self.assertEqual((t.w, t.h), (TILE, TILE))
        x0, y0, x1, y1 = wares.bounds(t)
        self.assertEqual(y1, wares.GROUND + 2, "the outline sits one row below the ground line")
        self.assertLessEqual(abs((x0 + x1) - TILE), 1, "centred")

    def test_look_is_the_appearance_only(self):
        t = lantern.Tile("ruby / gain ability", "ruby / gain ability", "objects", "potion")
        self.assertEqual(wares.look(t), "ruby")

    def test_sibling_and_greyed(self):
        m = wares.sibling("food")
        g = wares.greyed(wares.place(wares.grid(m.APPLE)))
        import palette
        self.assertTrue(all(palette.ramp_of(v)[0] in ("stone", "ink", "white") for v in g.px if v is not None))


class Objects(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tiles = lantern.nethack_tiles()
        cls.mods = modules()
        cls.drawn = {}
        for name in OBJECT_SHEETS + ("effects",):
            for k, v in cls.mods[name].sprites(cls.tiles).items():
                cls.drawn[k] = v if isinstance(v, list) else [v]

    def test_every_object_and_effect_is_drawn(self):
        for t in self.tiles:
            if t.kind in ("object", "effect"):
                self.assertIn(t.key, self.drawn, t.key)
                for f in self.drawn[t.key]:
                    self.assertEqual((f.w, f.h), (TILE, TILE), t.key)
                    self.assertTrue(f.opaque(), "%s is not blank" % t.key)

    def test_look_alikes_drawn_alike_and_others_apart(self):
        by_look = defaultdict(set)
        for t in self.tiles:
            if t.section == "objects":
                by_look[(t.oclass, dawnlike.appearance(t.name))].add(tuple(self.drawn[t.key][0].px))
        for look, pics in by_look.items():
            self.assertEqual(len(pics), 1, "%s %s: objects NetHack shows alike are one picture" % look)
        owner = {}
        for look, pics in by_look.items():
            pic = next(iter(pics))
            self.assertNotIn(pic, owner, "%s and %s look different in NetHack but are drawn alike"
                             % (owner.get(pic), look))
            owner[pic] = look

    def test_unidentified_gives_nothing_away(self):
        """A drawer sees only the appearance: renaming what an object really
        is does not change its picture. (Each tile keeps its key, the name
        the picture is filed under; only the name a drawer reads changes.)"""
        renamed, changed = [], 0
        for t in self.tiles:
            if t.section == "objects" and " / " in t.name:
                name = t.name.split(" / ", 1)[0] + " / something else entirely"
                renamed.append(lantern.Tile(t.key, name, t.section, t.oclass))
                changed += 1
            else:
                renamed.append(t)
        self.assertGreater(changed, 300)
        for name in OBJECT_SHEETS:
            out = self.mods[name].sprites(renamed)
            for k, v in out.items():
                v = v if isinstance(v, list) else [v]
                self.assertEqual(v[0].px, self.drawn[k][0].px, "%s changes with its identity" % k)

    def test_hand_drawn_grids(self):
        for sheet, grids in HAND_DRAWN.items():
            m = self.mods[sheet]
            for key, name in grids.items():
                rows = getattr(m, name) if hasattr(m, name) else getattr(m, "TOOLS")[name]
                want = wares.place(wares.grid(rows), ground=29 if key == "boulder" else wares.GROUND)
                self.assertEqual(self.drawn[key][0].px, want.px, "%s is the %s grid" % (key, name))

    def test_shuffled_appearances_read_apart_at_1x(self):
        """Appearances NetHack shuffles each game are told apart by sight,
        so every pair differs in at least APART pixels a player can see.
        A scroll's label is its difference, so scrolls need fewer."""
        for family, words in SHUFFLED.items():
            looks = {}
            for t in self.tiles:
                a = dawnlike.appearance(t.name)
                if t.section == "objects" and t.oclass == family[0] and (not words or a in words):
                    looks.setdefault(a, self.drawn[t.key][0])
            self.assertGreater(len(looks), 3, family)
            need = APART_LABELS if family[0] == "scroll" else APART
            names = sorted(looks)
            for i, a in enumerate(names):
                for b in names[i + 1:]:
                    n = wares.visible_difference(looks[a], looks[b])
                    self.assertGreaterEqual(n, need, "%s: %s and %s differ in %d visible pixels"
                                            % (family[1], a, b, n))

    def test_class_only_tiles_are_grey(self):
        import palette
        for t in self.tiles:
            if t.oclass == "generic":
                ramps = {palette.ramp_of(v)[0] for v in self.drawn[t.key][0].px if v is not None}
                self.assertLessEqual(ramps, {"stone", "ink", "white"}, t.key)


class Effects(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fx = modules()["effects"]
        cls.drawn = cls.fx.sprites(lantern.nethack_tiles())

    def test_every_zap_in_every_direction(self):
        for i, zap in enumerate(self.fx.ZAPS):
            pics = [self.drawn["%s zap %d %d" % (zap, i + 1, n)] for n in range(4)]
            self.assertEqual(len({tuple(p.px) for p in pics}), 4, zap)

    def test_straight_beams_join_end_to_end(self):
        for i, zap in enumerate(self.fx.ZAPS):
            v = self.drawn["%s zap %d 0" % (zap, i + 1)]
            h = self.drawn["%s zap %d 1" % (zap, i + 1)]
            core = [y for y in range(TILE) if h.get(TILE // 2, y) is not None]
            self.assertTrue(core, zap)
            # the beam's core crosses both edges of the tile it runs through
            self.assertIsNotNone(h.get(0, TILE // 2), "%s: horizontal reaches the left edge" % zap)
            self.assertIsNotNone(h.get(TILE - 1, TILE // 2), "%s: horizontal reaches the right edge" % zap)
            self.assertIsNotNone(v.get(TILE // 2, 0), "%s: vertical reaches the top edge" % zap)
            self.assertIsNotNone(v.get(TILE // 2, TILE - 1), "%s: vertical reaches the bottom edge" % zap)
            d = self.drawn["%s zap %d 2" % (zap, i + 1)]
            self.assertIsNotNone(d.get(0, 0), "%s: the diagonal reaches its corner" % zap)
            self.assertIsNotNone(d.get(TILE - 1, TILE - 1), zap)
            a = self.drawn["%s zap %d 3" % (zap, i + 1)]
            self.assertIsNotNone(a.get(TILE - 1, 0), zap)
            self.assertIsNotNone(a.get(0, TILE - 1), zap)

    def test_explosion_cells_meet(self):
        for kind in self.fx.EXPLOSIONS:
            cells = [self.drawn["explosion %s %s" % (kind, n)] for n in self.fx.CELLS]
            for i, s in enumerate(cells):
                self.assertTrue(s.opaque(), "explosion %s cell %d" % (kind, i))
            big = self.fx.explosion(kind)
            for i, s in enumerate(cells):
                self.assertEqual(s.px, self.fx.cut(big, i).px)
            # the centre cell is full, and the burst runs into its neighbours
            self.assertEqual(len(cells[4].opaque()), TILE * TILE, kind)
            for n in (1, 3, 5, 7):
                self.assertGreater(len(cells[n].opaque()), TILE * TILE // 3, kind)

    def test_swallow_frames_ring_the_hero(self):
        for name in self.fx.SWALLOW:
            self.assertTrue(self.drawn["swallow " + name].opaque(), name)

    def test_warnings_grow_with_level(self):
        sizes = [len(self.drawn["warning %d" % n].opaque()) for n in range(6)]
        self.assertEqual(sizes, sorted(sizes))
        self.assertEqual(len(set(sizes)), 6)


class Build(unittest.TestCase):
    def test_objects_and_effects_complete_and_clean(self):
        tiles = lantern.nethack_tiles()
        images, placed, drawn, variants, text, coverage, problems = lantern.generate(tiles)
        self.assertEqual(problems, [])
        for kind in ("object", "effect"):
            self.assertEqual(coverage[kind][0], coverage[kind][1], kind)
        floors = lantern.read_floors()
        self.assertEqual(floors["object"], 100)
        self.assertEqual(floors["effect"], 100)


if __name__ == "__main__":
    unittest.main()
