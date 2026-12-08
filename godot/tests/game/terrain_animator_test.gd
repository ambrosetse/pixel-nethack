## Headless test for the terrain animations, fed map cells without a game.
##
##   godot --headless --path godot -s res://tests/game/terrain_animator_test.gd
##
## Exits 0 on pass.
extends SceneTree

const DIR := "user://terrain_animator_test"
const JACKAL_TILE := 20

var map: MapView
var terrain: TerrainAnimator
var failures: PackedStringArray = []
var fountain := -1
var floor_tile := -1
var pool := -1
var hwall := -1
var dark_floor := -1


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(DIR)
	AnimationSettings.settings_path = DIR.path_join("settings.cfg")
	DirAccess.remove_absolute(AnimationSettings.settings_path)
	AnimationSettings.reload()
	Tilesets.settings_path = DIR.path_join("settings.cfg")
	Tilesets.reload_setting()
	map = MapView.new()
	map.tileset = Tilesets.get_tileset("dawnlike")
	root.add_child(map)
	fountain = TerrainAnimator.tile_named("fountain")
	floor_tile = TerrainAnimator.tile_named("floor of a room")
	pool = TerrainAnimator.tile_named("pool")
	hwall = TerrainAnimator.tile_named("main walls horizontal")
	dark_floor = TerrainAnimator.tile_named("dark part of a room")
	_run.call_deferred()


func _run() -> void:
	# After the map's _ready, which makes its layers.
	terrain = TerrainAnimator.new()
	map.add_child(terrain)
	terrain.setup(map)
	# The test moves the clock itself.
	terrain.set_process(false)
	_test_names()
	_test_discovery()
	_test_frame_swap()
	_test_cell_change()
	_test_background()
	_test_map_clear()
	_test_modes()
	_test_nethack_tiles()
	_test_tile_size_switch()
	_test_three_frames()
	_test_torch_spots()
	_test_torches_lit_room()
	_test_torches_dark_room()
	_test_torches_excluded()
	_test_torches_stable()
	_test_torches_lit_run()
	_test_halo_sources()
	_test_lava_shore()
	_test_ambience_modes()
	_test_water_shore()
	await _test_reduced_follows_camera()
	_finish()


# --- helpers --------------------------------------------------------------------

func _draw(cell: Vector2i, tile: int, bg_tile := -1) -> void:
	map.set_glyph(cell.x, cell.y, tile, bg_tile if bg_tile >= 0 else tile)
	terrain.note_cell(cell)


func _reset() -> void:
	AnimationSettings.set_mode("on")
	terrain.advance(0.0)
	map.clear_map()
	map.set_hero(-1, -1)
	terrain.note_cleared()
	terrain.advance(0.0)
	if terrain.frame() % 2 == 1:
		_next_frame()


## Advance to the next frame change.
func _next_frame() -> void:
	terrain.advance(TerrainAnimator.FRAME_SEC)


func _alt(cell: Vector2i, layer: TileMapLayer = null) -> int:
	return (layer if layer else map.foreground_layer()).get_cell_alternative_tile(cell)


func _check(cond: bool, what: String) -> void:
	print(("  ok   " if cond else "  FAIL ") + what)
	if not cond:
		failures.append(what)


# --- tests ------------------------------------------------------------------------

func _test_names() -> void:
	_check(fountain > 0 and floor_tile > 0 and pool > 0, "tile names resolve")
	_check(TerrainAnimator.effect_kind(fountain) == "fountain"
			and TerrainAnimator.effect_kind(pool) == "water"
			and TerrainAnimator.effect_kind(TerrainAnimator.tile_named("molten lava")) == "lava"
			and TerrainAnimator.effect_kind(TerrainAnimator.tile_named("lawful altar")) == "altar"
			and TerrainAnimator.effect_kind(TerrainAnimator.tile_named("sink")) == "sink"
			and TerrainAnimator.effect_kind(TerrainAnimator.tile_named("magic trap")) == "magic"
			and TerrainAnimator.effect_kind(TerrainAnimator.tile_named("fire trap")) == "fire",
			"features have their effects")
	_check(TerrainAnimator.effect_kind(floor_tile) == "" and not TerrainAnimator.is_feature(JACKAL_TILE),
			"plain floor has none, and a creature is not a feature")
	_check(map.tileset.frame_count(fountain) == 2, "DawnLike gives the fountain a second frame")


