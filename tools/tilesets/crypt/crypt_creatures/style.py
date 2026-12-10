"""The pack's style, measured from its own characters, written down as the
constants every Crypt creature is drawn with.

Measured from Dungeon_Character.png / Dungeon_Character_2.png, the
monsters_idle and priests_idle loops and the Enemy Animations Set strips:

- **Cell.** 16 x 16 source pixels, drawn 2x2 into the 32 px tile. A
  figure stands with its feet on row 14 (row 15 is empty) and fills
  about 12 x 14 pixels, outline included.
- **Outline.** One pixel of OUTLINE (#25131A) all round every figure, and
  the same colour inside it wherever two parts meet: between the head and
  the body, between an arm and the torso, between the legs. No black.
- **Proportions.** Big-head chibi: the head is 7 of the 14 rows (outline
  included), the torso and legs the other 7, so head : body is 1 : 1.
  The head is 8 pixels across, the torso 6.
- **Shading.** Each material has 2 or 3 tones and no more: a shadow, a
  base and a light, plus a near-white glint on metal and eyes. The light
  comes from the top left; shadow sits on the lower right. No dithering
  and no anti-aliasing.
- **Palette.** Muted and warm: dusty skin, brown leathers, blue-grey
  steel, khaki robes, ember red and a cold blue, on a purple-brown floor.
  The ramps below are the pack's own colours wherever the pack has the
  hue; a NetHack colour the pack lacks (a true green, cyan, magenta) is
  given the same lightness steps in the same muted key.
- **Animation.** The pack loops a 4-frame idle at 200 ms a frame: two
  frames standing, two with the upper body raised a pixel and the arms
  swaying.
"""

CELL = 16          # source pixels; every picture is drawn 2x2
FEET = 14          # the row the feet stand on
OUTLINE = 0x25131A
HEAD_ROWS = 7      # of FIGURE_ROWS, outline included: head : body = 1 : 1
FIGURE_ROWS = 14
HEAD_W = 8
TORSO_W = 6
IDLE_MS = [200, 200, 200, 200]
LIGHT = (-1, -1)   # the light's direction: from the top left


def _ramp(*hexes):
    return [int(h, 16) for h in hexes]


