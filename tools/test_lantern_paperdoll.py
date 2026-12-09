#!/usr/bin/env python3
"""Tests for the Lantern paperdoll (spec R5 to R9): the "paperdoll" section
map.json carries, the checks lantern.py runs on it, the compositor, and
each role's starting kit against its v0.7.0 hero.

    python3 -m unittest discover -s tools -p "test_*.py"
"""

import copy
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tilesets", "lantern"))
sys.path.insert(0, os.path.join(HERE, "tilesets"))
sys.path.insert(0, HERE)

import lantern  # noqa: E402
import paperdoll  # noqa: E402
import people  # noqa: E402
import pixelscale  # noqa: E402
from sprite import TILE  # noqa: E402

MAP = os.path.join(lantern.OUT_DIR, "map.json")

_STATE = {}


def committed():
    """(map.json, its pixel lookup, NetHack's tiles), read once."""
    if "doc" not in _STATE:
        with open(MAP, encoding="utf-8") as f:
            doc = json.load(f)
        images = {lantern.PAPERDOLL_SHEET: pixelscale.read_png(os.path.join(lantern.OUT_DIR, lantern.PAPERDOLL_SHEET))}
        _STATE["doc"] = doc
        _STATE["pixels"] = lantern.cell_pixels(doc, images)
        _STATE["tiles"] = lantern.nethack_tiles()
    return _STATE["doc"], _STATE["pixels"], _STATE["tiles"]


def drawn():
    if "bodies" not in _STATE:
        _STATE["bodies"] = paperdoll.bodies()
        _STATE["layers"] = paperdoll.layers()
    return _STATE["bodies"], _STATE["layers"]


def shifted(pixels, target, dx, dy):
    """A pixel lookup in which cell `target` is moved by (dx, dy)."""
    def get(cell):
        px = pixels(cell)
        if px is None or list(cell) != list(target):
            return px
        out = [0] * (TILE * TILE)
        for i, v in enumerate(px):
            x, y = i % TILE + dx, i // TILE + dy
            if v and 0 <= x < TILE and 0 <= y < TILE:
                out[y * TILE + x] = v
        return out
    return get


