## Headless test for the map.json keys that animate creatures and objects:
## "frame_ms", "actions", "variant_frames" and "variant_actions", the
## variant a creature carries as it moves, icons outside the map, and the
## animation settings. Uses the fixture res://tests/tiles/fixtures/actions.json,
## whose sheet paints each cell one flat colour, so a sprite's colour says
## which frame it shows; no real tileset is involved.
##
##   godot --headless --path godot -s res://tests/game/action_frames_test.gd
##
## Exits 0 on pass.
extends SceneTree

const DIR := "user://action_frames_test"
const MAP := "res://tests/tiles/fixtures/actions.json"
const HERO_GLYPH := 9000
## The cockatrice has four timed frames, every action, and two variants: the
## first with its own frames and walk, the second with neither.
const COCKATRICE_GLYPH := 17
## The pyrolisk has a second frame and no actions.
const PYROLISK_GLYPH := 18
const ROW := 8

var map: MapView
var camera: Camera2D
var anim: MapAnimator
var terrain: TerrainAnimator
var tileset: MapTileset
var failures: PackedStringArray = []
var cockatrice := -1
var pyrolisk := -1
var hero_tile := -1
var diamond := -1
var gold := -1
var floor_tile := -1


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(DIR)
	AnimationSettings.settings_path = DIR.path_join("settings.cfg")
	DirAccess.remove_absolute(AnimationSettings.settings_path)
	AnimationSettings.reload()
	cockatrice = TerrainAnimator.tile_named("cockatrice,male")
	pyrolisk = TerrainAnimator.tile_named("pyrolisk,male")
	hero_tile = TerrainAnimator.tile_named("gnome leader,male")
	diamond = TerrainAnimator.tile_named("white / diamond")
	gold = TerrainAnimator.tile_named("gold piece")
	floor_tile = TerrainAnimator.tile_named("floor of a room")
	tileset = MapTileset.from_map("actions", "Actions", "", MAP)
	map = MapView.new()
	map.tileset = tileset
	root.add_child(map)
	camera = Camera2D.new()
	root.add_child(camera)
	_run.call_deferred()


func _run() -> void:
	anim = MapAnimator.new()
	map.add_child(anim)
	anim.setup(map, camera)
	terrain = TerrainAnimator.new()
	map.add_child(terrain)
	terrain.setup(map)
	# The test moves every clock itself.
	anim.set_process(false)
	terrain.set_process(false)
	_test_tileset()
	_test_icons()
	_test_idle()
	_test_walk()
	_test_carried()
	_test_attack()
	_test_reduced()
	_test_off()
	_test_objects()
	_test_performance()
	_finish()


# --- helpers --------------------------------------------------------------------

## The flat colour the fixture sheet paints cell (col, row).
static func _colour(col: int, row: int) -> Color:
	var i := row * 8 + col
	return Color8(20 + i * 14, 255 - i * 12, (i * 53) % 256)


## The fixture sheet cell a texture region shows, or (-1, -1).
func _cell_of(tex: Texture2D, region: Rect2) -> Vector2i:
	if tex == null:
		return Vector2i(-1, -1)
	if tex is AtlasTexture:
		tex = (tex as AtlasTexture).atlas
	var px := tex.get_image().get_pixelv(Vector2i(region.position) + Vector2i(16, 16))
	for i in 16:
		if px.is_equal_approx(_colour(i % 8, i / 8)):
			return Vector2i(i % 8, i / 8)
	return Vector2i(-1, -1)


func _shows(s: Sprite2D) -> Vector2i:
	if s == null or not is_instance_valid(s):
		return Vector2i(-1, -1)
	return _cell_of(s.texture, s.region_rect)


func _glyph(cell: Vector2i, glyph: int, tile: int, ch: String, flags := 0) -> void:
	map.set_glyph(cell.x, cell.y, tile, floor_tile)
	anim.note_glyph(cell.x, cell.y, glyph, ch.unicode_at(0), flags)


func _floor(cell: Vector2i) -> void:
	_glyph(cell, 2000, floor_tile, ".")


