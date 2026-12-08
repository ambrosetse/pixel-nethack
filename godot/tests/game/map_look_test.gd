## Headless test for how the map draws a tileset's own look: per-cell tile
## variants, soft shadows and crisp zoom for a 32 px set. Uses the small
## fixture map files in res://tests/tiles/fixtures/, not a real tileset.
##
##   godot --headless --path godot -s res://tests/game/map_look_test.gd
##
## Exits 0 on pass.
extends SceneTree

const DIR := "user://map_look_test"
const FIXTURES := "res://tests/tiles/fixtures/"
const JACKAL_TILE := 20
const LEVEL := "The Dungeons of Doom/1"
## MapView.cell_hash((5, 7), LEVEL) and ((0, 0), ""), worked out by hand
## from the algorithm, so a change to it, or a platform that hashes
## differently, fails here.
const HASH_5_7 := 2757933631
const HASH_EMPTY := 414626237

var failures: PackedStringArray = []
var with_look: MapTileset
var plain: MapTileset
var map: MapView
var floor_tile := -1
var hwall := -1
var corridor := -1
var fountain := -1


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(DIR)
	AnimationSettings.settings_path = DIR.path_join("settings.cfg")
	DirAccess.remove_absolute(AnimationSettings.settings_path)
	AnimationSettings.reload()
	Tilesets.settings_path = DIR.path_join("settings.cfg")
	Tilesets.reload_setting()
	floor_tile = TerrainAnimator.tile_named("floor of a room")
	hwall = TerrainAnimator.tile_named("main walls horizontal")
	corridor = TerrainAnimator.tile_named("corridor")
	fountain = TerrainAnimator.tile_named("fountain")
	with_look = MapTileset.from_map("look", "Look", "", FIXTURES + "variants.json")
	plain = MapTileset.from_map("plain", "Plain", "", FIXTURES + "plain.json")
	map = MapView.new()
	map.tileset = with_look
	root.add_child(map)
	_run.call_deferred()


func _run() -> void:
	_test_tileset()
	_test_hash()
	_test_variants()
	_test_switches()
	_test_plain()
	await _test_shadows()
	await _test_crisp_zoom()
	if failures.is_empty():
		print("MAP LOOK TEST PASSED")
		quit(0)
	else:
		print("MAP LOOK TEST FAILED:")
		for f in failures:
			print("  - ", f)
		quit(1)


func _check(ok: bool, what: String) -> void:
	print("  %s %s" % ["ok  " if ok else "FAIL", what])
	if not ok:
		failures.append(what)


func _frames(n := 3) -> void:
	for i in n:
		await process_frame


## The picture at `region` of `tileset`'s texture, as an image.
func _picture(tileset: MapTileset, region: Rect2i) -> Image:
	return tileset.texture.get_image().get_region(region)


# --- the map file -----------------------------------------------------------

func _test_tileset() -> void:
	print("== variants and shadows in map.json")
	_check(with_look != null and plain != null, "both fixture map files load")
	_check(with_look.variant_count(floor_tile) == 3, "room floor has the 3 variants the map gives")
	_check(with_look.variant_count(hwall) == 0, "a tile with no variants has none")
	_check(with_look.has_variants() and not plain.has_variants(), "only the map with \"variants\" has any")
	_check(with_look.shadows and not plain.shadows, "\"shadows\": true is read; absent gives none")
	var sheet := Image.load_from_file(ProjectSettings.globalize_path(FIXTURES + "sheet.png"))
	sheet.convert(Image.FORMAT_RGBA8)
	var same := true
	for v in 4:
		var want := sheet.get_region(Rect2i(v * 32, 0, 32, 32))
		var got := _picture(with_look, with_look.variant_region(floor_tile, v))
		same = same and got.get_data() == want.get_data()
	_check(same, "variant 0 is the tiles entry and 1-3 the variants' cells")
	var ok := true
	for v in 4:
		var at := with_look.variant_region(floor_tile, v).position / 32
		ok = ok and with_look.tile_at_coords(at) == floor_tile
	_check(ok, "every variant's atlas coordinates read back as the tile")
	_check(with_look.tile_at_coords(Vector2i(0, 9999)) == -1, "coordinates past every slot are no tile")
	_check(Rect2i(with_look.tile_texture(floor_tile).region) == with_look.region(floor_tile),
			"an icon outside the map is always variant 0")
	_check(with_look.variant_region(floor_tile, 9) == with_look.region(floor_tile),
			"an out-of-range variant is the tile's own picture")


