#!/usr/bin/env python3
"""Tests for the Crypt tileset's generator, tools/tilesets/crypt/.

    python3 -m unittest discover -s tools -p "test_*.py"

`crypt_tiles.py check` (run in CI) compares the committed files with what
the build writes; these test the rules it builds them by: the pixel scale,
the mirroring and alignment of creature frames, the sampling of the enemy
strips, the merge with Lantern's map, and that the export check
resolves the sheets Crypt borrows from Lantern.
"""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tilesets", "crypt"))

import crypt_tiles as ct  # noqa: E402

RED, BLUE = 0xFF0000FF, 0x0000FFFF


class Pictures(unittest.TestCase):
    def test_scale_is_nearest_neighbour(self):
        img = ct.Img(2, 1, [RED, BLUE]).scaled(2)
        self.assertEqual((img.w, img.h), (4, 2))
        self.assertEqual(img.px, [RED, RED, BLUE, BLUE] * 2)

    def test_mirror(self):
        self.assertEqual(ct.Img(3, 1, [RED, 0, BLUE]).mirrored().px, [BLUE, 0, RED])

    def test_figure_window_centres_and_stands_on_the_bottom_row(self):
        frame = ct.Img(32, 32)
        for y in range(14, 29):
            for x in range(10, 20):
                frame.px[y * 32 + x] = RED
        x0, y0 = ct.figure_window([frame])
        self.assertEqual((x0, y0), (7, 13))
        cut = frame.crop(x0, y0, 16, 16)
        self.assertTrue(any(cut.px[15 * 16 + x] for x in range(16)), "feet on the bottom row")

    def test_even_keeps_the_last_death_frame(self):
        frames = list(range(17))
        self.assertEqual(ct.even(frames, 8, keep_last=True)[-1], 16)
        self.assertEqual(len(ct.even(frames, 4)), 4)
        self.assertEqual(ct.even([1, 2], 4), [1, 2])

    def test_darker_keeps_alpha_opaque(self):
        p = ct.darker(0.5)(0x808080FF)
        self.assertEqual(p, 0x404040FF)

    def test_rehue_leaves_grey_alone(self):
        self.assertEqual(ct.rehue(300)(0x808080FF), 0x808080FF)
        self.assertNotEqual(ct.rehue(300)(0x8A5A2AFF), 0x8A5A2AFF)


class Merge(unittest.TestCase):
    def setUp(self):
        self.b = ct.build_entries()
        self.lantern = ct.lantern_map()
        self.m = ct.build_map(self.b, self.lantern)

    def test_lantern_cells_point_at_lanterns_sheets(self):
        n = ct.OWN_SHEETS
        own = ["../lantern/" + s for s in self.lantern["sheets"]]
        self.assertEqual(self.m["sheets"][n:n + len(own)], own)
        cell = self.lantern["tiles"]["long sword"]
        self.assertEqual(ct.remap(cell), [cell[0] + n] + cell[1:])

    def test_pack_tiles_replace_lanterns_entries(self):
        for key in ("skeleton,male", "gold piece", "floor of a room"):
            self.assertIn(self.m["tiles"][key][0], (0,))
        self.assertTrue(all(c[0] == 1 for c in self.m["actions"]["skeleton,male"]["death"]))
        # The pack's Priest and Archeologist keep their pictures, and the
        # paperdoll gives them pack-style bodies like every other role.
        self.assertEqual(self.m["tiles"]["cleric,male"][0], 0)
        self.assertIn("cleric,male", self.m["paperdoll"]["bodies"])
        self.assertIn("archeologist,female", self.m["paperdoll"]["bodies"])

    def test_every_tile_is_drawn(self):
        total = sum(v[1] for v in self.m["coverage"].values())
        self.assertEqual(len(self.m["tiles"]), total)

    def test_action_frames_are_64_px(self):
        self.assertEqual(self.m["cell_sizes"], {"1": 64})
        self.assertTrue(all(img.w == 64 and img.h == 64 for img in self.b.acts))
        self.assertTrue(all(img.w == 32 and img.h == 32 for img in self.b.cells))

    def test_no_tile_is_lanterns(self):
        lantern = range(ct.OWN_SHEETS, ct.OWN_SHEETS + len(self.lantern["sheets"]))
        for key, _name, _section, _oclass in ct.dawnlike.nethack_tiles():
            self.assertNotIn(self.m["tiles"][key][0], lantern, key)
        self.assertTrue(all(n["lantern"] == 0 for n in ct.sources(self.b).values()))

    def test_pack_style_tiles_are_16_px_art_drawn_2x(self):
        base = self.m["sheets"].index(ct.creatures.SHEET_NAME % "")
        for key in self.b.drawn:
            c = self.m["tiles"][key]
            if c[0] == 0:
                img = self.b.cells[c[1] + c[2] * ct.COLS]
            else:
                img = self.b.store.imgs[(c[0] - base) * ct.creatures.PER_SHEET + c[1] + c[2] * ct.COLS]
            for y in range(0, 32, 2):
                for x in range(0, 32, 2):
                    p = img.get(x, y)
                    self.assertEqual({p, img.get(x + 1, y), img.get(x, y + 1), img.get(x + 1, y + 1)},
                                     {p}, key)

    def test_told_apart_needs_a_visible_difference(self):
        base = ct.Img(32, 32, [RED] * 1024)
        self.assertFalse(ct.told_apart(base, ct.Img(32, 32, [RED] * 1024)))
        self.assertFalse(ct.told_apart(base, ct.Img(32, 32, [0xFA0000FF] * 1024)))
        # Grays a mean of RGB would pass, but an eye barely tells apart.
        self.assertFalse(ct.told_apart(ct.Img(32, 32, [0x8A9098FF] * 1024),
                                       ct.Img(32, 32, [0x9098A0FF] * 1024)))
        self.assertTrue(ct.told_apart(base, ct.Img(32, 32, [BLUE] * 1024)))
        mark = ct.Img(32, 32, [RED] * 1000 + [BLUE] * 24)
        self.assertTrue(ct.told_apart(base, mark))

    def test_same_appearance_alone_may_look_alike(self):
        self.assertEqual(ct.appearance("gray / luckstone"), ct.appearance("gray / flint"))
        self.assertNotEqual(ct.appearance("rock"), ct.appearance("gray / flint"))
        self.assertEqual(ct.appearance("silver / polymorph#2"), "silver")

    def test_sources_add_up(self):
        for kind, n in ct.sources(self.b).items():
            self.assertEqual(sum(n.values()), self.m["coverage"][kind][1], kind)
        self.assertEqual(ct.sources(self.b)["effect"]["lantern"], 0)
        self.assertEqual(ct.sources(self.b)["feature"]["lantern"], 0)

    def test_the_chest_opens_on_32_px_cells(self):
        frames = self.m["actions"]["chest"]["open"]
        self.assertEqual(len(frames), 4)
        self.assertTrue(all(c[0] == 0 for c in frames))

    def test_the_export_check_finds_lanterns_sheets(self):
        sys.path.insert(0, HERE)
        import check_export
        files = check_export.tileset_files()
        self.assertFalse([f for f in files if ".." in f.split("/")])
        self.assertIn("tilesets/lantern/" + self.lantern["sheets"][0], files)

    def test_committed_files_are_current(self):
        self.assertEqual(ct.problems(), [])