## A fresh level with the hero at `hero` and nothing running.
func _reset(hero: Vector2i) -> void:
	anim.note_waiting()
	anim.note_cleared()
	map.clear_map()
	_glyph(hero, HERO_GLYPH, hero_tile, "@", MapAnimator.MG_HERO)
	anim.note_hero(hero.x, hero.y)
	anim.note_status("hp_max", "40")
	anim.note_status("hp", "40")
	anim.commit()
	anim.finish_all()
	anim.note_waiting()


## The first cell on `row` from `from_x` on where the cockatrice's own
## variant pick is `variant` and the cell to its right picks another one.
func _cell_with(variant: int, row := ROW, from_x := 2) -> Vector2i:
	for x in range(from_x, 70):
		var c := Vector2i(x, row)
		if map.hashed_variant(c, cockatrice) == variant \
				and map.hashed_variant(c + Vector2i.RIGHT, cockatrice) != variant:
			return c
	return Vector2i(-1, -1)


## The running animation of `kind` on `cell` (any cell: (-1, -1)), paused so
## the test steps it with custom_step().
func _tween(kind: String, cell := Vector2i(-1, -1)) -> Tween:
	for a in anim._active:
		if a.kind == kind and (cell.x < 0 or cell in a.cells):
			var t: Tween = a.tween
			t.pause()
			return t
	return null


func _coords(cell: Vector2i) -> Vector2i:
	return map.foreground_layer().get_cell_atlas_coords(cell)


func _ground(cell: Vector2i) -> Vector2:
	return map.foreground_layer().map_to_local(cell)


func _check(cond: bool, what: String) -> void:
	print(("  ok   " if cond else "  FAIL ") + what)
	if not cond:
		failures.append(what)


# --- the tileset ------------------------------------------------------------------

func _test_tileset() -> void:
	print("== the map.json keys")
	_check(tileset.frame_count(cockatrice) == 4 and tileset.frame_count(pyrolisk) == 2,
			"\"frames\": the cockatrice has 4 frames, the pyrolisk 2")
	var times_ok := true
	for pair in [[0.05, 0], [0.15, 1], [0.35, 2], [0.65, 3], [0.99, 3], [1.05, 0], [2.32, 2]]:
		times_ok = times_ok and tileset.timed_frame(cockatrice, pair[0]) == pair[1]
	_check(times_ok, "\"frame_ms\": 100, 200, 300 and 400 ms, looping every second")
	_check(tileset.timed_frame(pyrolisk, 0.3) == -1, "a tile without \"frame_ms\" keeps the caller's timing")
	_check(tileset.action_count(cockatrice, "walk") == 2 and tileset.action_count(cockatrice, "attack") == 1
			and tileset.action_count(cockatrice, "hurt") == 1 and tileset.action_count(cockatrice, "death") == 3,
			"\"actions\": walk 2, attack 1, hurt 1, death 3")
	var order_ok := true
	for i in 3:
		order_ok = order_ok and _cell_of(tileset.action_texture(cockatrice, "death", i),
				tileset.action_region(cockatrice, "death", i)) == Vector2i(i, 1)
	_check(order_ok, "action frames keep the map's order")
	_check(tileset.action_count(pyrolisk, "walk") == 0 and tileset.action_count(pyrolisk, "death") == 0,
			"a tile without \"actions\" has none")
	_check(tileset.variant_count(cockatrice) == 2 and tileset.shows_variants(cockatrice),
			"an animated creature with \"variant_frames\" shows its variants")
	_check(tileset.frame_count(cockatrice, 1) == 2 and tileset.frame_count(cockatrice, 2) == 1,
			"\"variant_frames\": variant 1 has 2 frames, variant 2 (an empty list) none")
	_check(_cell_of(tileset.frame_texture(cockatrice, 1, 1), tileset.frame_region(cockatrice, 1, 1))
			== Vector2i(5, 1), "variant 1's second frame is its own")
	_check(tileset.timed_frame(cockatrice, 0.15, 1) == 1 and tileset.timed_frame(cockatrice, 0.35, 1) == 0,
			"a variant takes the tile's times for the frames it has")
	_check(_cell_of(tileset.action_texture(cockatrice, "walk", 1, 1),
			tileset.action_region(cockatrice, "walk", 1, 1)) == Vector2i(7, 1),
			"\"variant_actions\": variant 1 walks with its own frames")
	_check(_cell_of(tileset.action_texture(cockatrice, "attack", 0, 1),
			tileset.action_region(cockatrice, "attack", 0, 1)) == Vector2i(6, 0),
			"a variant without a list uses the tile's")
	_check(_cell_of(tileset.action_texture(cockatrice, "walk", 0, 2),
			tileset.action_region(cockatrice, "walk", 0, 2)) == Vector2i(4, 0),
			"a variant without \"variant_actions\" uses the tile's actions")
	_check(not tileset.shows_variants(diamond) and tileset.variant_count(diamond) == 1,
			"a tile with frames and still variants only (no \"variant_frames\") shows variant 0, as before")
	_check(tileset.shows_variants(gold), "a still object with variants shows them")
	var reads_back := true
	for v in 3:
		var at := tileset.variant_region(cockatrice, v).position / 32
		reads_back = reads_back and tileset.tile_at_coords(at) == cockatrice and tileset.variant_at_coords(at) == v
	_check(reads_back, "every variant's atlas coordinates read back as the tile and the variant")


