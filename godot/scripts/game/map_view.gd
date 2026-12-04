## The dungeon map: two TileMapLayers (background under foreground) fed one
## cell at a time from NetHackSession's map_glyph signal, drawn with the
## tile atlas the build makes from NetHack's own tileset.
class_name MapView
extends Node2D

const TILES_PNG := "res://nethack/tiles.png"
const TILES_JSON := "res://nethack/tiles.json"
const MAP_COLUMNS := 80
const MAP_ROWS := 21

var tile_size := 16
var columns := 40
var tile_count := 0
var atlas_texture: Texture2D

var _source: TileSetAtlasSource
var _bg: TileMapLayer
var _fg: TileMapLayer
var _hero_marker: ColorRect
var _hero_cell := Vector2i(-1, -1)


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_load_atlas()
	var tileset := TileSet.new()
	tileset.tile_size = Vector2i(tile_size, tile_size)
	_source = TileSetAtlasSource.new()
	_source.texture = atlas_texture
	_source.texture_region_size = Vector2i(tile_size, tile_size)
	tileset.add_source(_source, 0)
	_bg = TileMapLayer.new()
	_bg.name = "Background"
	_bg.tile_set = tileset
	add_child(_bg)
	_fg = TileMapLayer.new()
	_fg.name = "Foreground"
	_fg.tile_set = tileset
	add_child(_fg)
	_hero_marker = ColorRect.new()
	_hero_marker.color = Color(1, 1, 1, 0)
	_hero_marker.size = Vector2(tile_size, tile_size)
	_hero_marker.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hero_marker.visible = false
	add_child(_hero_marker)
	_hero_marker.draw.connect(_draw_hero_marker)


func _load_atlas() -> void:
	var json_text := FileAccess.get_file_as_string(TILES_JSON)
	var info: Variant = JSON.parse_string(json_text)
	if info is Dictionary:
		tile_size = int(info.get("tile_size", tile_size))
		columns = int(info.get("columns", columns))
		tile_count = int(info.get("count", 0))
	else:
		push_error("MapView: cannot read %s; run scons first" % TILES_JSON)
	var image := Image.new()
	var bytes := FileAccess.get_file_as_bytes(TILES_PNG)
	if bytes.is_empty() or image.load_png_from_buffer(bytes) != OK:
		push_error("MapView: cannot read %s" % TILES_PNG)
		image = Image.create(tile_size, tile_size, false, Image.FORMAT_RGBA8)
	atlas_texture = ImageTexture.create_from_image(image)


## Atlas coordinates of a NetHack tile index.
func tile_coords(tile: int) -> Vector2i:
	return Vector2i(tile % columns, tile / columns)


## A texture of one tile, for icons outside the map (the quick-use bar).
func tile_texture(tile: int) -> Texture2D:
	if tile < 0:
		return null
	var t := AtlasTexture.new()
	t.atlas = atlas_texture
	t.region = Rect2(Vector2(tile_coords(tile) * tile_size), Vector2(tile_size, tile_size))
	return t


func set_glyph(x: int, y: int, tile: int, bg_tile: int) -> void:
	var cell := Vector2i(x, y)
	_set_layer_cell(_fg, cell, tile)
	_set_layer_cell(_bg, cell, bg_tile if bg_tile != tile else -1)


func _set_layer_cell(layer: TileMapLayer, cell: Vector2i, tile: int) -> void:
	if tile < 0 or (tile_count > 0 and tile >= tile_count):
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
