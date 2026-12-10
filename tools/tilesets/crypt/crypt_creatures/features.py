"""Features drawn onto a body plan (plans.py) to make one monster of a
template its own: a crown, a horn, flames, three heads... and the
markings that keep two monsters from sharing a picture.

Each works on the shaded Canvas, finding the head from the eye.
"""

from .paint import Canvas


def eye(c):
    """The frontmost eye (x, y), or the top right of the body."""
    best = None
    for y in range(c.h):
        for x in range(c.w):
            v = c.get(x, y)
            if v is not None and v[0] in ("#eye", "#redeye"):
                if best is None or x > best[0]:
                    best = (x, y)
    if best is None:
        x0, y0, x1, _y1 = c.bbox()
        best = (x1 - 1, y0 + 1)
    return best


def top_at(c, x):
    for y in range(c.h):
        if c.get(x, y) is not None:
            return y
    return c.h


def body_pixels(c):
    return [(x, y) for y in range(c.h) for x in range(c.w)
            if c.get(x, y) is not None and c.get(x, y)[0] == "body"]


def crown(c):
    ex, _ey = eye(c)
    xs = range(ex - 3, ex + 1)
    top = min(top_at(c, x) for x in xs)
    for i, x in enumerate(xs):
        c.put(x, top - 1, "gold", 0 if i % 2 else 1)
        if i % 2 == 0:
            c.put(x, top - 2, "gold", 1)


def flames(c, mat="fire"):
    x0, _y0, x1, _y1 = c.bbox()
    for x in range(x0 + 1, x1, 3):
        t = top_at(c, x)
        if t < c.h:
            c.put(x, t - 1, mat, 1)
            c.put(x, t, mat, 0)


def horn(c):
    ex, ey = eye(c)
    t = top_at(c, ex)
    c.put(ex + 1, t - 1, "#white", 0)
    c.put(ex + 2, t - 2, "#white", 0)
    c.put(ex + 2, t - 3, "#glint", 0)


def horns(c):
    ex, _ey = eye(c)
    for x in (ex - 2, ex + 1):
        t = top_at(c, x)
        c.put(x, t - 1, "bone", 0)
        c.put(x, t - 2, "bone", 1)


def tusks(c):
    ex, ey = eye(c)
    c.put(ex + 2, ey + 3, "#white", 0)
    c.put(ex + 3, ey + 4, "#white", 0)


def teeth(c):
    ex, ey = eye(c)
    for dx in (1, 3):
        if c.get(ex + dx, ey + 2) is not None:
            c.put(ex + dx, ey + 2, "#white", 0)


def spots(c, mat="black"):
    for x, y in body_pixels(c):
        if (x * 2 + y * 3) % 7 == 0:
            c.put(x, y, mat, 0)


def stripes(c, mat="black"):
    for x, y in body_pixels(c):
        if x % 3 == 0 and y % 2 == 0:
            c.put(x, y, mat, 0)


def sparks(c):
    x0, y0, x1, y1 = c.bbox()
    for x, y in ((x0 - 1, y0 + 1), (x1 + 1, y0), (x0, y1 - 1), (x1, y1 + 1)):
        if c.get(x, y) is None:
            c.put(x, y, "gold", 1)


def wings(c):
    x0, y0, x1, _y1 = c.bbox()
    mid = (x0 + x1) // 2 - 1
    t = top_at(c, mid)
    for i, (dx0, dx1) in enumerate(((-3, -1), (-3, 0), (-2, 1), (-1, 1))):
        for x in range(mid + dx0, mid + dx1 + 1):
            if c.get(x, t - 4 + i) is None:
                c.put(x, t - 4 + i, "accent2", 1 if i == 0 else 0)


def fin(c):
    x0, _y0, x1, _y1 = c.bbox()
    mid = (x0 + x1) // 2
    t = top_at(c, mid)
    for i in range(3):
        c.put(mid - i, t - 1, "body", 0)
    c.put(mid - 1, t - 2, "body", 1)
    c.put(mid - 2, t - 3, "body", 1)


def hood(c):
    ex, ey = eye(c)
    for y in range(ey + 2, ey + 5):
        for x in (ex - 3, ex - 2):
            if c.get(x, y) is None:
                c.put(x, y, "body", -1)


def threeheads(c):
    ex, ey = eye(c)
    head = Canvas()
    for y in range(max(0, ey - 3), ey + 3):
        for x in range(ex - 3, min(c.w, ex + 3)):
            v = c.get(x, y)
            if v is not None:
                head.set(x, y, v)
    out = Canvas()
    out.over(head, -5, -2)
    out.over(head, -3, -4)
    out.over(c)
    c.px = out.px


