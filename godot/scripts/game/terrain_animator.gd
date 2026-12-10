## Ambient animation of the map's features and objects, the things that are
## not creatures: a tile with animation frames in the tileset cycles through
## them (an object's sparkle, a feature's water or flame), each frame for its
## own time where the tileset gives one, and fountains, water, lava, altars,
## sinks and magical or fire traps
## get a small effect drawn over them (spray, ripple, glow), which works with
## any tileset, NetHack's own one-frame tiles included. On top of that it
## lights the dungeon: torches on the top wall of lit rooms, and a warm
## halo around torches, lava, altars, fire traps and fire explosions. A
## tileset that gives its own torch picture (MapTileset "decor") has it
## drawn in place of the animator's, and one that gives a banner has
## banners hung on the same walls, between the torches.
##
## It reads what the map draws: the NetHack tile of each cell of the
## MapView's background and foreground layers, told of every change by
## note_cell() and note_cleared(). It never changes which tile a cell holds.
## To show a tile's second frame it draws that frame on an overlay layer
## right above the cell's own layer, and hides the cell's tile meanwhile
## with a transparent alternative of the same tile, so the cell's atlas
## coordinates stay NetHack's tile at all times.
##
## Nothing here waits or is waited on: it runs on its own clock and input
## never looks at it. `reduced` keeps the frames, still torches and still
## halos and drops everything that moves; `off` shows every cell's first
## frame and draws nothing.
class_name TerrainAnimator
extends Node2D

## Seconds each frame of a tile with frames is shown.
const FRAME_SEC := 0.5
## Effects are redrawn at most this many times a second.
const EFFECT_FPS := 20.0
## The alternative tile id that draws a cell's tile fully transparent while
## the overlay shows another frame. Ids from 4096 up carry TileSetAtlasSource's
## transform flags, so it stays below them.
const HIDE_ALT := 4095
## The layers this animator reads, in MapView's drawing order.
const BACKGROUND := 0
const FOREGROUND := 1

## Effect kinds by NetHack tile name. A name ending in "altar" is an altar.
const EFFECTS := {
	"fountain": "fountain", "sink": "sink",
	"pool": "water", "water": "water",
	"molten lava": "lava", "wall of lava": "lava",
	"magic trap": "magic", "anti-magic field": "magic", "polymorph trap": "magic",
	"teleportation trap": "magic", "level teleporter": "magic", "magic portal": "magic",
	"fire trap": "fire",
}
## Tiles whose name starts with this are a fire explosion.
const BLAST_PREFIX := "explosion fiery "
## Tiles whose name ends with this are a horizontal wall, in every wall style.
const HWALL_SUFFIX := "walls horizontal"
## The lit floor a torch needs below its wall. A dark room shows the floor
## next to the hero with this tile too, see TORCH_RUN.
const LIT_FLOOR := "floor of a room"
## Torches stand on a row's spots, one every this many cells.
const TORCH_SPACING := 5
## Where a banner spot falls between two torch spots.
const BANNER_OFFSET := 2
## The lit floor below a torch must be part of a lit stretch of at least
## this many cells along its row. A dark room usually shows only the 3
## cells around the hero lit (4 for a moment while the hero steps), so it
## does not qualify, whatever the hero's cell is known to be. A jump or a
## short teleport within the room can leave 5 lit for a moment, so in rare
## cases a dark room gets a torch.
const TORCH_RUN := 5
## The strongest one light gets: the alpha of its centre, added to the
## floor. Lights that overlap add up.
const HALO_MAX := 0.4
## Light sources: {kind: [strength (times HALO_MAX), radius in tiles]}.
## A fire explosion is nine cells at once, so each is dim; lava lights only
## from the cells at its shore.
const HALOS := {
	"torch": [0.9, 2.0], "fire": [0.9, 1.7], "blast": [0.4, 1.6],
	"altar": [0.6, 1.4], "lava": [0.85, 1.6],
}
const HALO_COLOUR := Color(1.0, 0.62, 0.28)
## NetHack's tiles from this one on are map features and effects; the ones
## before it are creatures and objects.
const FIRST_FEATURE_NAME := "stone"
## NetHack's first object tile: the tiles before it are creatures, which this
## animator leaves to MapAnimator.
const FIRST_OBJECT_NAME := "strange object"
## Objects with frame times start their loop up to this far in, so a pile of
## gems does not glint in step.
const SPARKLE_PHASE_SEC := 7.0

var map_view: MapView
## The mode in force; changes are picked up from AnimationSettings.
var mode := ""

