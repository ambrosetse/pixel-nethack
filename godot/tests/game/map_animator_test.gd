## Headless test for the map animations, fed session events without a game.
##
##   godot --headless --path godot -s res://tests/game/map_animator_test.gd
##
## Exits 0 on pass.
extends SceneTree

const DIR := "user://map_animator_test"
## A creature tile without variants (dwarf leader): 2 frames in DawnLike, a walk
## cycle of its own in Lantern.
const HERO_TILE := 96
const JACKAL_TILE := 20
const FLOOR_TILE := 850
const DAGGER_TILE := 400
const HERO_GLYPH := 9000
const JACKAL_GLYPH := 17

var map: MapView
var camera: Camera2D
var anim: MapAnimator
var failures: PackedStringArray = []
var frames := 0
var _waits: Array = []


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(DIR)
	AnimationSettings.settings_path = DIR.path_join("settings.cfg")
	DirAccess.remove_absolute(AnimationSettings.settings_path)
	AnimationSettings.reload()
	Tilesets.settings_path = DIR.path_join("settings.cfg")
	Tilesets.reload_setting()
	map = MapView.new()
	root.add_child(map)
	camera = Camera2D.new()
	root.add_child(camera)
	anim = MapAnimator.new()
	map.add_child(anim)
	anim.setup(map, camera)
	_run.call_deferred()


func _run() -> void:
	await _test_glide()
	await _test_long_jump()
	_test_new_update_finishes()
	await _test_attacks()
	_test_level_fade()
	_test_pickup()
	_test_prompt_key_is_not_a_move()
	await _test_flash_outlives_glide()
	_test_reduced()
	await _test_off()
	await _test_tileset_switch()
	await _test_hidden_tile_stays_opaque()
	await _test_walk()
	await _test_attack_effects()
	await _test_flash_rides_recoil()
	_test_idle()
	_test_setting_saved()
	_finish()


# --- helpers --------------------------------------------------------------------

## Draw a cell and report it to the animator.
func _glyph(cell: Vector2i, glyph: int, tile: int, ch: String, flags := 0) -> void:
	map.set_glyph(cell.x, cell.y, tile, FLOOR_TILE)
	anim.note_glyph(cell.x, cell.y, glyph, ch.unicode_at(0), flags)


func _floor(cell: Vector2i) -> void:
	_glyph(cell, 2000, FLOOR_TILE, ".")


## A fresh level with the hero at `hero` and nothing running.
func _reset(hero: Vector2i) -> void:
	anim.note_waiting()
	anim.note_cleared()
	_glyph(hero, HERO_GLYPH, HERO_TILE, "@", MapAnimator.MG_HERO)
	anim.note_hero(hero.x, hero.y)
	anim.commit()
	anim.finish_all()
	anim.note_waiting()


func _move_hero(from: Vector2i, to: Vector2i) -> void:
	_floor(from)
	_glyph(to, HERO_GLYPH, HERO_TILE, "@", MapAnimator.MG_HERO)
	anim.note_hero(to.x, to.y)
	anim.commit()


func _seconds(sec: float) -> void:
	await create_timer(sec).timeout


func _check(cond: bool, what: String) -> void:
	print(("  ok   " if cond else "  FAIL ") + what)
	if not cond:
		failures.append(what)


func _hidden(cell: Vector2i) -> bool:
	return map.foreground_layer().get_cell_alternative_tile(cell) == MapAnimator.HIDDEN_ALT


# --- tests ------------------------------------------------------------------------

