## Soft shadows on the map, for a tileset whose map file asks for them
## ("shadows": true): a darkening band along the top of a floor, corridor or
## doorway cell with a wall to its north, and a small dark ellipse under each
## creature and object, beneath its sprite and above the floor.
##
## It reads what the map draws, like TerrainAnimator: MapView tells it of
## every cell change. It draws on three canvas items among the MapView's
## children, so each shadow lands between the right layers:
##   this node, right above the background layer: bands on cells whose
##     terrain is in the background (something stands on them), and the
##     ellipses of creatures and objects on the foreground layer;
##   `over`, right above the foreground layer: bands on bare terrain;
##   `moving`, above that: the ellipse under each sprite MapAnimator is
##     moving, kept on the ground while the sprite glides or hops.
## The first two redraw only the cells in view, and at most EFFECT_FPS times
## a second; `moving` follows its sprites every frame while there are any.
class_name MapShadows
extends Node2D

const EFFECT_FPS := TerrainAnimator.EFFECT_FPS
## The band's height and darkest alpha, at the top edge; it fades out in
## BAND_STEPS whole-pixel steps.
const BAND_SHARE := 0.3
const BAND_ALPHA := 0.4
const BAND_STEPS := 4
## The ellipse, in tiles: its width, its height, and how far below the
## cell's centre its middle sits (at the sprite's feet).
const ELLIPSE_WIDTH := 0.62
const ELLIPSE_HEIGHT := 0.2
const ELLIPSE_DROP := 0.36
const ELLIPSE_ALPHA := 0.34
## How much a hopping sprite's ellipse shrinks at the top of its hop.
const HOP_SHRINK := 0.3
const SHADOW := Color(0.02, 0.02, 0.05)
## Tiles whose name holds this are a wall, in every wall style.
const WALL_INFIX := " walls "
## Terrain that takes a band below a wall.
const GROUND_NAMES := ["floor of a room", "dark part of a room", "engraving in a room",
		"corridor", "lit corridor", "engraving in a corridor", "no door", "broken door"]

var map_view: MapView
## Draws bands on bare terrain, above the foreground layer.
var over: Node2D
## Draws the ellipses of moving sprites, above `over`.
var moving: Node2D

## {cell: "wall" or "ground"}, from the cell's terrain tile.
var _terrain := {}
## Cells whose foreground tile is a creature or an object: {cell: true}.
var _marks := {}
var _dirty := true
var _since_draw := 0.0
var _drawn_view := Rect2i()
var _had_moving := false

static var _kinds := {}
static var _kinds_read := false


## Shadow `view`'s map. Call from MapView, with its background layer added
## and its foreground layer not yet.
func setup(view: MapView) -> void:
	map_view = view
	name = "Shadows"
	view.add_child(self)
	over = Node2D.new()
	over.name = "ShadowsOver"
	over.draw.connect(_draw_over)
	moving = Node2D.new()
	moving.name = "ShadowsMoving"
	moving.draw.connect(_draw_moving)


## Add `over` and `moving`; call right after the foreground layer is added.
func add_upper() -> void:
	map_view.add_child(over)
	map_view.add_child(moving)


## Whether the current tileset has shadows.
func enabled() -> bool:
	return map_view != null and map_view.tileset != null and map_view.tileset.shadows


## Whether `cell` gets a band: floor, corridor or doorway below a wall.
func has_band(cell: Vector2i) -> bool:
	return _terrain.get(cell, "") == "ground" and _terrain.get(cell + Vector2i.UP, "") == "wall"


## Whether `cell` gets an ellipse: a creature or an object stands there.
func has_mark(cell: Vector2i) -> bool:
	return _marks.has(cell)


func band_cells() -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	for cell: Vector2i in _terrain:
		if has_band(cell):
			out.append(cell)
	return out


func mark_count() -> int:
	return _marks.size()


## The cells the last drawing covered.
func drawn_view() -> Rect2i:
	return _drawn_view


## `cell` was drawn again.
func note_cell(cell: Vector2i) -> void:
	_read(cell)
	_dirty = true


func note_cleared() -> void:
	_terrain.clear()
	_marks.clear()
	_dirty = true


## Read every cell again (another tileset).
func rescan() -> void:
	note_cleared()
	var cells := {}
	for layer: TileMapLayer in [map_view.background_layer(), map_view.foreground_layer()]:
		for cell in layer.get_used_cells():
			cells[cell] = true
	for cell: Vector2i in cells:
		_read(cell)


func _read(cell: Vector2i) -> void:
	var fg := map_view.tile_at(cell)
	var bg := map_view.background_tile_at(cell)
	var ground := bg if bg >= 0 else fg
	var kind := _kind_of(ground)
	if kind == "":
		_terrain.erase(cell)
	else:
		_terrain[cell] = kind
	if fg >= 0 and not TerrainAnimator.is_feature(fg):
		_marks[cell] = true
	else:
		_marks.erase(cell)