func _test_icons() -> void:
	print("== icons outside the map")
	_check(_cell_of(map.tile_texture(cockatrice), map.tile_texture(cockatrice).region) == Vector2i(0, 0),
			"a creature's icon is variant 0, frame 0")
	_check(_cell_of(map.tile_texture(diamond), map.tile_texture(diamond).region) == Vector2i(1, 1)
			and _cell_of(map.tile_texture(gold), map.tile_texture(gold).region) == Vector2i(2, 1),
			"an object's icon is variant 0, frame 0")


# --- idle -------------------------------------------------------------------------

## The frame idle shows on `cell` now: its source, back to a frame number.
func _idle_frame(cell: Vector2i) -> int:
	var src := map.foreground_layer().get_cell_source_id(cell)
	return 0 if src == 0 else src - MapAnimator.FRAME_SOURCE + 1


func _test_idle() -> void:
	print("== idle")
	AnimationSettings.set_mode("on")
	var hero := Vector2i(40, 2)
	_reset(hero)
	var plain := _cell_with(0)
	_glyph(plain, COCKATRICE_GLYPH, cockatrice, "c")
	var timed_ok := true
	var seen := {}
	for i in 60:
		anim.update_idle(MapAnimator.IDLE_TICK_SEC)
		var want := tileset.timed_frame(cockatrice,
				anim._idle_clock + anim._jitter(plain) * MapAnimator.IDLE_PHASE_SEC)
		timed_ok = timed_ok and _idle_frame(plain) == want
		seen[_idle_frame(plain)] = true
	_check(timed_ok, "idle shows the frame its \"frame_ms\" times give, tick by tick")
	_check(seen.size() == 4, "idle cycles through all 4 frames, not just the second (saw %s)" % [seen.keys()])

	var one := _cell_with(1, ROW + 2)
	var none := _cell_with(2, ROW + 4)
	_glyph(one, COCKATRICE_GLYPH, cockatrice, "c")
	_glyph(none, COCKATRICE_GLYPH, cockatrice, "c")
	var one_frames := {}
	var none_frames := {}
	var own_ok := true
	for i in 40:
		anim.update_idle(MapAnimator.IDLE_TICK_SEC)
		one_frames[_idle_frame(one)] = true
		none_frames[_idle_frame(none)] = true
		if _idle_frame(one) == 1:
			var src := map.foreground_layer().tile_set.get_source(MapAnimator.FRAME_SOURCE) as TileSetAtlasSource
			own_ok = own_ok and _cell_of(src.texture, Rect2(Vector2(_coords(one) * 32), Vector2(32, 32))) == Vector2i(5, 1)
	_check(one_frames.size() == 2 and own_ok, "a variant with frames idles through its own (saw %s)" % [one_frames.keys()])
	_check(none_frames.keys() == [0], "a variant without frames stays still")

	var untimed := _cell_with(0, ROW + 6)
	_glyph(untimed, PYROLISK_GLYPH, pyrolisk, "c")
	var untimed_frames := {}
	for i in 60:
		anim.update_idle(MapAnimator.IDLE_TICK_SEC)
		untimed_frames[_idle_frame(untimed)] = true
	_check(untimed_frames.size() == 2, "a creature without frame times alternates as before")


