## Ambient animation of the map's features, the things that are not
## creatures: a tile with animation frames in the tileset (a DawnLike
## fountain, sink, cloud, zap or explosion) alternates between them, and
## fountains, water, lava, altars, sinks and magical or fire traps get a
## small effect drawn over them (spray, ripple, glow), which works with any
## tileset, NetHack's own one-frame tiles included. docs/GAME_UI.md lists
## the tiles.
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
## never looks at it. `reduced` keeps the frames and drops the effects,
## `off` shows every cell's first frame and draws nothing.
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
## NetHack's tiles from this one on are map features and effects; the ones
## before it are creatures and objects, which this animator leaves alone.
const FIRST_FEATURE_NAME := "stone"

var map_view: MapView
## The mode in force; changes are picked up from AnimationSettings.
var mode := ""

## Per layer: {cell: tile} for cells whose tile has more than one frame.
var _framed: Array[Dictionary] = [{}, {}]
## Foreground cells with an effect: {cell: kind}.
var _effects := {}
## Per layer: {cell: [atlas coords]} for cells this animator hid.
var _hidden: Array[Dictionary] = [{}, {}]
var _overlays: Array[TileMapLayer] = []
var _tileset: MapTileset
var _frame: int = 0
var _frame_clock := 0.0
var _clock := 0.0
var _since_draw := 0.0

static var _kinds := {}
static var _first_feature := -1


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
	if mode == "on" and not _effects.is_empty():
		_since_draw += seconds
		if _since_draw >= 1.0 / EFFECT_FPS:
			_since_draw = 0.0
			queue_redraw()


# --- what the map draws -------------------------------------------------------

## `cell` was drawn again: read its tiles from the map's layers.
func note_cell(cell: Vector2i) -> void:
	for layer_index in 2:
		_read_cell(layer_index, cell)
	queue_redraw()


## The map was cleared: forget every cell.
func note_cleared() -> void:
	for layer_index in 2:
		_framed[layer_index].clear()
		_hidden[layer_index].clear()
		if layer_index < _overlays.size():
			_overlays[layer_index].clear()
	_effects.clear()
	queue_redraw()


## Read every cell of the map again.
func rescan() -> void:
	_unhide_all()
	note_cleared()
	for layer_index in 2:
		for cell in _layer(layer_index).get_used_cells():
			_read_cell(layer_index, cell)


## Called with every tileset change, after the MapView has redrawn with it.
func apply_tileset(_t: MapTileset) -> void:
	_sync_tileset()


# --- what tests and the docs ask ---------------------------------------------

## The frame `cell` shows on a layer (0 for an still or plain cell).
func shown_frame(cell: Vector2i, layer_index := FOREGROUND) -> int:
	if not _hidden[layer_index].has(cell):
		return 0
	return posmod(_frame, map_view.tileset.frame_count(_framed[layer_index].get(cell, -1)))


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


## Whether the animator looks at `tile` at all: a map feature or effect,
## never a creature or an object.
static func is_feature(tile: int) -> bool:
	_load_names()
	return _first_feature >= 0 and tile >= _first_feature


static func _load_names() -> void:
	if _first_feature >= 0 or not _kinds.is_empty():
		return
	var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(MapTileset.NETHACK_JSON))
	var names: Array = meta.get("names", []) if meta is Dictionary else []
	for i in names.size():
		var tile_name := str(names[i])
		if not _kinds.has("#" + tile_name):
			_kinds["#" + tile_name] = i
		if tile_name == FIRST_FEATURE_NAME and _first_feature < 0:
			_first_feature = i
		if _first_feature < 0:
			continue
		if EFFECTS.has(tile_name):
			_kinds[i] = EFFECTS[tile_name]
		elif tile_name.ends_with("altar"):
			_kinds[i] = "altar"


# --- frames -------------------------------------------------------------------

func _layer(layer_index: int) -> TileMapLayer:
	return map_view.background_layer() if layer_index == BACKGROUND else map_view.foreground_layer()


## The NetHack tile `cell` holds on a layer, or -1.
func _tile_at(layer_index: int, cell: Vector2i) -> int:
	var layer := _layer(layer_index)
	if layer.get_cell_source_id(cell) != 0:
		return -1
	var at := layer.get_cell_atlas_coords(cell)
	return at.y * map_view.columns + at.x


func _read_cell(layer_index: int, cell: Vector2i) -> void:
	# NetHack's redraw put back the tile's own alternative.
	_hidden[layer_index].erase(cell)
	_overlays[layer_index].erase_cell(cell)
	var tile := _tile_at(layer_index, cell)
	if is_feature(tile) and map_view.tileset.frame_count(tile) > 1:
		_framed[layer_index][cell] = tile
		_show_frame(layer_index, cell)
	else:
		_framed[layer_index].erase(cell)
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
## other is the overlay's copy of that frame over the hidden tile.
func _show_frame(layer_index: int, cell: Vector2i) -> void:
	var tile: int = _framed[layer_index][cell]
	var frame := 0 if mode == "off" else posmod(_frame, map_view.tileset.frame_count(tile))
	var over := _overlays[layer_index]
	if frame == 0:
		over.erase_cell(cell)
		_unhide(layer_index, cell)
		return
	var ts := map_view.tile_size
	var at := map_view.tileset.frame_region(tile, frame).position / ts
	var source := over.tile_set.get_source(frame) as TileSetAtlasSource
	if not source.has_tile(at):
		source.create_tile(at)
	over.set_cell(cell, frame, at)
	_hide(layer_index, cell)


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
	if frame == 1:
		return t.frame1_texture
	for tile in t.tile_count:
		if t.frame_count(tile) > frame:
			return t.frame_texture(tile, frame)
	return null


func _set_mode(value: String) -> void:
	mode = value
	_frame_clock = 0.0
	if mode == "off":
		_frame = 0
	_show_frames()
	queue_redraw()


# --- effects ------------------------------------------------------------------

func _draw() -> void:
	if mode != "on" or _effects.is_empty() or map_view == null:
		return
	var ts := float(map_view.tile_size)
	var view := _visible_cells()
	for y in range(view.position.y, view.end.y):
		for x in range(view.position.x, view.end.x):
			var cell := Vector2i(x, y)
			var kind: String = _effects.get(cell, "")
			if kind != "":
				_draw_effect(kind, Vector2(cell) * ts, ts, _seed(cell))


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


func _draw_effect(kind: String, origin: Vector2, ts: float, phase: float) -> void:
	var px := maxf(1.0, ts / 16.0)
	var t := _clock
	match kind:
		"fountain":
			_draw_fountain(origin, ts, px, t, phase)
		"water":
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
