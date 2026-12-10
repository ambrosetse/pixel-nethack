#!/usr/bin/env python3
"""Tests for the Lantern kit (shading, outline, size rules), the animation
contract map.json carries, the checks on it, and the APNG writer.

    python3 -m unittest discover -s tools -p "test_*.py"
"""

import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tilesets", "lantern"))
sys.path.insert(0, os.path.join(HERE, "tilesets"))

import anim  # noqa: E402
import apng  # noqa: E402
import kit  # noqa: E402
import lantern  # noqa: E402
import palette  # noqa: E402
from palette import c  # noqa: E402
from shapes import rect  # noqa: E402
from sprite import TILE, Sprite  # noqa: E402


def tile(key, kind_section="other"):
    return lantern.Tile(key, key.split("#", 1)[0], kind_section, None)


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


def full_anim(level):
    """An Anim that meets anim.RULES, every picture its own."""
    n = iter(range(100))

    def pic():
        s = picture(level)
        s.set(1, 1 + next(n), ("water", 2))
        return s
    return anim.Anim([pic() for _ in range(4)], [500, 300, 100, 300],
                     {"walk": [pic(), pic()], "attack": [pic()], "hurt": [pic()], "death": [pic(), pic()]})


class Kit(unittest.TestCase):
    def test_form_light(self):
        m = kit.Mat(12, 12)
        m.fill(rect(2, 2, 10, 10), "body")
        steps = kit.light(m)
        self.assertEqual(steps[(2, 2)], 2, "top-left corner: lit top and lit left")
        self.assertEqual(steps[(2, 5)], 1, "left edge lit")
        self.assertEqual(steps[(9, 5)], -1, "right side shaded")
        self.assertEqual(steps[(9, 9)], -2, "bottom right: shaded and nothing below")
        m.fill(rect(2, 0, 10, 2), "hat")
        self.assertEqual(kit.light(m)[(5, 2)], -1, "under another material: its cast shadow")

    def test_render_lights_rims_and_outlines(self):
        m = kit.Mat()
        m.fill(rect(8, 6, 20, 26), "top")
        m.set(12, 10, ("eye", 0))
        m.set(13, 10, ("white", 0))
        s = kit.render(m, {"top": ("crimson", 3)})
        self.assertEqual(s.get(8, 6), c("crimson", 5), "lit corner two tones up")
        self.assertEqual(s.get(19, 12), c("crimson", 4), "rim light on the right edge, upper part")
        self.assertEqual(s.get(19, 24), c("crimson", 2), "no rim low down: the core shadow")
        self.assertEqual(s.get(12, 10), c("ink", 0), "eyes are not lit")
        self.assertEqual(s.get(13, 10), palette.WHITE)
        self.assertEqual(s.get(20, 15), c("crimson", 0), "selective outline: the ramp's darkest")
        self.assertEqual(s.get(8, 5), c("crimson", 1), "lit outline on the top-left side")
        flat = kit.render(m, {"top": ("crimson", 3)}, rim=False, lines=False)
        self.assertIsNone(flat.get(20, 15))
        self.assertNotEqual(flat.get(19, 12), c("crimson", 4))
        with self.assertRaises(KeyError):
            kit.render(m, {})

    def test_volume_light(self):
        import volume
        disc = {(x, y) for x in range(20) for y in range(20) if (x - 9.5) ** 2 + (y - 9.5) ** 2 <= 90}
        k = volume.steps(disc)
        self.assertEqual(volume.steps(disc), k, "deterministic")
        self.assertEqual(k[(3, 5)], 2, "the highlight faces the top-left light")
        self.assertLess(k[(15, 15)], k[(9, 9)], "the far side is in shadow")
        self.assertEqual(k[(15, 15)], -2, "the core shadow sits inside the edge")
        self.assertGreater(k[(18, 13)], k[(15, 15)], "the reflected light lifts the shadow-side edge")
        m = kit.Mat()
        m.fill(rect(6, 4, 22, 28), "body")
        m.fill(rect(6, 4, 22, 8), "hair")
        f = kit.form(m)
        self.assertGreater(f[(8, 14)], f[(19, 24)], "a figure is lit left and shaded right")
        self.assertLess(f[(12, 8)], f[(12, 9)] + 1, "under the hair: its cast shadow")
        m.fill(rect(10, 12, 16, 18), "gem")
        self.assertEqual({f2 for p, f2 in kit.form(m).items() if m.get(*p)[0] == "gem"}, {0},
                         "a cut stone keeps its drawn facets")

    def test_surface_detail(self):
        m = kit.Mat()
        m.fill(rect(4, 4, 16, 24), "top")
        m.fill(rect(18, 4, 28, 14), "metal")
        mats = {"top": ("crimson", 3), "metal": ("steel", 3)}
        auto = kit.light(m)
        more = kit.detail(m, mats, auto)
        self.assertEqual(kit.detail(m, mats, auto), more, "deterministic")
        creases = [x for x in range(4, 16) if more.get((x, 19)) == -1]
        self.assertEqual(creases, [7, 11, 13], "cloth hangs in creases")
        self.assertEqual([x for x in creases if more.get((x, 5))], [], "but not from the shoulders")
        self.assertEqual(more.get((18, 4)), 1, "polished metal: a specular glint at its lit corner")
        lit = kit.render(m, mats)
        flat = kit.render(m, mats, surface=False)
        self.assertNotEqual(lit.px, flat.px)
        self.assertEqual(lit.opaque(), flat.opaque(), "detail never changes the silhouette")
        self.assertEqual(lit.get(18, 4), c("steel", 6), "the glint is the ramp's lightest steel")
        self.assertEqual(kit._kind("glow", "brass"), "plain", "a glow keeps its own pulse")
        self.assertEqual(kit._kind("body", "brass"), "plain")
        self.assertEqual(kit._kind("hair", "umber"), "strand")

    def test_more_tones_per_material(self):
        import people
        s = people.hero_still("knight", "male")
        tones = {v for v in s.px if v is not None and palette.ramp_of(v)[0] == "steel"}
        self.assertGreaterEqual(len(tones), 5, "a material shows five or more tones")

    def test_legend_and_transforms(self):
        m = kit.Mat(6, 6).paint(["sS", "z."], 1, 1)
        self.assertEqual(m.get(1, 1), ("skin", 0))
        self.assertEqual(m.get(2, 1), ("skin", 1))
        self.assertEqual(m.get(1, 2), ("skin", -1))
        self.assertIsNone(m.get(2, 2))
        self.assertEqual(m.flipped().get(4, 1), ("skin", 0))
        self.assertEqual(m.rotated(clockwise=False).get(1, 4), ("skin", 0))
        self.assertEqual(m.bbox(), (1, 1, 3, 3))
        moved = m.shifted(0, 1, rows=(0, 2))
        self.assertEqual(moved.get(1, 2), ("skin", 0), "the moved rows are drawn over the rest")
        self.assertIsNone(moved.get(1, 1))
        with self.assertRaises(KeyError):
            kit.Mat().paint(["?"])

    def test_size_rules(self):
        sizes = sorted(kit.BOX)
        for a, b in zip(sizes, sizes[1:]):
            self.assertLessEqual(kit.BOX[a][0], kit.BOX[b][0])
            self.assertLessEqual(kit.BOX[a][1], kit.BOX[b][1])
        self.assertLess(kit.BOX[0][1], TILE // 2, "a tiny creature stays small")
        self.assertGreaterEqual(kit.BOX[4][0], TILE, "a huge one may reach the cell's edges")
        self.assertEqual(kit.fill(40, 10, 0), (1.0, 1.0), "the box only grows a drawing")
        fx, fy = kit.fill(14, 8, 0)
        self.assertLessEqual(14 * fx, kit.BOX[0][0] + 0.01)
        self.assertLessEqual(8 * fy, kit.BOX[0][1] + 0.01)
        self.assertGreater(fx, 1.5, "a long, low body uses the cell's width")
        fx, fy = kit.fill(10, 12, 1)
        self.assertLessEqual(fx, fy * kit.LONG + 0.01)
        self.assertLessEqual(fy, fx * kit.LONG + 0.01)
        small = Sprite()
        small.fill(rect(10, 2, 20, 12), ("moss", 2))
        self.assertTrue(kit.fits(small, 0))
        self.assertFalse(kit.fits(picture(3), 0))
        stood = kit.stand(small, centre=True)
        self.assertEqual(kit.extent(stood), (11, kit.FOOT + 1 - 9, 21, kit.FOOT + 2))


class Animation(unittest.TestCase):
    def test_of(self):
        s = picture(3)
        self.assertEqual(anim.of(s).frames, [s])
        self.assertEqual(anim.of([s, s]).frames, [s, s])
        a = anim.Anim([s])
        self.assertIs(anim.of(a), a)

    def test_draw_layout_render(self):
        tiles = [tile("fountain"), tile("sink")]
        a = full_anim(3)
        v = full_anim(4)
        mods = [("t", FakeKind({"fountain": a, "sink": picture(2)}, {"fountain": [v, picture(5)]}))]
        sheets, extras, problems = lantern.draw_all(tiles, mods)
        self.assertEqual(problems, [])
        look = sheets["t"]["fountain"]
        self.assertEqual(len(look), 4)
        self.assertEqual(look.ms, [500, 300, 100, 300])
        self.assertEqual(list(look.actions), list(anim.ACTIONS))
        self.assertEqual(len(extras["t"]["fountain"][0].more), 3)
        w, h, px, where, vwhere = lantern.layout(sheets["t"], extras["t"])
        text, coverage = lantern.render(tiles, {"t.png": where}, {"t.png": vwhere})
        doc = json.loads(text)
        self.assertEqual(doc["frame_ms"], {"fountain": [500, 300, 100, 300]})
        self.assertEqual(len(doc["frames"]["fountain"]), 3)
        self.assertEqual(set(doc["actions"]["fountain"]), set(anim.ACTIONS))
        self.assertEqual(len(doc["actions"]["fountain"]["walk"]), 2)
        self.assertEqual(len(doc["variants"]["fountain"]), 2)
        self.assertEqual([len(f) for f in doc["variant_frames"]["fountain"]], [3, 0])
        self.assertEqual(len(doc["variant_actions"]["fountain"]), 2)
        self.assertEqual(doc["variant_actions"]["fountain"][1], {})
        self.assertNotIn("sink", doc["actions"])
        self.assertEqual(lantern.contract_problems(doc, {0: h // TILE}), [])
        cells = {tuple(f) for f in doc["actions"]["fountain"]["death"]}
        self.assertTrue(all(0 <= r < h // TILE for _, _, r in cells))

    def test_bad_frames_actions_and_times(self):
        tiles = [tile("fountain"), tile("sink"), tile("pool"), tile("water")]
        bad_size = anim.Anim([picture(3)], actions={"hurt": [Sprite(16, 16)]})
        blank = anim.Anim([picture(3)], actions={"death": [picture(3), Sprite()]})
        times = anim.Anim([picture(3), picture(4)], ms=[100])
        unknown = anim.Anim([picture(3)], actions={"dance": [picture(4)]})
        mods = [("t", FakeKind({"fountain": bad_size, "sink": blank, "pool": times, "water": unknown},
                               {"pool": [anim.Anim([picture(5), picture(6), picture(2)])]}))]
        sheets, extras, problems = lantern.draw_all(tiles, mods)
        text = "\n".join(problems)
        self.assertIn("frame hurt 0 of fountain is 16x16", text)
        self.assertIn("frame death 1 of sink is blank", text)
        self.assertIn("pool has 1 frame times for 2 frames", text)
        self.assertIn("variant 0 of pool has 3 frames, the tile 2", text)
        self.assertIn("action 'dance'", text)

    def test_contract_problems(self):
        doc = {"sheets": ["a.png"], "tiles": {"x": [0, 0, 0], "y": [0, 1, 0]},
               "frames": {"x": [[0, 2, 0], [0, 3, 0]]},
               "frame_ms": {"x": [100, 100], "y": [100], "z": [1]},
               "actions": {"x": {"walk": [], "dance": [[0, 1, 0]]}, "y": {"hurt": [[0, 99, 0]]}},
               "variants": {"x": [[0, 4, 0], [0, 5, 0]]},
               "variant_frames": {"x": [[[0, 6, 0]]]},
               "variant_actions": {"x": [{}, {}, {}]}}
        text = "\n".join(lantern.contract_problems(doc, {0: 1}))
        self.assertIn("frame_ms of 'x' has 2 times for 3 frames", text)
        self.assertIn("frame_ms of 'z', which is not a tile", text)
        self.assertIn("walk has no frames", text)
        self.assertIn("action 'dance'", text)
        self.assertIn("[0, 99, 0] is not a cell", text)
        self.assertIn("variant_frames of 'x' has 1 lists for 2 variants", text)
        self.assertIn("variant_actions of 'x' has 3 sets for 2 variants", text)
        doc["variant_frames"] = {"x": [[[0, 6, 0]], []]}
        text = "\n".join(lantern.contract_problems(doc, {0: 1}))
        self.assertIn("variant 0 of 'x' has 1 frames after its first, the tile 2", text)

    def test_animation_rules(self):
        tiles = [lantern.Tile("valkyrie,female", "valkyrie,female", "monsters", None),
                 lantern.Tile("jackal,male", "jackal,male", "monsters", None),
                 lantern.Tile("jackal,female", "jackal,female", "monsters", None),
                 lantern.Tile("newt,male", "newt,male", "monsters", None)]
        kinds = {t.key: t.kind for t in tiles}
        self.assertEqual(kinds["valkyrie,female"], "hero")
        self.assertEqual(kinds["newt,male"], "monster")
        mods = [("t", FakeKind({"valkyrie,female": picture(3), "jackal,male": full_anim(4),
                                "jackal,female": full_anim(5), "newt,male": anim.Anim([picture(6)] * 2)}))]
        sheets, extras, problems = lantern.draw_all(tiles, mods)
        drawn = sheets["t"]
        text = "\n".join(lantern.animation_problems(tiles, drawn, {"newt"}))
        self.assertIn("valkyrie,female: idle has 1 frames, not 4", text)
        self.assertIn("valkyrie,female: its idle has no frame times", text)
        self.assertIn("valkyrie,female has no walk frames", text)
        self.assertNotIn("newt", text, "an exempt monster is let off")
        self.assertNotIn("jackal", text)
        text = "\n".join(lantern.animation_problems(tiles, drawn, set()))
        self.assertIn("newt,male has no death frames", text)
        text = "\n".join(lantern.animation_problems(tiles, drawn, {"jackal", "unicorn"}))
        self.assertIn("jackal is drawn to the animation rules: take it off", text)
        self.assertIn("unicorn is exempt from the animation rules but is not a monster", text)
        few = full_anim(3)
        few.actions["death"] = few.actions["death"][:1]
        sheets, _, _ = lantern.draw_all(tiles[:1], [("t", FakeKind({"valkyrie,female": few}))])
        text = "\n".join(lantern.animation_problems(tiles[:1], sheets["t"], set()))
        self.assertIn("death has 1 frames, not 2 to 3", text)

    def test_variants_keep_look_alikes(self):
        tiles = [lantern.Tile("jackal,male", "jackal,male", "monsters", None),
                 lantern.Tile("coyote,male", "coyote,male", "monsters", None),
                 lantern.Tile("bag / sack", "bag / sack", "objects", "TOOL_CLASS"),
                 lantern.Tile("bag / bag of holding", "bag / bag of holding", "objects", "TOOL_CLASS")]
        jackal, coyote, bag = picture(3).packed(), picture(4).packed(), picture(5).packed()
        drawn = {"jackal,male": [jackal], "coyote,male": [coyote], "bag / sack": [bag],
                 "bag / bag of holding": [bag]}
        self.assertEqual(lantern.picture_problems(tiles, drawn, {}), [])
        text = "\n".join(lantern.picture_problems(tiles, drawn, {"coyote,male": [jackal]}))
        self.assertIn("coyote, jackal", text, "a variant may not look like another monster")
        text = "\n".join(lantern.picture_problems(tiles, drawn, {"bag / sack": [coyote]}))
        self.assertIn("TOOL_CLASS bag", text, "objects alike share one variant set")
        same = {"bag / sack": [coyote], "bag / bag of holding": [coyote]}
        self.assertEqual(lantern.picture_problems(tiles, drawn, same), [])

    def test_exempt_list_is_monsters_only(self):
        exempt = lantern.read_exempt()
        tiles = lantern.nethack_tiles()
        bases = {lantern.monster_base(t) for t in tiles if t.kind == "monster"}
        self.assertFalse(exempt - bases)
        heroes = {t.name.rsplit(",", 1)[0] for t in tiles if t.kind == "hero"}
        self.assertFalse(exempt & heroes, "heroes are never exempt")


class APNG(unittest.TestCase):
    def test_round_trip(self):
        w, h = 3, 2
        frames = [([0xFF0000FF, 0, 0x00FF00FF, 0x0000FFFF, 0x12345678, 0], 120),
                  ([0, 0xFFFFFFFF, 0, 0, 0, 0x0A0B0CFF], 900)]
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "a.png")
            apng.write(path, w, h, frames, plays=2)
            rw, rh, back, plays = apng.read(path)
            self.assertEqual((rw, rh, plays), (w, h, 2))
            self.assertEqual(back, frames)
            with open(path, "rb") as f:
                data = bytearray(f.read())
            self.assertEqual(data[:8], apng.SIGNATURE)
            self.assertEqual(data[12:16], b"IHDR")
            self.assertIn(b"acTL", data)
            self.assertIn(b"fdAT", data)
            data[-20] ^= 0xFF
            with open(path, "wb") as f:
                f.write(bytes(data))
            with self.assertRaises(ValueError):
                apng.read(path)

    def test_bad_input(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                apng.write(os.path.join(d, "a.png"), 2, 2, [])
            with self.assertRaises(ValueError):
                apng.write(os.path.join(d, "a.png"), 2, 2, [([0], 100)])

    def test_still_png_readers_see_the_first_frame(self):
        import pixelscale
        frames = [([0x11223344] * 4, 100), ([0x55667788] * 4, 100)]
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "a.png")
            apng.write(path, 2, 2, frames)
            self.assertEqual(pixelscale.read_png(path)[2], frames[0][0])


if __name__ == "__main__":
    unittest.main()
