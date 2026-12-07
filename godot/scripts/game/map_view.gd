## The dungeon map: two TileMapLayers (background under foreground) fed one
## cell at a time from NetHackSession's map_glyph signal, drawn with the
## chosen tileset (see Tilesets): it asks the tileset for each tile's region
## rather than reading a tile sheet itself.
class_name MapView
extends Node2D

const MAP_COLUMNS := 80
const MAP_ROWS := 21

var tile_size := 16
var columns := 40
var tile_count := 0
var atlas_texture: Texture2D
## What the map draws with; change it with apply_tileset().
var tileset: MapTileset

var _source: TileSetAtlasSource
var _bg: TileMapLayer
var _fg: TileMapLayer
var _hero_marker: ColorRect
var _hero_cell := Vector2i(-1, -1)


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_to_group(Tilesets.GROUP)
	_use_tileset(tileset if tileset else Tilesets.current())
	var tiles := TileSet.new()
	tiles.tile_size = Vector2i(tile_size, tile_size)
	_source = TileSetAtlasSource.new()
	_source.texture = atlas_texture
	_source.texture_region_size = Vector2i(tile_size, tile_size)
	tiles.add_source(_source, 0)
	_bg = TileMapLayer.new()
	_bg.name = "Background"
	_bg.tile_set = tiles
	add_child(_bg)
	_fg = TileMapLayer.new()
	_fg.name = "Foreground"
	_fg.tile_set = tiles
	add_child(_fg)
	_hero_marker = ColorRect.new()
	_hero_marker.color = Color(1, 1, 1, 0)
	_hero_marker.size = Vector2(tile_size, tile_size)
	_hero_marker.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hero_marker.visible = false
	add_child(_hero_marker)
	_hero_marker.draw.connect(_draw_hero_marker)


func _use_tileset(t: MapTileset) -> void:
	tileset = t
	tile_size = t.tile_size
	columns = t.columns
	tile_count = t.tile_count
	atlas_texture = t.texture


## Draw with `t` from now on. Cells keep their tiles, so an open map
## redraws at once. Tilesets share NetHack's tile size and order.
func apply_tileset(t: MapTileset) -> void:
	if t == null or t == tileset:
		return
	if _source == null:
		tileset = t
		return
	if t.tile_size != tile_size:
		push_warning("MapView: tileset %s has a different tile size; not applied" % t.id)
		return
	# A running animation's sprites are cut from the old atlas.
	for c in get_children():
		if c is MapAnimator:
			c.finish_all()
	_use_tileset(t)
	_source.texture = atlas_texture


## Atlas coordinates of a NetHack tile index, from the tileset.
func tile_coords(tile: int) -> Vector2i:
	return tileset.region(tile).position / tile_size


## A texture of one tile, for icons outside the map (the quick-use bar).
func tile_texture(tile: int) -> Texture2D:
	return tileset.tile_texture(tile) if tileset else null


func set_glyph(x: int, y: int, tile: int, bg_tile: int) -> void:
	var cell := Vector2i(x, y)
	_set_layer_cell(_fg, cell, tile)
	_set_layer_cell(_bg, cell, bg_tile if bg_tile != tile else -1)


func _set_layer_cell(layer: TileMapLayer, cell: Vector2i, tile: int) -> void:
	if not tileset.has_tile(tile):
		layer.erase_cell(cell)
		return
	var coords := tile_coords(tile)
	if not _source.has_tile(coords):
		_source.create_tile(coords)
	layer.set_cell(cell, 0, coords)


func clear_map() -> void:
	_fg.clear()
	_bg.clear()


func set_hero(x: int, y: int) -> void:
	_hero_cell = Vector2i(x, y)
	_hero_marker.position = Vector2(_hero_cell * tile_size)
	_hero_marker.visible = true
	_hero_marker.queue_redraw()


func hero_cell() -> Vector2i:
	return _hero_cell


func cell_center(cell: Vector2i) -> Vector2:
	return Vector2(cell * tile_size) + Vector2(tile_size, tile_size) * 0.5


## The map cell under a world position, or (-1, -1) off the map.
func world_to_cell(world: Vector2) -> Vector2i:
	var cell := Vector2i((to_local(world) / tile_size).floor())
	if cell.x < 1 or cell.x >= MAP_COLUMNS or cell.y < 0 or cell.y >= MAP_ROWS:
		return Vector2i(-1, -1)
	return cell


func map_size_pixels() -> Vector2:
	return Vector2(MAP_COLUMNS, MAP_ROWS) * tile_size


func foreground_layer() -> TileMapLayer:
	return _fg


func background_layer() -> TileMapLayer:
	return _bg


func _draw_hero_marker() -> void:
	_hero_marker.draw_rect(Rect2(Vector2.ZERO, _hero_marker.size), Color(1, 0.9, 0.3, 0.8), false, 1.0)