## Per layer: {cell: Vector2i(tile, variant)} for cells whose look has more
## than one frame.
var _framed: Array[Dictionary] = [{}, {}]
## Per layer: {cell: true} for the framed cells whose frames have times.
var _timed: Array[Dictionary] = [{}, {}]
## Per layer: {cell: frame} for cells showing a frame other than 0.
var _shown: Array[Dictionary] = [{}, {}]
## Foreground cells with an effect: {cell: kind}.
var _effects := {}
## {cell: "hwall" or "lit"} for horizontal walls and lit room floor, the
## cell's terrain: its background tile, or its foreground one with none.
var _ground := {}
## Wall cells with a torch: {cell: true}. A torch, once lit, stays while the
## cell is a horizontal wall, so it does not go out as the hero walks away.
var _torches := {}
## Wall cells with a banner, kept like the torches: {cell: true}. Drawn only
## with a tileset that gives a banner.
var _banners := {}
var _glow: Node2D
## The cells drawn last, so a still drawing (`reduced`) follows the camera.
var _drawn_view := Rect2i()
## Per layer: {cell: [atlas coords]} for cells this animator hid.
var _hidden: Array[Dictionary] = [{}, {}]
var _overlays: Array[TileMapLayer] = []
var _tileset: MapTileset
var _frame: int = 0
var _frame_clock := 0.0
var _timed_clock := 0.0
var _clock := 0.0
var _since_draw := 0.0

static var _kinds := {}
static var _grounds := {}
static var _first_feature := -1
static var _first_object := -1
static var _halo_texture: Texture2D


## Animate `view`'s map. The animator must already be a child of it.
func setup(view: MapView) -> void:
	map_view = view
	add_to_group(Tilesets.GROUP)
	for layer: TileMapLayer in [view.background_layer(), view.foreground_layer()]:
		var over := TileMapLayer.new()
		over.name = layer.name + "Frames"
		view.add_child(over)
		view.move_child(over, layer.get_index() + 1)
		_overlays.append(over)
	_glow = Node2D.new()
	_glow.name = "Glow"
	var additive := CanvasItemMaterial.new()
	additive.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_glow.material = additive
	_glow.draw.connect(_draw_glow)
	add_child(_glow)
	mode = AnimationSettings.mode()
	_sync_tileset()


func _process(delta: float) -> void:
	advance(delta)


## Move the animations on by `seconds`.
func advance(seconds: float) -> void:
	if map_view == null:
		return
	_sync_tileset()
	var now := AnimationSettings.mode()
	if now != mode:
		_set_mode(now)
	if mode == "off":
		return
	_clock += seconds
	_frame_clock += seconds
	if _frame_clock >= FRAME_SEC:
		_frame_clock = fmod(_frame_clock, FRAME_SEC)
		_frame += 1
		_show_frames()
	if not (_timed[BACKGROUND].is_empty() and _timed[FOREGROUND].is_empty()):
		_timed_clock += seconds
		if _timed_clock >= 1.0 / EFFECT_FPS:
			_timed_clock = 0.0
			for layer_index in 2:
				for cell in _timed[layer_index]:
					_show_frame(layer_index, cell)
	if mode == "on" and not (_effects.is_empty() and _torches.is_empty() and _banners.is_empty()):
		_since_draw += seconds
		if _since_draw >= 1.0 / EFFECT_FPS:
			_since_draw = 0.0
			_redraw()
	elif mode == "reduced" and _visible_cells() != _drawn_view:
		_redraw()


# --- what the map draws -------------------------------------------------------

## `cell` was drawn again: read its tiles from the map's layers.
func note_cell(cell: Vector2i) -> void:
	for layer_index in 2:
		_read_cell(layer_index, cell)
	_read_ground(cell)
	_check_torch(cell)
	for dx in range(1 - TORCH_RUN, TORCH_RUN):
		_check_torch(cell + Vector2i(dx, -1))
	_redraw()


## The map was cleared: forget every cell.
func note_cleared() -> void:
	for layer_index in 2:
		_framed[layer_index].clear()
		_timed[layer_index].clear()
		_shown[layer_index].clear()
		_hidden[layer_index].clear()
		if layer_index < _overlays.size():
			_overlays[layer_index].clear()
	_effects.clear()
	_ground.clear()
	_torches.clear()
	_banners.clear()
	_redraw()


## Read every cell of the map again. Torches already lit stay on walls that
## still take one, though their room may be remembered dark by now.
func rescan() -> void:
	var lit := _torches.duplicate()
	_unhide_all()
	note_cleared()
	var cells := {}
	for layer_index in 2:
		for cell in _layer(layer_index).get_used_cells():
			_read_cell(layer_index, cell)
			cells[cell] = true
	for cell: Vector2i in cells:
		_read_ground(cell)
	for cell: Vector2i in cells:
		_check_torch(cell)
	for wall: Vector2i in lit:
		if _ground.get(wall, "") == "hwall" and torch_spot(wall):
			_torches[wall] = true


## Called with every tileset change, after the MapView has redrawn with it.
func apply_tileset(_t: MapTileset) -> void:
	_sync_tileset()


# --- what tests and the docs ask ---------------------------------------------

## The frame `cell` shows on a layer (0 for a still or plain cell).
func shown_frame(cell: Vector2i, layer_index := FOREGROUND) -> int:
	if not _hidden[layer_index].has(cell):
		return 0
	return int(_shown[layer_index].get(cell, 0))


## The effect drawn on `cell`: fountain, water, lava, altar, sink, magic,
## fire, or "" for none.
func effect_at(cell: Vector2i) -> String:
	return _effects.get(cell, "")


