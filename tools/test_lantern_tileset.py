#!/usr/bin/env python3
"""Tests for the Lantern tileset's generator and framework,
tools/tilesets/lantern/.

    python3 -m unittest discover -s tools -p "test_*.py"

The generator's own `check` compares the committed sheets with what it
draws; these test the framework every sheet is drawn with (palette,
sprites, shapes, bodies, the ground), the rules check applies, on
made-up pictures, and the terrain the build draws.
"""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tilesets", "lantern"))

import dungeon  # noqa: E402
import lantern  # noqa: E402
import palette  # noqa: E402
from bodies import PLANS, body  # noqa: E402
from palette import c, darkest, ramp, ramp_of, shift  # noqa: E402
from shapes import bevel, disc, edge, ellipse, line, polygon, rect, shade_round, wave  # noqa: E402
from sprite import TILE, Sprite, hash2, outline  # noqa: E402


def tile(key, section="other", oclass=None):
    name = key.split("#", 1)[0]
    return lantern.Tile(key, name, section, oclass)


def picture(level, ramp_name="stone"):
    s = Sprite()
    s.fill(rect(8, 8, 24, 24), (ramp_name, level))
    return s


class FakeKind:
    def __init__(self, pictures, more=None):
        self.pictures = pictures
        if more is not None:
            self.variants = lambda tiles: more

    def sprites(self, tiles):
        return self.pictures


def lum(index):
    r, g, b = palette.COLOURS[index]
    return 299 * r + 587 * g + 114 * b


class Palette(unittest.TestCase):
    def test_size_and_ramps(self):
        self.assertTrue(40 <= len(palette.COLOURS) <= 160, len(palette.COLOURS))
        self.assertEqual(len(set(palette.COLOURS)), len(palette.COLOURS), "no colour twice")
        for name in palette.RAMPS:
            levels = ramp(name)
            for a, b in zip(levels, levels[1:]):
                self.assertLess(lum(a), lum(b), "%s runs dark to light" % name)

    def test_hue_shift(self):
        # Shadows cooler (more blue than red), highlights warmer (more red than blue).
        for name in ("stone", "earth", "moss", "fire"):
            lo, hi = palette.COLOURS[ramp(name)[0]], palette.COLOURS[ramp(name)[-1]]
            self.assertGreater(lo[2] - lo[0], hi[2] - hi[0], name)

    def test_lookup(self):
        self.assertEqual(c("stone", 99), ramp("stone")[-1])
        self.assertEqual(c("stone", -3), ramp("stone")[0])
        self.assertEqual(ramp_of(c("water", 2)), ("water", 2))
        self.assertEqual(shift(c("moss", 1), 2), c("moss", 3))
        self.assertEqual(darkest(c("fire", 4)), c("fire", 0))
        self.assertTrue(palette.in_palette(palette.rgba(c("gold", 2))))
        self.assertTrue(palette.in_palette(0))
        self.assertFalse(palette.in_palette(0x12345678))
        self.assertFalse(palette.in_palette(palette.rgba(c("gold", 2)) & ~0xFF | 0x80), "half alpha")


