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
        key = "long sword"
        self.assertEqual(self.m["tiles"][key][0], self.lantern["tiles"][key][0] + n)
        self.assertEqual(self.m["tiles"][key][1:], self.lantern["tiles"][key][1:])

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

    def test_only_creatures_and_pending_classes_are_lanterns(self):
        for key, _name, section, oclass in ct.dawnlike.nethack_tiles():
            kind = ct.dawnlike.tile_class(key.split("#")[0], section)
            if kind in ("monster", "hero") or oclass in ct.LANTERN_CLASSES:
                continue
            self.assertLess(self.m["tiles"][key][0], ct.OWN_SHEETS, key)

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


if __name__ == "__main__":
    unittest.main()
