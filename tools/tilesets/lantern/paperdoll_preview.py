"""The paperdoll preview, docs/images/lantern_paperdoll.png, at 2x: one row
per role, male on the left and female on the right; for each, the v0.7.0
hero, then the paperdoll body in its starting kit and in the three other
outfits (paperdoll.OUTFITS), each on a floor-coloured cell."""

import paperdoll
import people
import pixelscale
from palette import c, rgba
from sprite import TILE

SCALE = 2
GAP = 4


def cells_for(bodies, lay, hero_key):
    """[Sprite]: the v0.7.0 hero, the kit and each outfit, first idle frame."""
    role, gender = hero_key.rsplit(",", 1)
    out = [people.hero_still(role, gender)]
    for outfit in [paperdoll.kit_outfit(hero_key)] + paperdoll.OUTFITS:
        out.append(paperdoll.compose(bodies[hero_key], lay, outfit)[0])
    return out


def image(bodies, lay, rows=None, frame=0):
    roles = rows or list(people.ROLES)
    per = 1 + 1 + len(paperdoll.OUTFITS)
    cols = per * 2
    cw = TILE * SCALE
    w = cols * cw + GAP * (cols + 2)
    h = len(roles) * cw + GAP * (len(roles) + 1)
    floor, back = rgba(c("stone", 2)), rgba(c("ink", 0))
    px = [back] * (w * h)
    for r, role in enumerate(roles):
        for gi, gender in enumerate(("male", "female")):
            pics = cells_for(bodies, lay, "%s,%s" % (role, gender))
            for i, s in enumerate(pics):
                col = gi * per + i
                ox = GAP + col * (cw + GAP) + (GAP if gi else 0)
                oy = GAP + r * (cw + GAP)
                for y in range(cw):
                    for x in range(cw):
                        v = s.get(x // SCALE, y // SCALE)
                        px[(oy + y) * w + ox + x] = rgba(v) if v is not None else floor
    return w, h, px


def write(path, bodies, lay):
    w, h, px = image(bodies, lay)
    pixelscale.write_png(path, w, h, px)