func _test_glide() -> void:
	AnimationSettings.set_mode("on")
	var a := Vector2i(10, 5)
	var b := Vector2i(11, 5)
	_reset(a)
	_move_hero(a, b)
	var s := anim.stand_in(b)
	var last := [Vector2.ZERO]
	if s != null:
		s.tree_exiting.connect(func(): last[0] = s.position)
	_check(anim.active_count("glide") == 1 and s != null, "a one-square move glides")
	_check(s != null and s.position == map.foreground_layer().map_to_local(a),
			"the glide starts on the old square")
	_check(_hidden(b) and map.foreground_layer().get_cell_atlas_coords(b) == map.tile_coords(HERO_TILE),
			"the new square keeps its tile, drawn transparent under the sprite")
	await _seconds(MapAnimator.GLIDE_SEC * 0.5)
	# Timers run before tweens in a frame: let the tween catch up.
	await process_frame
	if is_instance_valid(s) and anim.stand_in(b) == s:
		var ax := map.foreground_layer().map_to_local(a).x
		var bx := map.foreground_layer().map_to_local(b).x
		_check(s.position.x > ax and s.position.x <= bx, "the sprite is on its way (x %.1f)" % s.position.x)
	await _seconds(MapAnimator.GLIDE_SEC + 0.1)
	_check(last[0] == map.foreground_layer().map_to_local(b), "the glide ends on the new square")
	_check(anim.active_count() == 0 and anim.stand_in(b) == null, "the glide is over")
	_check(not _hidden(b) and map.foreground_layer().get_cell_source_id(b) >= 0, "the tile shows again")

	# A monster moving one square glides too.
	_reset(Vector2i(20, 5))
	_glyph(Vector2i(30, 8), JACKAL_GLYPH, JACKAL_TILE, "d")
	anim.commit()
	anim.note_waiting()
	_floor(Vector2i(30, 8))
	_glyph(Vector2i(29, 8), JACKAL_GLYPH, JACKAL_TILE, "d")
	anim.commit()
	_check(anim.stand_in(Vector2i(29, 8)) != null, "a monster's step glides")
	anim.finish_all()


func _test_long_jump() -> void:
	AnimationSettings.set_mode("on")
	var a := Vector2i(10, 5)
	var far := Vector2i(40, 15)
	_reset(a)
	_move_hero(a, far)
	_check(anim.active_count() == 0 and anim.stand_in(far) == null and not _hidden(far),
			"a long jump snaps")
	anim.note_waiting()
	# A level change snaps even to a near square.
	anim.note_cleared()
	_glyph(Vector2i(41, 15), HERO_GLYPH, HERO_TILE, "@", MapAnimator.MG_HERO)
	anim.note_hero(41, 15)
	anim.commit()
	_check(anim.active_count("glide") == 0, "a move onto a new level snaps")
	anim.finish_all()
	await _seconds(0.01)


func _test_new_update_finishes() -> void:
	AnimationSettings.set_mode("on")
	var a := Vector2i(10, 5)
	var b := Vector2i(10, 6)
	_reset(a)
	_move_hero(a, b)
	_check(anim.active_count() > 0, "a glide is running")
	anim.note_waiting()
	_glyph(Vector2i(50, 3), JACKAL_GLYPH, JACKAL_TILE, "d")
	_check(anim.active_count() == 0 and anim.stand_in(b) == null and not _hidden(b),
			"the next update finishes it at once")
	# A redraw of a stood-in cell in the same update ends its animation too.
	_reset(a)
	_move_hero(a, b)
	_glyph(b, HERO_GLYPH, HERO_TILE, "@", MapAnimator.MG_HERO)
	_check(anim.stand_in(b) == null and not _hidden(b), "a redrawn cell ends its animation")


func _test_attacks() -> void:
	AnimationSettings.set_mode("on")
	var hero := Vector2i(10, 5)
	var jackal := Vector2i(11, 5)
	_reset(hero)
	_glyph(jackal, JACKAL_GLYPH, JACKAL_TILE, "d")
	anim.note_status("hp_max", "20")
	anim.note_status("hp", "20")
	anim.commit()
	anim.note_waiting()
	anim.note_command("move", "l", jackal)
	anim.note_message("You hit the jackal.")
	anim.commit()
	_check(anim.active_count("lunge") == 1 and anim.stand_in(hero) != null, "the hero lunges")
	_check(anim.active_count("flash") == 1, "the jackal flashes on a hit")
	anim.note_waiting()
	anim.note_message("You miss the jackal.")
	anim.commit()
	_check(anim.active_count("lunge") == 1 and anim.active_count("flash") == 0, "a miss lunges without a flash")
	anim.note_waiting()
	anim.note_message("The jackal bites!")
	anim.note_status("hp", "18")
	anim.commit()
	_check(anim.stand_in(jackal) != null and anim.active_count("lunge") == 1, "the jackal lunges")
	_check(anim.active_count("flash") == 1 and anim.active_count("shake") == 0,
			"the hero flashes; a small hit does not shake")
	anim.note_waiting()
	anim.note_status("hp", "10")
	anim.commit()
	_check(anim.active_count("shake") == 1, "a heavy hit shakes the camera")
	await _seconds(MapAnimator.SHAKE_SEC * 0.5)
	_check(camera.offset != Vector2.ZERO, "the camera is shaking")
	anim.note_waiting()
	_floor(Vector2i(60, 1))
	_check(camera.offset == Vector2.ZERO, "the shake ends with the next update")