# --- the hash ---------------------------------------------------------------

func _test_hash() -> void:
	print("== the cell hash")
	_check(MapView.cell_hash(Vector2i(5, 7), LEVEL) == HASH_5_7
			and MapView.cell_hash(Vector2i.ZERO, "") == HASH_EMPTY,
			"cell_hash gives the values worked out by hand")
	_check(MapView.cell_hash(Vector2i(5, 7), LEVEL) == MapView.cell_hash(Vector2i(5, 7), LEVEL),
			"the same cell and level hash the same")
	_check(MapView.cell_hash(Vector2i(5, 7), LEVEL) != MapView.cell_hash(Vector2i(5, 7), "Gnomish Mines/3"),
			"another level hashes differently")


# --- variants on the map ------------------------------------------------------

## {cell: atlas coords} of the foreground layer over the 20x20 test area.
func _area() -> Dictionary:
	var out := {}
	for y in 20:
		for x in range(1, 21):
			out[Vector2i(x, y)] = map.foreground_layer().get_cell_atlas_coords(Vector2i(x, y))
	return out


func _fill_floor() -> void:
	map.clear_map()
	for y in 20:
		for x in range(1, 21):
			map.set_glyph(x, y, floor_tile, floor_tile)


func _test_variants() -> void:
	print("== variants on the map")
	map.set_level(LEVEL)
	_fill_floor()
	var first := _area()
	var seen := {}
	var reads_back := true
	var follows_hash := true
	for cell: Vector2i in first:
		var v := map.variant_at(cell, floor_tile)
		seen[v] = int(seen.get(v, 0)) + 1
		reads_back = reads_back and map.tile_at(cell) == floor_tile
		follows_hash = follows_hash and v == MapView.cell_hash(cell, LEVEL) % 4 \
				and first[cell] == with_look.variant_region(floor_tile, v).position / 32
	_check(seen.size() >= 3, "a 20x20 floor shows at least 3 of its 4 pictures %s" % [seen])
	var most := 0
	for v in seen:
		most = maxi(most, seen[v])
	_check(most < 200, "no one picture covers half the floor")
	_check(follows_hash, "each cell shows variant cell_hash(cell, level) mod 4")
	_check(reads_back, "tile_at() reads every variant cell back as room floor")
	_fill_floor()
	_check(_area() == first, "drawing the same cells again gives the same pictures")
	map.set_level("Gnomish Mines/3")
	var other := _area()
	_check(other != first, "another level picks other pictures")
	map.set_level(LEVEL)
	_check(_area() == first, "coming back to the level gives the first pictures again")
	map.set_glyph(30, 5, fountain, fountain)
	_check(map.foreground_layer().get_cell_atlas_coords(Vector2i(30, 5)) == map.tile_coords(fountain)
			and map.variant_at(Vector2i(30, 5), fountain) == 0,
			"an animated tile ignores its variants")
	map.set_glyph(31, 5, hwall, hwall)
	_check(map.foreground_layer().get_cell_atlas_coords(Vector2i(31, 5)) == map.tile_coords(hwall),
			"a tile with no variants draws as before")


