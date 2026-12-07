## Animations over the dungeon map: creatures glide between squares, an
## attacker lunges and its target flashes, a new level fades in, a picked-up
## item hops over the hero, and the camera shakes on a heavy hit.
##
## Everything is read from what NetHackSession already reports: map cells,
## the hero's position, messages, status and inventory. The animator draws
## sprites cut from whatever atlas texture a cell's tile resolves to, so it
## works with any tileset, and never changes which tile a cell shows: while a
## sprite stands in for a cell, the cell is drawn with a transparent
## alternative of its own tile.
##
## Nothing waits on an animation. Every one is fire-and-forget, and the first
## event of the next update (anything after NetHack asked for input) finishes
## all of them at once.
class_name MapAnimator
extends Node2D

## An animation started: glide, lunge, flash, fade, bounce or shake.
signal animation_started(kind: String)

const GLIDE_SEC := 0.1
const REDUCED_GLIDE_SEC := 0.06
const LUNGE_SEC := 0.14
## How far a lunge reaches toward its target, in tiles.
const LUNGE_REACH := 0.35
const FLASH_SEC := 0.2
const FADE_SEC := 0.3
const REDUCED_FADE_SEC := 0.15
const BOUNCE_SEC := 0.32
## How high a picked-up item hops, in tiles.
const BOUNCE_HEIGHT := 0.6
const SHAKE_SEC := 0.25
## Shake amplitude, in tiles.
const SHAKE_AMPLITUDE := 0.2
## A hit that takes more than this share of maximum HP shakes the camera.
const BIG_HIT_FRACTION := 0.2
## A move farther than this (in squares, either axis) snaps instead of gliding.
const MAX_GLIDE_CELLS := 2
## The alternative tile id that draws a cell's tile fully transparent.
const HIDDEN_ALT := 4096
const FLASH_COLOR := Color(1.0, 0.45, 0.35, 0.9)

## NetHack's MG_* glyph flags.
const MG_HERO := 0x1
const MG_CORPSE := 0x2
const MG_INVIS := 0x4
const MG_DETECT := 0x8
const MG_PET := 0x10
const MG_RIDDEN := 0x20
const MG_STATUE := 0x40
const MG_OBJPILE := 0x80
## Map symbols that are creatures besides letters, in NetHack's default symbols.
const CREATURE_SYMBOLS := "@&';:~"

const DIRECTION_KEYS := {
	"h": Vector2i(-1, 0), "l": Vector2i(1, 0), "k": Vector2i(0, -1), "j": Vector2i(0, 1),
	"y": Vector2i(-1, -1), "u": Vector2i(1, -1), "b": Vector2i(-1, 1), "n": Vector2i(1, 1),
}

var map_view: MapView
var camera: Camera2D

var _hero_attack := RegEx.create_from_string(
	"^You (miss|hit|smite|kill|destroy|bite|kick|strike|bash|butt|sting|touch|slash|stab|whack|thrust|pummel)\\b")
var _monster_attack := RegEx.create_from_string(
	"^(?!You\\b|Your\\b).+ (bites|hits|misses|stings|butts|kicks|claws|touches|scratches|strikes|lashes|smites|whips|bashes|headbutts|gores)( you)?[!.]")
var _pickup := RegEx.create_from_string("^([a-zA-Z$]) - ")

## Creature glyphs on the map (not the hero), by cell.
var _creatures := {}
var _pets := {}
## Changes since the last commit: cells a creature left / arrived on.
var _vacated := {}
var _arrived := {}
var _hero := Vector2i(-1, -1)
var _hero_from := Vector2i(-1, -1)
var _hero_moved := false
var _last_dir := Vector2i.ZERO
var _waiting := false
var _cleared_in_update := false
var _level_changed := false
var _faded_in_update := false
var _level_key := ""
var _depth := ""
var _dungeon := ""
var _hp := -1
var _hp_max := -1
var _hp_lost := 0
## Hero attacks seen this update: true for a hit, false for a miss.
var _hero_attacks: Array[bool] = []
var _monster_attacked := false
var _pickups: Array[String] = []
var _inventory_tiles := {}
var _inventory_counts := {}
var _inventory_known := false
## Letters that are new or grew in this update; only those count as pickups,
## since NetHack prints the same "f - a dagger." line on wield, identify etc.
var _gained := {}
## A direction key is a move only while NetHack waits for a command or a
## direction; otherwise it answers some other prompt.
var _direction_keys_move := false

