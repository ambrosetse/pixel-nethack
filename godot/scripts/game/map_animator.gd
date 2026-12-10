## Animations over the dungeon map: creatures walk between squares, an
## attacker winds up and lunges with a slash, claw or bite drawn on its target
## (sparks and a recoil on a hit, a whiff and a sidestep on a miss), every
## creature idles in place, a new level fades in, a picked-up item hops over
## the hero, and the camera shakes on a heavy hit.
##
## Everything is read from what NetHackSession already reports: map cells,
## the hero's position, messages, status and inventory. The animator draws
## sprites cut from whatever atlas texture a cell's tile resolves to, so it
## works with any tileset, and never changes which tile a cell shows: while a
## sprite stands in for a cell, the cell is drawn with a transparent
## alternative of its own tile.
##
## Idle motion needs no sprites: a creature's cell is switched between the
## map's own atlas and atlases of its later frames laid out the same way (so
## its atlas coordinates, and the tile it reports, never change), each frame
## for its own time where the tileset gives one, and a single-frame tile
## breathes through an alternative tile drawn a pixel or so higher. Facing is
## the cell's horizontal flip.
##
## Where the tileset gives a creature frames for an event (MapTileset
## "actions"), they replace the generic motion's look: walk frames across a
## move's glide instead of the hop, attack frames through the lunge, hurt
## frames through the recoil and flash, and death frames, then a fade, where
## a creature the hero killed stood. A creature keeps the variant it was
## first seen with while it is tracked moving (MapView.set_carried_variant()).
## A container under the hero with "open" frames opens on its badge when
## NetHack asks what to do with it, and shuts at the next update.
##
## Where the tileset has a paperdoll, the hero is drawn composed from its
## body and gear (`paperdoll`): its cell takes its frames from hero atlases
## holding the composed frames where the hero's tile is, so it idles and
## acts like any creature, and its atlas coordinates never change.
##
## While the hero rides (MapView.set_rider()), the hero's cell shows the
## steed and the rider is a sprite above the steed's back, toward its rear
## so the steed's head shows: the composed hero where the tileset has a
## paperdoll body for the hero's tile, else the hero's own tile, playing its
## idle. It follows the steed's sprite through a walk or
## a lunge, faces its way, and flashes with it.
##
## Nothing waits on an animation. Every one is fire-and-forget, and the first
## event of the next update (anything after NetHack asked for input) finishes
## all of them at once.
class_name MapAnimator
extends Node2D

## An animation started: glide, lunge, flash, fade, bounce or shake.
signal animation_started(kind: String)

const GLIDE_SEC := 0.14
const REDUCED_GLIDE_SEC := 0.1
## How high a walking step hops, in tiles.
const STEP_HOP := 0.12
## How far a step squashes and stretches (share of the tile's height).
const STEP_SQUASH := 0.12
## The share of a step that shows the second frame, around its middle.
const STEP_FRAME_SHARE := 0.5
## Each death frame shows this long; then the sprite fades out.
const DEATH_FRAME_SEC := 0.12
const DEATH_FADE_SEC := 0.2
## Each frame of a container opening shows this long; the last stays.
const OPEN_FRAME_SEC := 0.08
const LUNGE_SEC := 0.16
## The pull-back before a lunge, and how far back it goes, in tiles.
const WINDUP_SEC := 0.07
const WINDUP_REACH := 0.12
const EFFECT_SEC := 0.24
const BURST_SEC := 0.22
## A hit target is knocked back this far (tiles); a missed one steps aside.
const RECOIL_REACH := 0.14
const RECOIL_SEC := 0.16
const SIDESTEP_REACH := 0.18
## Effects for a second and later attack in one update start this much later.
const ATTACK_STAGGER_SEC := 0.1
## How far a lunge reaches toward its target, in tiles.
const LUNGE_REACH := 0.35
const FLASH_SEC := 0.28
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
## The alternative tile id that draws a cell's tile fully transparent. It
## must stay under 4096: from TileSetAtlasSource.TRANSFORM_FLIP_H (4096) up,
## an id's high bits are transforms, so 4096 itself is alternative 0
## flipped, and hiding it would hide the tile everywhere.
const HIDDEN_ALT := 4094
## The alternative tile id drawn a breath higher, for idling; under 4096 too.
const BOB_ALT := 4093
## The first atlas source id the animator adds to the foreground layer's
## tile set: the map's second frames, in the map atlas's layout.
const FRAME_SOURCE := 1
## The most idle frames a creature cycles through on the map's frame sources.
const MAX_FRAME_SOURCES := 8
## The first source holding a composed hero's idle frames, one per frame,
## each laid out like the map's atlas where the hero's tile is.
const HERO_SOURCE := FRAME_SOURCE + MAX_FRAME_SOURCES
const MAX_HERO_FRAMES := 8
## How long each idle frame shows; every creature's runs up to a fifth
## faster or slower, and starts at its own point, so they do not march in step.
const IDLE_FRAME_SEC := 0.55
## A creature with frame times starts its loop up to this far in, so
## creatures of one kind do not idle in step.
const IDLE_PHASE_SEC := 5.0
const BOB_SEC := 1.3
## How often idle cells are looked at.
const IDLE_TICK_SEC := 0.05
## DawnLike (and most of NetHack's tiles) draw creatures facing left, so a
## creature is flipped when it walks or attacks to the right.
const ART_FACES_LEFT := true
const FLASH_COLOR := Color(1.0, 0.45, 0.35, 0.9)
## How far the rider sits above the steed's cell, in tiles.
const RIDER_LIFT := 0.38
## How far the rider sits toward the steed's rear, in tiles, so the steed's
## head and neck show.
const RIDER_BACK := 0.12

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
## The hero's equipment, composing the hero; null draws the hero's own tile.
var paperdoll: Paperdoll