## Whether effects are being drawn: only in mode `on`, with one on the map.
func effects_drawn() -> bool:
	return mode == "on" and not _effects.is_empty()


## The frame counter: a tile with n frames shows frame `frame() % n`.
func frame() -> int:
	return _frame


func framed_count() -> int:
	return _framed[BACKGROUND].size() + _framed[FOREGROUND].size()


func effect_count() -> int:
	return _effects.size()


## Whether `cell` carries a wall torch.
func torch_at(cell: Vector2i) -> bool:
	return _torches.has(cell)


## Whether `cell` carries a banner that is drawn (the tileset gives one).
func banner_at(cell: Vector2i) -> bool:
	return _banners.has(cell) and _decor_tileset("banner") != null


## Which frame of the tileset's own `kind` decoration ("torch", "banner")
## `cell` shows now; -1 where the tileset gives none.
func decor_frame(kind: String, cell: Vector2i) -> int:
	var t := _decor_tileset(kind)
	if t == null or mode == "off":
		return -1
	return 0 if mode != "on" else t.decor_frame(kind, _clock + _seed(cell) * 3.0)


## The current tileset if it gives a `kind` decoration, else null.
func _decor_tileset(kind: String) -> MapTileset:
	if map_view == null or map_view.tileset == null or map_view.tileset.decor_count(kind) == 0:
		return null
	return map_view.tileset


func torch_count() -> int:
	return _torches.size()


## The cells the last drawing covered.
func drawn_view() -> Rect2i:
	return _drawn_view


## The map cells the screen shows now, clamped to the map.
func visible_cells() -> Rect2i:
	return _visible_cells()


## Every light source on the map: {cell: kind}, kind a key of HALOS.
func halo_sources() -> Dictionary:
	var out := {}
	for cell: Vector2i in _effects:
		var kind: String = _effects[cell]
		if HALOS.has(kind) and (kind != "lava" or _is_shore(cell)):
			out[cell] = kind
	for cell: Vector2i in _torches:
		out[cell] = "torch"
	return out


## Whether halos (and torches) are drawn: in `on` and `reduced`.
func halos_drawn() -> bool:
	return mode != "off" and not halo_sources().is_empty()


## The alpha of the halo of `cell` now, 0 for none: steady in `reduced`,
## flickering in `on`, never above HALO_MAX.
func halo_strength(cell: Vector2i) -> float:
	var kind: String = "torch" if _torches.has(cell) else _effects.get(cell, "")
	if mode == "off" or not HALOS.has(kind) or (kind == "lava" and not _is_shore(cell)):
		return 0.0
	return HALO_MAX * float(HALOS[kind][0]) * _flicker(_seed(cell))


## The height of the torch flame on `cell`, in tiles, 0 for none.
func torch_flame(cell: Vector2i) -> float:
	if mode == "off" or not _torches.has(cell):
		return 0.0
	return 0.34 * _flicker(_seed(cell))


## Whether `cell`, a horizontal wall, is one of its row's torch spots. Fixed
## by the position alone, one every TORCH_SPACING cells along a row, each
## row shifted by its own amount.
static func torch_spot(cell: Vector2i) -> bool:
	var shift := int(_seed(Vector2i(0, cell.y)) * TORCH_SPACING)
	return posmod(cell.x + shift, TORCH_SPACING) == 0


## Whether `cell`, a horizontal wall, is a banner spot: one every
## 2 * TORCH_SPACING cells, between two torch spots.
static func banner_spot(cell: Vector2i) -> bool:
	var shift := int(_seed(Vector2i(0, cell.y)) * TORCH_SPACING)
	return posmod(cell.x + shift, TORCH_SPACING * 2) == BANNER_OFFSET


## The sides of water `cell` that meet a seen cell of something else:
## Vector2i.UP, DOWN, LEFT and RIGHT.
func shore_sides(cell: Vector2i) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	if _effects.get(cell, "") != "water":
		return out
	var fg := map_view.foreground_layer()
	for side: Vector2i in [Vector2i.UP, Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT]:
		var n := cell + side
		if _effects.get(n, "") != "water" and fg.get_cell_source_id(n) >= 0:
			out.append(side)
	return out


func overlay(layer_index: int) -> TileMapLayer:
	return _overlays[layer_index]


## The effect kind of NetHack tile `tile`, or "".
static func effect_kind(tile: int) -> String:
	_load_names()
	return _kinds.get(tile, "")


## The first NetHack tile named `tile_name`, or -1.
static func tile_named(tile_name: String) -> int:
	_load_names()
	return int(_kinds.get("#" + tile_name, -1))


## Whether `tile` is a map feature or effect, not a creature or an object.
static func is_feature(tile: int) -> bool:
	_load_names()
	return _first_feature >= 0 and tile >= _first_feature


## Whether `tile` is an object (a statue and a boulder included).
static func is_object(tile: int) -> bool:
	_load_names()
	return _first_object >= 0 and tile >= _first_object and not is_feature(tile)


## Whether this animator cycles `tile`'s frames: a feature or an object,
## never a creature.
static func animates(tile: int) -> bool:
	return is_feature(tile) or is_object(tile)


