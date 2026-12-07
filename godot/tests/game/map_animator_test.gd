## Headless test for the map animations, fed session events without a game.
##
##   godot --headless --path godot -s res://tests/game/map_animator_test.gd
##
## Exits 0 on pass.
extends SceneTree

const DIR := "user://map_animator_test"
const HERO_TILE := 340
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
