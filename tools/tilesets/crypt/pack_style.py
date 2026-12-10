"""Pictures in the packs' style for tiles the packs do not draw.

Drawn at the packs' 16 px and scaled like their tiles: the palette below is
the packs' own (read from Dungeon_Tileset.png and the props), with a few
ramps the packs lack (green, violet, deep blue) made to the same steps of
lightness. Every picture is a small grid of palette letters; `outlined()`
rings it with the packs' one-pixel dark outline, which touches the shape
on its four sides only, as the packs' props do.
"""

import colorsys

# The packs' palette, by letter. "." is transparent.
PAL = {
    "O": 0x25131AFF,  # outline
    "k": 0x362030FF,  # deep purple shadow
    "f": 0x3D253BFF,  # floor
    "p": 0x4C2F49FF,  # purple
    "P": 0x593756FF,  # purple light
    "m": 0x6E4A48FF,  # wall mauve
    "M": 0x78514FFF,  # wall mauve light
    "s": 0x90919EFF,  # steel
    "S": 0xADC1CFFF,  # steel light
    "H": 0xCAE6F5FF,  # highlight
    "w": 0x523B40FF,  # wood dark
    "W": 0x724736FF,  # wood
    "b": 0x895A45FF,  # wood light
    "B": 0xBF704DFF,  # orange wood
    "g": 0xC09344FF,  # gold dark
    "G": 0xFFD569FF,  # gold
    "Y": 0xFFF1CCFF,  # pale gold
    "r": 0xBC4C51FF,  # red
    "R": 0xCF686DFF,  # red light
    "c": 0x927A5DFF,  # bone dark
    "C": 0xB19D83FF,  # bone
    "Q": 0xD3D4A7FF,  # bone light
    "l": 0x62ABD4FF,  # blue
    "L": 0xA7D1E6FF,  # blue light
    "o": 0xD1851EFF,  # orange
    "n": 0x6B3613FF,  # brown dark
    "v": 0x919173FF,  # olive
    # Ramps the packs lack, at the packs' steps of lightness.
    "e": 0x3F5A3CFF,  # green dark
    "E": 0x5F8A4AFF,  # green
    "j": 0x9CBF6AFF,  # green light
    "u": 0x4E3570FF,  # violet dark
    "U": 0x8A5AA8FF,  # violet
    "i": 0xC08AD8FF,  # violet light
    "t": 0x2E4A6AFF,  # blue deep
    "K": 0x1E1616FF,  # near black
}
OUTLINE = PAL["O"]

# Ramps, dark to light, for things drawn in several colours.
RAMPS = {
    "steel": "sSH", "gold": "gGY", "red": "rRY", "wood": "wWb", "orange": "Bo G".replace(" ", ""),
    "bone": "cCQ", "blue": "tlL", "green": "eEj", "violet": "uUi", "purple": "pPM",
    "olive": "cvQ", "mauve": "mMC", "black": "KkP", "white": "SHY", "brown": "nWB",
}


def rgb(p):
    return (p >> 24) & 255, (p >> 16) & 255, (p >> 8) & 255


def pack(r, g, b, a=255):
    return (r << 24) | (g << 16) | (b << 8) | a


def hued(hue, sat, light):
    """A colour from hue (degrees), saturation and value, 0-1."""
    r, g, b = colorsys.hsv_to_rgb((hue % 360) / 360, sat, light)
    return pack(round(r * 255), round(g * 255), round(b * 255))


def ramp_of(hue, sat=0.45):
    """Three colours at the packs' lightness steps, for `hue`."""
    return [hued(hue, sat * 1.1, 0.42), hued(hue, sat, 0.66), hued(hue, sat * 0.7, 0.88)]


def grid(rows, img_cls, pal=None, w=16, h=16):
    """An Img from palette letters, centred in w x h."""
    pal = dict(PAL, **(pal or {}))
    rows = [r.rstrip() for r in rows]
    rw = max(len(r) for r in rows)
    x0, y0 = (w - rw) // 2, (h - len(rows)) // 2
    img = img_cls(w, h)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch not in ". ":
                c = pal[ch]
                img.px[(y0 + y) * w + x0 + x] = c if isinstance(c, int) else c
    return img


def outlined(img):
    """`img` ringed by the outline on the four sides of every opaque pixel."""
    out = type(img)(img.w, img.h, img.px)
    for y in range(img.h):
        for x in range(img.w):
            if img.px[y * img.w + x] & 255:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if img.get(x + dx, y + dy) & 255:
                    out.px[y * img.w + x] = OUTLINE
                    break
    return out


def shaded(mask, ramp, img_cls, w=16, h=16):
    """Fill the "#" pixels of `mask` rows with `ramp` (three colours, dark to
    light): lit where the pixel above or to the left is outside the shape,
    dark where the one below or to the right is, the middle tone between;
    then outlined."""
    rows = [r.rstrip() for r in mask]
    rw = max(len(r) for r in rows)
    x0, y0 = (w - rw) // 2, (h - len(rows)) // 2

    def inside(x, y):
        return 0 <= y < len(rows) and 0 <= x < len(rows[y]) and rows[y][x] not in ". "

    img = img_cls(w, h)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if not inside(x, y):
                continue
            if ch in PAL:
                c = PAL[ch]
            elif not inside(x + 1, y) or not inside(x, y + 1):
                c = ramp[0]
            elif not inside(x - 1, y) or not inside(x, y - 1):
                c = ramp[2]
            else:
                c = ramp[1]
            img.px[(y0 + y) * w + x0 + x] = c
    return outlined(img)


def ramp(name):
    return [PAL[c] for c in RAMPS[name]]


def recoloured(img, mapping):
    return type(img)(img.w, img.h, [mapping.get(p, p) if p & 255 else 0 for p in img.px])


def retoned(img, hue, sat, lift=1.0):
    """`img` in another hue: each colour keeps its lightness, takes `hue`
    and `sat`, and its value times `lift`. For the walls of other places."""
    def fn(p):
        r, g, b = rgb(p)
        _h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        r2, g2, b2 = colorsys.hsv_to_rgb(hue / 360, min(1.0, sat if s > 0.05 else sat * 0.5),
                                         min(1.0, v * lift))
        return pack(round(r2 * 255), round(g2 * 255), round(b2 * 255), p & 255)
    return type(img)(img.w, img.h, [fn(p) if p & 255 else 0 for p in img.px])


def noise(x, y, seed=0):
    """A fixed pseudo-random 0..1 for a pixel, so pictures are the same on
    every build."""
    n = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 0xFFFF


def lab(p):
    """CIE L*a*b* of a packed sRGB colour, D65 white."""
    def linear(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (linear((p >> s) & 255) for s in (24, 16, 8))
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883

    def f(t):
        return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    fx, fy, fz = f(x), f(y), f(z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def delta_e(p, q):
    """CIE 1976 colour difference: about 2 is just noticeable."""
    (l1, a1, b1), (l2, a2, b2) = lab(p), lab(q)
    return ((l1 - l2) ** 2 + (a1 - a2) ** 2 + (b1 - b2) ** 2) ** 0.5