var _hero_attack := RegEx.create_from_string(
	"^You (miss|hit|smite|kill|destroy|bite|kick|strike|bash|butt|sting|touch|slash|stab|whack|thrust|pummel)\\b")
var _monster_attack := RegEx.create_from_string(
	"^(?!You\\b|Your\\b).+ (bites|hits|misses|stings|butts|kicks|claws|touches|scratches|strikes|lashes|smites|whips|bashes|headbutts|gores)( you)?[!.]")
## Attack verbs that draw a bite or claw mark; any other blow is a slash.
const BITE_VERBS := ["bite", "bites", "sting", "stings"]
const CLAW_VERBS := ["claws", "scratches"]
## Hero attack verbs that mean the target died.
const KILL_VERBS := ["kill", "destroy"]
var _pickup := RegEx.create_from_string("^([a-zA-Z$]) - ")
## NetHack's question when the hero loots or opens a container.
var _loot_question := RegEx.create_from_string("Do what with ")
## The under-hero badge drawn open, and its tile, until the next update.
var _opened: Node2D
var _opened_tile := -1
var _opening: Tween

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
## Attacks seen this update: {hit: bool, mark: CreatureEffect kind}.
var _hero_attacks: Array[Dictionary] = []
var _monster_attacks: Array[Dictionary] = []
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
## Cells the hero is drawn on.
var _hero_cells := {}
## Creatures facing right, by cell (ART_FACES_LEFT: drawn flipped).
var _facing_right := {}
## Cells idle has changed from how NetHack drew them.
var _idled := {}
var _idle_clock := 0.0
var _idle_wait := 0.0
## Second-frame atlases built for a tileset: [tileset, [frame 1 texture, ...]].
var _frame_atlases: Array = []
## The look of each creature on the map, the hero included: {cell:
## Vector2i(tile, variant)}.
var _looks := {}
## Creatures that left a cell in this update: {cell: [look, flipped]}.
var _gone := {}
## What the hero atlases hold: [look, atlas coords, TileSet].
var _hero_atlas_for := []
## The hero drawn on the steed while riding; null until first needed.
var _rider: Sprite2D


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
	session.prompt_requested.connect(func(q, _c, _d, _r):
		note_waiting()
		note_question(q))
	session.direction_requested.connect(func(_q, _r): note_waiting(true))
	session.text_requested.connect(func(_p, _k, _r): note_waiting())
	session.menu_requested.connect(func(_w, p, _h, _i, _r):
		note_waiting()
		note_question(p))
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
	_idled.erase(cell)
	if is_creature(glyph, ch, flags):
		_end_deaths(cell)
	_note_look(cell, is_creature(glyph, ch, flags))
	if flags & MG_HERO and is_creature(glyph, ch, flags):
		_hero_cells[cell] = true
		if _composed(cell) != null:
			_idle_cell(cell)
	else:
		_hero_cells.erase(cell)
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
	_hero_cells.clear()
	_facing_right.clear()
	_idled.clear()
	_looks.clear()
	_gone.clear()
	if map_view != null:
		map_view.clear_carried_variants()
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
		_hero_attacks.append(_attack_of(m.get_string(1), "miss"))
	else:
		m = _monster_attack.search(text)
		if m != null:
			_monster_attacks.append(_attack_of(m.get_string(1), "misses"))
	var p := _pickup.search(text)
	if p != null:
		_pickups.append(p.get_string(1))


## NetHack asks what to do with a container: the one under the hero, where
## its tile has open frames, opens on its badge and stays open until the
## next update.
func note_question(text: String) -> void:
	if _loot_question.search(text) == null or _mode() == "off" or _hero.x < 0:
		return
	var badge := map_view.under_badge(_hero)
	var tileset := map_view.tileset
	if badge == null or tileset == null:
		return
	var tile: int = badge.get_meta("tile")
	var n := tileset.action_count(tile, "open")
	if n == 0:
		return
	_shut_container()
	_opened = badge
	_opened_tile = tile
	var frames: Array[Texture2D] = []
	for i in n:
		var t := AtlasTexture.new()
		t.atlas = tileset.action_texture(tile, "open", i)
		t.region = Rect2(tileset.action_region(tile, "open", i))
		frames.append(t)
	animation_started.emit("open")
	if _mode() != "on":
		_show_on_badge(badge, frames[n - 1])
		return
	_opening = create_tween()
	for t in frames:
		_opening.tween_callback(_show_on_badge.bind(badge, t))
		_opening.tween_interval(OPEN_FRAME_SEC)


## The badge opened by note_question() shows its tile's own picture again.
func _shut_container() -> void:
	if _opening != null and _opening.is_valid():
		_opening.kill()
	_opening = null
	if _opened != null and is_instance_valid(_opened) and map_view.tileset != null:
		_show_on_badge(_opened, map_view.tileset.tile_texture(_opened_tile))
	_opened = null
	_opened_tile = -1


