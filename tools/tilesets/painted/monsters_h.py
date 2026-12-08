"""NetHack's monster list, read from thirdparty/NetHack/include/monsters.h:
for each monster in tile order its name, class symbol, size, colour, flags
and attacks. The Painted monster and hero pictures are drawn from these
facts; nothing else of NetHack's is read.

monsters.txt gives each monster two tiles (male, female) in the order of
monsters.h, so `by_tile_name()` pairs them by position.
"""

import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MONSTERS_H = os.path.join(ROOT, "thirdparty", "NetHack", "include", "monsters.h")

SIZES = {"MZ_TINY": 0, "MZ_SMALL": 1, "MZ_MEDIUM": 2, "MZ_HUMAN": 2, "MZ_LARGE": 3,
         "MZ_HUGE": 4, "MZ_GIGANTIC": 5}


class Mon:
    __slots__ = ("name", "names", "cls", "level", "attacks", "size", "weight",
                 "flags", "color", "index")

    def __init__(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)

    def has(self, flag):
        return flag in self.flags

    def attacks_with(self, prefix):
        """Whether any attack's type or damage starts with `prefix`
        (AT_BREA, AD_FIRE, ...)."""
        return any(a.startswith(prefix) or d.startswith(prefix) for a, d in self.attacks)

    def __repr__(self):
        return "Mon(%r, %s)" % (self.name, self.cls)


def _args(text):
    """Split a C argument list at its top-level commas."""
    out, depth, cur = [], 0, []
    for ch in text:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            out.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    if cur and "".join(cur).strip():
        out.append("".join(cur).strip())
    return out


def _body(text, start):
    """The text inside the parentheses that open at text[start]."""
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "(":
            depth += 1
        elif text[i] == ")":
            depth -= 1
            if depth == 0:
                return text[start + 1:i]
    raise ValueError("unbalanced MON(")


_comment = re.compile(r"/\*.*?\*/", re.S)


def read(path=MONSTERS_H):
    with open(path, encoding="latin-1") as f:
        text = _comment.sub(" ", f.read())
    out = []
    for m in re.finditer(r"^\s*MON\(", text, re.M):
        a = _args(_body(text, m.end() - 1))
        if len(a) != 14 or not a[0].startswith("NAM"):
            continue
        names = re.findall(r'"([^"]*)"', a[0])
        lvl = _args(_body(a[2], a[2].index("(")))
        attacks = [tuple(x.strip() for x in at.split(",")[:2])
                   for at in re.findall(r"ATTK\(([^)]*)\)", a[4])]
        siz = _args(_body(a[5], a[5].index("(")))
        flags = set(re.findall(r"\b(M[123]_[A-Z_]+)", " ".join(a[8:11])))
        out.append(Mon(name=names[-1], names=names, cls=a[1], level=int(lvl[0]),
                       attacks=attacks, size=SIZES.get(siz[3], 2), weight=int(siz[0]) if siz[0].isdigit() else 0,
                       flags=flags, color=a[12], index=len(out)))
    return out


def by_tile_name():
    """{tile key: Mon} for NetHack's monster tiles, paired by position:
    monster n has the n-th pair of tiles in monsters.txt. The tile after
    the last pair ("invisible monster") has no Mon."""
    import dawnlike
    mons = read()
    out = {}
    pos = 0
    for key, name, section, _ in dawnlike.nethack_tiles():
        if section != "monsters":
            continue
        n = pos // 2
        pos += 1
        if n >= len(mons):
            continue
        base = name.rsplit(",", 1)[0]
        if base != mons[n].name:
            raise SystemExit("monsters.h and monsters.txt disagree at tile %r (expected %r)"
                             % (key, mons[n].name))
        out[key] = mons[n]
    return out
