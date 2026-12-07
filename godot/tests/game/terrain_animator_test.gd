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
	_finish()


# --- helpers --------------------------------------------------------------------

func _draw(cell: Vector2i, tile: int, bg_tile := -1) -> void:
	map.set_glyph(cell.x, cell.y, tile, bg_tile if bg_tile >= 0 else tile)
	terrain.note_cell(cell)


func _reset() -> void:
	AnimationSettings.set_mode("on")
	terrain.advance(0.0)
	map.clear_map()
	terrain.note_cleared()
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


func _finish() -> void:
	DirAccess.remove_absolute(AnimationSettings.settings_path)
	DirAccess.remove_absolute(DIR)
	if failures.is_empty():
		print("TERRAIN ANIMATOR TEST PASSED")
		quit(0)
	else:
		print("TERRAIN ANIMATOR TEST FAILED: ", ", ".join(failures))
		quit(1)