class Sprites(unittest.TestCase):
    def test_grid(self):
        s = Sprite.from_grid([".ab", "b.a"], {"a": ("stone", 1), "b": c("moss", 2)})
        self.assertEqual((s.w, s.h), (3, 2))
        self.assertIsNone(s.get(0, 0))
        self.assertEqual(s.get(1, 0), c("stone", 1))
        self.assertEqual(s.get(0, 1), c("moss", 2))
        with self.assertRaises(KeyError):
            Sprite.from_grid(["x"], {})

    def test_outline_is_selective_and_lit(self):
        s = Sprite(8, 8)
        s.fill(rect(2, 2, 6, 6), ("moss", 3))
        o = outline(s)
        self.assertEqual(o.get(3, 6), c("moss", 0), "below: the ramp's darkest")
        self.assertEqual(o.get(6, 3), c("moss", 0), "right: the ramp's darkest")
        self.assertEqual(o.get(3, 1), c("moss", 1), "above: one lighter, lit")
        self.assertEqual(o.get(1, 3), c("moss", 1), "left: one lighter, lit")
        self.assertIsNone(o.get(1, 1), "corners are not outlined")
        self.assertEqual(outline(s, lit=False).get(3, 1), c("moss", 0))
        inner = outline(s, inner=True)
        self.assertEqual(inner.get(2, 2), c("moss", 0))
        self.assertEqual(inner.get(3, 3), c("moss", 3))

    def test_flips_and_recolour(self):
        s = Sprite.from_grid(["ab", ".."], {"a": ("stone", 0), "b": ("stone", 6)})
        self.assertEqual(s.flipped_h().get(0, 0), c("stone", 6))
        self.assertEqual(s.flipped_v().get(0, 1), c("stone", 0))
        self.assertEqual(s.rotated().get(1, 0), c("stone", 0))
        r = s.recoloured({"stone": "earth"})
        self.assertEqual(r.get(0, 0), c("earth", 0))
        self.assertEqual(r.get(1, 0), c("earth", 5), "lightest stays lightest")
        self.assertEqual(s.recoloured({"stone": ("moss", -1)}).get(1, 0), c("moss", 3))

    def test_hash_is_stable(self):
        self.assertEqual(hash2(3, 4, 5), hash2(3, 4, 5))
        self.assertNotEqual(hash2(3, 4, 5), hash2(4, 3, 5))
        self.assertTrue(0 <= hash2(1, 2, 3) < 1)


class Shapes(unittest.TestCase):
    def test_masks(self):
        self.assertEqual(len(rect(0, 0, 3, 2)), 6)
        self.assertEqual(line(0, 0, 4, 0), {(x, 0) for x in range(5)})
        self.assertIn((5, 5), disc(5, 5, 3))
        self.assertNotIn((0, 0), ellipse(5, 5, 3, 2))
        self.assertIn((2, 2), polygon([(0, 0), (6, 0), (6, 6), (0, 6)]))
        self.assertEqual(edge(rect(0, 0, 3, 3), "top"), {(0, 0), (1, 0), (2, 0)})

    def test_light_from_top_left(self):
        s = Sprite(8, 8)
        m = rect(1, 1, 7, 7)
        s.fill(m, ("stone", 3))
        bevel(s, m)
        self.assertEqual(s.get(3, 1), c("stone", 4))
        self.assertEqual(s.get(6, 3), c("stone", 2))
        r = Sprite(16, 16)
        shade_round(r, disc(8, 8, 7), "water", (1, 5))
        self.assertGreater(lum(r.get(4, 4)), lum(r.get(12, 12)), "lit top left, shaded bottom right")

    def test_wave(self):
        self.assertAlmostEqual(wave(0.25), 1.0, places=6)
        self.assertAlmostEqual(wave(0.75), -1.0, places=6)
        self.assertAlmostEqual(wave(1.3), wave(0.3))

    def test_bodies(self):
        for plan in PLANS:
            a = body(plan, "moss", 0.8, seed=1)
            b = body(plan, "moss", 0.8, seed=1, frame=1)
            self.assertEqual((a.w, a.h), (TILE, TILE))
            self.assertTrue(a.opaque(), plan)
            self.assertNotEqual(a.px, b.px, "%s has a second frame" % plan)
            self.assertEqual(a.px, body(plan, "moss", 0.8, seed=1).px, "%s is deterministic" % plan)