# --- walking ----------------------------------------------------------------------

func _test_walk() -> void:
	print("== walk frames")
	AnimationSettings.set_mode("on")
	_reset(Vector2i(40, 2))
	var a := _cell_with(0)
	var b := a + Vector2i.RIGHT
	_glyph(a, COCKATRICE_GLYPH, cockatrice, "c")
	anim.commit()
	anim.note_waiting()
	_floor(a)
	_glyph(b, COCKATRICE_GLYPH, cockatrice, "c")
	anim.commit()
	var s := anim.stand_in(b)
	var glide := _tween("glide", b)
	_check(s != null and glide != null, "the cockatrice glides")
	if glide != null:
		glide.custom_step(MapAnimator.GLIDE_SEC * 0.25)
		var first := _shows(s)
		var flat := is_equal_approx(s.position.y, _ground(a).y) and s.scale == Vector2.ONE
		glide.custom_step(MapAnimator.GLIDE_SEC * 0.5)
		_check(first == Vector2i(4, 0) and _shows(s) == Vector2i(5, 0),
				"its walk frames play across the glide (%s, %s)" % [first, _shows(s)])
		_check(flat and is_equal_approx(s.position.y, _ground(a).y), "without the hop or squash")
		glide.custom_step(MapAnimator.GLIDE_SEC)
	_check(anim.stand_in(b) == null and _coords(b) == tileset.variant_region(cockatrice, 0).position / 32,
			"it ends on its own picture")

	anim.note_waiting()
	var c := Vector2i(a.x, ROW + 3)
	_glyph(c, PYROLISK_GLYPH, pyrolisk, "c")
	anim.commit()
	anim.note_waiting()
	_floor(c)
	_glyph(c + Vector2i.RIGHT, PYROLISK_GLYPH, pyrolisk, "c")
	anim.commit()
	var p := anim.stand_in(c + Vector2i.RIGHT)
	glide = _tween("glide", c + Vector2i.RIGHT)
	if glide != null:
		glide.custom_step(MapAnimator.GLIDE_SEC * 0.5)
	_check(p != null and _shows(p) == Vector2i(1, 0) and p.position.y < _ground(c).y,
			"without walk frames: today's hop with the second frame mid-step")
	anim.finish_all()


# --- carried variants -------------------------------------------------------------