func _test_discovery() -> void:
	_reset()
	var c := Vector2i(10, 5)
	_draw(c, fountain)
	_check(terrain.framed_count() == 1 and terrain.effect_at(c) == "fountain",
			"a fountain cell is found from the map")
	_check(terrain.effects_drawn(), "and its effect is drawn")
	_draw(Vector2i(12, 5), JACKAL_TILE)
	_check(terrain.framed_count() == 1, "a creature with frames is left to the creature animator")


func _test_frame_swap() -> void:
	_reset()
	var c := Vector2i(10, 5)
	_draw(c, fountain)
	_check(terrain.shown_frame(c) == 0 and _alt(c) == 0, "it starts on frame 0")
	_next_frame()
	var over := terrain.overlay(TerrainAnimator.FOREGROUND)
	var ts := map.tile_size
	_check(terrain.shown_frame(c) == 1 and _alt(c) == TerrainAnimator.HIDE_ALT,
			"frame 1: the cell's own tile is hidden")
	_check(map.foreground_layer().get_cell_atlas_coords(c) == map.tile_coords(fountain),
			"and the cell still holds the fountain tile")
	_check(over.get_cell_source_id(c) == 1
			and over.get_cell_atlas_coords(c) == map.tileset.frame_region(fountain, 1).position / ts,
			"the overlay shows the fountain's own frame 1")
	_next_frame()
	_check(terrain.shown_frame(c) == 0 and _alt(c) == 0 and over.get_cell_source_id(c) < 0,
			"and back to frame 0")


func _test_cell_change() -> void:
	_reset()
	var c := Vector2i(10, 5)
	_draw(c, fountain)
	_next_frame()
	_draw(c, floor_tile)
	var over := terrain.overlay(TerrainAnimator.FOREGROUND)
	_check(terrain.framed_count() == 0 and terrain.effect_at(c) == "" and over.get_cell_source_id(c) < 0,
			"a redrawn cell drops its frames and effect")
	_check(_alt(c) == 0 and map.foreground_layer().get_cell_atlas_coords(c) == map.tile_coords(floor_tile),
			"and shows the new tile")
	_draw(c, fountain)
	_check(terrain.shown_frame(c) == 1 and over.get_cell_source_id(c) == 1,
			"a fountain drawn mid-cycle joins the current frame")


func _test_background() -> void:
	_reset()
	var c := Vector2i(20, 8)
	_draw(c, JACKAL_TILE, fountain)
	var bg := map.background_layer()
	_check(terrain.framed_count() == 1 and terrain.effect_at(c) == "",
			"a fountain under a creature keeps its frames but no effect")
	_next_frame()
	_check(terrain.shown_frame(c, TerrainAnimator.BACKGROUND) == 1
			and _alt(c, bg) == TerrainAnimator.HIDE_ALT
			and terrain.overlay(TerrainAnimator.BACKGROUND).get_cell_source_id(c) == 1,
			"the background layer swaps to frame 1")
	_check(_alt(c) == 0 and map.foreground_layer().get_cell_atlas_coords(c) == map.tile_coords(JACKAL_TILE),
			"and the creature on top is untouched")
	_check(terrain.overlay(TerrainAnimator.BACKGROUND).get_index() < map.foreground_layer().get_index(),
			"the background overlay draws under the foreground")


func _test_map_clear() -> void:
	_reset()
	var c := Vector2i(10, 5)
	_draw(c, fountain)
	_draw(Vector2i(11, 5), pool)
	_next_frame()
	map.clear_map()
	terrain.note_cleared()
	_check(terrain.framed_count() == 0 and terrain.effect_count() == 0, "a cleared map forgets every cell")
	_check(terrain.overlay(TerrainAnimator.FOREGROUND).get_used_cells().is_empty()
			and terrain.overlay(TerrainAnimator.BACKGROUND).get_used_cells().is_empty(),
			"and the overlays are empty")


