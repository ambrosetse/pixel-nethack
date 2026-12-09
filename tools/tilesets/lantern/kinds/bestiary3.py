"""Monsters without a hand-drawn sprite, from their class plans, animated
(herd.py): share 3 of herd.SHEETS, so no sheet outgrows a texture."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import herd  # noqa: E402


def sprites(tiles):
    return herd.share(tiles, 2)