func _test_level_fade() -> void:
	AnimationSettings.set_mode("on")
	_reset(Vector2i(10, 5))
	anim.note_status("depth", "1")
	anim.note_status("dungeon", "The Dungeons of Doom")
	anim.commit()
	anim.note_waiting()
	anim.note_cleared()
	_glyph(Vector2i(30, 10), HERO_GLYPH, HERO_TILE, "@", MapAnimator.MG_HERO)
	anim.note_hero(30, 10)
	anim.note_status("depth", "2")
	anim.commit()
	_check(anim.active_count("fade") == 1 and map.modulate.a < 1.0, "a new level fades in")
	anim.note_waiting()
	anim.note_cleared()
	anim.commit()
	_check(map.modulate.a == 1.0 and anim.active_count("fade") == 0, "a redraw on the same level does not")


func _test_pickup() -> void:
	AnimationSettings.set_mode("on")
	_reset(Vector2i(10, 5))
	anim.note_inventory([{"letter": "a", "tile": DAGGER_TILE, "quantity": 1},
			{"letter": "d", "tile": DAGGER_TILE, "quantity": 5}])
	anim.note_message("f - a dagger.")
	anim.commit()
	_check(anim.active_count("bounce") == 0, "no hop before the item is in the inventory")
	anim.note_inventory([{"letter": "a", "tile": DAGGER_TILE, "quantity": 1},
			{"letter": "d", "tile": DAGGER_TILE, "quantity": 5},
			{"letter": "f", "tile": DAGGER_TILE, "quantity": 1}])
	_check(anim.active_count("bounce") == 1, "a picked-up item hops")
	anim.finish_all()
	anim.note_waiting()
	anim.note_message("a - a long sword (weapon in hand).")
	anim.note_inventory([{"letter": "a", "tile": DAGGER_TILE, "quantity": 1},
			{"letter": "d", "tile": DAGGER_TILE, "quantity": 5},
			{"letter": "f", "tile": DAGGER_TILE, "quantity": 1}])
	anim.commit()
	_check(anim.active_count("bounce") == 0, "wielding an item does not hop")
	anim.note_waiting()
	anim.note_inventory([{"letter": "a", "tile": DAGGER_TILE, "quantity": 1},
			{"letter": "d", "tile": DAGGER_TILE, "quantity": 7},
			{"letter": "f", "tile": DAGGER_TILE, "quantity": 1}])
	anim.note_message("d - 7 daggers.")
	anim.commit()
	_check(anim.active_count("bounce") == 1, "an item stacking onto a letter hops")
	anim.finish_all()


func _test_prompt_key_is_not_a_move() -> void:
	AnimationSettings.set_mode("on")
	var hero := Vector2i(10, 5)
	_reset(hero)
	_glyph(Vector2i(11, 5), JACKAL_GLYPH, JACKAL_TILE, "d")
	anim.commit()
	anim.note_waiting()
	anim.note_command("move", "l", Vector2i(11, 5))
	anim.note_waiting(false)
	anim.note_command("key", "y", Vector2i(-1, -1))
	anim.note_message("You hit the jackal.")
	anim.commit()
	_check(anim.active_count("flash") == 1, "a y answering a prompt is not taken as an up-left attack")
	anim.finish_all()


func _test_flash_outlives_glide() -> void:
	AnimationSettings.set_mode("on")
	var a := Vector2i(10, 5)
	var b := Vector2i(11, 5)
	_reset(a)
	anim.note_status("hp_max", "20")
	anim.note_status("hp", "20")
	anim.commit()
	anim.note_waiting()
	_move_hero(a, b)
	anim.note_status("hp", "18")
	anim.commit()
	_check(anim.active_count("glide") == 1 and anim.active_count("flash") == 1, "the hero glides and flashes")
	await _seconds(MapAnimator.GLIDE_SEC + 0.05)
	await process_frame
	_check(anim.active_count("glide") == 0 and anim.active_count("flash") == 1,
			"the flash keeps going after the glide ends")
	anim.finish_all()


