## Which NetHack command uses an inventory item, by its object class.
class_name ItemCommands
extends RefCounted

# NetHack's object classes (include/defsym.h, OBJCLASS).
const WEAPON := 2
const ARMOR := 3
const RING := 4
const AMULET := 5
const TOOL := 6
const FOOD := 7
const POTION := 8
const SCROLL := 9
const SPBOOK := 10
const WAND := 11
const GEM := 13

## Weapons that are thrown rather than wielded.
const MISSILE_WORDS := ["dart", "shuriken", "boomerang", "dagger", "arrow", "bolt", "javelin"]


## The command key for an inventory item (a Dictionary from
## inventory_changed), or "" when it has no quick use.
static func command_for(item: Dictionary) -> String:
	match int(item.get("object_class", 0)):
		POTION:
			return "q"
		SCROLL, SPBOOK:
			return "r"
		WAND:
			return "z"
		TOOL:
			return "a"
		FOOD:
			return "e"
		GEM:
			return "t"
		RING, AMULET:
			return "P"
		ARMOR:
			return "W"
		WEAPON:
			# A stack of missiles is for throwing; anything else is wielded.
			var text := str(item.get("text", "")).to_lower()
			return "t" if _is_missile(text) and int(item.get("quantity", 1)) > 1 else "w"
	return ""


static func _is_missile(text: String) -> bool:
	for word in MISSILE_WORDS:
		if text.contains(word):
			return true
	return false
