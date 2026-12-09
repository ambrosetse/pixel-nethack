"""Which sheet draws which monster: the early monsters are hand-drawn
(kinds/monsters.py); every other monster, and the invisible-monster
marker, comes from the class plans (kinds/bestiary.py). The heroes are
kinds/heroes.py's by their tile kind."""

# The monsters of the first levels and the Mines, hand-drawn one by one.
HAND = (
    "newt", "sewer rat", "giant rat", "jackal", "coyote",
    "kobold", "large kobold", "kobold leader", "kobold shaman",
    "gnome", "gnome leader", "dwarf", "hill orc", "goblin", "hobgoblin",
    "giant ant", "bat", "lichen", "brown mold", "yellow mold", "green mold", "red mold",
    "floating eye", "kitten", "little dog", "pony", "grid bug", "acid blob",
    "yellow light", "homunculus", "hobbit", "giant beetle",
    "shopkeeper", "watchman", "watch captain", "Oracle", "aligned cleric",
)


def base(t):
    """A monster tile's monster: its name without ",male"/",female",
    keeping any "#n" (werejackal,male#2 is the @ form)."""
    return t.name.rsplit(",", 1)[0] + t.key[len(t.name):]


def owner(t):
    """The kinds/ module that draws monster tile `t`."""
    return "monsters" if base(t) in HAND else "bestiary"
