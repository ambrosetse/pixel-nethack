## Screenshots of objects on the map, for reviewing the art: a shop full of
## wares with its shopkeeper at the door, and beside it a room with a floor
## of loot and a hero standing in it, drawn by MapView and TerrainAnimator
## at 1x and 2x. Needs a display (it renders), so it is not one of the
## headless tests:
##
##   godot --path godot --resolution 1680x760 -s res://tests/game/item_screenshots.gd -- <out dir> [<label> [<map.json>]]
##
## Writes <label>-1x.png and <label>-2x.png to <out dir>. The map.json
## defaults to the Lantern set's; give another (an older Lantern, say) to
## compare. A label ending in "-anim" plays the animation instead and writes
## <label>-NN.png, FRAMES 1x frames FRAME_MS apart, for an animated capture.
extends SceneTree

const DIR := "user://item_screenshots"
const SHOP := Rect2i(1, 1, 11, 9)
const LOOT := Rect2i(14, 1, 10, 9)
const SCENE := Vector2i(25, 11)
const FRAMES := 40
const FRAME_MS := 100
## The shop's wares, row by row inside its walls.
const WARES := [
	["long sword", "short sword", "dagger", "two-handed sword", "axe", "mace", "spear", "bow", "arrow"],
	["plate mail", "chain mail", "ring mail", "leather armor", "studded leather armor", "chest", "large box",
		"bag / sack", "brass lantern"],
	["ruby / gain ability", "pink / restore ability", "milky / gain level", "bubbly / monster detection",
		"sky blue / hallucination", "golden / polymorph", "swirly / enlightenment", "orange / confusion",
		"clear / water"],
	["wooden / adornment", "ruby / conflict", "diamond / warning", "oak / nothing",
		"glass / light", "jeweled", "circular / amulet of ESP", "ZELGO MER / enchant armor",
		"unlabeled / blank paper"],
	["food ration", "cram ration", "apple", "orange", "melon", "egg", "tin", "carrot", "fortune cookie"],
]
## The loot room: a scatter of the same few things, so the variants show.
const LOOT_ITEMS := [
	"gold piece", "red / ruby", "blue / sapphire", "white / diamond", "green / emerald", "apple",
	"food ration", "long sword", "dagger", "ruby / gain ability", "oak / nothing", "wooden / adornment",
	"gray / luckstone", "rock", "arrow", "gold piece", "yellow / citrine", "violet / amethyst",
]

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
	var animated := label.ends_with("-anim")
	AnimationSettings.set_mode("on" if animated else "off")
	var tiles := MapTileset.from_map("lantern", "Lantern", "", map_json)
	if tiles == null:
		push_error("item_screenshots: cannot load %s" % map_json)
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
	if animated:
		await _capture(out_dir, label, view)
		DirAccess.remove_absolute(AnimationSettings.settings_path)
		DirAccess.remove_absolute(DIR)
		quit(0)
		return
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


func _capture(out_dir: String, label: String, view: Vector2) -> void:
	map.scale = Vector2.ONE
	map.position = ((view - Vector2(SCENE * map.tile_size)) / 2).floor()
	await create_timer(0.5).timeout
	for i in FRAMES:
		await create_timer(FRAME_MS / 1000.0).timeout
		await RenderingServer.frame_post_draw
		var path := out_dir.path_join("%s-%02d.png" % [label, i])
		root.get_texture().get_image().save_png(path)
	print("wrote %d frames to %s" % [FRAMES, out_dir])


func _tile(tile_name: String) -> int:
	return TerrainAnimator.tile_named(tile_name)


func _put(x: int, y: int, tile_name: String, bg_name := "") -> void:
	var tile := _tile(tile_name)
	if tile < 0:
		push_error("item_screenshots: no tile %s" % tile_name)
		return
	map.set_glyph(x, y, tile, _tile(bg_name) if bg_name != "" else tile)
	terrain.note_cell(Vector2i(x, y))


func _room(r: Rect2i) -> void:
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


func _draw() -> void:
	map.clear_map()
	terrain.note_cleared()
	_room(SHOP)
	_room(LOOT)
	for y in WARES.size():
		var row: Array = WARES[y]
		for x in row.size():
			_put(SHOP.position.x + 1 + x, SHOP.position.y + 1 + y, row[x], "floor of a room")
	_put(SHOP.end.x - 1, 7, "vertical open door")
	_put(SHOP.end.x - 2, 7, "shopkeeper,male", "floor of a room")
	_put(SHOP.end.x, 7, "corridor")
	_put(SHOP.end.x + 1, 7, "corridor")
	_put(LOOT.position.x, 7, "vertical open door")
	var n := 0
	for y in range(LOOT.position.y + 1, LOOT.end.y - 1):
		for x in range(LOOT.position.x + 1, LOOT.end.x - 1):
			# a scatter: about half the floor, by a fixed pattern
			if (x * 7 + y * 5) % 3 != 0:
				continue
			_put(x, y, LOOT_ITEMS[n % LOOT_ITEMS.size()], "floor of a room")
			n += 1
	_put(LOOT.position.x + 4, LOOT.position.y + 4, "valkyrie,female", "floor of a room")
	map.set_hero(LOOT.position.x + 4, LOOT.position.y + 4)