func _test_modes() -> void:
	_reset()
	var c := Vector2i(10, 5)
	_draw(c, fountain)
	AnimationSettings.set_mode("reduced")
	terrain.advance(0.0)
	_check(not terrain.effects_drawn() and terrain.effect_at(c) == "fountain",
			"reduced: no effects are drawn")
	_next_frame()
	_check(terrain.shown_frame(c) == 1, "reduced: frames still alternate")
	AnimationSettings.set_mode("off")
	terrain.advance(0.0)
	_check(terrain.shown_frame(c) == 0 and _alt(c) == 0
			and terrain.overlay(TerrainAnimator.FOREGROUND).get_used_cells().is_empty(),
			"off: back to frame 0 at once")
	_next_frame()
	_next_frame()
	_next_frame()
	_check(terrain.shown_frame(c) == 0 and not terrain.effects_drawn(), "off: nothing moves")
	_draw(Vector2i(11, 5), fountain)
	_next_frame()
	_check(terrain.shown_frame(Vector2i(11, 5)) == 0, "off: a new fountain stays on frame 0")
	AnimationSettings.set_mode("on")
	terrain.advance(0.0)
	_next_frame()
	_check(terrain.shown_frame(c) == 1 and terrain.effects_drawn(), "on again: everything runs")


func _test_nethack_tiles() -> void:
	_reset()
	var c := Vector2i(10, 5)
	_draw(c, fountain)
	_next_frame()
	map.apply_tileset(Tilesets.get_tileset("nethack"))
	terrain.advance(0.0)
	_check(terrain.framed_count() == 0 and _alt(c) == 0
			and terrain.overlay(TerrainAnimator.FOREGROUND).get_used_cells().is_empty(),
			"NetHack's one-frame tiles: no frames, the cell shows again")
	_check(terrain.effect_at(c) == "fountain" and terrain.effects_drawn(),
			"but the fountain's effect still runs")
	map.apply_tileset(Tilesets.get_tileset("dawnlike"))
	terrain.advance(0.0)
	_check(terrain.framed_count() == 1, "back to DawnLike: the fountain has frames again")


func _test_tile_size_switch() -> void:
	_reset()
	var c := Vector2i(10, 5)
	_draw(c, fountain)
	_next_frame()
	var hd := Tilesets.get_tileset("dawnlike_hd")
	map.apply_tileset(hd)
	terrain.advance(0.0)
	var over := terrain.overlay(TerrainAnimator.FOREGROUND)
	_check(map.tile_size == hd.tile_size and over.tile_set.tile_size == Vector2i(hd.tile_size, hd.tile_size),
			"the overlay follows the tile size")
	_check(map.foreground_layer().get_cell_atlas_coords(c) == map.tile_coords(fountain)
			and terrain.shown_frame(c) == 1
			and over.get_cell_atlas_coords(c) == hd.frame_region(fountain, 1).position / hd.tile_size,
			"the fountain keeps its tile and frame at the new size")
	map.apply_tileset(Tilesets.get_tileset("dawnlike"))
	terrain.advance(0.0)


