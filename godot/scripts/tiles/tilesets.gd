## The tilesets the player can choose from, and the choice, saved in
## user://settings.cfg under [tiles] tileset. Changing it redraws any open
## map at once: every node in the `GROUP` group is called with
## `apply_tileset(tileset)`.
class_name Tilesets
extends RefCounted

const SETTINGS_PATH := "user://settings.cfg"
const SECTION := "tiles"
const KEY := "tileset"
const DEFAULT := "lantern"
const GROUP := "tileset_users"

## id -> [name, credit, source]. The source is a map file, or "nethack:N"
## for NetHack's own tiles scaled N times (1: at their own size).
const CHOICES := {
	"dawnlike_hd": ["DawnLike HD",
			"DawnLike by DragonDePlatino and DawnBringer, CC BY 4.0; scaled 3x with Scale3x",
			"res://tilesets/dawnlike_hd/map.json"],
	"dawnlike": ["DawnLike", "DawnLike by DragonDePlatino and DawnBringer, CC BY 4.0",
			"res://tilesets/dawnlike/map.json"],
	"dcss": ["Dungeon Crawl", "Dungeon Crawl Stone Soup tiles (crawl/tiles), CC0 1.0",
			"res://tilesets/dcss/map.json"],
	"lantern": ["Lantern", "Original pixel art for Pixel Nethack",
			"res://tilesets/lantern/map.json"],
	"crypt": ["Crypt", "2D Pixel Dungeon Asset Pack v2.0 and Enemy Animations Set by Pixel_Poem (pixel-poem.itch.io), used under the asset licence",
			"res://tilesets/crypt/map.json"],
	"nethack_hd": ["NetHack HD", "NetHack's own tiles, scaled 3x with Scale3x", "nethack:3"],
	"nethack": ["NetHack", "NetHack's own tiles", "nethack:1"],
}

## Saved ids of tilesets that are gone -> the id that replaces each. A saved
## old id is read as its replacement and written back as it.
const REPLACED := {"painted": "lantern"}

static var settings_path := SETTINGS_PATH
static var _loaded := {}
static var _current_id := ""


## Ids in the order the Settings view lists them.
static func ids() -> PackedStringArray:
	return PackedStringArray(CHOICES.keys())


static func display_name(tileset_id: String) -> String:
	return CHOICES[tileset_id][0] if CHOICES.has(tileset_id) else tileset_id


static func credit(tileset_id: String) -> String:
	return CHOICES[tileset_id][1] if CHOICES.has(tileset_id) else ""


## The tileset `tileset_id`, loaded once. An unknown id, or one that fails
## to load, gives NetHack's own tiles.
static func get_tileset(tileset_id: String) -> MapTileset:
	if _loaded.has(tileset_id):
		return _loaded[tileset_id]
	var t: MapTileset = null
	if CHOICES.has(tileset_id):
		var c: Array = CHOICES[tileset_id]
		var source: String = c[2]
		if source.begins_with("nethack:"):
			t = MapTileset.nethack(int(source.substr(8)))
		else:
			t = MapTileset.from_map(tileset_id, c[0], c[1], source)
		if t:
			t.id = tileset_id
			t.display_name = c[0]
			t.credit = c[1]
	if t == null:
		if tileset_id != "nethack":
			if CHOICES.has(tileset_id):
				push_warning("Tilesets: %s did not load; using NetHack's tiles" % tileset_id)
			return get_tileset("nethack")
		t = MapTileset.nethack()
	_loaded[tileset_id] = t
	return t


## The id of the chosen tileset (the saved choice, or the default).
static func current_id() -> String:
	if _current_id == "":
		var cfg := ConfigFile.new()
		var saved := DEFAULT
		if cfg.load(settings_path) == OK:
			saved = str(cfg.get_value(SECTION, KEY, DEFAULT))
			if REPLACED.has(saved):
				saved = REPLACED[saved]
				cfg.set_value(SECTION, KEY, saved)
				var err := cfg.save(settings_path)
				if err != OK:
					push_warning("Tilesets: cannot save %s (error %d)" % [settings_path, err])
		_current_id = saved if CHOICES.has(saved) else DEFAULT
	return _current_id


## Small textures of `tiles` in tileset `tileset_id`, for previews, without
## loading the tileset (MapTileset.preview_textures()).
static func preview_textures(tileset_id: String, tiles: Array[int]) -> Array[Texture2D]:
	var source: String = CHOICES[tileset_id][2] if CHOICES.has(tileset_id) else "nethack:1"
	return MapTileset.preview_textures(source, tiles)


static func current() -> MapTileset:
	return get_tileset(current_id())


## Choose a tileset: save it, keeping the file's other sections, and
## redraw every open map with it.
static func select(tileset_id: String, tree: SceneTree = null) -> void:
	if not CHOICES.has(tileset_id):
		push_warning("Tilesets: no tileset %s" % tileset_id)
		return
	_current_id = tileset_id
	var cfg := ConfigFile.new()
	cfg.load(settings_path)
	cfg.set_value(SECTION, KEY, tileset_id)
	var err := cfg.save(settings_path)
	if err != OK:
		push_warning("Tilesets: cannot save %s (error %d)" % [settings_path, err])
	if tree == null:
		tree = Engine.get_main_loop() as SceneTree
	if tree:
		tree.call_group(GROUP, "apply_tileset", get_tileset(tileset_id))


## Forget the cached choice, so the next call reads the settings file again.
static func reload_setting() -> void:
	_current_id = ""
