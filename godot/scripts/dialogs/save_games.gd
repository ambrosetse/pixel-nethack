## The player's profile (the name the last game was played under) and
## NetHack's save files for it. NetHack writes and restores the saves
## itself: a game started under a name that has a save restores it.
class_name SaveGames
extends RefCounted

const DEFAULT_NAME := "Adventurer"

## Where NetHack keeps its files and saves (tests point this elsewhere).
static var playground := "user://nethack"
static var profile_path := "user://pixelnethack/profile.cfg"


static func load_profile() -> Dictionary:
	var cfg := ConfigFile.new()
	if cfg.load(profile_path) != OK:
		return {}
	var out := {}
	for key in cfg.get_section_keys("player"):
		out[key] = cfg.get_value("player", key)
	return out


static func save_profile(profile: Dictionary) -> void:
	DirAccess.make_dir_recursive_absolute(profile_path.get_base_dir())
	var cfg := ConfigFile.new()
	for key in profile:
		cfg.set_value("player", key, profile[key])
	cfg.save(profile_path)


## NetHack's save files for `player_name`. NetHack names them after the
## player (on Unix-like systems with the user id in front, and possibly a
## compression suffix), in the playground's `save` folder.
static func save_files(player_name: String) -> PackedStringArray:
	var out := PackedStringArray()
	var dir := DirAccess.open(playground.path_join("save"))
	if dir == null or player_name == "":
		return out
	player_name = save_stem(player_name)
	for f in dir.get_files():
		var stem := f
		for suffix in [".gz", ".Z", ".bz2", ".lz4", ".zst"]:
			if stem.ends_with(suffix):
				stem = stem.trim_suffix(suffix)
		if stem == player_name or (stem.ends_with(player_name)
				and stem.trim_suffix(player_name).is_valid_int()):
			out.append(playground.path_join("save").path_join(f))
	return out


## The name as NetHack's Unix `regularize()` writes it into the save file
## name: '.', '/' and ' ' become '_'.
static func save_stem(player_name: String) -> String:
	return player_name.replace(".", "_").replace("/", "_").replace(" ", "_")


static func has_save(player_name: String) -> bool:
	return not save_files(player_name).is_empty()


static func delete_save(player_name: String) -> void:
	for path in save_files(player_name):
		DirAccess.remove_absolute(path)