## A map file whose fountain has three frames and whose sink has two, so
## frames past 1 and their wrap are shown, each tile on its own count.
func _test_three_frames() -> void:
	_reset()
	var size := 16
	var colours := [Color.RED, Color.GREEN, Color.BLUE, Color.YELLOW, Color.CYAN]
	var sheet := Image.create(size * colours.size(), size, false, Image.FORMAT_RGBA8)
	for i in colours.size():
		sheet.fill_rect(Rect2i(i * size, 0, size, size), colours[i])
	sheet.save_png(DIR.path_join("sheet.png"))
	var map_path := DIR.path_join("map.json")
	var f := FileAccess.open(map_path, FileAccess.WRITE)
	f.store_string(JSON.stringify({"tile_size": size, "sheets": ["sheet.png"],
			"tiles": {"fountain": [0, 0, 0], "sink": [0, 3, 0]},
			"frames": {"fountain": [[0, 1, 0], [0, 2, 0]], "sink": [[0, 4, 0]]}}))
	f.close()
	var t := MapTileset.from_map("three", "Test", "", map_path)
	var sink := TerrainAnimator.tile_named("sink")
	_check(t != null and t.frame_count(fountain) == 3 and t.frame_count(sink) == 2,
			"the test map gives the fountain three frames and the sink two")
	if t == null:
		return
	map.apply_tileset(t)
	terrain.advance(0.0)
	var c := Vector2i(10, 5)
	var s := Vector2i(12, 5)
	_draw(c, fountain)
	_draw(s, sink)
	var over := terrain.overlay(TerrainAnimator.FOREGROUND)
	var seen: Array[int] = []
	var all_match := true
	for step in 6:
		var want := posmod(terrain.frame(), 3)
		seen.append(terrain.shown_frame(c))
		if want == 0:
			all_match = all_match and _alt(c) == 0 and over.get_cell_source_id(c) < 0
		else:
			var src := over.tile_set.get_source(over.get_cell_source_id(c)) as TileSetAtlasSource
			var at := over.get_cell_atlas_coords(c)
			all_match = all_match and _alt(c) == TerrainAnimator.HIDE_ALT \
					and over.get_cell_source_id(c) == want \
					and at == t.frame_region(fountain, want).position / size \
					and src.texture == t.frame_texture(fountain, want)
			var px := src.texture.get_image().get_pixelv(at * size)
			all_match = all_match and px.is_equal_approx(colours[want])
		all_match = all_match and terrain.shown_frame(s) == posmod(terrain.frame(), 2)
		_next_frame()
	_check(seen.has(2), "the fountain reaches frame 2")
	_check(all_match, "each frame shows its own picture on its own source, the fountain wrapping at 3 and the sink at 2")
	DirAccess.remove_absolute(DIR.path_join("sheet.png"))
	DirAccess.remove_absolute(map_path)
	map.apply_tileset(Tilesets.get_tileset("dawnlike"))
	terrain.advance(0.0)


# --- ambience ---------------------------------------------------------------------

## The torch spots of row `y` from x `from` to `to`, inclusive.
func _spots(y: int, from: int, to: int) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	for x in range(from, to + 1):
		if TerrainAnimator.torch_spot(Vector2i(x, y)):
			out.append(Vector2i(x, y))
	return out


## A room's top wall on row `y` from `from` to `to`, and its floor below.
func _room_top(y: int, from: int, to: int, floor_below: int) -> void:
	for x in range(from, to + 1):
		_draw(Vector2i(x, y), hwall)
		_draw(Vector2i(x, y + 1), floor_below)


func _torch_set() -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	for y in MapView.MAP_ROWS:
		for x in MapView.MAP_COLUMNS:
			if terrain.torch_at(Vector2i(x, y)):
				out.append(Vector2i(x, y))
	return out


func _test_torch_spots() -> void:
	var row := _spots(3, 1, 79)
	var spaced := row.size() >= 14
	for i in range(1, row.size()):
		spaced = spaced and row[i].x - row[i - 1].x == TerrainAnimator.TORCH_SPACING
	_check(spaced, "torch spots: one every %d cells along a row" % TerrainAnimator.TORCH_SPACING)
	var shifted := false
	for y in range(1, 20):
		shifted = shifted or _spots(y, 1, 5) != _spots(3, 1, 5)
	_check(shifted, "and the rows are not all in step")


func _test_torches_lit_room() -> void:
	_reset()
	map.set_hero(60, 18)
	_room_top(3, 10, 30, floor_tile)
	var want := _spots(3, 10, 30)
	_check(not want.is_empty() and _torch_set() == want,
			"a lit room's top wall gets a torch on each of its spots (%d)" % want.size())
	var none_close := true
	var got := _torch_set()
	for i in got.size():
		for j in range(i + 1, got.size()):
			if got[i].y == got[j].y and absi(got[i].x - got[j].x) <= 3:
				none_close = false
	_check(none_close, "no two torches within 3 cells on a row")
	_check(terrain.halo_sources().get(want[0], "") == "torch", "a torch is a light source")
	# Bottom wall: the floor is above it, not below.
	_reset()
	map.set_hero(60, 18)
	for x in range(10, 31):
		_draw(Vector2i(x, 8), floor_tile)
		_draw(Vector2i(x, 9), hwall)
	_check(terrain.torch_count() == 0, "a bottom wall, floor above it, gets none")