func _test_reduced() -> void:
	AnimationSettings.set_mode("reduced")
	var hero := Vector2i(10, 5)
	_reset(hero)
	_glyph(Vector2i(11, 5), JACKAL_GLYPH, JACKAL_TILE, "d")
	anim.note_status("hp_max", "20")
	anim.note_status("hp", "20")
	anim.commit()
	anim.note_waiting()
	_move_hero(hero, Vector2i(10, 6))
	_check(anim.active_count("glide") == 1, "reduced: glides")
	anim.note_waiting()
	anim.note_command("move", "u", Vector2i(11, 5))
	anim.note_message("You hit the jackal.")
	anim.note_status("hp", "2")
	anim.note_message("q - a potion.")
	anim.note_inventory([{"letter": "q", "tile": DAGGER_TILE}])
	anim.commit()
	_check(anim.active_count("lunge") == 0 and anim.active_count("shake") == 0
			and anim.active_count("bounce") == 0, "reduced: no lunge, shake or hop")
	_check(anim.active_count("flash") == 2, "reduced: hits still flash")
	anim.finish_all()


func _test_off() -> void:
	AnimationSettings.set_mode("off")
	await _seconds(0.5)
	_check(get_processed_tweens().is_empty(), "no tween left over before the off test")
	var hero := Vector2i(10, 5)
	_reset(hero)
	_glyph(Vector2i(11, 5), JACKAL_GLYPH, JACKAL_TILE, "d")
	anim.note_status("hp_max", "20")
	anim.note_status("hp", "20")
	anim.note_status("depth", "7")
	anim.commit()
	anim.note_waiting()
	_move_hero(hero, Vector2i(10, 6))
	anim.note_waiting()
	anim.note_command("move", "u", Vector2i(11, 5))
	anim.note_message("You hit the jackal.")
	anim.note_message("The jackal bites!")
	anim.note_status("hp", "1")
	anim.note_message("q - a potion.")
	anim.note_inventory([{"letter": "q", "tile": DAGGER_TILE}])
	anim.commit()
	anim.note_waiting()
	anim.note_cleared()
	anim.note_status("depth", "8")
	anim.commit()
	_check(get_processed_tweens().is_empty() and anim.active_count() == 0, "off: no tweens at all")
	_check(anim.get_child_count() == 0, "off: no sprites")
	_check(map.modulate.a == 1.0 and camera.offset == Vector2.ZERO, "off: no fade or shake")


func _test_tileset_switch() -> void:
	AnimationSettings.set_mode("on")
	var a := Vector2i(10, 5)
	var b := Vector2i(11, 5)
	_reset(a)
	_move_hero(a, b)
	_check(_hidden(b), "a glide hides its square")
	var other := "nethack" if map.tileset.id != "nethack" else "dawnlike"
	map.apply_tileset(Tilesets.get_tileset(other))
	_check(anim.active_count() == 0 and not _hidden(b)
			and map.foreground_layer().get_cell_atlas_coords(b) == map.tile_coords(HERO_TILE),
			"a tileset switch finishes the glide and shows the square again")
	anim.note_waiting()
	_move_hero(b, a)
	var s := anim.stand_in(a)
	_check(s != null and _hidden(a) and s.texture == map.tileset.texture,
			"after the switch a glide hides its square and draws from the new atlas")
	await _seconds(MapAnimator.GLIDE_SEC + 0.1)
	_check(anim.active_count() == 0 and not _hidden(a), "and shows it again when done")


## Hiding a cell under a sprite must not hide its tile anywhere else: the
## hidden alternative is a real one, not alternative 0 with a flip bit.
func _test_hidden_tile_stays_opaque() -> void:
	AnimationSettings.set_mode("on")
	var a := Vector2i(10, 5)
	var b := Vector2i(11, 5)
	_reset(a)
	_move_hero(a, b)
	var layer := map.foreground_layer()
	var source := layer.tile_set.get_source(0) as TileSetAtlasSource
	var coords := map.tile_coords(HERO_TILE)
	_check(_hidden(b) and layer.get_cell_tile_data(b).modulate.a == 0.0,
			"the cell under the sprite really is hidden (not a flipped alternative 0)")
	_check(source.get_tile_data(coords, 0).modulate.a == 1.0,
			"a hidden cell leaves its tile opaque elsewhere (alternative 0)")
	_check(MapAnimator.HIDDEN_ALT < TileSetAtlasSource.TRANSFORM_FLIP_H
			and MapAnimator.BOB_ALT < TileSetAtlasSource.TRANSFORM_FLIP_H,
			"the animator's alternatives carry no transform bits")
	anim.finish_all()
	await process_frame
	_check(layer.get_cell_tile_data(b).modulate.a == 1.0, "the cell shows its tile again, opaque")