class Section(unittest.TestCase):
    def setUp(self):
        doc, self.pixels, self.tiles = committed()
        self.pd = copy.deepcopy(doc["paperdoll"])

    def problems(self, pixels=None):
        return paperdoll.problems(self.pd, pixels or self.pixels, self.tiles)

    def test_committed_section_is_clean(self):
        self.assertEqual(self.problems(), [])

    def test_shape_follows_the_contract(self):
        pd = self.pd
        self.assertEqual(set(pd), {"order", "bodies", "layers", "families", "two_handed"})
        self.assertEqual(pd["order"], ["cloak_back", "base", "shirt", "boots", "body", "gloves", "cloak",
                                       "shield", "helmet", "weapon"])
        heroes = [t.key for t in self.tiles if t.kind == "hero"]
        self.assertEqual(sorted(pd["bodies"]), sorted(heroes))
        self.assertEqual(len(heroes), 26)
        counts = {"idle": 4, "walk": 4, "attack": 2, "hurt": 1, "death": 3}
        sets = list(pd["bodies"].values()) + [s for fams in pd["layers"].values() for s in fams.values()]
        for st in sets:
            self.assertEqual({k: len(st[k]) for k in counts}, counts)
        self.assertIn("frame_ms", pd["bodies"]["wizard,male"])
        self.assertIn("cloak_back", pd["layers"])
        for fam in pd["layers"]["cloak_back"]:
            self.assertIn(fam, pd["layers"]["cloak"])
        for fam in pd["two_handed"]:
            self.assertIn(fam, pd["layers"]["weapon"])

    def test_every_r7_family_is_drawn_and_mapped(self):
        layers, fams = self.pd["layers"], self.pd["families"]
        want = {
            "body": ["plate", "mail", "mithril", "leather", "crystal plate", "red dragon scales"],
            "cloak": ["cloak", "robe", "apron", "mummy wrapping"],
            "helmet": ["open helm", "closed helm", "horned helm", "hat", "fedora", "cornuthaum"],
            "shield": ["small round", "large kite", "elven", "Uruk-hai", "orcish", "dwarvish", "mirror"],
            "gloves": ["gloves", "gauntlets"],
            "boots": ["low shoes", "high boots"],
            "weapon": ["dagger", "short sword", "long sword", "two-handed sword", "curved sword", "axe",
                       "two-handed axe", "mace", "hammer", "spear", "staff", "bow", "crossbow", "whip",
                       "pick-axe", "unicorn horn", "lance"],
        }
        for slot, names in want.items():
            for fam in names:
                self.assertIn(fam, layers[slot], (slot, fam))
        for slot, drawn_fams in layers.items():
            if slot == "cloak_back":
                continue
            used = set(fams[slot].values())
            self.assertEqual(sorted(set(drawn_fams) - used), [], "%s families drawn but not mapped" % slot)

    def test_hero_tiles_stay(self):
        doc, _, _ = committed()
        for key in self.pd["bodies"]:
            self.assertIn(key, doc["tiles"])
            self.assertIn(key, doc["frames"])
            self.assertIn("death", doc["actions"][key])

    def test_order_without_base(self):
        self.pd["order"].remove("base")
        self.assertIn("paperdoll order has no 'base': where the body is drawn", self.problems())

    def test_missing_body(self):
        del self.pd["bodies"]["knight,female"]
        self.assertIn("paperdoll has no body for knight,female", self.problems())

    def test_missing_frame(self):
        self.pd["layers"]["helmet"]["fedora"]["walk"].pop()
        self.assertTrue(any("layer helmet fedora: walk has 3 frames" in p for p in self.problems()))

    def test_missing_family_set(self):
        self.pd["layers"]["weapon"]["axe"]["death"] = None
        self.assertTrue(any("layer weapon axe: death has no frames" in p for p in self.problems()))

    def test_frame_from_another_pose(self):
        st = self.pd["layers"]["body"]["plate"]
        st["idle"][0] = st["death"][2]
        self.assertIn("layer body plate: idle frame 0 does not line up with the body", self.problems())

    def test_moved_armour(self):
        cell = self.pd["layers"]["body"]["mail"]["hurt"][0]
        got = self.problems(shifted(self.pixels, cell, 3, 0))
        self.assertTrue(any("layer body mail: hurt frame 0 does not line up" in p for p in got), got)

    def test_moved_gloves(self):
        cell = self.pd["layers"]["gloves"]["gloves"]["idle"][0]
        got = self.problems(shifted(self.pixels, cell, 0, 2))
        self.assertTrue(any("layer gloves gloves: idle frame 0 does not line up" in p for p in got), got)

    def test_weapon_out_of_the_hand(self):
        st = self.pd["layers"]["weapon"]["long sword"]
        st["attack"] = [st["attack"][1], st["attack"][0]]
        got = self.problems()
        self.assertIn("layer weapon long sword: attack frame 0 is not in the right hand", got)

    def test_shield_away_from_the_arm(self):
        st = self.pd["layers"]["shield"]["large kite"]
        st["hurt"][0] = st["idle"][0]
        self.assertIn("layer shield large kite: hurt frame 0 should be empty: the shield arm is away",
                      self.problems())

    def test_unknown_family(self):
        self.pd["families"]["body"]["plate mail"] = "full plate"
        self.assertIn("paperdoll families body: 'plate mail' maps to 'full plate', which is not a body layer",
                      self.problems())

    def test_unmapped_armour(self):
        del self.pd["families"]["boots"]["jackboots / high boots"]
        self.assertIn("jackboots / high boots has no paperdoll family and is not on the no-layer list",
                      self.problems())

    def test_unknown_two_handed(self):
        self.pd["two_handed"].append("greatsword")
        self.assertIn("two_handed 'greatsword' is not a weapon family", self.problems())

    def test_colour_outside_the_palette(self):
        cell = self.pd["bodies"]["monk,male"]["idle"][0]
        pixels = self.pixels

        def get(c):
            px = pixels(c)
            if list(c) == list(cell):
                px = list(px)
                px[16 * TILE + 16] = 0x12345678 | 0xff
            return px
        self.assertIn("body monk,male: idle frame %r has a colour outside the palette" % cell, self.problems(get))

    def test_no_layer_reasons(self):
        for key, why in paperdoll.NO_LAYER.items():
            self.assertTrue(why.strip(), key)
            self.assertNotIn(key, paperdoll.FAMILIES["weapon"])