## Running animations: {kind, tween, cells, done}.
var _active: Array[Dictionary] = []
## Sprites standing in for hidden cells.
var _stand_ins := {}


## Connect to a session. The animator must be a child of the MapView.
func attach(session: NetHackSession, follow_camera: Camera2D = null) -> void:
	map_view = get_parent() as MapView
	camera = follow_camera
	session.map_glyph.connect(func(x, y, glyph, _tile, ch, _color, flags, _bg, _bg_tile):
		note_glyph(x, y, glyph, ch, flags))
	session.map_cleared.connect(note_cleared)
	session.player_moved.connect(note_hero)
	session.map_flushed.connect(commit)
	session.status_changed.connect(func(field, value, _c, _p): note_status(field, value))
	session.status_flushed.connect(commit)
	session.message.connect(func(text, _a): note_message(text))
	session.inventory_changed.connect(note_inventory)
	session.input_requested.connect(note_waiting.bind(true))
	session.prompt_requested.connect(func(_q, _c, _d, _r): note_waiting())
	session.direction_requested.connect(func(_q, _r): note_waiting(true))
	session.text_requested.connect(func(_p, _k, _r): note_waiting())
	session.menu_requested.connect(func(_w, _p, _h, _i, _r): note_waiting())
	session.text_window_requested.connect(func(_w, _l, _r): note_waiting())
	session.game_ended.connect(func(_s, _o, _v): finish_all())


## The map and camera to animate, without connecting to a session.
func setup(view: MapView, follow_camera: Camera2D = null) -> void:
	map_view = view
	camera = follow_camera


# --- what the session reports ---------------------------------------------------

## NetHack waits for the player: the next event starts a new update.
func note_waiting(for_command_or_direction := false) -> void:
	_waiting = true
	_direction_keys_move = for_command_or_direction


func note_glyph(x: int, y: int, glyph: int, ch: int, flags: int) -> void:
	_begin_update()
	var cell := Vector2i(x, y)
	if _stand_ins.has(cell):
		_finish_cell(cell)
	var was: int = _creatures.get(cell, -1)
	var now := glyph if is_creature(glyph, ch, flags) and flags & MG_HERO == 0 else -1
	if was == now:
		return
	if was >= 0:
		_creatures.erase(cell)
		_pets.erase(cell)
		if _arrived.get(cell, -1) == was:
			_arrived.erase(cell)
		else:
			_vacated[cell] = was
	if now >= 0:
		_creatures[cell] = now
		if flags & MG_PET:
			_pets[cell] = true
		if _vacated.get(cell, -1) == now:
			_vacated.erase(cell)
		else:
			_arrived[cell] = now


func note_cleared() -> void:
	_begin_update()
	finish_all()
	_creatures.clear()
	_pets.clear()
	_vacated.clear()
	_arrived.clear()
	_cleared_in_update = true


func note_hero(x: int, y: int) -> void:
	_begin_update()
	if not _hero_moved:
		_hero_from = _hero
		_hero_moved = true
	_hero = Vector2i(x, y)


func note_status(field: String, value: String) -> void:
	_begin_update()
	match field:
		"hp":
			var hp := value.to_int()
			if _hp >= 0 and hp < _hp:
				_hp_lost += _hp - hp
			_hp = hp
		"hp_max":
			_hp_max = value.to_int()
		"depth":
			_depth = value
		"dungeon":
			_dungeon = value
	if field == "depth" or field == "dungeon":
		var key := "%s/%s" % [_dungeon, _depth]
		if key != _level_key:
			_level_key = key
			_level_changed = true


func note_message(text: String) -> void:
	_begin_update()
	var m := _hero_attack.search(text)
	if m != null:
		_hero_attacks.append(m.get_string(1) != "miss")
	elif _monster_attack.search(text) != null:
		_monster_attacked = true
	var p := _pickup.search(text)
	if p != null:
		_pickups.append(p.get_string(1))


