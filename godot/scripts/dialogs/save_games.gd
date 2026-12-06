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


## Characters a player name may use. NetHack writes bytes of 0x80 and up
## into Windows save names as negative numbers, so those names would not
## match their saves, and it cuts a name at its first '-' (the rest names a
## role, race, gender or alignment), so the save takes only the first part.
const NAME_CHARS := "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 _."
const NAME_HINT := "Names use letters, digits, spaces, _ and ."
## Characters NetHack's Windows build keeps as they are in a save file name;
## every other byte is written as "%" and two hex digits.
const WINDOWS_SAVE_CHARS := "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-."
const WINDOWS_SAVE_EXTENSION := ".NetHack-saved-game"


## `player_name` without the characters NAME_CHARS leaves out.
static func clean_name(player_name: String) -> String:
	var out := ""
	for c in player_name:
		if NAME_CHARS.contains(c):
			out += c
	return out


## NetHack's save files for `player_name`, in the playground's `save` folder.
## On Windows the file is the encoded name plus WINDOWS_SAVE_EXTENSION, in
## any case, as Windows file names ignore case. On
## Unix-like systems NetHack puts the user id in front of the name, and may
## add a compression suffix.
static func save_files(player_name: String) -> PackedStringArray:
	var out := PackedStringArray()
	var dir := DirAccess.open(playground.path_join("save"))
	if dir == null or player_name == "":
		return out
	var windows := OS.get_name() == "Windows"
	player_name = save_stem(player_name)
	var windows_file := (player_name + WINDOWS_SAVE_EXTENSION).to_lower()
	for f in dir.get_files():
		if windows:
			if f.to_lower() == windows_file:
				out.append(playground.path_join("save").path_join(f))
			continue
		var stem := f
		for suffix in [".gz", ".Z", ".bz2", ".lz4", ".zst"]:
			if stem.ends_with(suffix):
				stem = stem.trim_suffix(suffix)
		if stem == player_name or (stem.ends_with(player_name)
				and stem.trim_suffix(player_name).is_valid_int()):
			out.append(playground.path_join("save").path_join(f))
	return out


## The name as NetHack writes it into the save file name: on Windows
## `windows_save_stem()`, elsewhere Unix `regularize()`, where '.', '/' and
## ' ' become '_'.
static func save_stem(player_name: String) -> String:
	if OS.get_name() == "Windows":
		return windows_save_stem(player_name)
	return player_name.replace(".", "_").replace("/", "_").replace(" ", "_")


## The name as NetHack's Windows build encodes it (`fname_encode()`): each
## UTF-8 byte in WINDOWS_SAVE_CHARS is kept, every other byte becomes "%"
## and two uppercase hex digits. "Ann Lee" becomes "Ann%20Lee".
static func windows_save_stem(player_name: String) -> String:
	var out := ""
	for b in player_name.to_utf8_buffer():
		if b < 0x80 and WINDOWS_SAVE_CHARS.contains(char(b)):
			out += char(b)
		else:
			out += "%%%02X" % b
	return out


static func has_save(player_name: String) -> bool:
	return not save_files(player_name).is_empty()


static func delete_save(player_name: String) -> void:
	for path in save_files(player_name):
		DirAccess.remove_absolute(path)