## Sample a stand-in sprite every frame until it is gone.
func _watch(s: Sprite2D, seen: Dictionary) -> void:
	while is_instance_valid(s) and not s.is_queued_for_deletion():
		seen["textures"].append(s.texture)
		seen["regions"].append(s.region_rect)
		seen["ys"].append(s.position.y)
		seen["scales"].append(s.scale)
		seen["flip"] = s.flip_h
		await process_frame


func _test_walk() -> void:
	for id in ["dawnlike_hd", "lantern"]:
		await _test_walk_in(id)


func _test_walk_in(id: String) -> void:
	Tilesets.select(id)
	var tileset := map.tileset
	var walks := tileset.action_count(HERO_TILE, "walk")
	if id == "lantern":
		_check(tileset.frame_count(HERO_TILE) == 4 and walks >= 2,
				"the hero tile has a 4-frame idle and a walk cycle in lantern")
	else:
		_check(tileset.frame_count(HERO_TILE) == 2 and walks == 0, "the hero tile has two frames in %s" % id)
	# A first step and idle on a new tileset build its textures; one frame
	# of that would swallow the whole glide being watched.
	AnimationSettings.set_mode("on")
	_reset(Vector2i(10, 5))
	_move_hero(Vector2i(10, 5), Vector2i(11, 5))
	anim.update_idle(0.0)
	anim.finish_all()
	for i in 3:
		await process_frame
	for mode in ["on", "reduced"]:
		AnimationSettings.set_mode(mode)
		var a := Vector2i(10, 5)
		var b := Vector2i(11, 5)
		_reset(a)
		_move_hero(a, b)
		var s := anim.stand_in(b)
		var seen := {"textures": [], "regions": [], "ys": [], "scales": [], "flip": false}
		await _watch(s, seen)
		var base_y := map.foreground_layer().map_to_local(b).y
		var hopped: bool = seen["ys"].any(func(y): return y < base_y - 1.0)
		var squashed: bool = seen["scales"].any(func(sc): return not sc.is_equal_approx(Vector2.ONE))
		if walks > 0:
			var cycle := true
			for i in walks:
				cycle = cycle and Rect2(tileset.action_region(HERO_TILE, "walk", i)) in seen["regions"]
			_check(cycle, "%s, %s: a step plays the walk cycle" % [id, mode])
			_check(not hopped and not squashed, "%s, %s: walk frames take the hop's place" % [id, mode])
		else:
			_check(tileset.frame1_texture in seen["textures"] and tileset.texture in seen["textures"],
					"%s, %s: a step shows frame 1 between frame 0" % [id, mode])
			_check(hopped == (mode == "on") and squashed == (mode == "on"),
					"%s: a step %s" % [mode, "hops and squashes" if mode == "on" else "neither hops nor squashes"])
		_check(seen["flip"] == MapAnimator.ART_FACES_LEFT, "%s: walking right turns the sprite right" % mode)
		anim.update_idle(0.0)
		var alt := map.foreground_layer().get_cell_alternative_tile(b)
		_check(alt & TileSetAtlasSource.TRANSFORM_FLIP_H != 0
				and map.foreground_layer().get_cell_atlas_coords(b) == map.tile_coords(HERO_TILE),
				"%s: it keeps facing right after the step, on the same tile" % mode)
		anim.note_waiting()
		_move_hero(b, a)
		_check(anim.stand_in(a) != null and not anim.stand_in(a).flip_h, "%s: walking left turns it back" % mode)
		anim.finish_all()


func _children_left() -> int:
	var n := 0
	for c in anim.get_children():
		if not c.is_queued_for_deletion():
			n += 1
	return n


func _effect_marks() -> Array:
	var marks := []
	for c in anim.get_children():
		if c is CreatureEffect and not c.is_queued_for_deletion():
			marks.append(c.kind)
	return marks


## The hero next to a jackal, ready for an attack: [hero, jackal].
func _face_off() -> Array[Vector2i]:
	var hero := Vector2i(10, 5)
	var jackal := Vector2i(11, 5)
	_reset(hero)
	_glyph(jackal, JACKAL_GLYPH, JACKAL_TILE, "d")
	anim.note_status("hp_max", "20")
	anim.note_status("hp", "20")
	anim.commit()
	anim.note_waiting()
	return [hero, jackal]