func note_inventory(items: Array) -> void:
	_begin_update()
	_inventory_tiles.clear()
	var counts := {}
	for item in items:
		var letter := str(item.get("letter", ""))
		_inventory_tiles[letter] = int(item.get("tile", -1))
		counts[letter] = int(item.get("quantity", 1))
		if _inventory_known and counts[letter] > int(_inventory_counts.get(letter, 0)):
			_gained[letter] = true
	_inventory_counts = counts
	_inventory_known = true
	_start_bounces()


## A command sent to NetHack: remembers the direction of the last move, so an
## attack knows its target.
func note_command(kind: String, keys: String, cell: Vector2i) -> void:
	_last_dir = Vector2i.ZERO
	if kind == "move" and _hero.x >= 0 and cell.x >= 0:
		_last_dir = cell - _hero
	elif _direction_keys_move and keys.length() == 1 and DIRECTION_KEYS.has(keys.to_lower()):
		_last_dir = DIRECTION_KEYS[keys.to_lower()]


## Start the animations for what this update changed so far.
func commit() -> void:
	_commit_moves()
	_commit_attacks()
	_commit_hits()
	_start_bounces()
	if _cleared_in_update and _level_changed and not _faded_in_update:
		_faded_in_update = true
		_fade_in()


## Finish every running animation now, leaving the map as NetHack drew it.
func finish_all() -> void:
	for i in range(_active.size() - 1, -1, -1):
		if i < _active.size():
			_end(_active[i])


func active_count(kind := "") -> int:
	var n := 0
	for a in _active:
		if kind == "" or a.kind == kind:
			n += 1
	return n


func stand_in(cell: Vector2i) -> Sprite2D:
	return _stand_ins.get(cell)


## A creature on the map in NetHack's glyph flags and default symbols: a
## monster, pet or the hero, not a statue, corpse, remembered "I" or warning.
static func is_creature(glyph: int, ch: int, flags: int) -> bool:
	if glyph < 0 or flags & (MG_CORPSE | MG_INVIS | MG_STATUE | MG_OBJPILE):
		return false
	if flags & (MG_HERO | MG_PET | MG_DETECT | MG_RIDDEN):
		return true
	if ch <= 32 or ch > 126:
		return false
	var c := char(ch)
	return (c >= "a" and c <= "z") or (c >= "A" and c <= "Z") or CREATURE_SYMBOLS.contains(c)


static func chebyshev(a: Vector2i, b: Vector2i) -> int:
	return maxi(absi(a.x - b.x), absi(a.y - b.y))


# --- updates ----------------------------------------------------------------

func _begin_update() -> void:
	if not _waiting:
		return
	_waiting = false
	finish_all()
	_cleared_in_update = false
	_level_changed = false
	_faded_in_update = false
	_hero_moved = false
	_hero_attacks.clear()
	_monster_attacked = false
	_pickups.clear()
	_gained.clear()
	_hp_lost = 0


func _commit_moves() -> void:
	if _hero_moved:
		_hero_moved = false
		if _hero_from.x >= 0 and not _cleared_in_update \
				and chebyshev(_hero_from, _hero) <= MAX_GLIDE_CELLS:
			_glide(_hero_from, _hero)
	for cell in _arrived:
		var glyph: int = _arrived[cell]
		var best := Vector2i(-1, -1)
		var best_d := MAX_GLIDE_CELLS + 1
		for left in _vacated:
			var d := chebyshev(left, cell)
			if _vacated[left] == glyph and d < best_d:
				best = left
				best_d = d
		if best.x >= 0:
			_vacated.erase(best)
			_glide(best, cell)
	_arrived.clear()
	_vacated.clear()


func _commit_attacks() -> void:
	for hit in _hero_attacks:
		var target := _hero + _last_dir if _last_dir != Vector2i.ZERO else _single_adjacent(false)
		if _hero.x < 0 or target.x < 0:
			continue
		_lunge(_hero, target)
		if hit:
			_flash(target, LUNGE_SEC * 0.5)
	_hero_attacks.clear()
	if _monster_attacked:
		_monster_attacked = false
		var attacker := _single_adjacent(true)
		if attacker.x >= 0:
			_lunge(attacker, _hero)


