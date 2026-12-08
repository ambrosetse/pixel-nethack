## Screenshots of the dungeon ambience, for the docs: one lit room with
## wall torches, a lava pool, a pool of water, a fire trap and an altar,
## drawn by MapView and TerrainAnimator alone, in each tileset asked for.
## Needs a display (it renders), so it is not one of the headless tests:
##
##   godot --path godot --resolution 1280x720 -s res://tests/game/ambience_screenshots.gd -- [<out dir> [tileset...]]
##
## Writes ambience-<tileset>.png to <out dir> (default: docs/images) for each
## tileset (default: dawnlike_hd and dcss).
extends SceneTree

const DIR := "user://ambience_screenshots"
## The part of the map shown: columns and rows.
const VIEW := Vector2i(26, 13)
const ROOM := Rect2i(1, 1, 24, 11)

var out_dir := ""
var tilesets: PackedStringArray = []
var map: MapView
var terrain: TerrainAnimator


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	out_dir = args[0] if args.size() > 0 else ProjectSettings.globalize_path("res://").path_join("../docs/images")
	tilesets = PackedStringArray(args.slice(1)) if args.size() > 1 \
			else PackedStringArray(["dawnlike_hd", "dcss"])
	_run.call_deferred()


func _frames(n := 6) -> void:
	for i in n:
		await process_frame


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)
	DirAccess.make_dir_recursive_absolute(DIR)
	AnimationSettings.settings_path = DIR.path_join("settings.cfg")
	AnimationSettings.reload()
	AnimationSettings.set_mode("on")
	Tilesets.settings_path = DIR.path_join("settings.cfg")
	Tilesets.reload_setting()
	var back := ColorRect.new()
	back.color = Color.BLACK
	back.size = Vector2(4000, 4000)
	root.add_child(back)
	map = MapView.new()
	map.tileset = Tilesets.get_tileset(tilesets[0])
	root.add_child(map)
	await _frames(2)
	terrain = TerrainAnimator.new()
	map.add_child(terrain)
	terrain.setup(map)
	for name in tilesets:
		map.apply_tileset(Tilesets.get_tileset(name))
		_draw_room()
		if terrain.torch_count() == 0:
			push_error("ambience_screenshots: the room's top wall has no torch")
			quit(1)
			return
		var view := root.get_visible_rect().size
		var s := minf(view.x / (VIEW.x * map.tile_size), view.y / (VIEW.y * map.tile_size))
		map.scale = Vector2(s, s)
		await create_timer(0.7).timeout
		await _frames()
		await RenderingServer.frame_post_draw
		var path := out_dir.path_join("ambience-%s.png" % name)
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


func _draw_room() -> void:
	map.clear_map()
	terrain.note_cleared()
	var r := ROOM
	map.set_hero(r.position.x + 12, r.end.y - 2)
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
	var o := r.position
	_put(o.x + 9, o.y, "no door")
	for p: Vector2i in [Vector2i(3, 6), Vector2i(4, 6), Vector2i(5, 6), Vector2i(3, 7), Vector2i(4, 7),
			Vector2i(5, 7), Vector2i(4, 8)]:
		_put(o.x + p.x, o.y + p.y, "molten lava")
	for p: Vector2i in [Vector2i(15, 5), Vector2i(16, 5), Vector2i(17, 5), Vector2i(18, 5),
			Vector2i(15, 6), Vector2i(16, 6), Vector2i(17, 6), Vector2i(18, 6), Vector2i(16, 7), Vector2i(17, 7)]:
		_put(o.x + p.x, o.y + p.y, "pool")
	_put(o.x + 10, o.y + 4, "fire trap")
	_put(o.x + 20, o.y + 3, "lawful altar")