class Ground(unittest.TestCase):
    def test_walls_three_quarter(self):
        h = dungeon.wall(Sprite(), "main", dungeon.JOINS["horizontal"])
        v = dungeon.wall(Sprite(), "main", dungeon.JOINS["vertical"])
        cap = lum(h.get(16, 6))
        face = sum(lum(h.get(x, 22)) for x in range(TILE)) / TILE
        self.assertGreater(cap, face, "the cap is lit, the front face darker")
        self.assertGreater(lum(v.get(16, 28)), face, "a vertical wall is all cap: no front face")
        for join in ("horizontal", "blcorn", "brcorn", "tuwall"):
            w = dungeon.wall(Sprite(), "main", dungeon.JOINS[join])
            self.assertEqual(w.get(10, TILE - 1), c("stone", 0), "%s has a front face, dark at its foot" % join)

    def test_floors_differ_lit_and_dark(self):
        lit = dungeon.floor(Sprite(), True)
        dark = dungeon.floor(Sprite(), False)
        self.assertGreater(sum(map(lum, lit.px)), sum(map(lum, dark.px)) * 1.3)

    def test_floor_and_wall_texture(self):
        lit = dungeon.floor(Sprite(), True)
        self.assertGreaterEqual(len(set(lit.px)), 6)
        self.assertTrue(any(palette.ramp_of(v)[0] == "moss" for v in lit.px), "moss in the grout")
        face = dungeon.wall(Sprite(), "main", dungeon.JOINS["horizontal"])
        self.assertGreaterEqual(len({face.get(x, y) for x in range(TILE) for y in range(13, TILE)}), 5)

    def test_highlight_steps_keep_spans(self):
        for name in palette.HIGHLIGHT:
            self.assertEqual(palette.span(name), len(ramp(name)) - 1)
            self.assertLess(lum(ramp(name)[-2]), lum(ramp(name)[-1]), name)
            r, g, b = palette.COLOURS[ramp(name)[-1]]
            self.assertGreaterEqual(r, b, "%s: the highlight is not cool" % name)
        s = Sprite()
        s.fill(rect(0, 0, 6, 1), c("earth", 5))
        self.assertEqual(s.recoloured({"earth": "umber"}).get(0, 0), c("umber", 5),
                         "a recoloured top stays at the span's top, below the highlight")

    def test_liquids_join(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("terrain_kind", os.path.join(
            HERE, "tilesets", "lantern", "kinds", "terrain.py"))
        terrain = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(terrain)
        for ph in (0.0, 0.25):
            for y in range(TILE):
                self.assertEqual(terrain._ripple(0, y, ph), terrain._ripple(TILE, y, ph))
                self.assertEqual(terrain._ripple(y, 0, ph), terrain._ripple(y, TILE, ph))

    def test_weather_keeps_edges(self):
        s = Sprite()
        s.fill(rect(4, 4, 24, 24), c("stone", 3))
        w = dungeon.weather(s.copy(), seed=1)
        self.assertNotEqual(w.px, s.px, "pits and glints inside")
        for x in range(4, 24):
            for y in (4, 23):
                self.assertEqual(w.get(x, y), s.get(x, y), "the edge is left clean")
                self.assertEqual(w.get(y, x), s.get(y, x))
        self.assertEqual(dungeon.weather(s.copy(), "earth").px, s.px, "only the ramp asked for")

    def test_floor_variants_join(self):
        # The slab joints are where every variant has them, so any variant
        # joins any other.
        base = dungeon.floor(Sprite(), True)
        for v in range(1, 6):
            f = dungeon.floor(Sprite(), True, v)
            self.assertNotEqual(f.px, base.px)
            for i in range(TILE):
                self.assertEqual(f.get(i, 0), base.get(i, 0))
                self.assertEqual(f.get(0, i), base.get(0, i))


class Rules(unittest.TestCase):
    def test_blank_wrong_size_unknown_and_twice_drawn(self):
        tiles = [tile("fountain"), tile("sink"), tile("pool")]
        mods = [("a", FakeKind({"fountain": Sprite(), "sink": Sprite(16, 16), "no such tile": picture(3)})),
                ("b", FakeKind({"pool": picture(3)})), ("c", FakeKind({"pool": picture(4)}))]
        sheets, extras, problems = lantern.draw_all(tiles, mods)
        text = "\n".join(problems)
        self.assertIn("frame 0 of fountain is blank", text)
        self.assertIn("sink is 16x16", text)
        self.assertIn("not a NetHack tile", text)
        self.assertIn("'pool' is drawn by both b and c", text)
        self.assertEqual(list(sheets["b"]), ["pool"])

    def test_variants(self):
        tiles = [tile("floor of a room"), tile("corridor")]
        mods = [("t", FakeKind({"floor of a room": picture(3)},
                               {"floor of a room": [picture(4), picture(5)], "corridor": [picture(2)]}))]
        sheets, extras, problems = lantern.draw_all(tiles, mods)
        self.assertIn("gives variants of 'corridor', which it does not draw", "\n".join(problems))
        self.assertEqual(len(extras["t"]["floor of a room"]), 2)
        w, h, px, where, vwhere = lantern.layout(sheets["t"], extras["t"])
        self.assertEqual(where["floor of a room"], [(0, 0)])
        self.assertEqual(vwhere["floor of a room"], [(1, 0), (2, 0)])
        text, coverage = lantern.render(tiles, {"t.png": where}, {"t.png": vwhere})
        self.assertIn('"shadows": true', text)
        self.assertIn('"floor of a room": [[0, 1, 0], [0, 2, 0]]', text)
        late = {lantern.identity("variant", "floor of a room", 0)}
        w, h, px, where, vwhere = lantern.layout(sheets["t"], extras["t"], late)
        self.assertEqual(where["floor of a room"], [(0, 0)])
        self.assertEqual(vwhere["floor of a room"], [(2, 0), (1, 0)], "a late picture goes after the rest")

    def test_late_cells_listed(self):
        late = lantern.read_late()
        self.assertTrue(late)
        roles = {"frame", "action", "variant", "vframe", "vaction"}
        for name in late:
            self.assertIn(name.split("\t")[0], roles, name)

    def test_palette_rule(self):
        good = [palette.rgba(c("stone", 2)), 0]
        self.assertEqual(lantern.palette_problems("x.png", 2, good), [])
        self.assertTrue(lantern.palette_problems("x.png", 2, [0x10203040, 0]))
        self.assertTrue(lantern.palette_problems("x.png", 2, [palette.rgba(c("stone", 2)) - 1, 0]))

    def test_same_monsters_and_alike_objects(self):
        tiles = [tile("jackal,male", "monsters"), tile("jackal,female", "monsters"),
                 tile("coyote,male", "monsters"), tile("bag / sack", "objects", "TOOL_CLASS"),
                 tile("bag / bag of holding", "objects", "TOOL_CLASS")]
        same = picture(3).packed()
        drawn = {"jackal,male": [same], "jackal,female": [same], "coyote,male": [same],
                 "bag / sack": [picture(3).packed()], "bag / bag of holding": [picture(4).packed()]}
        text = "\n".join(lantern.picture_problems(tiles, drawn))
        self.assertIn("coyote, jackal", text)
        self.assertIn("TOOL_CLASS bag", text)

    def test_floors(self):
        cov = {"feature": (122, 122), "monster": (10, 763)}
        self.assertEqual(lantern.floor_problems(cov, {"feature": 100, "monster": 1}), [])
        self.assertTrue(lantern.floor_problems(cov, {"feature": 100, "monster": 5}))


class Build(unittest.TestCase):
    """The real tileset: every terrain tile drawn, in the palette,
    deterministically, with the variants and frames the client needs."""

    @classmethod
    def setUpClass(cls):
        cls.tiles = lantern.nethack_tiles()
        cls.out = lantern.generate(cls.tiles)

    def test_coverage_and_rules(self):
        images, placed, drawn, variants, text, coverage, problems = self.out
        self.assertEqual(problems, [])
        self.assertEqual(coverage["feature"][0], coverage["feature"][1])
        self.assertEqual(coverage["other"][0], coverage["other"][1])

    def test_deterministic(self):
        self.assertEqual(lantern.generate(self.tiles)[4], self.out[4])

    def test_variants_and_frames(self):
        images, placed, drawn, variants, text, coverage, problems = self.out
        self.assertGreaterEqual(len(variants["floor of a room"]), 4)
        self.assertGreaterEqual(len(variants["dark part of a room"]), 4)
        self.assertGreaterEqual(len(variants["corridor"]), 3)
        for style in dungeon.STYLES:
            for join in dungeon.JOINS:
                key = "%s walls %s" % (style, join)
                self.assertGreaterEqual(len(variants[key]), 3, key)
                self.assertEqual(len({tuple(p) for p in variants[key] + drawn[key][:1]}),
                                 len(variants[key]) + 1, "%s: every variant differs" % key)
        for key in ("fountain", "sink", "pool", "water", "molten lava", "wall of lava", "lawful altar",
                    "chaotic altar", "neutral altar", "unaligned altar", "other altar", "magic trap",
                    "fire trap", "anti-magic field", "polymorph trap", "teleportation trap",
                    "level teleporter", "magic portal"):
            self.assertGreater(len(drawn[key]), 1, "%s has frames" % key)
        self.assertEqual(len(drawn["arrow trap"]), 1)


if __name__ == "__main__":
    unittest.main()
