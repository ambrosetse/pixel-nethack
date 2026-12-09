"""The second half of the common monsters drawn one by one (see
kinds/monsters.py)."""

import importlib.util
import os

_spec = importlib.util.spec_from_file_location("lantern_kind_monsters_half",
                                               os.path.join(os.path.dirname(os.path.abspath(__file__)), "monsters.py"))
_half = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_half)
_half.SHARE = 1


def sprites(tiles):
    return _half.sprites(tiles)


def variants(tiles):
    return _half.variants(tiles)