# Each ramp is dark to light: deep, shadow, base, light. A material at step
# 0 is the base; -1 the shadow, -2 the deep tone, +1 the light.
RAMPS = {
    # the pack's own
    "steel": _ramp("3E4652", "6D758D", "90919E", "ADC1CF"),
    "silver": _ramp("6D758D", "90919E", "ADC1CF", "DAE0EA"),
    "bone": _ramp("5E4E3A", "8C7254", "B19D83", "D3D4A7"),
    "skin": _ramp("895A45", "BF704D", "C48C64", "E1A171"),
    "leather": _ramp("4B3726", "5E4E3A", "79593F", "895A45"),
    "rust": _ramp("4B3726", "79593F", "895A45", "BF704D"),
    "khaki": _ramp("4F4A40", "64594F", "7C7159", "9A8571"),
    "sand": _ramp("7C7159", "9A8571", "B3B2A1", "D3D4A7"),
    "cloth": _ramp("25131A", "373737", "4E4C55", "606060"),
    "ash": _ramp("313B35", "44504F", "606E6D", "CDD5D0"),
    "red": _ramp("4F1418", "79191D", "BE2B25", "CF686D"),
    "ember": _ramp("79191D", "9B534A", "BC4C51", "CF686D"),
    "blue": _ramp("34416B", "577EA1", "62ABD4", "A7D1E6"),
    "ice": _ramp("577EA1", "A7D1E6", "CAE6F5", "E6E6E6"),
    "gold": _ramp("7A5A26", "C09344", "FFD569", "FFF1CC"),
    "orange": _ramp("7A3A12", "C26A20", "D9701A", "E6A353"),
    "purple": _ramp("2F1E33", "593756", "56587B", "8E8AB0"),
    "floorish": _ramp("362030", "3D253B", "4C2F49", "6E4A48"),
    # the same steps for hues the pack lacks
    "green": _ramp("26402A", "3E6B3A", "5E9447", "9CC46A"),
    "yellow": _ramp("6E5A14", "B39A22", "EBD33A", "FFF59A"),
    "lime": _ramp("3E6B3A", "5E9447", "8FC75A", "C8E68A"),
    "moss": _ramp("313B35", "44504F", "5E7050", "8A9A6A"),
    "cyan": _ramp("2E5A63", "4C8C8F", "6FC3C0", "B5E8E0"),
    "teal": _ramp("244448", "2E5A63", "4C8C8F", "6FC3C0"),
    "magenta": _ramp("3C2340", "6E3A6A", "9E5592", "C27BB8"),
    "pink": _ramp("6E3A6A", "9E5592", "C27BB8", "E6A8DE"),
    "violet": _ramp("2F1E33", "4A3268", "6E52A0", "9E86CC"),
    "black": _ramp("1E1616", "2A2630", "3C3844", "56587B"),
    "white": _ramp("90919E", "B3B9D1", "DAE0EA", "F2F2EE"),
    "brown": _ramp("4B3726", "79593F", "8C7254", "B19D83"),
    "fire": _ramp("BE2B25", "D9701A", "FFD569", "FFF1CC"),
    "glass": _ramp("577EA1", "A7D1E6", "CAE6F5", "F2F2EE"),
    "wood": _ramp("4B3726", "5E4E3A", "79593F", "8C7254"),
    "straw": _ramp("7A5A26", "9A8571", "C09344", "E6C88A"),
    "paper": _ramp("9A8571", "B3B2A1", "D3D4A7", "F2F2EE"),
    "clay": _ramp("5E3A2A", "895A45", "A8705A", "C48C64"),
    "stone": _ramp("44504F", "606E6D", "7E8880", "A8B0A8"),
    "iron": _ramp("313B35", "44504F", "606E6D", "90919E"),
    "flesh": _ramp("79593F", "BF704D", "C9907A", "E1A171"),
    "rot": _ramp("313B35", "44504F", "606E6D", "8A9A80"),
    "night": _ramp("1E1616", "25131A", "2F1E33", "4A3268"),
}

# Fixed single colours.
EYE = 0xCAE6F5      # the pack's pale eye glint
EYE_RED = 0xBE2B25  # the vampire's eyes
WHITE = 0xE6E6E6
GLINT = 0xDAE0EA

# NetHack's colour of a monster, as the ramp its body is drawn in.
NETHACK = {
    "CLR_BLACK": "black", "CLR_RED": "red", "CLR_GREEN": "green", "CLR_BROWN": "rust",
    "CLR_BLUE": "blue", "CLR_MAGENTA": "magenta", "CLR_CYAN": "cyan", "CLR_GRAY": "steel",
    "NO_COLOR": "steel", "CLR_ORANGE": "orange", "CLR_BRIGHT_GREEN": "lime",
    "CLR_YELLOW": "gold", "CLR_BRIGHT_BLUE": "ice", "CLR_BRIGHT_MAGENTA": "pink",
    "CLR_BRIGHT_CYAN": "glass", "CLR_WHITE": "white",
    "HI_DOMESTIC": "white", "HI_LORD": "magenta", "HI_OVERLORD": "pink", "HI_ZAP": "ice",
    "HI_GOLD": "gold", "HI_METAL": "cyan", "HI_LEATHER": "leather", "HI_WOOD": "wood",
    "HI_PAPER": "paper", "HI_CLOTH": "rust", "HI_GLASS": "glass", "DRAGON_SILVER": "silver",
}


def tone(ramp, step):
    """The colour of `ramp` (a name) at `step` (-2 .. +1; clamped)."""
    r = RAMPS[ramp]
    return r[max(0, min(len(r) - 1, 2 + step))]


def palette():
    """Every colour a creature may be drawn in."""
    out = {OUTLINE, EYE, EYE_RED, WHITE, GLINT}
    for r in RAMPS.values():
        out.update(r)
    return out