func _test_torches_dark_room() -> void:
	_reset()
	map.set_hero(60, 18)
	_room_top(3, 10, 30, dark_floor)
	_check(terrain.torch_count() == 0, "a dark room's top wall gets none")
	# The hero walks along under the wall of a dark room: the floor next to
	# the hero shows as lit floor, and as dark floor once the hero moves on.
	_reset()
	for x in range(10, 31):
		_draw(Vector2i(x, 3), hwall)
		_draw(Vector2i(x, 4), dark_floor)
	for x in range(11, 30):
		map.set_hero(x, 4)
		terrain.advance(0.0)
		for dx in [-1, 0, 1]:
			_draw(Vector2i(x + dx, 4), floor_tile)
		_draw(Vector2i(x - 2, 4), dark_floor)
	_check(terrain.torch_count() == 0, "the floor lit next to the hero in a dark room lights none")


func _test_torches_excluded() -> void:
	_reset()
	map.set_hero(60, 18)
	var spot := _spots(3, 10, 30)[0]
	for x in range(spot.x - 4, spot.x + 5):
		_draw(Vector2i(x, 4), floor_tile)
	for tile_name in ["horizontal closed door", "horizontal open door", "no door", "main walls tlcorn",
			"main walls trcorn", "main walls tdwall", "main walls tuwall", "main walls cross wall",
			"main walls vertical"]:
		_draw(spot, TerrainAnimator.tile_named(tile_name))
		_draw(spot + Vector2i.DOWN, floor_tile)
		_check(not terrain.torch_at(spot), "no torch on a %s" % tile_name)
	_draw(spot, hwall)
	_check(terrain.torch_at(spot), "the same spot as a horizontal wall gets one")
	_draw(spot, TerrainAnimator.tile_named("horizontal open door"))
	_check(not terrain.torch_at(spot), "and loses it when it becomes a door")
	_draw(spot, TerrainAnimator.tile_named("mines walls horizontal"))
	_check(terrain.torch_at(spot), "any wall style's horizontal wall takes a torch (the mines')")
	var off_spot := spot + Vector2i.RIGHT
	_draw(off_spot, hwall)
	_draw(off_spot + Vector2i.DOWN, floor_tile)
	_check(not terrain.torch_at(off_spot), "a wall between spots gets none")


func _test_torches_stable() -> void:
	_reset()
	map.set_hero(60, 18)
	_room_top(3, 10, 30, floor_tile)
	_room_top(12, 40, 70, floor_tile)
	var first := _torch_set()
	# Redrawn in another order: floor first, right to left.
	map.clear_map()
	terrain.note_cleared()
	for x in range(70, 39, -1):
		_draw(Vector2i(x, 13), floor_tile)
		_draw(Vector2i(x, 12), hwall)
	for x in range(30, 9, -1):
		_draw(Vector2i(x, 4), floor_tile)
		_draw(Vector2i(x, 3), hwall)
	_check(not first.is_empty() and _torch_set() == first, "the map redrawn in another order: the same torches")
	terrain.rescan()
	_check(_torch_set() == first, "a rescan: the same torches")
	map.apply_tileset(Tilesets.get_tileset("nethack_hd"))
	terrain.advance(0.0)
	_check(_torch_set() == first, "another tileset: the same torches")
	map.apply_tileset(Tilesets.get_tileset("dawnlike"))
	terrain.advance(0.0)
	# The hero walks under a torch, a creature over the floor below.
	var spot: Vector2i = first[0]
	map.set_hero(spot.x, spot.y + 1)
	_draw(spot + Vector2i.DOWN, JACKAL_TILE, floor_tile)
	terrain.advance(0.0)
	map.set_hero(spot.x + 1, spot.y + 1)
	_draw(spot + Vector2i.DOWN, floor_tile)
	terrain.advance(0.0)
	_check(_torch_set() == first, "the hero walking under a torch: the same torches")
	# The hero leaves; the floor is remembered as dark.
	map.set_hero(60, 18)
	terrain.advance(0.0)
	for x in range(10, 31):
		_draw(Vector2i(x, 4), dark_floor)
	_check(_torch_set() == first, "the room remembered dark once the hero leaves: they stay")
	map.apply_tileset(Tilesets.get_tileset("dcss"))
	terrain.advance(0.0)
	_check(_torch_set() == first, "and a tileset switch with the room remembered dark keeps them")
	map.apply_tileset(Tilesets.get_tileset("dawnlike"))
	terrain.advance(0.0)
	_check(_torch_set() == first, "and switching back too")