func _test_switches() -> void:
	print("== variants across tileset switches")
	map.apply_tileset(with_look)
	var first := _area()
	map.apply_tileset(plain)
	var plain_ok := true
	for cell: Vector2i in first:
		plain_ok = plain_ok and map.foreground_layer().get_cell_atlas_coords(cell) == map.tile_coords(floor_tile)
	_check(plain_ok, "a set without variants shows every floor cell's own picture")
	map.apply_tileset(with_look)
	_check(_area() == first, "switching back gives every cell its picture again")
	map.apply_tileset(Tilesets.get_tileset("dawnlike"))
	_check(map.tile_at(Vector2i(4, 4)) == floor_tile, "a set of another size keeps the cell's tile")
	map.apply_tileset(with_look)
	_check(_area() == first, "and so does a round trip through another tile size")


# --- a set without the keys ---------------------------------------------------

func _test_plain() -> void:
	print("== a set without variants or shadows")
	map.apply_tileset(plain)
	map.clear_map()
	var tiles := [floor_tile, hwall, corridor, fountain, JACKAL_TILE]
	var same := true
	for i in tiles.size():
		map.set_glyph(2 + i, 2, tiles[i], floor_tile)
		same = same and map.foreground_layer().get_cell_atlas_coords(Vector2i(2 + i, 2)) == map.tile_coords(tiles[i])
	_check(same, "every cell is the tile's own atlas cell, as before")
	_check(not map.shadows().enabled(), "no shadows")


# --- shadows ----------------------------------------------------------------

func _test_shadows() -> void:
	print("== shadows")
	map.apply_tileset(with_look)
	map.clear_map()
	# A wall row with room floor below, one cell holding a jackal; a
	# corridor below a wall; floor below floor; floor with nothing above.
	for x in range(1, 7):
		map.set_glyph(x, 2, hwall, hwall)
		map.set_glyph(x, 3, floor_tile, floor_tile)
	map.set_glyph(3, 3, JACKAL_TILE, floor_tile)
	map.set_glyph(8, 2, hwall, hwall)
	map.set_glyph(8, 3, corridor, corridor)
	map.set_glyph(10, 2, floor_tile, floor_tile)
	map.set_glyph(10, 3, floor_tile, floor_tile)
	map.set_glyph(12, 6, floor_tile, floor_tile)
	map.set_glyph(1, 6, hwall, hwall)
	var shadows := map.shadows()
	var bands := {}
	for cell in shadows.band_cells():
		bands[cell] = true
	var want := {Vector2i(8, 3): true}
	for x in range(1, 7):
		want[Vector2i(x, 3)] = true
	_check(bands == want, "bands only on floor and corridor right below a wall %s" % [bands.keys()])
	_check(not shadows.has_band(Vector2i(1, 2)), "never on the wall itself")
	_check(shadows.has_mark(Vector2i(3, 3)) and shadows.mark_count() == 1,
			"one ellipse, under the jackal")
	map.set_glyph(3, 3, floor_tile, floor_tile)
	_check(shadows.mark_count() == 0 and shadows.has_band(Vector2i(3, 3)),
			"the jackal gone, its ellipse goes and the band stays")
	map.set_glyph(4, 2, floor_tile, floor_tile)
	_check(not shadows.has_band(Vector2i(4, 3)), "a wall redrawn as floor drops the band below it")
	await _frames()
	_check(shadows.visible and shadows.over.visible and shadows.drawn_view().has_point(Vector2i(8, 3)),
			"the shadow layers draw, over the cells in view")
	var names := []
	for c in map.get_children():
		names.append(c.name)
	_check(names.find("Background") < names.find("Shadows") and names.find("Shadows") < names.find("Foreground")
			and names.find("Foreground") < names.find("ShadowsOver"),
			"shadows sit above the floor layer and below the creatures' %s" % [names])
	# A creature mid-step: MapAnimator's sprite stands in for its cell, and
	# its ellipse moves to the sprite's point on the ground, under any hop.
	map.set_glyph(5, 3, JACKAL_TILE, floor_tile)
	var animator := MapAnimator.new()
	map.add_child(animator)
	var sprite := Sprite2D.new()
	animator.add_child(sprite)
	sprite.position = map.cell_center(Vector2i(4, 3)) + Vector2(0, -6)
	sprite.set_meta("ground", map.cell_center(Vector2i(4, 3)))
	animator._stand_ins[Vector2i(5, 3)] = sprite
	var moving := shadows._moving_cells()
	_check(moving.has(Vector2i(5, 3)) and (moving[Vector2i(5, 3)] as Sprite2D).get_meta("ground")
			== map.cell_center(Vector2i(4, 3)),
			"a walking creature's ellipse follows its sprite, on the ground")
	animator._stand_ins.clear()
	animator.queue_free()
	map.apply_tileset(plain)
	await _frames()
	_check(not shadows.visible and not shadows.over.visible and not shadows.moving.visible,
			"a set without \"shadows\" draws none")
	map.apply_tileset(with_look)
	_check(shadows.has_band(Vector2i(8, 3)), "a tileset switch reads the map again")