class Gear(unittest.TestCase):
    """drawn_gear.py: weapons, armour, food, tools and the generic icons."""

    @classmethod
    def setUpClass(cls):
        cls.b = ct.build_entries()
        cls.names = {k: n for k, n, _s, _c in ct.dawnlike.nethack_tiles()}
        cls.classes = {k: c for k, _n, _s, c in ct.dawnlike.nethack_tiles()}

    def cell(self, key):
        return tuple(self.b.tiles[key])

    def test_every_object_of_its_classes_is_pack_or_pack_style(self):
        for key, oclass in self.classes.items():
            if oclass in ct.drawn_gear.CLASSES:
                self.assertIn(key, self.b.tiles, key)
        self.assertIn("long sword", self.b.drawn)
        self.assertNotIn("chest", self.b.drawn, "the pack's own chest is not redrawn")

    def test_pictures_are_outlined(self):
        outline = ct.drawn_gear.PAL["O"]
        for key, (img, _note, variants) in ct.drawn_gear.pictures(ct.Img).items():
            for pic in [img] + variants:
                for y in range(16):
                    for x in range(16):
                        p = pic.get(x, y)
                        if not p or p == outline:
                            continue
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            self.assertTrue(pic.get(x + dx, y + dy), "%s: bare edge at %d,%d" % (key, x, y))

    def test_look_alikes_share_a_picture(self):
        for group in (["lamp / oil lamp", "lamp / magic lamp"],
                      ["wooden shield / small shield", "wooden shield / shield of drain resistance",
                       "wooden shield / shield of shock resistance"],
                      ["bag / sack", "bag / bag of holding", "bag / bag of tricks", "bag / oilskin sack"],
                      ["conical hat / cornuthaum", "conical hat / dunce cap"],
                      ["runed broadsword / elven broadsword", "runed broadsword / runesword"]):
            self.assertEqual(len({self.cell(k) for k in group}), 1, group)

    def test_appearances_are_told_apart(self):
        for word in ("cloak", "boots", "shoes", "helm", "gloves", "gauntlets", "shield", "mail", "sword"):
            keys = [k for k, c in self.classes.items()
                    if c in ("armor", "weapon") and word in self.names[k]]
            looks = {}
            for k in keys:
                looks.setdefault(ct.dawnlike.appearance(self.names[k]), set()).add(self.cell(k))
            cells = [next(iter(v)) for v in looks.values()]
            self.assertEqual(len(cells), len(set(cells)), word)

    def test_corpse_and_egg_have_two_piles(self):
        for key in ("corpse", "egg"):
            self.assertEqual(len(self.b.variants[key]), 2, key)
            self.assertEqual(len({tuple(v) for v in self.b.variants[key]} | {self.cell(key)}), 3, key)

    def test_the_book_of_the_dead_is_its_own(self):
        book = self.cell("papyrus / Book of the Dead")
        others = {self.cell(k) for k, c in self.classes.items()
                  if c == "spellbook" and k != "papyrus / Book of the Dead"}
        self.assertNotIn(book, others)
        self.assertIn("papyrus / Book of the Dead", self.b.drawn)


if __name__ == "__main__":
    unittest.main()