## The hero's cell from MapView can lag the map (it comes after the cells),
## so the dark-room rule must not depend on it.
func _test_torches_lit_run() -> void:
	_reset()
	var spot := _spots(3, 10, 30)[1]
	map.set_hero(70, 18)
	for x in range(spot.x - 6, spot.x + 7):
		_draw(Vector2i(x, 3), hwall)
		_draw(Vector2i(x, 4), dark_floor)
	# The hero arrives under the wall; the map still says the hero is far off.
	for dx in range(-1, 2):
		for dy in range(0, 3):
			_draw(Vector2i(spot.x + dx, 4 + dy), floor_tile)
	_check(not terrain.torch_at(spot), "a dark room lit 3 cells round a hero the map has not placed yet: none")
	_draw(Vector2i(spot.x + 2, 4), floor_tile)
	_check(not terrain.torch_at(spot), "4 lit while the hero steps: none")
	_draw(Vector2i(spot.x - 2, 4), floor_tile)
	_check(terrain.torch_at(spot), "a lit stretch of %d lights it" % TerrainAnimator.TORCH_RUN)
	# Near a room's corner the stretch runs one way only.
	_reset()
	var corner := spot.x
	for x in range(corner, corner + 5):
		_draw(Vector2i(x, 3), hwall)
		_draw(Vector2i(x, 4), floor_tile)
	_draw(Vector2i(corner - 1, 4), TerrainAnimator.tile_named("main walls vertical"))
	_check(terrain.torch_at(spot), "a spot beside the room's side wall, the floor lit to the right: lit")


func _test_halo_sources() -> void:
	_reset()
	var cells := {
		Vector2i(5, 15): "molten lava", Vector2i(7, 15): "wall of lava", Vector2i(9, 15): "fire trap",
		Vector2i(11, 15): "chaotic altar", Vector2i(13, 15): "explosion fiery middle center",
		Vector2i(15, 15): "fountain", Vector2i(17, 15): "pool", Vector2i(19, 15): "magic trap",
	}
	for c: Vector2i in cells:
		_draw(c + Vector2i.DOWN, floor_tile)
		_draw(c, TerrainAnimator.tile_named(cells[c]))
	var src := terrain.halo_sources()
	_check(src.get(Vector2i(5, 15)) == "lava" and src.get(Vector2i(7, 15)) == "lava"
			and src.get(Vector2i(9, 15)) == "fire" and src.get(Vector2i(11, 15)) == "altar"
			and src.get(Vector2i(13, 15)) == "blast",
			"halos: lava, wall of lava, fire trap, altar and a fire explosion")
	_check(not src.has(Vector2i(15, 15)) and not src.has(Vector2i(17, 15)) and not src.has(Vector2i(19, 15)),
			"and none on a fountain, water or a magic trap")
	_check(TerrainAnimator.effect_kind(TerrainAnimator.tile_named("explosion frosty middle center")) == "",
			"a frost explosion is not a light")
	var capped := true
	var moved := false
	var before := terrain.halo_strength(Vector2i(9, 15))
	for step in 30:
		terrain.advance(0.037)
		for c: Vector2i in src:
			var a := terrain.halo_strength(c)
			capped = capped and a > 0.0 and a <= TerrainAnimator.HALO_MAX + 0.0001
		moved = moved or not is_equal_approx(terrain.halo_strength(Vector2i(9, 15)), before)
	_check(capped, "every halo stays at or under HALO_MAX (%.2f)" % TerrainAnimator.HALO_MAX)
	_check(moved, "on: the halos flicker")
	_draw(Vector2i(5, 15), floor_tile)
	_check(not terrain.halo_sources().has(Vector2i(5, 15)), "a redrawn cell drops its halo")


