## Headless test for the tilesets and the tileset setting.
##
##   godot --headless --path godot -s res://tests/tiles/tileset_test.gd
##
## Checks a sample of each kind of NetHack tile (monster, hero, object, an
## unidentified appearance, dungeon feature, wall, trap, zap, explosion) in
## both tilesets against the sheets they come from; that a tile DawnLike
## does not cover falls back to NetHack's; that objects that look alike in
## NetHack look alike in DawnLike; that the number of tiles DawnLike covers
## has not dropped; the setting's round trip through user://settings.cfg,
## keeping other sections; that the Settings view, the title screen and
## the game menu reach it and an open map redraws at once; the animation
## setting in the same view; and that the back button closes the view. Needs `scons`
## first (for res://nethack/tiles.*). Exits 0 on pass.
extends SceneTree

## How many NetHack tiles DawnLike covers. Raise it when the map
## covers more; the test fails if it drops.
const MIN_MAPPED := 1451
const SETTINGS := "user://tileset_test/settings.cfg"
const MAP := "res://tilesets/dawnlike/map.json"

## One tile of each kind DawnLike should draw, by its key in map.json.
const SAMPLES := [
	"giant ant,male", "red dragon,female", "valkyrie,female", "cave dweller,male",
	"werewolf,male#2", "long sword", "ruby / gain ability", "ZELGO MER / enchant armor",
	"glass / light", "white / diamond", "fountain", "main walls vertical", "floor of a room",
	"staircase down", "arrow trap", "fire zap 2 0", "explosion fiery middle center",
	"swallow top left",
]
## Tiles DawnLike leaves to NetHack.
const FALLBACKS := ["egg", "nothing", "unexplored"]

var failures: PackedStringArray = []
var names: Array = []
var map_info: Dictionary


func _initialize() -> void:
	var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(MapTileset.NETHACK_JSON))
	if not meta is Dictionary:
		print("FAIL: %s is missing; run scons first" % MapTileset.NETHACK_JSON)
		quit(1)
		return
	names = meta["names"]
	map_info = JSON.parse_string(FileAccess.get_file_as_string(MAP))
	DirAccess.make_dir_recursive_absolute(SETTINGS.get_base_dir())
	DirAccess.remove_absolute(SETTINGS)
	Tilesets.settings_path = SETTINGS
	Tilesets.reload_setting()
	# Its static vars are set up on first use, which would undo an earlier
	# assignment.
	AnimationSettings.reload()
	AnimationSettings.settings_path = SETTINGS
	_check_nethack()
	_check_dawnlike()
	_check_setting()
	_check_views.call_deferred()


func _check_nethack() -> void:
	print("== NetHack tileset")
	var t := Tilesets.get_tileset("nethack")
	_check(t.tile_count == names.size(), "NetHack's tileset has every tile (%d)" % t.tile_count)
	var atlas := Image.new()
	atlas.load_png_from_buffer(FileAccess.get_file_as_bytes(MapTileset.NETHACK_PNG))
	atlas.convert(Image.FORMAT_RGBA8)
	for key in SAMPLES + FALLBACKS:
		var i := _index(key)
		var r := t.region(i)
		_check(r == Rect2i(Vector2i(i % t.columns, i / t.columns) * 16, Vector2i(16, 16)),
				"nethack: region of %s is its place in NetHack's atlas" % key)
		_check(_same(_pixels(t, i), atlas.get_region(r)), "nethack: %s is NetHack's tile" % key)
	_check(t.region(-1) == Rect2i() and t.region(t.tile_count) == Rect2i(),
			"nethack: no region outside the tiles")


