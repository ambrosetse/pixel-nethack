## Screenshots of monsters on the map, for reviewing the art: a lit room
## crowded with early monsters, and a stretch of the Gnomish Mines with gnomes
## and dwarves, drawn by MapView and TerrainAnimator at 1x and 2x. Needs a
## display (it renders), so it is not one of the headless tests:
##
##   godot --path godot --resolution 1280x720 -s res://tests/game/monster_screenshots.gd -- <out dir> [<label> [<map.json>]]
##
## Writes <label>-crowd-1x.png, <label>-crowd-2x.png, <label>-mines-1x.png and
## <label>-mines-2x.png to <out dir>. The map.json defaults to the Lantern
## set's; give another (an older Lantern, say) to compare.
extends SceneTree

const DIR := "user://monster_screenshots"
## The scene's cells.
const SCENE := Vector2i(24, 11)
const ROOM := Rect2i(1, 1, 22, 9)
const CROWD := {
	Vector2i(3, 3): "newt,male", Vector2i(5, 3): "jackal,male", Vector2i(7, 3): "sewer rat,male",
	Vector2i(9, 3): "grid bug,male", Vector2i(11, 3): "kobold,male", Vector2i(13, 3): "giant ant,male",
	Vector2i(15, 3): "killer bee,male", Vector2i(17, 3): "floating eye,male", Vector2i(19, 3): "acid blob,male",
	Vector2i(3, 5): "little dog,male", Vector2i(5, 5): "kitten,male", Vector2i(7, 5): "pony,male",
	Vector2i(9, 5): "hobbit,male", Vector2i(13, 5): "goblin,male", Vector2i(15, 5): "hill orc,male",
	Vector2i(17, 5): "yellow light,male", Vector2i(19, 5): "lichen,male",
	Vector2i(3, 7): "garter snake,male", Vector2i(5, 7): "bat,male", Vector2i(7, 7): "homunculus,male",
	Vector2i(9, 7): "imp,male", Vector2i(11, 7): "leprechaun,male", Vector2i(13, 7): "large kobold,male",
	Vector2i(15, 7): "werejackal,male", Vector2i(17, 7): "giant beetle,male", Vector2i(19, 7): "red mold,male",
}
## The Mines: open cave floor inside mine walls, rows of [first x, last x].
const CAVE := {1: [3, 9], 2: [2, 12], 3: [2, 15], 4: [3, 20], 5: [4, 21], 6: [3, 21], 7: [2, 17], 8: [3, 12],
	9: [5, 9]}
const MINERS := {
	Vector2i(4, 3): "gnome,male", Vector2i(7, 2): "gnome,female", Vector2i(10, 3): "gnome leader,male",
	Vector2i(6, 5): "dwarf,male", Vector2i(9, 6): "dwarf,female", Vector2i(13, 4): "gnome lord,male",
	Vector2i(16, 5): "gnome ruler,male", Vector2i(19, 5): "dwarf,male", Vector2i(12, 7): "hill orc,male",
	Vector2i(5, 8): "gnome,male", Vector2i(15, 7): "hobbit,male", Vector2i(8, 8): "dwarf leader,male",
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
		push_error("monster_screenshots: cannot load %s" % map_json)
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
	var view := root.get_visible_rect().size
	for scene in ["crowd", "mines"]:
		if scene == "crowd":
			_draw_crowd()
		else:
			_draw_mines()
		for zoom: int in [1, 2]:
			var size: Vector2 = Vector2(SCENE * map.tile_size) * zoom
			map.scale = Vector2(zoom, zoom)
			map.position = ((view - size) / 2).floor()
			await create_timer(0.5).timeout
			await _frames()
			await RenderingServer.frame_post_draw
			var path := out_dir.path_join("%s-%s-%dx.png" % [label, scene, zoom])
			root.get_texture().get_image().save_png(path)
			print("wrote ", path)
	DirAccess.remove_absolute(AnimationSettings.settings_path)
	DirAccess.remove_absolute(DIR)
	quit(0)


func _put(x: int, y: int, tile_name: String, bg_name := "") -> void:
	var tile := TerrainAnimator.tile_named(tile_name)
	map.set_glyph(x, y, tile, TerrainAnimator.tile_named(bg_name) if bg_name != "" else tile)
	terrain.note_cell(Vector2i(x, y))


func _draw_crowd() -> void:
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
	for cell: Vector2i in CROWD:
		_put(cell.x, cell.y, CROWD[cell], "floor of a room")
	map.set_hero(11, 5)


func _open(x: int, y: int) -> bool:
	return CAVE.has(y) and x >= CAVE[y][0] and x <= CAVE[y][1]


func _draw_mines() -> void:
	map.clear_map()
	terrain.note_cleared()
	for y in SCENE.y:
		for x in SCENE.x:
			if _open(x, y):
				_put(x, y, "floor of a room")
				continue
			var near := false
			for d: Vector2i in [Vector2i(-1, 0), Vector2i(1, 0), Vector2i(0, -1), Vector2i(0, 1),
					Vector2i(-1, -1), Vector2i(1, -1), Vector2i(-1, 1), Vector2i(1, 1)]:
				near = near or _open(x + d.x, y + d.y)
			if near:
				var vertical := _open(x - 1, y) or _open(x + 1, y)
				_put(x, y, "mines walls vertical" if vertical else "mines walls horizontal")
	for cell: Vector2i in MINERS:
		_put(cell.x, cell.y, MINERS[cell], "floor of a room")
	map.set_hero(11, 5)