## Draw `texture` as the badge's tile and its outline. Untyped, as the badge
## may have been rebuilt and freed before a frame comes due.
func _show_on_badge(badge: Variant, texture: Texture2D) -> void:
	if not is_instance_valid(badge):
		return
	for s in (badge as Node2D).get_children():
		(s as Sprite2D).texture = texture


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
## Idle motion stops too, and picks up again on the next tick.
func finish_all() -> void:
	for i in range(_active.size() - 1, -1, -1):
		if i < _active.size():
			_end(_active[i])
	_rest_all()


func active_count(kind := "") -> int:
	var n := 0
	for a in _active:
		if kind == "" or a.kind == kind:
			n += 1
	return n


func stand_in(cell: Vector2i) -> Sprite2D:
	return _stand_ins.get(cell)


## Every sprite standing in for a cell now: {cell: Sprite2D}. A walking
## one carries its point on the ground, under any hop, as meta "ground".
func stand_ins() -> Dictionary:
	return _stand_ins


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
	_shut_container()
	_cleared_in_update = false
	_level_changed = false
	_faded_in_update = false
	_hero_moved = false
	_hero_attacks.clear()
	_monster_attacks.clear()
	_pickups.clear()
	_gained.clear()
	_gone.clear()
	_hp_lost = 0


func _commit_moves() -> void:
	if _hero_moved:
		_hero_moved = false
		if _hero_from.x >= 0 and not _cleared_in_update \
				and chebyshev(_hero_from, _hero) <= MAX_GLIDE_CELLS:
			_carry(_hero_from, _hero)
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
			_carry(best, cell)
			_glide(best, cell)
	_arrived.clear()
	_vacated.clear()
	for cell in _facing_right.keys():
		if not _creatures.has(cell) and not _hero_cells.has(cell):
			_facing_right.erase(cell)


func _commit_attacks() -> void:
	var n := 0
	for attack in _hero_attacks:
		var target := _hero + _last_dir if _last_dir != Vector2i.ZERO else _single_adjacent(false)
		if _hero.x < 0 or target.x < 0:
			continue
		_attack(_hero, target, attack, n * ATTACK_STAGGER_SEC)
		n += 1
	_hero_attacks.clear()
	if not _monster_attacks.is_empty():
		var attacker := _single_adjacent(true)
		if attacker.x >= 0:
			for i in _monster_attacks.size():
				_attack(attacker, _hero, _monster_attacks[i], i * ATTACK_STAGGER_SEC)
		_monster_attacks.clear()


## {hit, mark, kill} for an attack verb; `miss_verb` is the one that means a miss.
func _attack_of(verb: String, miss_verb: String) -> Dictionary:
	var mark := CreatureEffect.SLASH
	if verb in BITE_VERBS:
		mark = CreatureEffect.BITE
	elif verb in CLAW_VERBS:
		mark = CreatureEffect.CLAW
	return {"hit": verb != miss_verb, "mark": mark, "kill": verb in KILL_VERBS}


func _commit_hits() -> void:
	if _hp_lost <= 0 or _hero.x < 0:
		return
	if not _stand_ins.has(_hero):
		_act(_hero, "hurt", 0.0, FLASH_SEC)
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


## End a death collapse playing on `cell`: a creature stands there now.
func _end_deaths(cell: Vector2i) -> void:
	for i in range(_active.size() - 1, -1, -1):
		if i < _active.size() and _active[i].kind == "death" and cell in _active[i].cells:
			_end(_active[i])


# --- looks --------------------------------------------------------------------

## Keep the look of `cell` as MapView just drew it, if a creature is there;
## a creature that was there and is no longer is remembered in `_gone`, and
## its carried variant dropped.
func _note_look(cell: Vector2i, creature: bool) -> void:
	var look := _look_at(cell) if creature and map_view != null else Vector2i(-1, -1)
	var old: Variant = _looks.get(cell)
	if old != null and (old as Vector2i).x != look.x:
		_gone[cell] = [old, _flipped(cell)]
		map_view.clear_carried_variant(cell)
	if look.x >= 0:
		_looks[cell] = look
	else:
		_looks.erase(cell)


## The tile and variant `cell`'s foreground draws: Vector2i(tile, variant).
func _look_at(cell: Vector2i) -> Vector2i:
	var coords := _layer().get_cell_atlas_coords(cell)
	var tileset := map_view.tileset
	return Vector2i(tileset.tile_at_coords(coords), tileset.variant_at_coords(coords))


## The creature that left `from` arrived on `to`: it keeps the variant it
## showed there. Done in every mode, gliding or not.
func _carry(from: Vector2i, to: Vector2i) -> void:
	var gone: Variant = _gone.get(from)
	var now: Variant = _looks.get(to)
	if gone == null or now == null:
		return
	_gone.erase(from)
	var look: Vector2i = gone[0]
	if look.x != (now as Vector2i).x or not map_view.tileset.shows_variants(look.x):
		return
	map_view.set_carried_variant(to, look.x, look.y)
	_looks[to] = look
	_idled.erase(to)


## The variant of the creature on `cell` (0 for none or no variants).
func look_variant(cell: Vector2i) -> int:
	var look: Variant = _looks.get(cell)
	return (look as Vector2i).y if look != null else 0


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
## or null when the cell is empty or already stood in for. Idle motion on
## the cell stops while the sprite is there; the sprite faces the same way.
func _stand_in_for(cell: Vector2i) -> Sprite2D:
	if _stand_ins.has(cell):
		return null
	_rest(cell)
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
	s.set_meta("tile", map_view.tileset.tile_at_coords(coords))
	s.set_meta("variant", map_view.tileset.variant_at_coords(coords))
	var composed := _composed(cell)
	if composed != null:
		s.set_meta("look", composed)
	s.position = _cell_position(cell)
	s.flip_h = _flipped(cell)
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
		_idle_cell(cell)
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


