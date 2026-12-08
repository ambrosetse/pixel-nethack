#!/usr/bin/env python3
"""Tests for the Painted tileset's generator, tools/tilesets/painted/.

    python3 -m unittest discover -s tools -p "test_*.py"

The generator's own `check` compares the committed sheets with what it
draws; these test the rules that check applies, on made-up pictures.
"""

import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tilesets", "painted"))

import painted  # noqa: E402
from canvas import Canvas, box  # noqa: E402


def tile(key, section="other", oclass=None):
    name = key.split("#", 1)[0]
    return painted.Tile(key, name, section, oclass)


def picture(shade):
    c = Canvas(64, 64)
    c.fill(box(8, 8, 56, 56), (shade, shade, shade))
    return c


class FakeKind:
    def __init__(self, pictures):
        self.pictures = pictures

    def sprites(self, tiles):
        return self.pictures


class Rules(unittest.TestCase):
    def test_kinds(self):
        self.assertEqual(tile("giant ant,male", "monsters").kind, "monster")
        self.assertEqual(tile("valkyrie,female", "monsters").kind, "hero")
        self.assertEqual(tile("fountain").kind, "feature")
        self.assertEqual(tile("fire zap 2 0").kind, "effect")
        self.assertEqual(tile("unexplored").kind, "other")

    def test_blank_wrong_size_unknown_and_twice_drawn(self):
        tiles = [tile("fountain"), tile("sink"), tile("pool")]
        mods = [("a", FakeKind({"fountain": Canvas(64, 64), "sink": Canvas(32, 32), "no such tile": picture(9)})),
                ("b", FakeKind({"pool": picture(50)})), ("c", FakeKind({"pool": picture(60)}))]
        sheets, problems = painted.draw_all(tiles, mods)
        text = "\n".join(problems)
        self.assertIn("frame 0 of fountain is blank", text)
        self.assertIn("sink is 32x32", text)
        self.assertIn("not a NetHack tile", text)
        self.assertIn("'pool' is drawn by both b and c", text)
        self.assertEqual(list(sheets["b"]), ["pool"])

    def test_layout_draws_a_picture_once(self):
        same = picture(80).packed()
        w, h, px, where = painted.layout({"a": [same], "b": [same, picture(90).packed()]})
        self.assertEqual((w, h), (painted.COLUMNS * 64, 64))
        self.assertEqual(where, {"a": [(0, 0)], "b": [(0, 0), (1, 0)]})

    def test_two_monsters_with_the_same_pixels(self):
        ant = picture(100).packed()
        tiles = [tile("giant ant,male", "monsters"), tile("giant ant,female", "monsters"),
                 tile("killer bee,male", "monsters")]
        ok = painted.picture_problems(tiles, {"giant ant,male": [ant], "giant ant,female": [ant],
                                              "killer bee,male": [picture(110).packed()]})
        self.assertEqual(ok, [], "male and female of one monster may share a picture")
        bad = painted.picture_problems(tiles, {"giant ant,male": [ant], "killer bee,male": [ant]})
        self.assertEqual(len(bad), 1)
        self.assertIn("giant ant, killer bee", bad[0])
        # The two werewolves are different creatures.
        wolves = [tile("werewolf,male", "monsters"), tile("werewolf,male#2", "monsters")]
        self.assertEqual(len(painted.picture_problems(wolves, {w.key: [ant] for w in wolves})), 1)

    def test_look_alike_objects_drawn_differently(self):
        tiles = [tile("whistle / tin whistle", "objects", "tool"), tile("whistle / magic whistle", "objects", "tool")]
        same = painted.picture_problems(tiles, {t.key: [picture(70).packed()] for t in tiles})
        self.assertEqual(same, [])
        apart = painted.picture_problems(tiles, {tiles[0].key: [picture(70).packed()],
                                                 tiles[1].key: [picture(71).packed()]})
        self.assertEqual(len(apart), 1)
        self.assertIn("tool whistle", apart[0])

    def test_floors(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "floors.txt")
            with open(path, "w", encoding="utf-8") as f:
                f.write("# comment\nfeature 100\nmonster 0\n")
            floors = painted.read_floors(path)
        self.assertEqual(floors, {"feature": 100, "monster": 0})
        self.assertEqual(painted.floor_problems({"feature": (10, 10), "monster": (0, 5)}, floors), [])
        low = painted.floor_problems({"feature": (9, 10), "monster": (0, 5), "effect": (1, 1)}, floors)
        self.assertEqual(len(low), 2)
        self.assertTrue(any("feature coverage 9 / 10" in p for p in low))
        self.assertTrue(any("effect has no coverage floor" in p for p in low))

    def test_shipped_floors(self):
        floors = painted.read_floors()
        for kind in ("feature", "effect", "other", "object", "monster", "hero"):
            self.assertEqual(floors[kind], 100, kind)


