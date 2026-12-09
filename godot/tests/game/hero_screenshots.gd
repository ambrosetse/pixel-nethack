## Screenshots of heroes on the map, for reviewing the art: a lit room with
## a door, a corridor leading off, and heroes standing in both, drawn by
## MapView and TerrainAnimator at 1x and 2x. Needs a display (it renders),
## so it is not one of the headless tests:
##
##   godot --path godot --resolution 1280x720 -s res://tests/game/hero_screenshots.gd -- <out dir> [<label> [<map.json>]]
##
## Writes <label>-1x.png and <label>-2x.png to <out dir>. The map.json
## defaults to the Lantern set's; give another (an older Lantern, say) to
## compare.
extends SceneTree

const DIR := "user://hero_screenshots"
const ROOM := Rect2i(2, 1, 12, 8)
## The scene's cells: the room and the corridor east of it.
const SCENE := Vector2i(24, 11)
const HEROES := {
	Vector2i(4, 3): "valkyrie,female", Vector2i(6, 3): "wizard,male", Vector2i(8, 3): "knight,male",
	Vector2i(10, 3): "samurai,female", Vector2i(5, 5): "archeologist,female", Vector2i(7, 5): "barbarian,male",
	Vector2i(9, 5): "healer,female", Vector2i(11, 5): "monk,male", Vector2i(4, 7): "ranger,male",
	Vector2i(8, 7): "cleric,female", Vector2i(12, 7): "tourist,male",
	Vector2i(17, 5): "rogue,female", Vector2i(20, 5): "cave dweller,male", Vector2i(22, 7): "wizard,female",
}

var map: MapView
var terrain: TerrainAnimator


func _initialize() -> void:
	_run.call_deferred()


func _frames(n := 6) -> void:
	for i in n:
		await process_frame


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var out_dir := args[0] if args.size() > 0 else OS.get_user_data_dir()
	var label := args[1] if args.size() > 1 else "lantern"
	var map_json := args[2] if args.size() > 2 else "res://tilesets/lantern/map.json"
	DirAccess.make_dir_recursive_absolute(out_dir)
	DirAccess.make_dir_recursive_absolute(DIR)
	AnimationSettings.settings_path = DIR.path_join("settings.cfg")
	AnimationSettings.reload()
	AnimationSettings.set_mode("off")
	var tiles := MapTileset.from_map("lantern", "Lantern", "", map_json)
	if tiles == null:
		push_error("hero_screenshots: cannot load %s" % map_json)
		quit(1)
		return
	var back := ColorRect.new()
	back.color = Color.BLACK
	back.size = Vector2(4000, 4000)
	root.add_child(back)
	map = MapView.new()
	map.tileset = tiles
	root.add_child(map)
	await _frames(2)
	terrain = TerrainAnimator.new()
	map.add_child(terrain)
	terrain.setup(map)
	map.apply_tileset(tiles)
	_draw()
	var view := root.get_visible_rect().size
	for zoom: int in [1, 2]:
		var size: Vector2 = Vector2(SCENE * map.tile_size) * zoom
		map.scale = Vector2(zoom, zoom)
		map.position = ((view - size) / 2).floor()
		await create_timer(0.5).timeout
		await _frames()
		await RenderingServer.frame_post_draw
		var path := out_dir.path_join("%s-%dx.png" % [label, zoom])
		root.get_texture().get_image().save_png(path)
		print("wrote ", path)
	DirAccess.remove_absolute(AnimationSettings.settings_path)
	DirAccess.remove_absolute(DIR)
	quit(0)


func _tile(tile_name: String) -> int:
	return TerrainAnimator.tile_named(tile_name)


func _put(x: int, y: int, tile_name: String, bg_name := "") -> void:
	var tile := _tile(tile_name)
	map.set_glyph(x, y, tile, _tile(bg_name) if bg_name != "" else tile)
	terrain.note_cell(Vector2i(x, y))


func _draw() -> void:
	map.clear_map()
	terrain.note_cleared()
	var r := ROOM
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			var top := y == r.position.y
			var bottom := y == r.end.y - 1
			var left := x == r.position.x
			var right := x == r.end.x - 1
			var name := "floor of a room"
			if top and left:
				name = "main walls tlcorn"
			elif top and right:
				name = "main walls trcorn"
			elif bottom and left:
				name = "main walls blcorn"
			elif bottom and right:
				name = "main walls brcorn"
			elif top or bottom:
				name = "main walls horizontal"
			elif left or right:
				name = "main walls vertical"
			_put(x, y, name)
	_put(r.end.x - 1, 5, "vertical open door")
	for x in range(r.end.x, SCENE.x):
		_put(x, 5, "corridor")
	for y in range(5, 10):
		_put(20, y, "corridor")
	for x in range(20, SCENE.x):
		_put(x, 7, "corridor")
	for cell: Vector2i in HEROES:
		var under := "floor of a room" if ROOM.has_point(cell) else "corridor"
		_put(cell.x, cell.y, HEROES[cell], under)
	map.set_hero(7, 5)