func _test_carried() -> void:
	print("== carried creature variants")
	AnimationSettings.set_mode("on")
	_reset(Vector2i(40, 2))
	var a := _cell_with(1)
	var b := a + Vector2i.RIGHT
	_glyph(a, COCKATRICE_GLYPH, cockatrice, "c")
	anim.commit()
	_check(anim.look_variant(a) == 1, "a creature first seen picks the variant of its cell's hash")
	anim.note_waiting()
	_floor(a)
	_glyph(b, COCKATRICE_GLYPH, cockatrice, "c")
	anim.commit()
	_check(map.hashed_variant(b, cockatrice) != 1 and anim.look_variant(b) == 1
			and _coords(b) == tileset.variant_region(cockatrice, 1).position / 32,
			"it keeps that variant on the cell it glides to")
	var glide := _tween("glide", b)
	if glide != null:
		glide.custom_step(MapAnimator.GLIDE_SEC * 0.25)
	_check(_shows(anim.stand_in(b)) == Vector2i(6, 1), "and walks with that variant's own frames")
	anim.finish_all()
	anim.note_waiting()
	map.set_glyph(b.x, b.y, cockatrice, floor_tile)
	anim.note_glyph(b.x, b.y, COCKATRICE_GLYPH, "c".unicode_at(0), 0)
	anim.commit()
	_check(_coords(b) == tileset.variant_region(cockatrice, 1).position / 32,
			"a redraw of its cell keeps the carried variant")
	anim.note_waiting()
	var c := b + Vector2i.RIGHT
	_floor(b)
	_glyph(c, COCKATRICE_GLYPH, cockatrice, "c")
	anim.commit()
	_check(anim.look_variant(c) == 1, "it carries the variant step after step")
	anim.finish_all()
	anim.note_waiting()
	var far := _cell_with(0, ROW + 5)
	_floor(c)
	_glyph(far, COCKATRICE_GLYPH, cockatrice, "c")
	anim.commit()
	_check(anim.look_variant(far) == 0 and _coords(far) == tileset.variant_region(cockatrice, 0).position / 32,
			"tracking lost (a jump): it picks again from its new cell")
	anim.finish_all()
	anim.note_waiting()
	var redrawn := c
	map.set_glyph(redrawn.x, redrawn.y, cockatrice, floor_tile)
	anim.note_glyph(redrawn.x, redrawn.y, COCKATRICE_GLYPH, "c".unicode_at(0), 0)
	anim.commit()
	_check(_coords(redrawn) == tileset.variant_region(cockatrice, map.hashed_variant(redrawn, cockatrice)).position / 32,
			"a creature arriving where another left picks from the hash, not the old carried variant")

	var g1 := Vector2i(10, ROW + 7)
	var picks := {}
	var items_ok := true
	for x in range(10, 40):
		var cell := Vector2i(x, ROW + 7)
		map.set_glyph(cell.x, cell.y, gold, floor_tile)
		var v := map.variant_at(cell, gold)
		picks[v] = true
		items_ok = items_ok and v == map.hashed_variant(cell, gold) \
				and _coords(cell) == tileset.variant_region(gold, v).position / 32
	_check(items_ok and picks.size() > 1 and g1.x >= 0, "items keep per-cell variants")

	AnimationSettings.set_mode("off")
	_reset(Vector2i(40, 2))
	a = _cell_with(1, ROW + 1)
	_glyph(a, COCKATRICE_GLYPH, cockatrice, "c")
	anim.commit()
	anim.note_waiting()
	_floor(a)
	_glyph(a + Vector2i.RIGHT, COCKATRICE_GLYPH, cockatrice, "c")
	anim.commit()
	_check(anim.active_count() == 0 and anim.look_variant(a + Vector2i.RIGHT) == 1,
			"off: no glide, but the creature still carries its variant")
	AnimationSettings.set_mode("on")


# --- attack, hurt and death -------------------------------------------------------

## A hero at `hero` and a creature of `glyph`/`tile` to its right.
func _face_off(hero: Vector2i, glyph: int, tile: int) -> Vector2i:
	_reset(hero)
	var foe := hero + Vector2i.RIGHT
	_glyph(foe, glyph, tile, "c")
	anim.commit()
	anim.note_waiting()
	return foe


## The death sprite of `tile` the animator is drawing, or null.
func _death_sprite(tile: int) -> Sprite2D:
	for child in anim.get_children():
		if child is Sprite2D and child.get_meta("tile", -1) == tile \
				and not anim.stand_ins().values().has(child) and not child.is_queued_for_deletion():
			return child
	return null