func _tile_px() -> float:
	return float(_layer().tile_set.tile_size.x)


## Turn the creature on `cell` toward a horizontal step `dx` (none: as it was).
func _face(cell: Vector2i, dx: int) -> void:
	if dx > 0:
		_facing_right[cell] = true
	elif dx < 0:
		_facing_right.erase(cell)


func _flipped(cell: Vector2i) -> bool:
	return _facing_right.has(cell) == ART_FACES_LEFT


## A walking step: the sprite slides from `from` to `to`, hopping and
## squashing as it goes (on), showing its second frame mid-step (on and
## reduced), turned the way it walks. A creature with walk frames plays them
## across the step instead, without the hop.
func _glide(from: Vector2i, to: Vector2i) -> void:
	var mode := _mode()
	if mode == "off" or from == to:
		return
	if _facing_right.has(from):
		_facing_right.erase(from)
		_facing_right[to] = true
	_face(to, to.x - from.x)
	var s := _stand_in_for(to)
	if s == null:
		return
	s.position = _cell_position(from)
	var walk := _action_frames(s, "walk")
	var tween := create_tween()
	tween.tween_method(_step.bind(s, _cell_position(from), _cell_position(to),
			mode == "on" and walk == 0, walk),
			0.0, 1.0, REDUCED_GLIDE_SEC if mode == "reduced" else GLIDE_SEC)
	_run("glide", tween, [to], _release.bind(to))


## One moment of a step, `t` from 0 to 1, with `walk` walk frames (0: none).
func _step(t: float, s: Sprite2D, from: Vector2, to: Vector2, bounce: bool, walk := 0) -> void:
	if not is_instance_valid(s):
		return
	var pos := from.lerp(to, ease(t, 0.6))
	s.set_meta("ground", pos)
	var scale_y := 1.0
	if bounce:
		var ts := _tile_px()
		pos.y -= sin(PI * t) * STEP_HOP * ts
		# Squash on push-off and landing, stretch in the air, back to 1 at the ends.
		scale_y = 1.0 - STEP_SQUASH * sin(3.0 * PI * t)
		# Keep the feet on the ground while the height changes.
		pos.y += (1.0 - scale_y) * ts * 0.5
	s.position = pos
	s.scale = Vector2(1.0 / scale_y, scale_y)
	if walk > 0:
		_show_action(s, "walk", mini(floori(t * walk), walk - 1))
	else:
		_show_frame(s, 1 if absf(t - 0.5) < STEP_FRAME_SHARE * 0.5 else 0)


## The composed hero a stand-in sprite draws, or null for any other sprite.
## (get_meta() with a default still reports a missing key as an error.)
func _look_of(s: Sprite2D) -> PaperdollLook:
	return s.get_meta("look") if s.has_meta("look") else null


## Show frame `frame` of the sprite's tile (nothing to do for a still tile).
func _show_frame(s: Sprite2D, frame: int) -> void:
	var composed := _look_of(s)
	if composed != null:
		s.texture = composed.texture
		s.region_rect = Rect2(composed.region("idle", frame))
		_sync_flashes(s)
		return
	var tile: int = s.get_meta("tile", -1)
	var variant: int = s.get_meta("variant", 0)
	var tileset := map_view.tileset
	if tile < 0 or tileset.frame_count(tile, variant) < 2:
		return
	s.texture = tileset.frame_texture(tile, frame, variant)
	s.region_rect = Rect2(tileset.frame_region(tile, frame, variant))
	_sync_flashes(s)


## How many `action` frames the sprite's tile has: 0 for none.
func _action_frames(s: Sprite2D, action: String) -> int:
	var composed := _look_of(s)
	if composed != null:
		return composed.count(action)
	var tile: int = s.get_meta("tile", -1)
	return 0 if tile < 0 else map_view.tileset.action_count(tile, action, s.get_meta("variant", 0))


## Show frame `i` of the sprite's tile's `action` frames.
func _show_action(s: Sprite2D, action: String, i: int) -> void:
	var composed := _look_of(s)
	if composed != null:
		s.texture = composed.texture
		s.region_rect = Rect2(composed.region(action, i))
		_sync_flashes(s)
		return
	var tile: int = s.get_meta("tile", -1)
	var variant: int = s.get_meta("variant", 0)
	var tileset := map_view.tileset
	s.texture = tileset.action_texture(tile, action, i, variant)
	s.region_rect = Rect2(tileset.action_region(tile, action, i, variant))
	_sync_flashes(s)


## Show the sprite's tile's own picture again, frame 0. Untyped, as an
## action's end may come after the sprite was released and freed.
func _show_base(sprite: Variant) -> void:
	if not is_instance_valid(sprite):
		return
	var s: Sprite2D = sprite
	var composed := _look_of(s)
	if composed != null:
		_show_frame(s, 0)
		return
	var tile: int = s.get_meta("tile", -1)
	if tile < 0:
		return
	s.texture = map_view.tileset.texture
	s.region_rect = Rect2(map_view.tileset.variant_region(tile, s.get_meta("variant", 0)))
	_sync_flashes(s)


