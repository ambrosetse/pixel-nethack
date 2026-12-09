"""Animation authoring: what a kinds/ module gives for one tile when it is
more than a still picture.

    from anim import Anim
    Anim(idle, ms=[700, 450, 110, 450],
         actions={"walk": [w0, w1, w2, w3], "attack": [a0, a1],
                  "hurt": [h0], "death": [d0, d1, d2]})

`idle` is the tile's frames, the first the still picture the inventory,
dialogs and `off` animation show; `ms` one time per idle frame, the first
included (map.json "frame_ms"); `actions` the frames played for each event
(map.json "actions"). A module's sprites(tiles) may give, per key, a
Sprite, a list of Sprites (frames, no times, no actions) or an Anim; its
variants(tiles) a list whose items are each a Sprite or an Anim, so a
variant has its own frames and actions (map.json "variant_frames" and
"variant_actions"). A variant's frame times are the tile's: it has as many
frames as the tile, or only its still.

RULES is what `lantern.py check` asks of a hero or monster (kind "hero" or
"monster") that is not on the exempt list: the number of frames of its
idle and of each action, inclusive.
"""

ACTIONS = ("walk", "attack", "hurt", "death")

# kind of picture -> (fewest, most) frames
RULES = {"idle": (4, 4), "walk": (2, 8), "attack": (1, 4), "hurt": (1, 2), "death": (2, 3)}


class Anim:
    __slots__ = ("frames", "ms", "actions")

    def __init__(self, frames, ms=None, actions=None):
        self.frames = list(frames)
        self.ms = list(ms) if ms is not None else None
        self.actions = {k: list(v) for k, v in (actions or {}).items()}

    def __repr__(self):
        return "Anim(%d frames, actions %s)" % (len(self.frames), sorted(self.actions))


def of(value):
    """Any value a module gives for a key -- Sprite, [Sprite, ...] or
    Anim -- as an Anim."""
    if isinstance(value, Anim):
        return value
    if isinstance(value, (list, tuple)):
        return Anim(value)
    return Anim([value])
