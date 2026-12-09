#!/usr/bin/env python3
"""Tests for the Lantern tileset's objects and effects: the object sheets
(weapons, armour, food, tools, magic, stones), effects, and wares.py.

    python3 -m unittest discover -s tools -p "test_*.py"

These hold NetHack's identification rules (look-alikes are one picture,
other appearances read apart at 1x, a drawer never sees what an object
really is), the hand-drawn grids, and the effects' joins.
"""

import json
import os
import sys
import unittest
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tilesets", "lantern"))

import lantern  # noqa: E402  (puts tools/tilesets on the path)
import anim  # noqa: E402
import dawnlike  # noqa: E402
import items  # noqa: E402
import kit  # noqa: E402
import wares  # noqa: E402
from sprite import TILE  # noqa: E402

OBJECT_SHEETS = ("weapons", "armour", "food", "tools", "magic", "stones")

# The hand-drawn objects, by tile key, and the grid each is.
HAND_DRAWN = {
    "food": {"corpse": "CORPSE", "meatball": "MEATBALL"},
    "tools": {"magic marker": "MARKER"},
    "stones": {"boulder": "BOULDER"},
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
VARIANT_APART = items.READS_APART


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
        cls.drawn, cls.variants = {}, {}
        for name in OBJECT_SHEETS + ("effects",):
            mod = cls.mods[name]
            for k, v in mod.sprites(cls.tiles).items():
                cls.drawn[k] = anim.of(v).frames
            if hasattr(mod, "variants"):
                for k, vs in mod.variants(cls.tiles).items():
                    cls.variants[k] = [anim.of(v).frames for v in vs]

    def pictures(self, key):
        """Every still a tile can show on the map: its own and its variants'."""
        return [self.drawn[key][0]] + [v[0] for v in self.variants.get(key, [])]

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
                by_look[(t.oclass, dawnlike.appearance(t.name))].add(
                    tuple(tuple(p.px) for p in self.pictures(t.key)))
        for look, pics in by_look.items():
            self.assertEqual(len(pics), 1, "%s %s: objects NetHack shows alike are one picture" % look)
        owner = {}
        for look, pics in by_look.items():
            for pic in next(iter(pics)):
                self.assertIn(owner.get(pic, look), (look,), "%s and %s look different in NetHack but are "
                              "drawn alike" % (owner.get(pic), look))
                owner[pic] = look

    def test_variants_are_other_pictures(self):
        """A variant reads as another picture at 1x -- another pose, another
        arrangement, another detail -- not a lean or a mirror of the same
        one: every two pictures of a tile differ in VARIANT_APART pixels by
        wares.picture_difference."""
        seen = set()
        for key in sorted(self.variants):
            pics = self.pictures(key)
            sig = tuple(tuple(p.px) for p in pics)
            if sig in seen:
                continue
            seen.add(sig)
            for i in range(len(pics)):
                for j in range(i + 1, len(pics)):
                    n = wares.picture_difference(pics[i], pics[j])
                    self.assertGreaterEqual(n, VARIANT_APART, "%s: pictures %d and %d read alike (%d pixels)"
                                            % (key, i, j, n))

    def test_picture_difference_sees_through_a_lean(self):
        a = wares.place(wares.grid(["0123", "4560", "0123", "4560", "0123", "4560", "0123"]))
        self.assertLess(wares.picture_difference(a, wares.place(wares.leaning(wares.grid(
            ["0123", "4560", "0123", "4560", "0123", "4560", "0123"]), 4))), VARIANT_APART)
        self.assertGreaterEqual(wares.picture_difference(a, wares.place(wares.grid(["0123456012345601"]))),
                                VARIANT_APART)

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
                v = anim.of(v).frames
                self.assertEqual(v[0].px, self.drawn[k][0].px, "%s changes with its identity" % k)

    def test_hand_drawn_grids(self):
        for sheet, grids in HAND_DRAWN.items():
            m = self.mods[sheet]
            for key, name in grids.items():
                if name is None:
                    continue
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
                    looks.setdefault(a, self.pictures(t.key))
            self.assertGreater(len(looks), 3, family)
            need = APART_LABELS if family[0] == "scroll" else APART
            names = sorted(looks)
            for i, a in enumerate(names):
                for b in names[i + 1:]:
                    # every picture of one against every picture of the other:
                    # a variant never makes two appearances look alike
                    for pa in looks[a]:
                        for pb in looks[b]:
                            n = wares.visible_difference(pa, pb)
                            self.assertGreaterEqual(n, need, "%s: %s and %s differ in %d visible pixels"
                                                    % (family[1], a, b, n))

    def test_class_only_tiles_are_grey(self):
        import palette
        for t in self.tiles:
            if t.oclass == "generic":
                ramps = {palette.ramp_of(v)[0] for v in self.drawn[t.key][0].px if v is not None}
                self.assertLessEqual(ramps, {"stone", "ink", "white"}, t.key)


def kit_appearances(mods, tiles):
    """{(object class, appearance): tile key} of every object drawn to the
    v0.7.0 standard: the magic families, gold and gems, and the kit
    tables of the other sheets."""
    out = {}
    for t in tiles:
        if t.section != "objects":
            continue
        a = dawnlike.appearance(t.name)
        if ((t.oclass in ("ring", "amulet", "potion", "wand", "scroll", "spellbook", "coin", "gem"))
                or (t.oclass == "weapon" and a in mods["weapons"].KIT_WEAPONS)
                or (t.oclass == "armor" and (a in mods["armour"].KIT_ARMOUR or a in mods["armour"].KIT_WEAR))
                or (t.oclass == "tool" and a in mods["tools"].KIT_TOOLS)
                or (t.oclass == "food" and (t.name in mods["food"].KIT_FOODS or t.name in mods["food"].GRID_FOODS))):
            out.setdefault((t.oclass, a), t.key)
    return out


def v060_sizes():
    out = {}
    with open(os.path.join(lantern.HERE, "v060_object_sizes.txt"), encoding="utf-8") as f:
        for line in f:
            if line.startswith("#"):
                continue
            key, wh = line.rstrip("\n").split("\t")
            out[key] = tuple(int(n) for n in wh.split())
    return out


# Classes whose objects sparkle on the map (spec R9), but the gray stone
# and rocks, which are not glass.
SPARKLE = ("coin", "gem", "wand", "ring", "amulet", "potion")


class KitItems(unittest.TestCase):
    """The objects drawn to the v0.7.0 standard (spec R1-R3, R9, R10)."""

    pictures = Objects.pictures

    @classmethod
    def setUpClass(cls):
        Objects.setUpClass.__func__(cls)
        cls.kit = kit_appearances(cls.mods, cls.tiles)
        cls.anims = {}
        for name in OBJECT_SHEETS:
            for k, v in cls.mods[name].sprites(cls.tiles).items():
                cls.anims[k] = anim.of(v)

    def test_about_eighty_and_more(self):
        self.assertGreaterEqual(len(self.kit), 80)

    def test_fit_the_item_box_and_grow(self):
        """Every kit object fits items.ITEM_BOX (smaller than a human's
        box, so it never crowds a creature on it); none that fitted that
        box in v0.6.0 is smaller now; on average they fill more."""
        old = v060_sizes()
        ratios = []
        for look, key in sorted(self.kit.items()):
            for pic in self.pictures(key):
                self.assertTrue(items.fits(pic), "%s %s is bigger than the item box" % look)
            x0, y0, x1, y1 = wares.bounds(self.drawn[key][0])
            w, h = x1 - x0, y1 - y0
            ow, oh = old[key]
            if ow <= items.ITEM_BOX[0] and oh <= items.ITEM_BOX[1]:
                self.assertGreaterEqual(w * h, ow * oh, "%s %s is smaller than in v0.6.0" % look)
            ratios.append(w * h / float(ow * oh))
        self.assertGreaterEqual(sum(ratios) / len(ratios), 1.25)
        self.assertLess(items.ITEM_BOX[1], kit.BOX[2][1])

    def test_every_object_grows(self):
        """Not only the kit: every object, wares.place() growing the rest
        toward the item box, fills clearly more than in v0.6.0, and every
        one fits the box or was already past it."""
        old = v060_sizes()
        ratios = []
        for t in self.tiles:
            if t.section != "objects" or t.key not in old:
                continue
            x0, y0, x1, y1 = wares.bounds(self.drawn[t.key][0])
            ow, oh = old[t.key]
            ratios.append((x1 - x0) * (y1 - y0) / float(ow * oh))
            if ow <= items.ITEM_BOX[0] and oh <= items.ITEM_BOX[1]:
                self.assertTrue(items.fits(self.drawn[t.key][0]), "%s is bigger than the item box" % t.key)
        self.assertGreaterEqual(sum(ratios) / len(ratios), 1.4)

    def test_variants(self):
        """The kit objects and every food, gold, rock and gem have 2-4
        pictures: their own and 1-3 variants (spec R10)."""
        keys = set(self.kit.values()) | {t.key for t in self.tiles if t.oclass in ("food", "coin", "gem")}
        for key in sorted(keys):
            self.assertIn(len(self.variants.get(key, [])), (1, 2, 3), "%s has no variants" % key)

    def test_sparkle(self):
        """Gems, glass, gold, wands, rings, amulets and potions glint or
        bubble: a still held long, then short frames; every variant has as
        many frames (spec R9, R11's variant_frames)."""
        for t in self.tiles:
            if t.oclass not in SPARKLE or dawnlike.appearance(t.name) in ("gray", "rock"):
                continue
            a = self.anims[t.key]
            self.assertEqual(len(a.frames), 4, t.key)
            self.assertEqual(len(a.ms), 4, t.key)
            self.assertGreaterEqual(a.ms[0], 10 * max(a.ms[1:]), "%s is mostly still" % t.key)
            for f in a.frames[1:]:
                self.assertNotEqual(f.px, a.frames[0].px, t.key)
            for v in self.variants.get(t.key, []):
                self.assertEqual(len(v), 4, "a variant of %s has its own frames" % t.key)

    def test_sparkle_and_variants_in_map_json(self):
        doc = json.loads(lantern.generate(self.tiles)[4])
        ring = next(t.key for t in self.tiles if t.oclass == "ring")
        self.assertEqual(len(doc["frame_ms"][ring]), 4)
        self.assertEqual(len(doc["variant_frames"][ring]), len(doc["variants"][ring]))
        for lst in doc["variant_frames"][ring]:
            self.assertEqual(len(lst), 3)

    def test_check_catches_a_variant_that_tells_look_alikes_apart(self):
        """Two objects NetHack shows alike with different variants: check
        fails (an unidentified appearance must never be told apart)."""
        tiles = [lantern.Tile("ruby / gain ability", "ruby / gain ability", "objects", "potion"),
                 lantern.Tile("ruby / healing", "ruby / healing", "objects", "potion")]
        a, b = wares.blank(), wares.blank()
        a.set(1, 1, 5)
        b.set(2, 2, 5)
        still = wares.blank()
        still.set(3, 3, 5)
        drawn = {t.key: [still.packed()] for t in tiles}
        same = lantern.picture_problems(tiles, drawn, {tiles[0].key: [a.packed()], tiles[1].key: [a.packed()]})
        apart = lantern.picture_problems(tiles, drawn, {tiles[0].key: [a.packed()], tiles[1].key: [b.packed()]})
        self.assertEqual(same, [])
        self.assertEqual(len(apart), 1)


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
                self.assertEqual(s.px, self.fx.kitted(self.fx.cut(big, i)).px)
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