## A flash riding on `s` draws the picture `s` shows now.
func _sync_flashes(s: Sprite2D) -> void:
	if s.get_child_count() == 0:
		return
	for child in s.get_children():
		if child is Sprite2D and child.has_meta("flash"):
			child.texture = s.texture
			child.region_rect = s.region_rect


## Play the sprite's `action` frames from `delay` seconds on, across `sec`,
## then its own picture again, as a running "action"; false if its tile has
## none. `release` releases the sprite's cell at the end.
func _play_action(s: Sprite2D, cell: Vector2i, action: String, delay: float, sec: float,
		release := false) -> bool:
	var n := _action_frames(s, action)
	if n == 0:
		return false
	var tween := create_tween()
	if delay > 0.0:
		tween.tween_interval(delay)
	tween.tween_method(_action_step.bind(s, action, n), 0.0, 1.0, sec)
	_run("action", tween, [cell], _release.bind(cell) if release else _show_base.bind(s))
	return true


func _action_step(t: float, s: Sprite2D, action: String, n: int) -> void:
	if not is_instance_valid(s):
		return
	if t >= 1.0:
		_show_base(s)
	else:
		_show_action(s, action, mini(floori(t * n), n - 1))


## Play `cell`'s creature's `action` frames in place, on the sprite already
## standing in for it or a new one; false where it has none (or mode off).
func _act(cell: Vector2i, action: String, delay: float, sec: float) -> bool:
	if _mode() == "off":
		return false
	var s: Sprite2D = _stand_ins.get(cell)
	if s != null:
		return _play_action(s, cell, action, delay, sec)
	var look := _look_at(cell)
	var composed := _composed(cell)
	var n := composed.count(action) if composed != null \
			else map_view.tileset.action_count(look.x, action, look.y)
	if look.x < 0 or n == 0:
		return false
	s = _stand_in_for(cell)
	if s == null:
		return false
	return _play_action(s, cell, action, delay, sec, true)


## The creature the hero killed on `cell` collapses through its death frames,
## from `delay` seconds on, then fades, over whatever the cell shows now.
func _death(cell: Vector2i, delay: float) -> void:
	var gone: Array = _gone[cell]
	_gone.erase(cell)
	var look: Vector2i = gone[0]
	var tileset := map_view.tileset
	var n := tileset.action_count(look.x, "death", look.y)
	if n == 0:
		return
	var s := Sprite2D.new()
	s.texture = tileset.texture
	s.region_enabled = true
	s.region_rect = Rect2(tileset.variant_region(look.x, look.y))
	s.set_meta("tile", look.x)
	s.set_meta("variant", look.y)
	s.position = _cell_position(cell)
	s.flip_h = gone[1]
	add_child(s)
	var tween := create_tween()
	if delay > 0.0:
		tween.tween_interval(delay)
	tween.tween_method(func(t: float):
		if is_instance_valid(s):
			_show_action(s, "death", mini(floori(t * n), n - 1)), 0.0, 1.0, DEATH_FRAME_SEC * n)
	tween.tween_property(s, "modulate:a", 0.0, DEATH_FADE_SEC)
	# On its cell, so a creature drawn there ends it (note_glyph).
	_run("death", tween, [cell], func():
		if is_instance_valid(s):
			s.queue_free())


## An attack from `from` on `target`. On: a wind-up and lunge, the attack's
## mark on the target, then sparks and a recoil on a hit, or a whiff, a
## puff and a sidestep on a miss. Reduced: the mark (a whiff on a miss) and
## the hit flash only.
func _attack(from: Vector2i, target: Vector2i, attack: Dictionary, delay := 0.0) -> void:
	var mode := _mode()
	if mode == "off" or from == target:
		return
	var hit: bool = attack.hit
	var dir := Vector2(target - from).normalized()
	var contact := delay
	if mode == "on":
		_face(from, target.x - from.x)
		if _lunge(from, target):
			contact += WINDUP_SEC + LUNGE_SEC * 0.4
	else:
		_act(from, "attack", delay, WINDUP_SEC + LUNGE_SEC)
	var mark: String = attack.mark if hit else CreatureEffect.SLASH
	_effect(mark, target, dir, contact, EFFECT_SEC, not hit)
	# After a killing blow the square holds a corpse, an object or nothing:
	# sparks still fly, but nothing there recoils or flashes; the creature
	# that stood there plays its death frames, where it has them.
	var standing := target == _hero or _creatures.has(target)
	if attack.get("kill", false) and not standing and _gone.has(target):
		_death(target, contact)
	if hit and standing and mode != "on":
		_act(target, "hurt", contact, FLASH_SEC)
	if mode == "on":
		if hit:
			_effect(CreatureEffect.BURST, target, dir, contact, BURST_SEC)
			if standing:
				_nudge(target, dir * RECOIL_REACH, contact, "recoil")
		else:
			_effect(CreatureEffect.PUFF, target, dir, contact, BURST_SEC)
			_nudge(target, dir.orthogonal() * SIDESTEP_REACH, contact, "sidestep")
	# After the recoil, so the flash rides on the sprite that moves. The
	# hero's own flash comes from the HP it loses (_commit_hits).
	if hit and standing and target != _hero:
		_flash(target, contact)