# --- crisp zoom -------------------------------------------------------------

func _test_crisp_zoom() -> void:
	print("== crisp zoom at 32 px")
	var cam := FollowCamera.new()
	root.add_child(cam)
	# The canvas is 720 units on the short side: a 720, 1440 (1440p) and
	# 2160 (4K) window stretch it 1, 2 and 3 times.
	for side in [720, 1440, 2160]:
		root.size = Vector2i(side * 16 / 9, side)
		await _frames()
		_check_crisp_steps(cam, side)
	root.size = Vector2i(1280, 720)
	await _frames()
	cam.fit_to_screen(32)
	cam.set_zoom_level(cam.min_zoom())
	for i in 6:
		cam.zoom_by(1.1)
	_check(is_equal_approx(cam.tile_screen_pixels(), 64.0), "a slow pinch still reaches the next step")
	cam.fit_to_screen(64)
	cam.set_zoom_level(1.37)
	_check(not cam.crisp() and is_equal_approx(cam.zoom_level(), 1.37), "a 64 px set zooms freely, as before")
	cam.fit_to_screen(48)
	cam.set_zoom_level(1.37)
	_check(not cam.crisp() and is_equal_approx(cam.zoom_level(), 1.37), "and so does a 48 px one")
	_check(map.texture_filter == CanvasItem.TEXTURE_FILTER_NEAREST, "the map is drawn with nearest filtering")
	cam.queue_free()


## Every zoom on a `side` px tall window: a whole multiple of 32 screen px,
## and every step from MIN_TILE_PIXELS to MAX_TILE_PIXELS canvas units on offer.
func _check_crisp_steps(cam: FollowCamera, side: int) -> void:
	cam.fit_to_screen(32)
	var stretch := cam._stretch()
	_check(cam.crisp() and is_equal_approx(stretch, side / 720.0),
			"%d px window: stretch %.2f, whole steps" % [side, stretch])
	var whole := true
	var sizes := {}
	var low := cam.min_zoom()
	var high := cam.max_zoom()
	for i in 25:
		cam.set_zoom_level(lerpf(low * 0.5, high * 1.5, i / 24.0))
		var px := cam.tile_screen_pixels()
		# The zoom is a 32-bit float: a millionth of a pixel off is whole.
		var steps := px / 32.0
		var units := px / stretch
		whole = whole and absf(steps - roundf(steps)) < 0.001 and units >= FollowCamera.MIN_TILE_PIXELS - 0.01 \
				and units <= FollowCamera.MAX_TILE_PIXELS + 0.01
		sizes[roundi(px)] = true
	var want := floori(FollowCamera.MAX_TILE_PIXELS * stretch / 32.0)
	var fewest := maxi(1, ceili(FollowCamera.MIN_TILE_PIXELS * stretch / 32.0))
	_check(whole and sizes.size() == want - fewest + 1,
			"%d px window: every whole step within 12-128 canvas units %s" % [side, sizes.keys()])
	_check(roundi(cam.tile_screen_pixels()) == want * 32, "%d px window: zooms in to %d screen px (128 units)"
			% [side, want * 32])