func _test_attack_effects() -> void:
	AnimationSettings.set_mode("on")
	var cells := _face_off()
	anim.note_command("move", "l", cells[1])
	anim.note_message("You hit the jackal.")
	anim.commit()
	_check(anim.active_count("lunge") == 1 and anim.active_count("effect") == 1
			and anim.active_count("burst") == 1 and anim.active_count("recoil") == 1
			and anim.active_count("puff") == 0, "a hit: lunge, mark, sparks and recoil")
	_check(_effect_marks().has(CreatureEffect.SLASH), "the hero's hit draws a slash")
	await _seconds(MapAnimator.WINDUP_SEC * 0.6)
	await process_frame
	var s := anim.stand_in(cells[0])
	_check(s != null and s.position.x < map.foreground_layer().map_to_local(cells[0]).x,
			"the hero winds up (pulls back) before the lunge")
	anim.finish_all()
	await process_frame
	_check(_children_left() == 0 and anim.active_count() == 0, "finish_all() leaves no sprite or effect")

	anim.note_waiting()
	anim.note_message("You miss the jackal.")
	anim.commit()
	_check(anim.active_count("effect") == 1 and anim.active_count("burst") == 0
			and anim.active_count("recoil") == 0 and anim.active_count("puff") == 1
			and anim.active_count("sidestep") == 1 and anim.active_count("flash") == 0,
			"a miss: a whiff, a puff and a sidestep, no sparks")
	var whiffs := anim.get_children().filter(func(c): return c is CreatureEffect and c.whiff)
	_check(whiffs.size() == 1, "the missed slash is drawn as a whiff")

	for verb in [["claws", CreatureEffect.CLAW], ["bites", CreatureEffect.BITE], ["hits", CreatureEffect.SLASH]]:
		anim.note_waiting()
		anim.note_message("The jackal %s!" % verb[0])
		anim.commit()
		_check(anim.stand_in(cells[1]) != null and _effect_marks().has(verb[1])
				and anim.active_count("burst") == 1 and anim.active_count("recoil") == 1,
				"the jackal %s: it lunges, with a %s mark, sparks, and the hero recoils" % verb)
	anim.note_waiting()
	anim.note_message("The jackal misses!")
	anim.commit()
	_check(anim.active_count("sidestep") == 1 and anim.active_count("burst") == 0,
			"a monster's miss: the hero sidesteps, no sparks")

	AnimationSettings.set_mode("reduced")
	anim.note_waiting()
	anim.note_message("You hit the jackal.")
	anim.commit()
	_check(anim.active_count("effect") == 1 and anim.active_count("lunge") == 0
			and anim.active_count("burst") == 0 and anim.active_count("recoil") == 0,
			"reduced: the mark only, no wind-up, lunge, sparks or recoil")
	anim.finish_all()
	await process_frame
	_check(_children_left() == 0, "no effect left after finish_all() in reduced")


## Flash sprites over `cell`: [on its stand-in, loose on the animator].
func _flashes(cell: Vector2i) -> Array:
	var is_flash := func(c): return c is Sprite2D and c.material is CanvasItemMaterial \
			and not c.is_queued_for_deletion()
	var holder := anim.stand_in(cell)
	var on := holder.get_children().filter(is_flash) if holder != null else []
	var loose := anim.get_children().filter(func(c): return is_flash.call(c) \
			and c.position == map.foreground_layer().map_to_local(cell))
	return [on, loose]