class Compose(unittest.TestCase):
    def test_order_and_two_handed(self):
        got = paperdoll.outfit_layers(paperdoll.FAMILIES, {
            "weapon": "two-handed sword", "shield": "large shield", "body": "plate mail",
            "cloak": "faded pall / elven cloak", "helmet": "fedora", "boots": "hard shoes / iron shoes"})
        self.assertEqual(got, [("cloak_back", "green cloak"), ("boots", "iron shoes"), ("body", "plate"),
                               ("cloak", "green cloak"), ("helmet", "fedora"), ("weapon", "two-handed sword")])
        self.assertEqual(paperdoll.outfit_layers(paperdoll.FAMILIES, {"shirt": "T-shirt", "body": "ring mail"}),
                         [("body", "mail")])
        self.assertEqual(paperdoll.outfit_layers(paperdoll.FAMILIES, {"shirt": "T-shirt"}), [("shirt", "T-shirt")])
        got = paperdoll.outfit_layers(paperdoll.FAMILIES, {"weapon": "long sword", "shield": "large shield"})
        self.assertEqual(got, [("shield", "large kite"), ("weapon", "long sword")])

    def test_no_family_no_layer(self):
        self.assertEqual(paperdoll.outfit_layers(paperdoll.FAMILIES, {"weapon": "dart", "body": "nothing"}), [])
        bodies, layers = drawn()
        body = bodies["rogue,male"]
        same = paperdoll.compose(body, layers, {"weapon": "dart"})
        self.assertEqual([s.px for s in same], [s.px for s in body])

    def test_cape_stays_behind_the_body(self):
        """A cloaked kit: wherever the body is drawn and no front layer covers
        it, the composed hero shows the body, not the cape behind it."""
        bodies, layers = drawn()
        for key in ("ranger,male", "wizard,female"):
            outfit = paperdoll.kit_outfit(key)
            body = bodies[key]
            comp = paperdoll.compose(body, layers, outfit)
            front = [slot_fam for slot_fam in paperdoll.outfit_layers(paperdoll.FAMILIES, outfit)
                     if slot_fam[0] != "cloak_back"]
            cape = layers["cloak_back"][paperdoll.FAMILIES["cloak"][outfit["cloak"]]]
            for n in range(len(body)):
                covered = set()
                for slot, fam in front:
                    covered |= layers[slot][fam][n].opaque()
                shown = body[n].opaque() - covered
                behind = shown & cape[n].opaque()
                self.assertTrue(behind, (key, n))
                for x, y in shown:
                    self.assertEqual(comp[n].get(x, y), body[n].get(x, y), (key, n, x, y))
        # without "base" the body is drawn first, so the cape covers it
        ranger = paperdoll.kit_outfit("ranger,male")
        old = paperdoll.compose(bodies["ranger,male"], layers, ranger,
                                order=[s for s in paperdoll.ORDER if s != "base"])
        new = paperdoll.compose(bodies["ranger,male"], layers, ranger)
        self.assertNotEqual(old[0].px, new[0].px)

    def test_layers_line_up_with_every_body(self):
        """A weapon follows the hand in every frame: its grip is next to the
        body's own hand pixels, which it leaves showing."""
        bodies, layers = drawn()
        g = paperdoll.geos()
        for key, body in bodies.items():
            for n in range(paperdoll.HELD):
                hx, hy = g[n].hand["r"]
                for x, y in ((hx, hy), (hx + 1, hy + 1)):
                    self.assertIsNotNone(body[n].get(x, y), (key, n))
                    self.assertIsNone(layers["weapon"]["long sword"][n].get(x, y), (key, n))

    def test_starting_kits_look_like_the_heroes(self):
        """R8: each role in its starting kit fills about the same shape as its
        v0.7.0 hero at 1x (silhouette overlap)."""
        bodies, layers = drawn()
        for key, body in bodies.items():
            role, gender = key.rsplit(",", 1)
            hero = people.hero_still(role, gender).opaque()
            comp = paperdoll.compose(body, layers, paperdoll.kit_outfit(key))[0].opaque()
            share = len(hero & comp) / len(hero | comp)
            self.assertGreaterEqual(share, 0.75, "%s: %.2f" % (key, share))

    def test_kits_name_real_objects(self):
        tiles = {t.key for t in committed()[2]}
        for role, kit in paperdoll.KITS.items():
            self.assertIn(role, people.ROLES)
            for slot, key in kit.items():
                self.assertIn(key, tiles, (role, slot))
                self.assertIn(key, paperdoll.FAMILIES[slot], (role, slot))


if __name__ == "__main__":
    unittest.main()