func _test_lava_shore() -> void:
	_reset()
	for x in range(20, 25):
		for y in range(5, 10):
			_draw(Vector2i(x, y), TerrainAnimator.tile_named("molten lava"))
	for x in range(19, 26):
		_draw(Vector2i(x, 4), floor_tile)
		_draw(Vector2i(x, 10), floor_tile)
	var src := terrain.halo_sources()
	_check(src.has(Vector2i(22, 5)) and src.has(Vector2i(22, 9)) and not src.has(Vector2i(22, 7)),
			"lava lights from its shore, not from the middle of the pool")
	_check(not src.has(Vector2i(20, 7)) and terrain.halo_strength(Vector2i(22, 7)) == 0.0,
			"and not from a side that meets nothing seen")
	_check(terrain.halo_strength(Vector2i(22, 5)) >= 0.25 and terrain.halo_strength(Vector2i(22, 5)) <= TerrainAnimator.HALO_MAX,
			"a shore cell glows clearly, within the cap")


func _test_ambience_modes() -> void:
	_reset()
	map.set_hero(60, 18)
	_room_top(3, 10, 30, floor_tile)
	var trap := Vector2i(20, 6)
	_draw(trap, TerrainAnimator.tile_named("fire trap"))
	var torch: Vector2i = _torch_set()[0]
	var flames := {}
	for step in 10:
		terrain.advance(0.043)
		flames[snappedf(terrain.torch_flame(torch), 0.0001)] = true
	_check(terrain.halos_drawn() and terrain.effects_drawn() and flames.size() > 1,
			"on: torches, halos and effects drawn, the flame flickering")
	AnimationSettings.set_mode("reduced")
	terrain.advance(0.0)
	var flame := terrain.torch_flame(torch)
	var halo := terrain.halo_strength(trap)
	var still := true
	for step in 10:
		terrain.advance(0.043)
		still = still and terrain.torch_flame(torch) == flame and terrain.halo_strength(trap) == halo
	_check(terrain.halos_drawn() and terrain.torch_count() > 0 and not terrain.effects_drawn(),
			"reduced: torches and halos drawn, no moving effects")
	_check(still and flame > 0.0 and halo > 0.0, "reduced: torch flames and halos hold still")
	AnimationSettings.set_mode("off")
	terrain.advance(0.0)
	_check(not terrain.halos_drawn() and not terrain.effects_drawn()
			and terrain.torch_flame(torch) == 0.0 and terrain.halo_strength(trap) == 0.0,
			"off: no torch, halo or effect drawn")
	AnimationSettings.set_mode("on")
	terrain.advance(0.0)
	_check(terrain.torch_at(torch) and terrain.halos_drawn(), "on again: the torches are back")


## In `reduced` nothing moves, so the drawing is redone when the camera
## shows other cells, or torches and halos scrolled in would be missing.
func _test_reduced_follows_camera() -> void:
	_reset()
	_room_top(3, 10, 30, floor_tile)
	AnimationSettings.set_mode("reduced")
	terrain.advance(0.0)
	await process_frame
	await process_frame
	var before := terrain.drawn_view()
	map.position -= Vector2(20, 0) * map.tile_size
	terrain.advance(0.016)
	await process_frame
	await process_frame
	_check(before != Rect2i() and terrain.drawn_view() != before
			and terrain.drawn_view() == terrain.visible_cells(),
			"reduced: a camera move redraws the torches and halos for the cells now in view")
	map.position = Vector2.ZERO
	AnimationSettings.set_mode("on")
	terrain.advance(0.0)


func _test_water_shore() -> void:
	_reset()
	var a := Vector2i(10, 12)
	var b := Vector2i(11, 12)
	_draw(a, pool)
	_draw(b, pool)
	_draw(Vector2i(9, 12), floor_tile)
	_draw(Vector2i(10, 11), floor_tile)
	var sides := terrain.shore_sides(a)
	_check(sides.size() == 2 and sides.has(Vector2i.LEFT) and sides.has(Vector2i.UP),
			"water shimmers on the sides that meet land")
	_check(terrain.shore_sides(b).is_empty(), "but not beside water or an unseen cell")


func _finish() -> void:
	DirAccess.remove_absolute(AnimationSettings.settings_path)
	DirAccess.remove_absolute(DIR)
	if failures.is_empty():
		print("TERRAIN ANIMATOR TEST PASSED")
		quit(0)
	else:
		print("TERRAIN ANIMATOR TEST FAILED: ", ", ".join(failures))
		quit(1)