func _check_dawnlike() -> void:
	print("== DawnLike tileset")
	var d := Tilesets.get_tileset("dawnlike")
	var n := Tilesets.get_tileset("nethack")
	_check(d.id == "dawnlike", "DawnLike loads")
	_check(d.tile_count == n.tile_count and d.tile_size == n.tile_size,
			"DawnLike has NetHack's tile order and size")
	print("  DawnLike draws %d of %d tiles" % [d.mapped_count, d.tile_count])
	_check(d.mapped_count >= MIN_MAPPED,
			"DawnLike covers at least %d tiles (has %d)" % [MIN_MAPPED, d.mapped_count])
	var expected := 0
	for cls: String in map_info["coverage"]:
		expected += int(map_info["coverage"][cls][0])
	_check(d.mapped_count == expected,
			"every tile in map.json was drawn (%d of %d)" % [d.mapped_count, expected])
	var sheets := {}
	for key in SAMPLES:
		var i := _index(key)
		var where: Array = map_info["tiles"].get(key, [])
		if where.is_empty():
			_check(false, "dawnlike: map.json lists %s" % key)
			continue
		var path: String = map_info["sheets"][int(where[0])]
		if not sheets.has(path):
			sheets[path] = MapTileset._read_png(MAP.get_base_dir().path_join(path))
		var sprite: Image = sheets[path].get_region(
				Rect2i(Vector2i(int(where[1]), int(where[2])) * 16, Vector2i(16, 16)))
		_check(d.is_mapped(i), "dawnlike: %s is drawn from DawnLike" % key)
		_check(_same(_pixels(d, i), sprite), "dawnlike: %s is its sprite from %s" % [key, path])
		_check(not _same(_pixels(d, i), _pixels(n, i)), "dawnlike: %s differs from NetHack's" % key)
	for key in FALLBACKS:
		var i := _index(key)
		_check(not d.is_mapped(i) and _same(_pixels(d, i), _pixels(n, i)),
				"dawnlike: %s falls back to NetHack's tile" % key)
	_check(_same(_pixels(d, _index("whistle / tin whistle")), _pixels(d, _index("whistle / magic whistle"))),
			"dawnlike: the two whistles look alike, as in NetHack")
	_check(not _same(_pixels(d, _index("ruby / gain ability")), _pixels(d, _index("pink / restore ability"))),
			"dawnlike: two potion colours look different")


func _check_setting() -> void:
	print("== setting")
	_check(Tilesets.current_id() == "dawnlike", "DawnLike is the default")
	var other := ConfigFile.new()
	other.set_value("animation", "mode", "reduced")
	other.save(SETTINGS)
	Tilesets.select("nethack")
	var cfg := ConfigFile.new()
	_check(cfg.load(SETTINGS) == OK, "settings.cfg was written")
	_check(cfg.get_value("tiles", "tileset", "") == "nethack", "[tiles] tileset = nethack saved")
	_check(cfg.get_value("animation", "mode", "") == "reduced", "other sections are kept")
	Tilesets.reload_setting()
	_check(Tilesets.current_id() == "nethack", "the choice is read back after a restart")
	_check(Tilesets.current().id == "nethack", "current() follows the choice")
	cfg.set_value("tiles", "tileset", "no-such-tileset")
	cfg.save(SETTINGS)
	Tilesets.reload_setting()
	_check(Tilesets.current_id() == "dawnlike", "an unknown saved tileset gives the default")
	Tilesets.select("dawnlike")


