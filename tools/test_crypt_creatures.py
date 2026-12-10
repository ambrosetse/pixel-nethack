#!/usr/bin/env python3
"""Tests for Crypt's pack-style creatures, tools/tilesets/crypt/crypt_creatures/.

    python3 -m unittest discover -s tools -p "test_*.py"

The pictures themselves are checked by eye in the previews; these test the
rules they are drawn by: the measured style, one picture per creature and
none left to Lantern, the frame counts of the action contract, the
paperdoll's bodies and layers lining up with them, and a build that gives
the same pixels every time.
"""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tilesets", "crypt"))

import crypt_tiles as ct  # noqa: E402
from crypt_creatures import creatures, dolls, style  # noqa: E402
from crypt_creatures.heroes import ROLES  # noqa: E402

OUTLINE = style.OUTLINE << 8 | 0xFF


class Style(unittest.TestCase):
    def test_measured_proportions(self):
        self.assertEqual((style.CELL, style.FEET), (16, 14))
        self.assertEqual(style.HEAD_ROWS * 2, style.FIGURE_ROWS)
        self.assertEqual(style.IDLE_MS, [200] * 4)

    def test_ramps_run_dark_to_light(self):
        def lum(c):
            return 0.3 * (c >> 16) + 0.59 * (c >> 8 & 0xFF) + 0.11 * (c & 0xFF)
        for name, ramp in style.RAMPS.items():
            self.assertEqual(len(ramp), 4, name)
            self.assertEqual(sorted(ramp, key=lum), ramp, name)

    def test_figures_are_ringed_by_the_outline(self):
        frames = dolls._frames(dolls.PROBE)
        px = frames[0]
        w = style.CELL
        for i, p in enumerate(px):
            if not p:
                continue
            x, y = i % w, i // w
            edge = any(not (0 <= x + dx < w and 0 <= y + dy < w) or not px[(y + dy) * w + x + dx]
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if edge:
                self.assertEqual(p, OUTLINE, (x, y))


class Built(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = ct.build_entries()
        cls.m = ct.build_map(cls.b, ct.lantern_map())

    def test_no_creature_falls_back_to_lantern(self):
        cov = creatures.coverage(self.b)
        self.assertEqual(sum(n[2] for n in cov.values()), 0)
        self.assertGreater(cov["hero"][1], 0)

    def test_pack_art_stays_pack_art(self):
        for key in ("skeleton,male", "vampire,male", "ghost,male", "cleric,female"):
            self.assertIn(key, self.b.creatures.pack)
            self.assertNotIn(key, self.b.creatures.drawn)

    def test_kin_are_told_apart(self):
        self.assertEqual(creatures.alike(self.b), [])

    def test_the_likeness_rule_catches_a_marking_and_a_size_step(self):
        a = self.b.store.imgs[self.m_cell("dog")]
        speckled = ct.Img(a.w, a.h, list(a.px))
        n = 0
        for y in range(0, 32, 2):
            for x in range(0, 32, 2):
                p = a.get(x, y)
                if p & 255 and p != OUTLINE and n < 12:
                    for dy in (0, 1):
                        for dx in (0, 1):
                            speckled.px[(y + dy) * 32 + x + dx] = p ^ 0x08080800
                    n += 1
        self.assertEqual(n, 12)
        self.assertFalse(creatures.told_apart(a, speckled), "markings a tone apart are not enough")
        grown = self.b.store.imgs[self.m_cell("large dog")]
        self.assertGreaterEqual(creatures._size(grown), creatures._size(a) + 2 * creatures.STEP)

    def m_cell(self, name):
        return self.b.tiles[name + ",male"][1]

    def test_no_two_creatures_look_alike(self):
        stills = {}
        for key in self.b.creatures.drawn:
            name = key.rsplit(",", 1)[0]
            role = name in ROLES
            who = key if role else name
            stills.setdefault(tuple(self.m["tiles"][key]), set()).add(who)
        shared = {c: w for c, w in stills.items() if len(w) > 1}
        self.assertEqual(shared, {})

    def test_every_creature_keeps_the_action_contract(self):
        for key in self.b.creatures.drawn:
            self.assertEqual(len(self.m["frames"][key]) + 1, 4, key)
            self.assertEqual(self.m["frame_ms"][key], [200] * 4, key)
            counts = {a: len(v) for a, v in self.m["actions"][key].items()}
            self.assertEqual(counts, {"walk": 4, "attack": 2, "hurt": 1, "death": 3}, key)

    def test_creature_cells_are_16_px_art_drawn_2x(self):
        for img in self.b.store.imgs[:200]:
            for y in range(0, 32, 2):
                for x in range(0, 32, 2):
                    p = img.get(x, y)
                    self.assertEqual({img.get(x + 1, y), img.get(x, y + 1), img.get(x + 1, y + 1)}, {p})

    def test_every_role_has_a_body_and_every_family_a_layer(self):
        pd = self.m["paperdoll"]
        for role in ROLES:
            for gender in ("male", "female"):
                self.assertIn("%s,%s" % (role, gender), pd["bodies"])
        for slot, fams in pd["families"].items():
            for fam in set(fams.values()):
                if fam:
                    self.assertIn(fam, pd["layers"][slot], slot)

    def test_layers_line_up_with_the_bodies(self):
        bare = dolls._frames(dolls.PROBE)
        for layer, fams in dolls.layers().items():
            for fam, frames in fams.items():
                self.assertEqual(len(frames), len(bare), (layer, fam))
                self.assertTrue(any(any(f) for f in frames), (layer, fam))

    def test_no_problems(self):
        self.assertEqual(creatures.problems(self.b, self.m), [])

    def test_the_build_is_deterministic(self):
        again = ct.build_entries()
        self.assertEqual([i.px for i in again.store.imgs], [i.px for i in self.b.store.imgs])


if __name__ == "__main__":
    unittest.main()