def chromatic(c):
    hues = ["red", "blue", "green", "white", "black"]
    for x, y in body_pixels(c):
        v = c.get(x, y)
        c.put(x, y, hues[(x // 3) % len(hues)], v[1])


def chameleon(c):
    hues = ["green", "rust", "gold", "teal"]
    for x, y in body_pixels(c):
        v = c.get(x, y)
        c.put(x, y, hues[(x // 2) % len(hues)], v[1])


def shimmer(c):
    for x, y in body_pixels(c):
        if (x + y) % 3 == 0:
            v = c.get(x, y)
            c.put(x, y, "body", min(1, v[1] + 1))


def redeye(c):
    for i, v in enumerate(c.px):
        if v is not None and v[0] == "#eye":
            c.px[i] = ("#redeye", 0)


def manyeyes(c):
    px = body_pixels(c)
    for n, (x, y) in enumerate(px):
        if n % 9 == 4:
            c.put(x, y, "#eye", 0)


def arms(c):
    ex, ey = eye(c)
    for i, y in enumerate(range(ey + 3, ey + 7, 2)):
        c.put(ex - 4, y, "skin", 0)
        c.put(ex - 5, y - 1, "skin", 1)
        c.put(ex + 2, y, "skin", 0)
        c.put(ex + 3, y - 1, "skin", 1)
        c.put(ex + 3, y - 2, "steel", 1)


def whiskers(c):
    ex, ey = eye(c)
    c.put(ex + 2, ey + 2, "accent", 1)
    c.put(ex + 3, ey + 3, "accent", 1)
    c.put(ex - 1, ey - 2, "#eye", 0)


def claws(c):
    x0, _y0, x1, y1 = c.bbox()
    for x in range(x0, x1 + 1):
        if c.get(x, y1) is not None and c.get(x + 1, y1) is None:
            c.put(x + 1, y1, "#white", 0)


def barding(c):
    x0, _y0, x1, _y1 = c.bbox()
    ex, ey = eye(c)
    for x in range(x0 + 2, ex - 2):
        t = top_at(c, x)
        if t < c.h:
            c.put(x, t, "red", 1)
            c.put(x, t + 1, "red", 0)
            c.put(x, t + 2, "gold", 0)


def bow(c):
    ex, ey = eye(c)
    for dy, dx in ((2, 2), (3, 3), (4, 3), (5, 3), (6, 2)):
        c.put(ex + dx - 1, ey + dy, "wood", 0)
    c.put(ex + 1, ey + 4, "#white", 0)


def tail(c):
    x0, _y0, _x1, y1 = c.bbox()
    c.put(x0 - 1, y1 - 1, "accent", 0)
    c.put(x0 - 2, y1, "accent", 0)


def tall(c):
    c.px = c.resized(1.0, 1.12).px


def tentacles(c):
    x0, y0, _x1, _y1 = c.bbox()
    for i in range(4):
        c.put(x0 + 4 - i, y0 - 1 - i // 2, "accent", 0)
    c.put(x0 + 1, y0 - 3, "accent", 1)


FEATURES = {
    "crown": crown, "flames": flames, "frost": lambda c: flames(c, "ice"), "horn": horn,
    "horns": horns, "tusks": tusks, "teeth": teeth, "spots": spots, "stripes": stripes,
    "sparks": sparks, "wings": wings, "fin": fin, "hood": hood, "threeheads": threeheads,
    "chromatic": chromatic, "chameleon": chameleon, "shimmer": shimmer, "redeye": redeye,
    "eyes": manyeyes, "arms": arms, "whiskers": whiskers, "claws": claws, "barding": barding,
    "bow": bow, "tail": tail, "tall": tall, "tentacles": tentacles, "wumpus": spots,
}


def apply(c, names):
    for n in names:
        FEATURES[n](c)
    return c


def mark(c, k):
    """Markings number `k` (1, 2, ...): a pattern of darker or lighter
    patches over the body that sets this picture apart from one drawn
    alike. The pattern for each k is fixed, so the build is repeatable."""
    out = c.copy()
    px = [(x, y) for y in range(c.h) for x in range(c.w)
          if c.get(x, y) is not None and c.get(x, y)[0] not in ("ink",)
          and not c.get(x, y)[0].startswith("#")]
    if not px:
        return out
    step = -1 if k % 2 else 1
    period = 5 + (k // 2) % 4
    hit = False
    for x, y in px:
        if (x * (k + 2) + y * (k + 3)) % period == k % period:
            v = c.get(x, y)
            out.set(x, y, (v[0], v[1] + step))
            hit = True
    if not hit:
        x, y = px[k % len(px)]
        v = c.get(x, y)
        out.set(x, y, (v[0], v[1] + step))
    return out