static func _load_names() -> void:
	if _first_feature >= 0 or not _kinds.is_empty():
		return
	var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(MapTileset.NETHACK_JSON))
	var names: Array = meta.get("names", []) if meta is Dictionary else []
	for i in names.size():
		var tile_name := str(names[i])
		if not _kinds.has("#" + tile_name):
			_kinds["#" + tile_name] = i
		if tile_name == FIRST_OBJECT_NAME and _first_object < 0:
			_first_object = i
		if tile_name == FIRST_FEATURE_NAME and _first_feature < 0:
			_first_feature = i
		if _first_feature < 0:
			continue
		if EFFECTS.has(tile_name):
			_kinds[i] = EFFECTS[tile_name]
		elif tile_name.ends_with("altar"):
			_kinds[i] = "altar"
		elif tile_name.begins_with(BLAST_PREFIX):
			_kinds[i] = "blast"
		if tile_name.ends_with(HWALL_SUFFIX):
			_grounds[i] = "hwall"
		elif tile_name == LIT_FLOOR:
			_grounds[i] = "lit"


# --- torches -----------------------------------------------------------------

func _read_ground(cell: Vector2i) -> void:
	var tile := _tile_at(BACKGROUND, cell)
	if tile < 0:
		tile = _tile_at(FOREGROUND, cell)
	var kind: String = _grounds.get(tile, "")
	if kind == "":
		_ground.erase(cell)
	else:
		_ground[cell] = kind


## Light a torch on `wall` if it is a horizontal wall on a torch spot with
## lit room floor directly below, in a lit stretch of TORCH_RUN cells or
## more. Doors, corners and T-junctions have tiles of their own and are
## never a horizontal wall. A torch that is lit stays until the wall is
## redrawn as something else or the map is cleared.
func _check_torch(wall: Vector2i) -> void:
	_check_banner(wall)
	if _ground.get(wall, "") != "hwall" or not torch_spot(wall):
		_torches.erase(wall)
		return
	if _torches.has(wall) or _lit_run(wall + Vector2i.DOWN) < TORCH_RUN:
		return
	_torches[wall] = true


## Hang a banner on `wall` on the same terms as a torch, on a banner spot.
func _check_banner(wall: Vector2i) -> void:
	if _ground.get(wall, "") != "hwall" or not banner_spot(wall):
		_banners.erase(wall)
		return
	if _banners.has(wall) or _lit_run(wall + Vector2i.DOWN) < TORCH_RUN:
		return
	_banners[wall] = true


## The length of the lit floor stretch along the row through `cell`,
## counted up to TORCH_RUN; 0 when `cell` is not lit floor.
func _lit_run(cell: Vector2i) -> int:
	if _ground.get(cell, "") != "lit":
		return 0
	var n := 1
	for dir: int in [-1, 1]:
		var at := cell + Vector2i(dir, 0)
		while n < TORCH_RUN and _ground.get(at, "") == "lit":
			n += 1
			at.x += dir
	return n


## Whether lava `cell` meets a seen cell that is not lava.
func _is_shore(cell: Vector2i) -> bool:
	var fg := map_view.foreground_layer()
	for side: Vector2i in [Vector2i.UP, Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT]:
		var n := cell + side
		if _effects.get(n, "") != "lava" and fg.get_cell_source_id(n) >= 0:
			return true
	return false


# --- frames -------------------------------------------------------------------

func _layer(layer_index: int) -> TileMapLayer:
	return map_view.background_layer() if layer_index == BACKGROUND else map_view.foreground_layer()


## The NetHack tile `cell` holds on a layer, or -1.
func _tile_at(layer_index: int, cell: Vector2i) -> int:
	var layer := _layer(layer_index)
	if layer.get_cell_source_id(cell) != 0:
		return -1
	return map_view.tileset.tile_at_coords(layer.get_cell_atlas_coords(cell))


func _read_cell(layer_index: int, cell: Vector2i) -> void:
	# NetHack's redraw put back the tile's own alternative.
	_hidden[layer_index].erase(cell)
	_shown[layer_index].erase(cell)
	_overlays[layer_index].erase_cell(cell)
	var tile := _tile_at(layer_index, cell)
	var variant := map_view.tileset.variant_at_coords(_layer(layer_index).get_cell_atlas_coords(cell))
	if animates(tile) and map_view.tileset.frame_count(tile, variant) > 1:
		_framed[layer_index][cell] = Vector2i(tile, variant)
		if map_view.tileset.timed_frame(tile, 0.0, variant) >= 0:
			_timed[layer_index][cell] = true
		else:
			_timed[layer_index].erase(cell)
		_show_frame(layer_index, cell)
	else:
		_framed[layer_index].erase(cell)
		_timed[layer_index].erase(cell)
	if layer_index == FOREGROUND:
		var kind := effect_kind(tile) if is_feature(tile) else ""
		if kind == "":
			_effects.erase(cell)
		else:
			_effects[cell] = kind