func _test_attack() -> void:
	print("== attack, hurt and death frames (on)")
	AnimationSettings.set_mode("on")
	var hero := Vector2i(20, ROW)
	var foe := _face_off(hero, COCKATRICE_GLYPH, cockatrice)
	anim.note_message("The cockatrice bites!")
	anim.note_status("hp", "38")
	anim.commit()
	var s := anim.stand_in(foe)
	var frames := _tween("action", foe)
	_check(anim.active_count("lunge") == 1 and frames != null, "a creature with attack frames lunges and plays them")
	if frames != null:
		frames.custom_step((MapAnimator.WINDUP_SEC + MapAnimator.LUNGE_SEC) * 0.5)
	_check(_shows(s) == Vector2i(6, 0), "its attack frame shows during the lunge")
	if frames != null:
		frames.custom_step(MapAnimator.LUNGE_SEC + MapAnimator.WINDUP_SEC)
	_check(not is_instance_valid(s) or _shows(s) != Vector2i(6, 0), "and its own picture after")
	anim.finish_all()

	anim.note_waiting()
	anim.note_command("move", "l", foe)
	anim.note_message("You hit the cockatrice.")
	anim.commit()
	s = anim.stand_in(foe)
	frames = _tween("action", foe)
	var contact := MapAnimator.WINDUP_SEC + MapAnimator.LUNGE_SEC * 0.4
	_check(anim.active_count("recoil") == 1 and frames != null, "a hit creature with hurt frames recoils and plays them")
	if frames != null:
		frames.custom_step(contact + MapAnimator.RECOIL_SEC * 0.5)
	_check(_shows(s) == Vector2i(7, 0), "its hurt frame shows during the recoil")
	var flash: Sprite2D = null
	if s != null:
		for child in s.get_children():
			if child.has_meta("flash"):
				flash = child
	_check(flash != null and _shows(flash) == Vector2i(7, 0), "the hit flash rides on the hurt frame")
	anim.finish_all()

	anim.note_waiting()
	anim.note_command("move", "l", foe)
	_floor(foe)
	anim.note_message("You kill the cockatrice!")
	anim.commit()
	var dead := _death_sprite(cockatrice)
	var death := _tween("death")
	_check(anim.active_count("death") == 1 and dead != null and death != null,
			"a creature the hero kills plays its death frames where it stood")
	if death != null:
		death.custom_step(contact + MapAnimator.DEATH_FRAME_SEC * 1.5)
		var mid := _shows(dead)
		death.custom_step(MapAnimator.DEATH_FRAME_SEC * 1.4)
		var last := _shows(dead)
		var opaque := dead.modulate.a
		death.custom_step(MapAnimator.DEATH_FADE_SEC * 0.5)
		_check(mid == Vector2i(1, 1) and last == Vector2i(2, 1) and opaque == 1.0,
				"through each death frame in order (%s, %s)" % [mid, last])
		_check(dead.modulate.a < 1.0, "then it fades")
		death.custom_step(MapAnimator.DEATH_FADE_SEC)
		_check(dead.is_queued_for_deletion() and anim.active_count("death") == 0, "and is gone")
	anim.finish_all()

	foe = _face_off(hero, COCKATRICE_GLYPH, cockatrice)
	anim.note_command("move", "l", foe)
	_floor(foe)
	anim.note_message("You hit the cockatrice.")
	anim.commit()
	_check(anim.active_count("death") == 0 and _death_sprite(cockatrice) == null,
			"a creature hit that then leaves its square (flees, teleports) does not die")
	anim.finish_all()

	foe = _face_off(hero, COCKATRICE_GLYPH, cockatrice)
	anim.note_command("move", "l", foe)
	_floor(foe)
	anim.note_message("You kill the cockatrice!")
	anim.commit()
	dead = _death_sprite(cockatrice)
	_glyph(foe, PYROLISK_GLYPH, pyrolisk, "c")
	_check(dead != null and anim.active_count("death") == 0 and dead.is_queued_for_deletion(),
			"a creature drawn on the cell ends the collapse at once")
	anim.finish_all()

	print("== no action frames: today's motion")
	foe = _face_off(hero, PYROLISK_GLYPH, pyrolisk)
	anim.note_message("The pyrolisk bites!")
	anim.commit()
	_check(anim.active_count("lunge") == 1 and anim.active_count("action") == 0,
			"a creature without attack frames lunges as before")
	anim.finish_all()
	anim.note_waiting()
	anim.note_command("move", "l", foe)
	anim.note_message("You hit the pyrolisk.")
	anim.commit()
	_check(anim.active_count("recoil") == 1 and anim.active_count("action") == 0,
			"and recoils as before")
	anim.finish_all()
	anim.note_waiting()
	anim.note_command("move", "l", foe)
	_floor(foe)
	anim.note_message("You kill the pyrolisk!")
	anim.commit()
	_check(anim.active_count("death") == 0 and _death_sprite(pyrolisk) == null, "and dies as before")
	anim.finish_all()


