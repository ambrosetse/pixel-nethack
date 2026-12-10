## The licences and notices the app ships with: NetHack's first, then those
## of the code, fonts, translations and art built into it.
class_name Licences
extends RefCounted

const NETHACK_PATH := "res://nethack/LICENSE"
const STAGED_NOTICES := [
	["godot-cpp", "res://nethack/licenses/godot-cpp.txt"],
	["Lua (built into NetHack)", "res://nethack/licenses/lua.txt"],
	["Noto Sans CJK (SIL Open Font License 1.1)", "res://nethack/licenses/noto-sans-cjk.txt"],
	["Cinzel (SIL Open Font License 1.1)", "res://nethack/licenses/cinzel.txt"],
	["Painted UI art (CC BY-SA 4.0)", "res://assets/ui/painted/LICENSE.txt"],
	["Translations from ambrosetse/game-nethack-client (NetHack General Public License)",
			"res://nethack/licenses/translations.txt"],
	["DawnLike tileset (CC BY 4.0)", "res://tilesets/dawnlike/LICENSE.txt"],
	["DawnLike HD tileset (an adaptation of DawnLike, CC BY 4.0)", "res://tilesets/dawnlike_hd/README.txt"],
	["Dungeon Crawl tileset (Dungeon Crawl Stone Soup tiles, CC0 1.0)", "res://tilesets/dcss/README.txt"],
	["Lantern tileset (original pixel art for Pixel Nethack, CC BY-SA 4.0)", "res://tilesets/lantern/LICENSE.txt"],
	["Crypt tileset (2D Pixel Dungeon Asset Pack v2.0 and Enemy Animations Set by Pixel_Poem (pixel-poem.itch.io), used under the asset licence)", "res://tilesets/crypt/LICENSE.txt"],
]


static func nethack() -> String:
	return _read(NETHACK_PATH)


static func third_party() -> String:
	var out := PackedStringArray()
	out.append(_section("Godot Engine", Engine.get_license_text()))
	for notice in STAGED_NOTICES:
		out.append(_section(notice[0], _read(notice[1])))
	out.append(_section("Libraries in Godot Engine", _godot_components()))
	return "\n".join(out)


static func _godot_components() -> String:
	var lines := PackedStringArray()
	for component: Dictionary in Engine.get_copyright_info():
		lines.append(component["name"])
		for part: Dictionary in component["parts"]:
			for holder: String in part["copyright"]:
				lines.append("  Copyright (c) " + holder)
			lines.append("  License: " + part["license"])
		lines.append("")
	var texts := Engine.get_license_info()
	for licence_name: String in texts:
		lines.append("-- License: %s --" % licence_name)
		lines.append("")
		lines.append(texts[licence_name])
		lines.append("")
	return "\n".join(lines)


static func _section(heading: String, body: String) -> String:
	return "==== %s ====\n\n%s\n" % [heading, body.strip_edges()]


static func _read(path: String) -> String:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return "This file is missing from this build (%s)." % path
	return f.get_as_text()