func _commit_hits() -> void:
	if _hp_lost <= 0 or _hero.x < 0:
		return
	_flash(_hero)
	if _hp_max > 0 and _hp_lost > _hp_max * BIG_HIT_FRACTION:
		_shake()
	_hp_lost = 0


## The one creature next to the hero (hostile only, if asked), or (-1, -1)
## when there is none or more than one.
func _single_adjacent(hostile_only: bool) -> Vector2i:
	var found := Vector2i(-1, -1)
	for cell in _creatures:
		if chebyshev(cell, _hero) != 1 or (hostile_only and _pets.has(cell)):
			continue
		if found.x >= 0:
			return Vector2i(-1, -1)
		found = cell
	return found


# --- effects ------------------------------------------------------------------

func _mode() -> String:
	return AnimationSettings.mode()


func _layer() -> TileMapLayer:
	return map_view.foreground_layer()


func _cell_position(cell: Vector2i) -> Vector2:
	return _layer().map_to_local(cell)


## A sprite showing the foreground tile of `cell`, or null for an empty cell.
func _sprite_of(cell: Vector2i) -> Sprite2D:
	var layer := _layer()
	var src := layer.get_cell_source_id(cell)
	if src < 0:
		return null
	var source := layer.tile_set.get_source(src) as TileSetAtlasSource
	if source == null:
		return null
	var s := Sprite2D.new()
	s.texture = source.texture
	s.region_enabled = true
	s.region_rect = source.get_tile_texture_region(layer.get_cell_atlas_coords(cell))
	return s


## Hide `cell`'s foreground tile behind a sprite of it; returns the sprite,
## or null when the cell is empty or already stood in for.
func _stand_in_for(cell: Vector2i) -> Sprite2D:
	if _stand_ins.has(cell):
		return null
	var layer := _layer()
	var s := _sprite_of(cell)
	if s == null:
		return null
	var src := layer.get_cell_source_id(cell)
	var coords := layer.get_cell_atlas_coords(cell)
	var alt := layer.get_cell_alternative_tile(cell)
	var source := layer.tile_set.get_source(src) as TileSetAtlasSource
	if not source.has_alternative_tile(coords, HIDDEN_ALT):
		source.create_alternative_tile(coords, HIDDEN_ALT)
		source.get_tile_data(coords, HIDDEN_ALT).modulate = Color(1, 1, 1, 0)
	layer.set_cell(cell, src, coords, HIDDEN_ALT)
	s.set_meta("restore", [src, coords, alt])
	s.position = _cell_position(cell)
	add_child(s)
	_stand_ins[cell] = s
	return s


func _release(cell: Vector2i) -> void:
	var s: Sprite2D = _stand_ins.get(cell)
	_stand_ins.erase(cell)
	if s == null or not is_instance_valid(s):
		return
	var r: Array = s.get_meta("restore")
	var layer := _layer()
	# Put the tile back only if NetHack has not drawn something else since.
	if layer.get_cell_source_id(cell) == r[0] and layer.get_cell_atlas_coords(cell) == r[1] \
			and layer.get_cell_alternative_tile(cell) == HIDDEN_ALT:
		layer.set_cell(cell, r[0], r[1], r[2])
	# A flash riding on the sprite stays where it is and runs to its end.
	for child in s.get_children():
		child.reparent(self)
	s.queue_free()


func _run(kind: String, tween: Tween, cells: Array, done: Callable) -> void:
	var entry := {"kind": kind, "tween": tween, "cells": cells, "done": done}
	_active.append(entry)
	tween.finished.connect(func(): _end(entry))
	animation_started.emit(kind)


func _end(entry: Dictionary) -> void:
	var i := _active.find(entry)
	if i < 0:
		return
	_active.remove_at(i)
	var tween: Tween = entry.tween
	if tween.is_valid():
		tween.kill()
	entry.done.call()


func _finish_cell(cell: Vector2i) -> void:
	for i in range(_active.size() - 1, -1, -1):
		if i < _active.size() and cell in _active[i].cells:
			_end(_active[i])
	_release(cell)