func _show_frames() -> void:
	for layer_index in 2:
		for cell in _framed[layer_index]:
			_show_frame(layer_index, cell)


## Show `cell` at the current frame: frame 0 is the cell's own tile; any
## other is the overlay's copy of that frame over the hidden tile. A cell
## already showing its frame is left alone.
func _show_frame(layer_index: int, cell: Vector2i) -> void:
	var look: Vector2i = _framed[layer_index][cell]
	var frame := _frame_of(cell, look)
	if frame == int(_shown[layer_index].get(cell, 0)):
		return
	var over := _overlays[layer_index]
	if frame == 0:
		_shown[layer_index].erase(cell)
		over.erase_cell(cell)
		_unhide(layer_index, cell)
		return
	_shown[layer_index][cell] = frame
	var ts := map_view.tile_size
	var at := map_view.tileset.frame_region(look.x, frame, look.y).position / ts
	var source := over.tile_set.get_source(frame) as TileSetAtlasSource
	if not source.has_tile(at):
		source.create_tile(at)
	over.set_cell(cell, frame, at)
	_hide(layer_index, cell)


## The frame `look` shows on `cell` now: by its frame times where the tileset
## gives them (an object's starting at its own point), else every FRAME_SEC,
## all in step; 0 in mode off.
func _frame_of(cell: Vector2i, look: Vector2i) -> int:
	if mode == "off":
		return 0
	var t := map_view.tileset
	var phase := _seed(cell) * SPARKLE_PHASE_SEC if is_object(look.x) else 0.0
	var f := t.timed_frame(look.x, _clock + phase, look.y)
	return f if f >= 0 else posmod(_frame, t.frame_count(look.x, look.y))


func _hide(layer_index: int, cell: Vector2i) -> void:
	if _hidden[layer_index].has(cell):
		return
	var layer := _layer(layer_index)
	var at := layer.get_cell_atlas_coords(cell)
	var source := layer.tile_set.get_source(0) as TileSetAtlasSource
	if not source.has_alternative_tile(at, HIDE_ALT):
		source.create_alternative_tile(at, HIDE_ALT)
		source.get_tile_data(at, HIDE_ALT).modulate = Color(1, 1, 1, 0)
	layer.set_cell(cell, 0, at, HIDE_ALT)
	_hidden[layer_index][cell] = at


func _unhide(layer_index: int, cell: Vector2i) -> void:
	if not _hidden[layer_index].has(cell):
		return
	var at: Vector2i = _hidden[layer_index][cell]
	_hidden[layer_index].erase(cell)
	var layer := _layer(layer_index)
	# Only a cell still showing the tile this animator hid.
	if layer.get_cell_source_id(cell) == 0 and layer.get_cell_atlas_coords(cell) == at \
			and layer.get_cell_alternative_tile(cell) == HIDE_ALT:
		layer.set_cell(cell, 0, at, 0)


func _unhide_all() -> void:
	for layer_index in 2:
		for cell in _hidden[layer_index].keys():
			_unhide(layer_index, cell)
		_shown[layer_index].clear()
		if layer_index < _overlays.size():
			_overlays[layer_index].clear()


## A new tileset: one overlay source per frame after the first, on that
## frame's texture, then every cell read again.
func _sync_tileset() -> void:
	var t := map_view.tileset
	if t == _tileset or _overlays.is_empty():
		return
	_unhide_all()
	_tileset = t
	var tiles := TileSet.new()
	tiles.tile_size = Vector2i(t.tile_size, t.tile_size)
	var frame := 1
	while true:
		var tex := _frame_texture(t, frame)
		if tex == null:
			break
		var source := TileSetAtlasSource.new()
		source.texture = tex
		source.texture_region_size = Vector2i(t.tile_size, t.tile_size)
		tiles.add_source(source, frame)
		frame += 1
	for over in _overlays:
		over.clear()
		over.tile_set = tiles
	rescan()


## The texture of animation frame `frame` (1 or more) of whichever tile has
## it, or null when no tile has that many frames.
static func _frame_texture(t: MapTileset, frame: int) -> Texture2D:
	return t.frames_texture(frame)


func _set_mode(value: String) -> void:
	mode = value
	_frame_clock = 0.0
	if mode == "off":
		_frame = 0
	_show_frames()
	_redraw()


# --- effects ------------------------------------------------------------------

func _redraw() -> void:
	queue_redraw()
	if _glow:
		_glow.queue_redraw()


func _draw() -> void:
	if mode == "off" or map_view == null:
		return
	var ts := float(map_view.tile_size)
	var view := _visible_cells()
	_drawn_view = view
	for cell: Vector2i in _torches:
		if view.has_point(cell):
			if not _draw_decor("torch", cell, ts):
				_draw_torch(cell, Vector2(cell) * ts, ts)
	for cell: Vector2i in _banners:
		if view.has_point(cell):
			_draw_decor("banner", cell, ts)
	if mode != "on":
		return
	for cell: Vector2i in _effects:
		if view.has_point(cell):
			_draw_effect(_effects[cell], cell, Vector2(cell) * ts, ts, _seed(cell))