## A hit's flash goes on the recoiling sprite, turned the same way, and a
## killing blow knocks nothing back.
func _test_flash_rides_recoil() -> void:
	AnimationSettings.set_mode("on")
	var cells := _face_off()
	anim.note_command("move", "l", cells[1])
	anim.note_message("You hit the jackal.")
	anim.commit()
	var f := _flashes(cells[1])
	_check(anim.active_count("recoil") == 1 and f[0].size() == 1 and f[1].is_empty(),
			"the jackal's flash rides on its recoiling sprite, none left on its square")
	_check(f[0].size() == 1 and f[0][0].flip_h == anim.stand_in(cells[1]).flip_h,
			"the jackal's flash faces the way the jackal does")
	anim.finish_all()

	# The hero faces right after attacking right; a bite flashes it while it recoils.
	anim.note_waiting()
	anim.note_message("The jackal bites!")
	anim.note_status("hp", "18")
	anim.commit()
	var hero := anim.stand_in(cells[0])
	f = _flashes(cells[0])
	_check(hero != null and hero.flip_h == MapAnimator.ART_FACES_LEFT and f[0].size() == 1
			and f[0][0].flip_h == hero.flip_h,
			"the right-facing hero flashes the right way round on its recoiling sprite")
	anim.finish_all()

	anim.note_waiting()
	_glyph(cells[1], 3000, JACKAL_TILE, "%", MapAnimator.MG_CORPSE)
	anim.note_message("You kill the jackal!")
	anim.commit()
	_check(anim.active_count("burst") == 1 and anim.active_count("recoil") == 0
			and anim.active_count("flash") == 0,
			"a killing blow: sparks, but the corpse neither recoils nor flashes")
	anim.finish_all()
	await process_frame
	_check(_children_left() == 0, "no sprite left after the kill")


## What `cell` showed while idle ran for `sec` seconds: sources, alternatives
## and atlas coordinates seen.
func _idle_over(cell: Vector2i, sec: float) -> Dictionary:
	var seen := {"sources": {}, "alts": {}, "coords": {}}
	var layer := map.foreground_layer()
	var t := 0.0
	while t < sec:
		anim.update_idle(MapAnimator.IDLE_TICK_SEC)
		t += MapAnimator.IDLE_TICK_SEC
		seen["sources"][layer.get_cell_source_id(cell)] = true
		seen["alts"][layer.get_cell_alternative_tile(cell)] = true
		seen["coords"][layer.get_cell_atlas_coords(cell)] = true
	return seen


