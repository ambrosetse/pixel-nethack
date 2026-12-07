#!/usr/bin/env python3
"""Tests for the pixel-art scaler, tools/tilesets/pixelscale.py.

    python3 -m unittest discover -s tools -p "test_*.py"
"""

import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tilesets"))

import pixelscale  # noqa: E402

R, B, T = 0xFF0000FF, 0x0000FFFF, 0


def grid(rows):
    """Packed pixels from rows of characters: r red, b blue, . transparent."""
    colours = {"r": R, "b": B, ".": T}
    return len(rows[0]), len(rows), [colours[c] for row in rows for c in row]


class ScalerTest(unittest.TestCase):
    def test_flat_colour_stays_flat(self):
        w, h, px = grid(["rrr", "rrr", "rrr"])
        for factor in (2, 3, 4):
            ow, oh, out = pixelscale.scale(w, h, px, factor, 3)
            self.assertEqual((ow, oh), (w * factor, h * factor))
            self.assertEqual(set(out), {R})

    def test_scale2x_rounds_a_diagonal(self):
        # A diagonal step: Scale2x fills the inner corner, nearest would not.
        w, h, px = grid(["rb", "br"])
        _, _, out = pixelscale.scale2x(w, h, px, 2)
        ow = 4
        # Top-left red pixel: its right and lower neighbours are blue and
        # equal, so its bottom-right quarter takes blue.
        self.assertEqual(out[1 * ow + 1], B)
        self.assertEqual(out[0], R)

    def test_scale3x_keeps_centres(self):
        w, h, px = grid(["r.b.", ".rbr", "bb.r", "r..b"])
        ow, _, out = pixelscale.scale3x(w, h, px, 4)
        for y in range(h):
            for x in range(w):
                self.assertEqual(out[(y * 3 + 1) * ow + x * 3 + 1], px[y * w + x])

    def test_no_bleed_across_tiles(self):
        # Two 2x2 tiles side by side: a red tile next to a blue one. Scaled
        # tile by tile, the red tile stays all red.
        w, h, px = grid(["rrbb", "rrbb"])
        ow, oh, out = pixelscale.scale3x(w, h, px, 2)
        for y in range(oh):
            for x in range(6):
                self.assertEqual(out[y * ow + x], R)

    def test_png_round_trip(self):
        w, h, px = grid(["r.b", "b.r"])
        with tempfile.TemporaryDirectory() as d:
            src, dst = os.path.join(d, "a.png"), os.path.join(d, "b.png")
            pixelscale.write_png(src, w, h, px)
            self.assertEqual(pixelscale.read_png(src), (w, h, px))
            pixelscale.scale_png(src, dst, 2, 3)
            self.assertEqual(pixelscale.read_png(dst), pixelscale.scale(w, h, px, 2, 3))

    def test_reads_dawnlike_palette_sheets(self):
        path = os.path.join(HERE, "..", "godot", "tilesets", "dawnlike", "Characters", "Pest0.png")
        w, h, px = pixelscale.read_png(path)
        self.assertEqual((w, h), (128, 176))
        self.assertIn(T, px)
        self.assertTrue(any(p & 0xFF == 0xFF for p in px))

    def test_bad_factor(self):
        with self.assertRaises(ValueError):
            pixelscale.scale(1, 1, [R], 5, 1)


if __name__ == "__main__":
    unittest.main()