## The halos, on the additive Glow child: a soft round light per source,
## centred on the source (a torch's low on its wall, so it lights the wall
## and the floor below).
func _draw_glow() -> void:
	if mode == "off" or map_view == null:
		return
	var ts := float(map_view.tile_size)
	var view := _visible_cells().grow(2)
	var tex := _halo()
	for cell: Vector2i in _torches:
		if view.has_point(cell):
			# Cut at the top of the wall: no light on what lies beyond it.
			_draw_halo(tex, cell, "torch", Vector2(cell) * ts + Vector2(0.5, 1.0) * ts, ts, cell.y * ts)
	for cell: Vector2i in _effects:
		var kind: String = _effects[cell]
		if not HALOS.has(kind) or not view.has_point(cell):
			continue
		if kind == "lava" and not _is_shore(cell):
			continue
		_draw_halo(tex, cell, kind, (Vector2(cell) + Vector2(0.5, 0.5)) * ts, ts)


## One light centred on `centre`, cut off above `top` when given.
func _draw_halo(tex: Texture2D, cell: Vector2i, kind: String, centre: Vector2, ts: float,
		top := -INF) -> void:
	var f := _flicker(_seed(cell))
	var r := float(HALOS[kind][1]) * ts * (0.96 + 0.04 * f)
	var col := HALO_COLOUR
	col.a = HALO_MAX * float(HALOS[kind][0]) * f
	var rect := Rect2(centre - Vector2(r, r), Vector2(r, r) * 2.0)
	var cut := clampf((top - rect.position.y) / rect.size.y, 0.0, 1.0)
	var size := Vector2(tex.get_width(), tex.get_height())
	var src := Rect2(Vector2(0, size.y * cut), Vector2(size.x, size.y * (1.0 - cut)))
	rect.position.y += rect.size.y * cut
	rect.size.y *= 1.0 - cut
	_glow.draw_texture_rect_region(tex, rect, src, col)


## A light's flicker, 1.0 when still: in `on` it wavers between about 0.75
## and 1.0, never above, so HALO_MAX stays the cap.
func _flicker(phase: float) -> float:
	if mode != "on":
		return 1.0
	var t := _clock
	return 0.875 + 0.08 * sin(t * 8.3 + phase * 21.0) + 0.045 * sin(t * 19.7 + phase * 5.0)


## A soft round light, white, fading out to the rim.
static func _halo() -> Texture2D:
	if _halo_texture == null:
		var g := Gradient.new()
		g.offsets = PackedFloat32Array([0.0, 0.35, 0.7, 1.0])
		g.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0.55),
				Color(1, 1, 1, 0.15), Color(1, 1, 1, 0)])
		var tex := GradientTexture2D.new()
		tex.gradient = g
		tex.fill = GradientTexture2D.FILL_RADIAL
		tex.fill_from = Vector2(0.5, 0.5)
		tex.fill_to = Vector2(1.0, 0.5)
		tex.width = 64
		tex.height = 64
		_halo_texture = tex
	return _halo_texture


## The map cells the screen shows, clamped to the map.
func _visible_cells() -> Rect2i:
	var all := Rect2i(0, 0, MapView.MAP_COLUMNS, MapView.MAP_ROWS)
	if not is_inside_tree():
		return all
	var screen := get_viewport_rect()
	var local := get_global_transform_with_canvas().affine_inverse() * screen
	var ts := float(map_view.tile_size)
	var from := Vector2i((local.position / ts).floor()) - Vector2i.ONE
	var to := Vector2i((local.end / ts).ceil()) + Vector2i.ONE
	return all.intersection(Rect2i(from, to - from))


## A steady number in [0, 1) per cell, so neighbours are out of step.
static func _seed(cell: Vector2i) -> float:
	return fposmod(sin(cell.x * 12.9898 + cell.y * 78.233) * 43758.5453, 1.0)


func _draw_effect(kind: String, cell: Vector2i, origin: Vector2, ts: float, phase: float) -> void:
	var px := maxf(1.0, ts / 16.0)
	var t := _clock
	match kind:
		"fountain":
			_draw_fountain(origin, ts, px, t, phase)
		"water":
			_draw_water(cell, origin, ts, px, t, phase)
			_draw_ripple(origin, ts, px, t, phase)
		"lava":
			_draw_lava(origin, ts, px, t, phase)
		"altar":
			_draw_altar(origin, ts, px, t, phase)
		"sink":
			_draw_drip(origin, ts, px, t, phase)
		"magic":
			_draw_sparkles(origin, ts, px, t, phase)
		"fire":
			_draw_brazier(origin, ts, px, t, phase)
			_draw_embers(origin, ts, px, t, phase)