static func _kind_of(tile: int) -> String:
	if not _kinds_read:
		_kinds_read = true
		var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(MapTileset.NETHACK_JSON))
		var names: Array = meta.get("names", []) if meta is Dictionary else []
		for i in names.size():
			var tile_name := str(names[i])
			if tile_name.contains(WALL_INFIX):
				_kinds[i] = "wall"
			elif tile_name in GROUND_NAMES:
				_kinds[i] = "ground"
	return _kinds.get(tile, "")


func _process(delta: float) -> void:
	if map_view == null:
		return
	var on := enabled()
	visible = on
	over.visible = on
	moving.visible = on
	if not on:
		return
	_since_draw += delta
	if _since_draw >= 1.0 / EFFECT_FPS and (_dirty or _visible_cells() != _drawn_view):
		_since_draw = 0.0
		_dirty = false
		queue_redraw()
		over.queue_redraw()
	var any_moving := not _moving_cells().is_empty()
	if any_moving or _had_moving:
		moving.queue_redraw()
	_had_moving = any_moving


func _draw() -> void:
	if not enabled():
		return
	var view := _visible_cells()
	_drawn_view = view
	var standing := _moving_cells()
	var bg := map_view.background_layer()
	for cell: Vector2i in _terrain:
		if view.has_point(cell) and bg.get_cell_source_id(cell) >= 0 and has_band(cell):
			_draw_band(self, cell)
	for cell: Vector2i in _marks:
		if view.has_point(cell) and not standing.has(cell):
			_draw_ellipse(self, map_view.cell_center(cell), 1.0)


func _draw_over() -> void:
	if not enabled():
		return
	var view := _visible_cells()
	var bg := map_view.background_layer()
	for cell: Vector2i in _terrain:
		if view.has_point(cell) and bg.get_cell_source_id(cell) < 0 and has_band(cell):
			_draw_band(over, cell)


func _draw_moving() -> void:
	if not enabled():
		return
	var ts := float(map_view.tile_size)
	var standing := _moving_cells()
	for cell: Vector2i in standing:
		var s: Sprite2D = standing[cell]
		var pos := map_view.to_local(s.global_position)
		var ground: Vector2 = s.get_meta("ground", pos)
		var hop := clampf((ground.y - pos.y) / (MapAnimator.STEP_HOP * ts), 0.0, 1.0)
		_draw_ellipse(moving, ground, 1.0 - HOP_SHRINK * hop)


## The sprites MapAnimator is moving for creatures and objects: {cell: sprite}.
func _moving_cells() -> Dictionary:
	var out := {}
	for c in map_view.get_children():
		if c is MapAnimator:
			var stand_ins: Dictionary = c.stand_ins()
			for cell: Vector2i in stand_ins:
				if _marks.has(cell) and is_instance_valid(stand_ins[cell]):
					out[cell] = stand_ins[cell]
	return out


func _draw_band(on: CanvasItem, cell: Vector2i) -> void:
	var ts := float(map_view.tile_size)
	var px := maxf(1.0, floorf(ts / 32.0))
	var step := maxf(px, floorf(ts * BAND_SHARE / BAND_STEPS / px) * px)
	var origin := Vector2(cell) * ts
	for i in BAND_STEPS:
		var alpha := BAND_ALPHA * float(BAND_STEPS - i) / BAND_STEPS
		on.draw_rect(Rect2(origin + Vector2(0, i * step), Vector2(ts, step)), Color(SHADOW, alpha))


func _draw_ellipse(on: CanvasItem, centre: Vector2, size: float) -> void:
	var ts := float(map_view.tile_size)
	var at := centre + Vector2(0, ELLIPSE_DROP * ts)
	var radius := ELLIPSE_WIDTH * ts * 0.5 * size
	on.draw_set_transform(at, 0.0, Vector2(1.0, ELLIPSE_HEIGHT / ELLIPSE_WIDTH))
	on.draw_circle(Vector2.ZERO, radius, Color(SHADOW, ELLIPSE_ALPHA * 0.5))
	on.draw_circle(Vector2.ZERO, radius * 0.7, Color(SHADOW, ELLIPSE_ALPHA * 0.5))
	on.draw_set_transform(Vector2.ZERO)


## The map cells the screen shows now, clamped to the map.
func _visible_cells() -> Rect2i:
	var all := Rect2i(0, 0, MapView.MAP_COLUMNS, MapView.MAP_ROWS)
	if not is_inside_tree():
		return all
	var local := get_global_transform_with_canvas().affine_inverse() * get_viewport_rect()
	var ts := float(map_view.tile_size)
	var from := Vector2i((local.position / ts).floor()) - Vector2i.ONE
	var to := Vector2i((local.end / ts).ceil()) + Vector2i.ONE
	return all.intersection(Rect2i(from, to - from))