func _check_views() -> void:
	print("== views")
	var map := MapView.new()
	root.add_child(map)
	_check(map.tileset.id == "dawnlike", "a new map draws with the chosen tileset")
	var tile := _index("giant ant,male")
	map.set_glyph(10, 5, tile, -1)
	var coords := map.foreground_layer().get_cell_atlas_coords(Vector2i(10, 5))
	_check(coords == map.tile_coords(tile), "a cell shows the region the tileset gives")

	var view: SettingsView = load("res://scenes/settings/settings.tscn").instantiate()
	root.add_child(view)
	_check(view.tileset_buttons.has("nethack") and view.tileset_buttons.has("dawnlike"),
			"the Settings view offers both tilesets")
	_check(view.tileset_buttons["dawnlike"].button_pressed, "the Settings view shows the choice")
	view.tileset_buttons["nethack"].pressed.emit()
	_check(map.tileset.id == "nethack", "choosing in the Settings view redraws the open map")
	_check(map.foreground_layer().tile_set.get_source(0).texture == Tilesets.get_tileset("nethack").texture,
			"the map's atlas is NetHack's now")
	_check(map.foreground_layer().get_cell_atlas_coords(Vector2i(10, 5)) == coords,
			"the cell keeps its tile")
	var cfg := ConfigFile.new()
	cfg.load(SETTINGS)
	_check(cfg.get_value("tiles", "tileset", "") == "nethack", "the Settings view saved the choice")
	_check(DialogStyle.tile_icon(tile).atlas == Tilesets.get_tileset("nethack").texture,
			"dialog icons follow the choice")
	view.tileset_buttons["dawnlike"].pressed.emit()
	_check(map.tileset.id == "dawnlike", "and back to DawnLike")
	_check(view.animation_buttons.keys() == AnimationSettings.MODES,
			"the Settings view offers every animation setting")
	_check(view.animation_buttons[AnimationSettings.mode()].button_pressed,
			"and shows the current one")
	view.animation_buttons["off"].pressed.emit()
	cfg = ConfigFile.new()
	cfg.load(SETTINGS)
	_check(AnimationSettings.mode() == "off" and cfg.get_value("animation", "mode", "") == "off"
			and cfg.get_value("tiles", "tileset", "") == "dawnlike",
			"choosing an animation setting saves it beside the tileset")
	view.close_view()

	var title: Control = load("res://scenes/title/title.tscn").instantiate()
	root.add_child(title)
	var found := false
	for b in title.find_children("*", "Button", true, false):
		if b.text == "Settings":
			b.pressed.emit()
			found = true
	_check(found, "the title screen has a Settings button")
	_check(not title.find_children("*", "SettingsView", true, false).is_empty() \
			or _has_settings_child(title), "it opens the Settings view")
	root.get_node("PromptRouter").notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	var open := title.find_children("*", "SettingsView", true, false).filter(
			func(v): return not v.is_queued_for_deletion())
	_check(open.is_empty(), "the back button on the title screen closes Settings, not the app")
	var menu := GameMenuDialog.new().setup()
	root.add_child(menu)
	var labels := []
	for b in menu.find_children("*", "Button", true, false):
		labels.append(b.text)
	_check(not labels.any(func(t): return t.begins_with("Animations")),
			"the animation setting lives in Settings, not the game menu")
	menu.queue_free()
	var has_entry := false
	for e in GameMenuDialog.entries():
		has_entry = has_entry or e[1] == GameMenuDialog.SETTINGS
	_check(has_entry, "the game menu has a Settings entry")
	_finish()


func _has_settings_child(node: Node) -> bool:
	for c in node.get_children():
		if c is SettingsView:
			return true
	return false


func _index(key: String) -> int:
	var seen := {}
	for i in names.size():
		var n: String = names[i]
		seen[n] = int(seen.get(n, 0)) + 1
		var k := n if seen[n] == 1 else "%s#%d" % [n, seen[n]]
		if k == key:
			return i
	_check(false, "NetHack has a tile %s" % key)
	return 0


func _pixels(t: MapTileset, tile: int) -> Image:
	return t.texture.get_image().get_region(t.region(tile))


func _same(a: Image, b: Image) -> bool:
	a.convert(Image.FORMAT_RGBA8)
	b.convert(Image.FORMAT_RGBA8)
	return a.get_size() == b.get_size() and a.get_data() == b.get_data()


func _check(ok: bool, what: String) -> void:
	if not ok:
		failures.append(what)
	print(("  ok    " if ok else "  FAIL  ") + what)


func _finish() -> void:
	if failures.is_empty():
		print("TILESET TEST PASSED")
		quit(0)
	else:
		print("TILESET TEST FAILED: %d" % failures.size())
		quit(1)