## A shimmer on the basin and droplets thrown up from the spout.
func _draw_fountain(o: Vector2, ts: float, px: float, t: float, phase: float) -> void:
	var shimmer := 0.10 + 0.07 * sin(t * 3.1 + phase * TAU)
	draw_circle(o + Vector2(0.5, 0.62) * ts, 0.3 * ts, Color(0.65, 0.88, 1.0, shimmer))
	var spout := o + Vector2(0.5, 0.35) * ts
	for i in 5:
		var u := fposmod(t / 0.9 + i / 5.0 + phase, 1.0)
		var drift := (i - 2) * 0.09 * ts
		var p := spout + Vector2(drift * u, -0.45 * ts * u + 0.75 * ts * u * u)
		draw_rect(Rect2(p - Vector2(px, px) * 0.5, Vector2(px, px)), Color(0.8, 0.95, 1.0, 0.9 * (1.0 - u)))


## A ring spreading out and fading, and a glint now and then.
func _draw_ripple(o: Vector2, ts: float, px: float, t: float, phase: float) -> void:
	var u := fposmod(t / 1.8 + phase, 1.0)
	var at := o + Vector2(0.3 + 0.4 * phase, 0.3 + 0.4 * fposmod(phase * 7.0, 1.0)) * ts
	draw_arc(at, (0.08 + 0.3 * u) * ts, 0.0, TAU, 16, Color(0.85, 0.95, 1.0, 0.35 * (1.0 - u)), px)
	var glint := sin(t * 2.3 + phase * 40.0)
	if glint > 0.8:
		var g := o + Vector2(fposmod(phase * 3.0, 1.0), fposmod(phase * 5.0, 1.0)) * ts * 0.8 + Vector2(px, px)
		draw_rect(Rect2(g, Vector2(px * 2.0, px)), Color(1, 1, 1, (glint - 0.8) * 4.0))


## A slow glow over the whole square and a bubble that rises and pops.
func _draw_lava(o: Vector2, ts: float, px: float, t: float, phase: float) -> void:
	draw_rect(Rect2(o, Vector2(ts, ts)), Color(1.0, 0.45, 0.1, 0.10 + 0.08 * sin(t * 2.2 + phase * TAU)))
	var u := fposmod(t / 1.4 + phase, 1.0)
	var at := o + Vector2(0.25 + 0.5 * fposmod(phase * 9.0, 1.0), 0.75 - 0.35 * u) * ts
	if u < 0.85:
		draw_circle(at, px * (1.0 + u), Color(1.0, 0.8, 0.3, 0.8))
	else:
		draw_arc(at, px * 2.5, 0.0, TAU, 8, Color(1.0, 0.85, 0.4, (1.0 - u) * 5.0), px)


## A warm flicker over the altar top and a candle flame that wavers.
func _draw_altar(o: Vector2, ts: float, px: float, t: float, phase: float) -> void:
	var flicker := 0.5 + 0.25 * sin(t * 11.0 + phase * 9.0) + 0.25 * sin(t * 17.3 + phase * 3.0)
	draw_circle(o + Vector2(0.5, 0.4) * ts, 0.32 * ts, Color(1.0, 0.8, 0.45, 0.05 + 0.08 * flicker))
	var flame := o + Vector2(0.5, 0.18) * ts
	draw_rect(Rect2(flame - Vector2(px * 0.5, px * (1.0 + flicker)), Vector2(px, px * (1.0 + flicker))),
			Color(1.0, 0.75 + 0.2 * flicker, 0.3, 0.85))


## A drop falling from the tap and a small splash.
func _draw_drip(o: Vector2, ts: float, px: float, t: float, phase: float) -> void:
	var u := fposmod(t / 1.5 + phase, 1.0)
	var tap := o + Vector2(0.5, 0.3) * ts
	if u < 0.5:
		var p := tap + Vector2(0, 0.25 * ts * (u / 0.5) * (u / 0.5))
		draw_rect(Rect2(p - Vector2(px * 0.5, 0), Vector2(px, px * 1.5)), Color(0.75, 0.9, 1.0, 0.9))
	elif u < 0.8:
		var s := (u - 0.5) / 0.3
		draw_arc(tap + Vector2(0, 0.27 * ts), px * (1.0 + 2.0 * s), PI, TAU, 6,
				Color(0.8, 0.95, 1.0, 0.7 * (1.0 - s)), px)


## Three points that twinkle in turn.
func _draw_sparkles(o: Vector2, ts: float, px: float, t: float, phase: float) -> void:
	for i in 3:
		var a := sin(t * 2.6 + phase * 13.0 + i * 2.1)
		if a <= 0.3:
			continue
		var c := o + Vector2(fposmod(phase * (3.0 + i * 5.0), 0.7) + 0.15,
				fposmod(phase * (7.0 + i * 3.0), 0.7) + 0.15) * ts
		var col := Color(0.85, 0.75, 1.0, (a - 0.3) / 0.7)
		var arm := px * (1.0 + a)
		draw_rect(Rect2(c - Vector2(arm, px * 0.5), Vector2(arm * 2.0, px)), col)
		draw_rect(Rect2(c - Vector2(px * 0.5, arm), Vector2(px, arm * 2.0)), col)