func _test_idle() -> void:
	var jackal := Vector2i(30, 8)
	var hero := Vector2i(10, 5)
	for id in ["dawnlike_hd", "dawnlike", "lantern"]:
		Tilesets.select(id)
		AnimationSettings.set_mode("on")
		_reset(hero)
		_glyph(jackal, JACKAL_GLYPH, JACKAL_TILE, "d")
		var seen := _idle_over(jackal, 3.0)
		_check(seen["sources"].has(0) and seen["sources"].has(MapAnimator.FRAME_SOURCE)
				and seen["coords"].size() == 1 and seen["coords"].has(map.tile_coords(JACKAL_TILE)),
				"%s: an idle jackal alternates frames 0 and 1 on its own tile" % id)
		_check(_idle_over(hero, 3.0)["sources"].has(MapAnimator.FRAME_SOURCE), "%s: the hero idles too" % id)
		var src := map.foreground_layer().tile_set.get_source(MapAnimator.FRAME_SOURCE) as TileSetAtlasSource
		_check(src != null and src.texture.get_size() == map.tileset.texture.get_size(),
				"%s: the frame atlas is laid out like the map's atlas" % id)
		_floor(Vector2i(31, 8))
		_check(_idle_over(Vector2i(31, 8), 1.0)["sources"].keys() == [0],
				"%s: idle leaves a square with no creature alone" % id)

	# Two creatures do not idle in step.
	Tilesets.select("dawnlike")
	_reset(hero)
	var other := Vector2i(33, 9)
	_glyph(jackal, JACKAL_GLYPH, JACKAL_TILE, "d")
	_glyph(other, JACKAL_GLYPH, JACKAL_TILE, "d")
	var differ := false
	for i in 60:
		anim.update_idle(MapAnimator.IDLE_TICK_SEC)
		if map.foreground_layer().get_cell_source_id(jackal) != map.foreground_layer().get_cell_source_id(other):
			differ = true
	_check(differ, "two jackals idle out of step")

	# A glide onto a square: idle leaves the hidden square alone.
	anim.commit()
	anim.note_waiting()
	_floor(jackal)
	var step := jackal + Vector2i(-1, 0)
	_glyph(step, JACKAL_GLYPH, JACKAL_TILE, "d")
	anim.commit()
	_check(anim.stand_in(step) != null, "the jackal steps")
	var during := _idle_over(step, 0.06)
	_check(during["alts"].keys() == [MapAnimator.HIDDEN_ALT] and during["sources"].keys() == [0],
			"idle never fights a glide")
	anim.finish_all()

	# NetHack's own tiles have one frame: they breathe instead.
	Tilesets.select("nethack")
	_reset(hero)
	_glyph(jackal, JACKAL_GLYPH, JACKAL_TILE, "d")
	_check(map.tileset.frame_count(JACKAL_TILE) == 1, "NetHack's jackal has one frame")
	var nh := _idle_over(jackal, 3.0)
	_check(nh["alts"].has(MapAnimator.BOB_ALT) and nh["alts"].has(0)
			and not nh["sources"].has(MapAnimator.FRAME_SOURCE),
			"a one-frame tile breathes (bob alternative) instead")
	var bob := (map.foreground_layer().tile_set.get_source(0) as TileSetAtlasSource) \
			.get_tile_data(map.tile_coords(JACKAL_TILE), MapAnimator.BOB_ALT)
	_check(bob.texture_origin.y >= 1, "the breath lifts the tile")
	AnimationSettings.set_mode("reduced")
	_check(not _idle_over(jackal, 3.0)["alts"].has(MapAnimator.BOB_ALT), "reduced: no breathing bob")
	Tilesets.select("dawnlike")
	_reset(hero)
	_glyph(jackal, JACKAL_GLYPH, JACKAL_TILE, "d")
	_check(_idle_over(jackal, 3.0)["sources"].has(MapAnimator.FRAME_SOURCE), "reduced: frames still alternate")

	# Off stops idle and shows frame 0; on starts it again.
	AnimationSettings.set_mode("on")
	_idle_over(jackal, 0.6)
	AnimationSettings.set_mode("off")
	var off := _idle_over(jackal, 2.0)
	_check(anim.idle_count() == 0 and off["sources"].keys() == [0] and off["alts"].keys() == [0],
			"off: idle stops, frame 0 at rest")
	AnimationSettings.set_mode("on")
	# Watched over two seconds, not at one instant: a jackal on frame 0 and
	# unflipped counts as at rest, wherever the idle clock happens to be.
	var restarted := false
	for i in ceili(2.0 / MapAnimator.IDLE_TICK_SEC):
		anim.update_idle(MapAnimator.IDLE_TICK_SEC)
		restarted = restarted or anim.idle_count() > 0
	_check(restarted, "idle starts again when animations are back on")
	# A level change forgets every creature.
	anim.note_waiting()
	anim.note_cleared()
	map.clear_map()
	anim.update_idle(1.0)
	_check(anim.idle_count() == 0 and _children_left() == 0, "a level change leaves nothing idling")
	# A tileset switch while idling puts the cells back first.
	_glyph(jackal, JACKAL_GLYPH, JACKAL_TILE, "d")
	var t := 0.0
	while map.foreground_layer().get_cell_source_id(jackal) != MapAnimator.FRAME_SOURCE and t < 3.0:
		anim.update_idle(MapAnimator.IDLE_TICK_SEC)
		t += MapAnimator.IDLE_TICK_SEC
	Tilesets.select("dawnlike_hd")
	_check(map.foreground_layer().get_cell_source_id(jackal) == 0
			and map.foreground_layer().get_cell_atlas_coords(jackal) == map.tile_coords(JACKAL_TILE),
			"a tileset switch puts idling cells back on their own tile first")
	_check(_idle_over(jackal, 3.0)["sources"].has(MapAnimator.FRAME_SOURCE), "and they idle again at the new size")
	anim.finish_all()


func _test_setting_saved() -> void:
	var cfg := ConfigFile.new()
	cfg.load(AnimationSettings.settings_path)
	cfg.set_value("tiles", "set", "other")
	cfg.save(AnimationSettings.settings_path)
	AnimationSettings.set_mode("reduced")
	AnimationSettings.reload()
	_check(AnimationSettings.mode() == "reduced", "the setting is read back")
	cfg = ConfigFile.new()
	cfg.load(AnimationSettings.settings_path)
	_check(cfg.get_value("tiles", "set", "") == "other", "other sections are kept")
	_check(AnimationSettings.next_mode() == "off", "next_mode() moves to the next mode")


func _finish() -> void:
	DirAccess.remove_absolute(AnimationSettings.settings_path)
	DirAccess.remove_absolute(DIR)
	if failures.is_empty():
		print("MAP ANIMATOR TEST PASSED")
		quit(0)
	else:
		print("MAP ANIMATOR TEST FAILED: ", ", ".join(failures))
		quit(1)