## Pull back, lunge toward `toward` and come home; false if `from` could
## not be stood in for (it is already moving).
func _lunge(from: Vector2i, toward: Vector2i) -> bool:
	var s := _stand_in_for(from)
	if s == null:
		return false
	var home := _cell_position(from)
	var dir := (_cell_position(toward) - home).normalized()
	var ts := _tile_px()
	var tween := create_tween()
	tween.tween_property(s, "position", home - dir * WINDUP_REACH * ts, WINDUP_SEC) \
			.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.tween_property(s, "position", home + dir * LUNGE_REACH * ts, LUNGE_SEC * 0.4) \
			.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tween.tween_property(s, "position", home, LUNGE_SEC * 0.6) \
			.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	_run("lunge", tween, [from], _release.bind(from))
	_play_action(s, from, "attack", 0.0, WINDUP_SEC + LUNGE_SEC)
	return true


## Push the creature on `cell` by `offset` tiles and back, after `delay`
## seconds: a recoil or a sidestep.
func _nudge(cell: Vector2i, offset: Vector2, delay: float, kind: String) -> void:
	var s := _stand_in_for(cell)
	if s == null:
		return
	var home := _cell_position(cell)
	var tween := create_tween()
	if delay > 0.0:
		tween.tween_interval(delay)
	tween.tween_property(s, "position", home + offset * _tile_px(), RECOIL_SEC * 0.35) \
			.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.tween_property(s, "position", home, RECOIL_SEC * 0.65) \
			.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	_run(kind, tween, [cell], _release.bind(cell))
	if kind == "recoil":
		_play_action(s, cell, "hurt", delay, RECOIL_SEC)


## A CreatureEffect over `cell`, from `delay` seconds on, for `sec` seconds.
## Runs as kind "effect" for a slash, claw or bite, else as its own kind.
func _effect(kind: String, cell: Vector2i, dir: Vector2, delay: float, sec: float,
		missed := false) -> void:
	var e := CreatureEffect.new(kind, int(_tile_px()), dir, missed)
	e.position = _cell_position(cell)
	e.visible = delay <= 0.0
	add_child(e)
	var tween := create_tween()
	if delay > 0.0:
		tween.tween_interval(delay)
		tween.tween_callback(e.show)
	tween.tween_property(e, "progress", 1.0, sec)
	var run_kind := kind if kind in [CreatureEffect.BURST, CreatureEffect.PUFF] else "effect"
	_run(run_kind, tween, [], func():
		if is_instance_valid(e):
			e.queue_free())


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
	s.set_meta("flash", true)
	# A child does not inherit its parent's flip.
	s.flip_h = _flipped(cell)
	var holder: Sprite2D = _stand_ins.get(cell)
	if holder != null:
		holder.add_child(s)
		_sync_flashes(holder)
	else:
		s.position = _cell_position(cell)
		add_child(s)
	# The rider flashes with the steed.
	var rs := _rider_flash() if cell == _hero else null
	var tween := create_tween()
	if delay > 0.0:
		tween.tween_interval(delay)
	tween.tween_property(s, "modulate:a", FLASH_COLOR.a, 0.0)
	if rs != null:
		tween.parallel().tween_property(rs, "modulate:a", FLASH_COLOR.a, 0.0)
	tween.tween_property(s, "modulate:a", 0.0, FLASH_SEC).set_ease(Tween.EASE_IN)
	if rs != null:
		tween.parallel().tween_property(rs, "modulate:a", 0.0, FLASH_SEC).set_ease(Tween.EASE_IN)
	_run("flash", tween, [cell], func():
		if is_instance_valid(s):
			s.queue_free()
		if rs != null and is_instance_valid(rs):
			rs.queue_free())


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


# --- idle ---------------------------------------------------------------------

const _TRANSFORMS := TileSetAtlasSource.TRANSFORM_FLIP_H | TileSetAtlasSource.TRANSFORM_FLIP_V \
		| TileSetAtlasSource.TRANSFORM_TRANSPOSE


func _process(delta: float) -> void:
	_update_rider()
	_idle_wait += delta
	if _idle_wait < IDLE_TICK_SEC:
		return
	update_idle(_idle_wait)
	_idle_wait = 0.0


## Advance idle motion by `elapsed` seconds and redraw the creatures that
## change. Off: every creature is put back as NetHack drew it.
func update_idle(elapsed: float) -> void:
	if map_view == null or _layer() == null or map_view.tileset == null:
		return
	_idle_clock += elapsed
	if _mode() == "off":
		_rest_all()
		for cell in _hero_cells:
			_idle_cell(cell)
		return
	for cell in _creatures:
		_idle_cell(cell)
	for cell in _hero_cells:
		_idle_cell(cell)


## How many cells idle motion has changed from how NetHack drew them.
func idle_count() -> int:
	return _idled.size()