func _glide(from: Vector2i, to: Vector2i) -> void:
	var mode := _mode()
	if mode == "off" or from == to:
		return
	var s := _stand_in_for(to)
	if s == null:
		return
	s.position = _cell_position(from)
	var tween := create_tween()
	tween.tween_property(s, "position", _cell_position(to),
			REDUCED_GLIDE_SEC if mode == "reduced" else GLIDE_SEC) \
			.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	_run("glide", tween, [to], _release.bind(to))


func _lunge(from: Vector2i, toward: Vector2i) -> void:
	if _mode() != "on" or from == toward:
		return
	var s := _stand_in_for(from)
	if s == null:
		return
	var home := _cell_position(from)
	var reach := home + (_cell_position(toward) - home).normalized() \
			* LUNGE_REACH * _layer().tile_set.tile_size.x
	var tween := create_tween()
	tween.tween_property(s, "position", reach, LUNGE_SEC * 0.4) \
			.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.tween_property(s, "position", home, LUNGE_SEC * 0.6) \
			.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	_run("lunge", tween, [from], _release.bind(from))


## Brighten `cell`'s tile for a moment, after `delay` seconds.
func _flash(cell: Vector2i, delay := 0.0) -> void:
	if _mode() == "off":
		return
	var s := _sprite_of(cell)
	if s == null:
		return
	var mat := CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	s.material = mat
	s.modulate = Color(FLASH_COLOR, 0.0)
	var holder: Sprite2D = _stand_ins.get(cell)
	if holder != null:
		holder.add_child(s)
	else:
		s.position = _cell_position(cell)
		add_child(s)
	var tween := create_tween()
	if delay > 0.0:
		tween.tween_interval(delay)
	tween.tween_property(s, "modulate:a", FLASH_COLOR.a, 0.0)
	tween.tween_property(s, "modulate:a", 0.0, FLASH_SEC).set_ease(Tween.EASE_IN)
	_run("flash", tween, [cell], func():
		if is_instance_valid(s):
			s.queue_free())


func _fade_in() -> void:
	var mode := _mode()
	if mode == "off":
		return
	map_view.modulate.a = 0.0
	var tween := create_tween()
	tween.tween_property(map_view, "modulate:a", 1.0,
			REDUCED_FADE_SEC if mode == "reduced" else FADE_SEC)
	_run("fade", tween, [], func(): map_view.modulate.a = 1.0)


func _start_bounces() -> void:
	if _pickups.is_empty() or _hero.x < 0:
		return
	var left: Array[String] = []
	for letter in _pickups:
		if _gained.has(letter):
			_gained.erase(letter)
			_bounce(int(_inventory_tiles.get(letter, -1)))
		else:
			left.append(letter)
	_pickups = left


func _bounce(tile: int) -> void:
	if _mode() != "on" or tile < 0:
		return
	var tex := map_view.tile_texture(tile)
	if tex == null:
		return
	var s := Sprite2D.new()
	s.texture = tex
	var start := _cell_position(_hero)
	s.position = start
	add_child(s)
	var up := start - Vector2(0, BOUNCE_HEIGHT * _layer().tile_set.tile_size.y)
	var tween := create_tween()
	tween.tween_property(s, "position", up, BOUNCE_SEC * 0.4) \
			.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.tween_property(s, "position", start, BOUNCE_SEC * 0.35) \
			.set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
	tween.tween_property(s, "modulate:a", 0.0, BOUNCE_SEC * 0.25)
	_run("bounce", tween, [], func():
		if is_instance_valid(s):
			s.queue_free())


func _shake() -> void:
	if _mode() != "on" or camera == null:
		return
	var amplitude := SHAKE_AMPLITUDE * _layer().tile_set.tile_size.x
	var tween := create_tween()
	tween.tween_method(_shake_step.bind(amplitude), 0.0, 1.0, SHAKE_SEC)
	_run("shake", tween, [], func(): camera.offset = Vector2.ZERO)


## A decaying wobble: two sines at different rates, fading out linearly.
func _shake_step(t: float, amplitude: float) -> void:
	camera.offset = Vector2(sin(t * 47.0), cos(t * 61.0)) * amplitude * (1.0 - t)