func _test_reduced() -> void:
	print("== reduced: action frames without motion")
	AnimationSettings.set_mode("reduced")
	var hero := Vector2i(20, ROW)
	var foe := _face_off(hero, COCKATRICE_GLYPH, cockatrice)
	anim.note_message("The cockatrice bites!")
	anim.commit()
	var s := anim.stand_in(foe)
	var frames := _tween("action", foe)
	_check(anim.active_count("lunge") == 0 and frames != null, "attack frames play without the lunge")
	if frames != null:
		frames.custom_step((MapAnimator.WINDUP_SEC + MapAnimator.LUNGE_SEC) * 0.5)
	_check(_shows(s) == Vector2i(6, 0) and s.position == _ground(foe), "in place")
	if frames != null:
		frames.custom_step(MapAnimator.WINDUP_SEC + MapAnimator.LUNGE_SEC)
	_check(anim.stand_in(foe) == null, "then the cell shows its tile again")
	anim.finish_all()

	anim.note_waiting()
	anim.note_command("move", "l", foe)
	anim.note_message("You hit the cockatrice.")
	anim.commit()
	s = anim.stand_in(foe)
	frames = _tween("action", foe)
	_check(anim.active_count("recoil") == 0 and frames != null and anim.active_count("flash") == 1,
			"hurt frames play with the flash, without the recoil")
	if frames != null:
		frames.custom_step(MapAnimator.FLASH_SEC * 0.5)
	_check(_shows(s) == Vector2i(7, 0) and s.position == _ground(foe), "in place")
	anim.finish_all()

	anim.note_waiting()
	anim.note_command("move", "l", foe)
	_floor(foe)
	anim.note_message("You kill the cockatrice!")
	anim.commit()
	_check(anim.active_count("death") == 1, "death frames play")
	anim.finish_all()

	anim.note_waiting()
	var a := Vector2i(30, ROW + 4)
	_glyph(a, COCKATRICE_GLYPH, cockatrice, "c")
	anim.commit()
	anim.note_waiting()
	_floor(a)
	_glyph(a + Vector2i.DOWN, COCKATRICE_GLYPH, cockatrice, "c")
	anim.commit()
	s = anim.stand_in(a + Vector2i.DOWN)
	var glide := _tween("glide", a + Vector2i.DOWN)
	if glide != null:
		glide.custom_step(MapAnimator.REDUCED_GLIDE_SEC * 0.25)
	var walk_first := Vector2i(6, 1) if anim.look_variant(a + Vector2i.DOWN) == 1 else Vector2i(4, 0)
	_check(_shows(s) == walk_first, "walking keeps its walk frames")
	_check(s != null and is_equal_approx(s.position.x, _ground(a).x) and s.scale == Vector2.ONE,
			"no hop or squash")
	anim.finish_all()

	var cell := _cell_with(0, ROW + 6)
	_glyph(cell, COCKATRICE_GLYPH, cockatrice, "c")
	var seen := {}
	for i in 40:
		anim.update_idle(MapAnimator.IDLE_TICK_SEC)
		seen[_idle_frame(cell)] = true
	_check(seen.size() == 4, "idle frames are kept")
	AnimationSettings.set_mode("on")


func _test_off() -> void:
	print("== off")
	AnimationSettings.set_mode("off")
	var hero := Vector2i(20, ROW)
	var foe := _face_off(hero, COCKATRICE_GLYPH, cockatrice)
	anim.note_message("The cockatrice bites!")
	anim.note_status("hp", "30")
	anim.commit()
	anim.note_waiting()
	anim.note_command("move", "l", foe)
	anim.note_message("You hit the cockatrice.")
	anim.commit()
	anim.note_waiting()
	anim.note_command("move", "l", foe)
	_floor(foe)
	anim.note_message("You kill the cockatrice!")
	anim.commit()
	var sprites := 0
	for child in anim.get_children():
		if not child.is_queued_for_deletion():
			sprites += 1
	_check(anim.active_count() == 0 and sprites == 0, "no action frames, no sprites")
	var cell := _cell_with(0, ROW + 6)
	_glyph(cell, COCKATRICE_GLYPH, cockatrice, "c")
	var seen := {}
	for i in 40:
		anim.update_idle(MapAnimator.IDLE_TICK_SEC)
		seen[_idle_frame(cell)] = true
	_check(seen.keys() == [0], "idle shows frame 0")
	AnimationSettings.set_mode("on")


# --- objects ----------------------------------------------------------------------