## Draw `cell`'s creature as idle motion has it now: its frame (tiles with
## frames, each for its own time where the tileset gives one, else
## IDLE_FRAME_SEC give or take a fifth), its breath (still tiles, on only)
## and its facing.
func _idle_cell(cell: Vector2i) -> void:
	if _stand_ins.has(cell):
		return
	var layer := _layer()
	var src := layer.get_cell_source_id(cell)
	var alt := layer.get_cell_alternative_tile(cell)
	if src < 0 or src >= HERO_SOURCE + MAX_HERO_FRAMES or alt & ~_TRANSFORMS == HIDDEN_ALT:
		return
	var coords := layer.get_cell_atlas_coords(cell)
	var mode := _mode()
	var want_src := 0
	var want_alt := 0
	var composed := _composed(cell)
	if composed != null:
		want_src = HERO_SOURCE
		if mode != "off":
			var n := composed.count("idle")
			var h := _jitter(cell)
			var f := composed.timed_idle(_idle_clock + h * IDLE_PHASE_SEC)
			if f < 0:
				f = map_view.tileset.timed_frame(map_view.tileset.tile_at_coords(coords),
						_idle_clock + h * IDLE_PHASE_SEC, 0, n)
			if f < 0:
				f = posmod(floori(_idle_clock / (IDLE_FRAME_SEC * (0.8 + 0.4 * h)) + h * n), n)
			want_src = HERO_SOURCE + mini(f, MAX_HERO_FRAMES - 1)
			if _flipped(cell):
				want_alt |= TileSetAtlasSource.TRANSFORM_FLIP_H
	elif mode != "off":
		var tileset := map_view.tileset
		var tile := tileset.tile_at_coords(coords)
		var variant := tileset.variant_at_coords(coords)
		var n := tileset.frame_count(tile, variant)
		var h := _jitter(cell)
		if n > 1:
			var f := tileset.timed_frame(tile, _idle_clock + h * IDLE_PHASE_SEC, variant, n)
			if f < 0:
				f = posmod(floori(_idle_clock / (IDLE_FRAME_SEC * (0.8 + 0.4 * h)) + h * n), n)
			if f > 0 and _frame_source(f):
				want_src = FRAME_SOURCE + f - 1
		elif mode == "on" and fposmod(_idle_clock / (BOB_SEC * (0.8 + 0.4 * h)) + h, 1.0) < 0.5:
			want_alt = BOB_ALT
		if _flipped(cell):
			want_alt |= TileSetAtlasSource.TRANSFORM_FLIP_H
	if src == want_src and alt == want_alt:
		return
	var source := layer.tile_set.get_source(want_src) as TileSetAtlasSource
	if not source.has_tile(coords):
		source.create_tile(coords)
	if want_alt & ~_TRANSFORMS == BOB_ALT and not source.has_alternative_tile(coords, BOB_ALT):
		source.create_alternative_tile(coords, BOB_ALT)
		source.get_tile_data(coords, BOB_ALT).texture_origin = \
				Vector2i(0, maxi(1, roundi(_tile_px() / 16.0)))
	layer.set_cell(cell, want_src, coords, want_alt)
	if want_src == 0 and want_alt == 0:
		_idled.erase(cell)
	else:
		_idled[cell] = true


## Put `cell` back as NetHack drew it, if idle motion changed it; a
## composed hero as its first idle frame.
func _rest(cell: Vector2i) -> void:
	if not _idled.has(cell):
		return
	_idled.erase(cell)
	var layer := _layer()
	if layer == null or layer.get_cell_source_id(cell) < 0:
		return
	var src := HERO_SOURCE if _composed(cell) != null else 0
	layer.set_cell(cell, src, layer.get_cell_atlas_coords(cell), 0)
	if src != 0:
		_idled[cell] = true


## The equipment changed: the hero is drawn in it at once.
func note_outfit() -> void:
	if map_view == null or _layer() == null:
		return
	for cell in _hero_cells:
		_idle_cell(cell)


## The composed hero on `cell`, with the hero atlases holding its idle
## frames; null where `cell` is not the hero's, the hero's tile has no
## paperdoll body, or there is no paperdoll.
func _composed(cell: Vector2i) -> PaperdollLook:
	if paperdoll == null or not _hero_cells.has(cell) or map_view == null:
		return null
	var layer := _layer()
	if layer == null or layer.get_cell_source_id(cell) < 0:
		return null
	var coords := layer.get_cell_atlas_coords(cell)
	var tileset := map_view.tileset
	var made := paperdoll.look(tileset, tileset.tile_at_coords(coords))
	if made != null and made.count("idle") > 0:
		_fill_hero_atlases(made, coords)
		return made
	return null


## Put `look`'s idle frames into the hero atlases at `coords`, one source
## per frame; nothing to do when they hold them already.
func _fill_hero_atlases(look: PaperdollLook, coords: Vector2i) -> void:
	var tiles := _layer().tile_set
	var want := [look, coords, tiles]
	if want == _hero_atlas_for and tiles.has_source(HERO_SOURCE):
		return
	var ts := look.tile_size
	var size := (coords + Vector2i.ONE) * ts
	var n := mini(look.count("idle"), MAX_HERO_FRAMES)
	for f in MAX_HERO_FRAMES:
		var id := HERO_SOURCE + f
		if f >= n:
			if tiles.has_source(id):
				tiles.remove_source(id)
			continue
		var image := Image.create(size.x, size.y, false, Image.FORMAT_RGBA8)
		image.blit_rect(look.image, look.region("idle", f), coords * ts)
		var source: TileSetAtlasSource
		if tiles.has_source(id):
			source = tiles.get_source(id) as TileSetAtlasSource
		else:
			source = TileSetAtlasSource.new()
			tiles.add_source(source, id)
		source.texture_region_size = Vector2i(ts, ts)
		source.texture = ImageTexture.create_from_image(image)
		if not source.has_tile(coords):
			source.create_tile(coords)
	_hero_atlas_for = want


func _rest_all() -> void:
	for cell in _idled.keys():
		_rest(cell)


# --- the rider ------------------------------------------------------------------

## The hero mounted or dismounted: the rider shows or goes at once.
func note_rider() -> void:
	_update_rider()


## The sprite drawing the hero on the steed, or null; visible only while riding.
func rider() -> Sprite2D:
	return _rider


