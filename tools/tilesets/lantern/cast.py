"""Which sheet draws which monster: the common monsters are drawn one by
one (menagerie.py, kinds/monsters.py); every other monster, and the
invisible-monster marker, comes from the class plans (herd.py,
kinds/bestiary*.py). The heroes are
kinds/heroes.py's by their tile kind."""

# The common monsters, drawn one by one (menagerie.py).
from menagerie import HAND  # noqa: E402


def base(t):
    """A monster tile's monster: its name without ",male"/",female",
    keeping any "#n" (werejackal,male#2 is the @ form)."""
    return t.name.rsplit(",", 1)[0] + t.key[len(t.name):]


def owner(t):
    """The kinds/ module that draws monster tile `t`."""
    return "monsters" if base(t) in HAND else "bestiary"