func _test_objects() -> void:
	print("== object sparkle")
	AnimationSettings.set_mode("on")
	terrain.advance(0.0)
	anim.note_cleared()
	map.clear_map()
	terrain.note_cleared()
	var gems: Array[Vector2i] = []
	for x in range(5, 25):
		var cell := Vector2i(x, 3)
		map.set_glyph(cell.x, cell.y, diamond, floor_tile)
		terrain.note_cell(cell)
		gems.append(cell)
	_check(terrain.framed_count() == gems.size(), "every diamond on the map has frames")
	var still_variant := true
	for cell in gems:
		still_variant = still_variant and map.variant_at(cell, diamond) == 0
	_check(still_variant, "a sparkling object without variant frames keeps variant 0")
	var timed_ok := true
	var frames := {}
	var lit_at_once := 0
	for i in 60:
		terrain.advance(0.051)
		var lit := 0
		for cell in gems:
			var want := tileset.timed_frame(diamond,
					terrain._clock + TerrainAnimator._seed(cell) * TerrainAnimator.SPARKLE_PHASE_SEC)
			timed_ok = timed_ok and terrain.shown_frame(cell) == want
			frames[terrain.shown_frame(cell)] = true
			lit += terrain.shown_frame(cell)
		lit_at_once = maxi(lit_at_once, lit)
	_check(timed_ok and frames.size() == 2, "objects on the map cycle their frames by \"frame_ms\"")
	_check(lit_at_once < gems.size(), "each starts at its own point, so they do not glint in step")
	AnimationSettings.set_mode("reduced")
	frames.clear()
	for i in 40:
		terrain.advance(0.051)
		frames[terrain.shown_frame(gems[0])] = true
	_check(frames.size() == 2, "reduced: the sparkle is kept")
	AnimationSettings.set_mode("off")
	terrain.advance(0.051)
	var all_still := true
	for cell in gems:
		all_still = all_still and terrain.shown_frame(cell) == 0
	_check(all_still, "off: every object shows frame 0")
	AnimationSettings.set_mode("on")
	terrain.advance(0.0)
	var creature := Vector2i(30, 3)
	_glyph(creature, COCKATRICE_GLYPH, cockatrice, "c")
	terrain.note_cell(creature)
	_check(terrain.framed_count() == gems.size(), "the terrain animator leaves creatures to MapAnimator")


# --- performance ------------------------------------------------------------------

func _test_performance() -> void:
	print("== performance: a full map of animated creatures and sparkling objects")
	AnimationSettings.set_mode("on")
	_reset(Vector2i(1, 0))
	terrain.note_cleared()
	var creatures := 0
	for y in range(1, MapView.MAP_ROWS):
		for x in range(1, MapView.MAP_COLUMNS):
			if (x + y) % 2 == 0:
				_glyph(Vector2i(x, y), COCKATRICE_GLYPH, cockatrice, "c")
				creatures += 1
			else:
				map.set_glyph(x, y, diamond, floor_tile)
				terrain.note_cell(Vector2i(x, y))
	# Warm up: the frame atlases are built on the first idle tick.
	for i in 5:
		anim.update_idle(MapAnimator.IDLE_TICK_SEC)
		terrain.advance(1.0 / TerrainAnimator.EFFECT_FPS)
	var objects := Performance.get_monitor(Performance.OBJECT_COUNT)
	var ticks := 100
	var start := Time.get_ticks_usec()
	for i in ticks:
		anim.update_idle(MapAnimator.IDLE_TICK_SEC)
		terrain.advance(1.0 / TerrainAnimator.EFFECT_FPS)
	var per_tick := (Time.get_ticks_usec() - start) / float(ticks)
	start = Time.get_ticks_usec()
	for i in ticks:
		anim.update_idle(MapAnimator.IDLE_TICK_SEC)
	print("  idle alone: %.0f us" % ((Time.get_ticks_usec() - start) / float(ticks)))
	print("  %d creatures and %d objects: %.0f us per animator tick (both animators), at most %d ticks a second"
			% [creatures, terrain.framed_count(), per_tick, int(TerrainAnimator.EFFECT_FPS)])
	_check(Performance.get_monitor(Performance.OBJECT_COUNT) == objects,
			"no object is made per tick (frame swaps only)")
	_check(per_tick < 1000000.0 / TerrainAnimator.EFFECT_FPS,
			"a tick of a full map takes less than the time between ticks")


func _finish() -> void:
	DirAccess.remove_absolute(AnimationSettings.settings_path)
	DirAccess.remove_absolute(DIR)
	if failures.is_empty():
		print("ACTION FRAMES TEST PASSED")
		quit(0)
	else:
		print("ACTION FRAMES TEST FAILED: ", ", ".join(failures))
		quit(1)