func _riding() -> bool:
	return map_view != null and map_view.tileset != null and map_view.rider_tile() >= 0 \
			and _hero.x >= 0 and _layer() != null


## Draw the rider where the steed is now: on the steed's sprite while one
## stands in for its cell (a walk, a lunge), else on the cell, lifted onto
## its back, facing its way, in its idle frame.
func _update_rider() -> void:
	if not _riding():
		if _rider != null:
			_rider.visible = false
		return
	if _rider == null:
		_rider = Sprite2D.new()
		_rider.name = "Rider"
		_rider.region_enabled = true
		# Above the steed's stand-in sprites, which are later children.
		_rider.z_index = 1
		add_child(_rider)
	var tileset := map_view.tileset
	var tile := map_view.rider_tile()
	var look: PaperdollLook = paperdoll.look(tileset, tile) if paperdoll != null else null
	var n := look.count("idle") if look != null else tileset.frame_count(tile)
	var f := 0
	if _mode() != "off" and n > 1:
		var h := _jitter(_hero)
		f = look.timed_idle(_idle_clock + h * IDLE_PHASE_SEC) if look != null else -1
		if f < 0:
			f = tileset.timed_frame(tile, _idle_clock + h * IDLE_PHASE_SEC, 0, n)
		if f < 0:
			f = posmod(floori(_idle_clock / (IDLE_FRAME_SEC * (0.8 + 0.4 * h)) + h * n), n)
	if look != null:
		_rider.texture = look.texture
		_rider.region_rect = Rect2(look.region("idle", f))
	else:
		_rider.texture = tileset.frame_texture(tile, f)
		_rider.region_rect = Rect2(tileset.frame_region(tile, f))
	var steed: Sprite2D = _stand_ins.get(_hero)
	var at := steed.position if steed != null and is_instance_valid(steed) \
			else _cell_position(_hero)
	_rider.flip_h = steed.flip_h if steed != null and is_instance_valid(steed) \
			else _flipped(_hero)
	# The art faces left unflipped, so the steed's rear is to the right.
	var back := RIDER_BACK * _tile_px() * (-1.0 if _rider.flip_h == ART_FACES_LEFT else 1.0)
	_rider.position = at + Vector2(roundf(back), -RIDER_LIFT * _tile_px())
	_rider.scale = Vector2.ONE * (_tile_px() / _rider.region_rect.size.x) \
			if _rider.region_rect.size.x > 0 else Vector2.ONE
	_rider.visible = true


## A flash over the rider, a child of it, transparent until tweened; null
## when the hero is not riding.
func _rider_flash() -> Sprite2D:
	_update_rider()
	if _rider == null or not _rider.visible:
		return null
	var rs := Sprite2D.new()
	rs.texture = _rider.texture
	rs.region_enabled = true
	rs.region_rect = _rider.region_rect
	var mat := CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	rs.material = mat
	rs.modulate = Color(FLASH_COLOR, 0.0)
	rs.flip_h = _rider.flip_h
	_rider.add_child(rs)
	return rs


## A fixed share in [0, 1) for each cell, so creatures idle out of step.
func _jitter(cell: Vector2i) -> float:
	return posmod(cell.x * 7919 + cell.y * 104729, 997) / 997.0


## Make sure the foreground tile set has the source for idle frame `f`, on
## the current tileset's atlas of that frame; false if no tile has it.
func _frame_source(f: int) -> bool:
	var textures := _frame_atlases_of(map_view.tileset)
	if f < 1 or f > textures.size():
		return false
	var tiles := _layer().tile_set
	var id := FRAME_SOURCE + f - 1
	var source: TileSetAtlasSource
	if tiles.has_source(id):
		source = tiles.get_source(id) as TileSetAtlasSource
	else:
		source = TileSetAtlasSource.new()
		source.texture_region_size = tiles.tile_size
		tiles.add_source(source, id)
	if source.texture != textures[f - 1]:
		source.texture = textures[f - 1]
	return true


## One texture per frame after the first, each laid out like the tileset's
## own atlas with each tile's (and variant's) frame where its first frame is
## (empty elsewhere), so a cell keeps its atlas coordinates whichever frame
## it shows. Built once per tileset, the first time one of its creatures idles.
func _frame_atlases_of(tileset: MapTileset) -> Array:
	for entry in _frame_atlases:
		if entry[0] == tileset:
			return entry[1]
	## Vector2i(tile, variant) for every look with frames.
	var animated: Array[Vector2i] = []
	var most := 1
	for tile in tileset.tile_count:
		for variant in tileset.variant_count(tile) + 1:
			var n := tileset.frame_count(tile, variant)
			if n > 1:
				animated.append(Vector2i(tile, variant))
				most = maxi(most, n)
	var textures: Array[Texture2D] = []
	var images := {}
	var size := Vector2i(tileset.texture.get_size())
	for f in range(1, most):
		var atlas := Image.create(size.x, size.y, false, Image.FORMAT_RGBA8)
		for look in animated:
			if tileset.frame_count(look.x, look.y) <= f:
				continue
			var tex := tileset.frame_texture(look.x, f, look.y)
			if not images.has(tex):
				var image := tex.get_image()
				image.convert(Image.FORMAT_RGBA8)
				images[tex] = image
			atlas.blit_rect(images[tex], tileset.frame_region(look.x, f, look.y),
					tileset.variant_region(look.x, look.y).position)
		textures.append(ImageTexture.create_from_image(atlas))
	_frame_atlases.append([tileset, textures])
	return textures