class Drawing(unittest.TestCase):
    def test_the_same_picture_every_time(self):
        mods = dict(painted.kind_modules())
        tiles = [tile("fountain"), tile("main walls tlcorn")]
        first = [f.packed() for f in mods["furniture"].sprites(tiles)["fountain"]]
        again = [f.packed() for f in dict(painted.kind_modules())["furniture"].sprites(tiles)["fountain"]]
        self.assertEqual(first, again)
        self.assertGreater(len(first), 1, "the fountain is animated")

    def test_monsters_pair_with_their_tiles(self):
        import monsters_h
        tiles = painted.nethack_tiles()
        mons = monsters_h.by_tile_name()
        drawn = [t for t in tiles if t.section == "monsters"]
        self.assertEqual(len(mons), len(drawn) - 1, "every monster tile but the invisible one has a monster")
        self.assertEqual(mons["giant ant,female"].cls, "S_ANT")
        self.assertEqual(mons["werewolf,male"].cls, "S_DOG")
        self.assertEqual(mons["werewolf,male#2"].cls, "S_HUMAN", "the second werewolf is the @")
        self.assertEqual(mons["dwarf leader,female"].names, ["dwarf lord", "dwarf lady", "dwarf leader"])
        self.assertTrue(mons["red dragon,male"].attacks_with("AD_FIRE"))
        self.assertEqual(mons["newt,male"].size, 0)

    def test_monsters_and_heroes_are_animated_and_distinct(self):
        mods = dict(painted.kind_modules())
        tiles = [t for t in painted.nethack_tiles()
                 if t.name.rsplit(",", 1)[0] in ("jackal", "valkyrie", "wizard", "invisible monster")]
        monsters = mods["monsters"].sprites(tiles)
        heroes = mods["heroes"].sprites(tiles)
        self.assertEqual(set(monsters), {"jackal,male", "jackal,female", "invisible monster, nogender"})
        self.assertEqual(set(heroes), {"valkyrie,male", "valkyrie,female", "wizard,male", "wizard,female"})
        for key, frames in list(monsters.items()) + list(heroes.items()):
            self.assertEqual(len(frames), 2, key)
            self.assertNotEqual(frames[0].packed(), frames[1].packed(), key)
        self.assertEqual(monsters["jackal,male"][0].packed(), monsters["jackal,female"][0].packed())
        self.assertNotEqual(heroes["wizard,male"][0].packed(), heroes["wizard,female"][0].packed(),
                            "a hero's female version is drawn on its own")

    def test_objects_are_drawn_from_their_appearance_only(self):
        """An object with a made-up identity behind a real appearance is
        drawn exactly as the real one: the drawing never reads the
        identity, so an unidentified object gives nothing away."""
        real = [t for t in painted.nethack_tiles() if t.section == "objects"]
        samples = {}
        for t in real:
            if " / " in t.name and t.oclass not in samples:
                samples[t.oclass] = t
        self.assertGreaterEqual(len(samples), 10)
        mods = painted.kind_modules()
        for oclass, t in sorted(samples.items()):
            look = t.name.split(" / ", 1)[0]
            fake = painted.Tile(look + " / no such object", look + " / no such object", "objects", oclass)
            drawn = {}
            for _, mod in mods:
                drawn.update(mod.sprites([t, fake]))
            self.assertIn(t.key, drawn, t.key)
            self.assertEqual(drawn[t.key][0].packed(), drawn[fake.key][0].packed(), oclass)

    def test_map_json_format(self):
        tiles = [tile("fountain"), tile("sink"), tile("pool")]
        text, coverage = painted.render(tiles, {"x.png": {"fountain": [(0, 0), (1, 0)], "pool": [(2, 0)]}})
        import json
        data = json.loads(text)
        self.assertEqual(data["tile_size"], 64)
        self.assertEqual(data["sheets"], ["x.png"])
        self.assertEqual(data["tiles"], {"fountain": [0, 0, 0], "pool": [0, 2, 0]})
        self.assertEqual(data["frames"], {"fountain": [[0, 1, 0]]})
        self.assertEqual(coverage["feature"], (2, 3))


if __name__ == "__main__":
    unittest.main()