## Sparks rising from the trap and fading.
func _draw_embers(o: Vector2, ts: float, px: float, t: float, phase: float) -> void:
	for i in 3:
		var u := fposmod(t / 1.1 + phase + i / 3.0, 1.0)
		var p := o + Vector2(0.3 + 0.4 * fposmod(phase * (5.0 + i), 1.0) + 0.05 * sin(u * 9.0),
				0.8 - 0.6 * u) * ts
		draw_rect(Rect2(p, Vector2(px, px)), Color(1.0, 0.55 + 0.3 * (1.0 - u), 0.15, 0.9 * (1.0 - u)))


## Draw the tileset's own `kind` decoration over wall `cell`; false where the
## tileset gives none.
func _draw_decor(kind: String, cell: Vector2i, ts: float) -> bool:
	var f := decor_frame(kind, cell)
	if f < 0:
		return false
	var t := map_view.tileset
	draw_texture_rect_region(t.decor_texture, Rect2(Vector2(cell) * ts, Vector2(ts, ts)),
			Rect2(t.decor_region(kind, f)))
	return true


## A wall torch: an iron bracket on the wall, a flame on it that wavers in
## `on` and stands still in `reduced`.
func _draw_torch(cell: Vector2i, o: Vector2, ts: float) -> void:
	var px := maxf(1.0, ts / 16.0)
	var x := o.x + 0.5 * ts
	var top := o.y + 0.5 * ts
	draw_rect(Rect2(x - px, top, px * 2.0, 0.38 * ts), Color(0.2, 0.15, 0.11))
	draw_rect(Rect2(x - 0.1 * ts, top, 0.2 * ts, px * 1.5), Color(0.4, 0.3, 0.2))
	draw_rect(Rect2(x - 0.07 * ts, top + 0.24 * ts, 0.14 * ts, px), Color(0.3, 0.23, 0.16))
	var h := torch_flame(cell) * ts
	var w := 0.1 * ts
	var sway := 0.0
	if mode == "on":
		sway = 0.03 * ts * sin(_clock * 6.1 + _seed(cell) * 17.0)
	var base := Vector2(x, top)
	draw_colored_polygon(PackedVector2Array([base + Vector2(-w, 0), base + Vector2(w, 0),
			base + Vector2(sway, -h)]), Color(1.0, 0.5, 0.12, 0.95))
	draw_colored_polygon(PackedVector2Array([base + Vector2(-w * 0.5, 0), base + Vector2(w * 0.5, 0),
			base + Vector2(sway * 0.6, -h * 0.6)]), Color(1.0, 0.88, 0.45, 0.95))


## A brazier's fire on a fire trap: four tongues of flame of their own
## heights, flickering, a hot core at their foot.
func _draw_brazier(o: Vector2, ts: float, px: float, t: float, phase: float) -> void:
	var foot := o.y + 0.78 * ts
	for i in 4:
		var cx := o.x + (0.3 + 0.13 * i) * ts
		var lick := 0.5 + 0.3 * sin(t * (9.0 + i * 2.3) + phase * 11.0 + i * 1.7) \
				+ 0.2 * sin(t * 15.1 + i * 2.9)
		var h := (0.22 + 0.18 * lick) * ts * (1.0 if i in [1, 2] else 0.75)
		var w := 0.08 * ts
		var tip := Vector2(cx + 0.03 * ts * sin(t * 5.0 + i), foot - h)
		draw_colored_polygon(PackedVector2Array([Vector2(cx - w, foot), Vector2(cx + w, foot), tip]),
				Color(1.0, 0.42 + 0.1 * lick, 0.1, 0.85))
		draw_colored_polygon(PackedVector2Array([Vector2(cx - w * 0.45, foot), Vector2(cx + w * 0.45, foot),
				Vector2(tip.x, foot - h * 0.55)]), Color(1.0, 0.85, 0.35, 0.9))
	draw_rect(Rect2(o.x + 0.25 * ts, foot - px, 0.5 * ts, px * 1.5), Color(1.0, 0.75, 0.3, 0.8))


## Slow light bands drifting across the water, in step from cell to cell so
## they read as one surface, and a shimmer along the shore.
func _draw_water(cell: Vector2i, o: Vector2, ts: float, px: float, t: float, phase: float) -> void:
	for b in 2:
		var u := fposmod(t * 0.12 + cell.x * 0.17 + b * 0.5, 1.0)
		var y := o.y + u * ts
		var h := minf(0.1 * ts, o.y + ts - y)
		draw_rect(Rect2(o.x, y, ts, h), Color(0.75, 0.9, 1.0, 0.09 if b == 0 else 0.06))
	for side in shore_sides(cell):
		var a := 0.25 + 0.2 * sin(t * 3.0 + phase * 17.0 + side.x * 1.3 + side.y * 2.1)
		var col := Color(0.85, 0.97, 1.0, a)
		match side:
			Vector2i.UP:
				draw_rect(Rect2(o, Vector2(ts, px)), col)
			Vector2i.DOWN:
				draw_rect(Rect2(o + Vector2(0, ts - px), Vector2(ts, px)), col)
			Vector2i.LEFT:
				draw_rect(Rect2(o, Vector2(px, ts)), col)
			Vector2i.RIGHT:
				draw_rect(Rect2(o + Vector2(ts - px, 0), Vector2(px, ts)), col)
