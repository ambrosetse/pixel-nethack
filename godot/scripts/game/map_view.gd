## The dungeon map: two TileMapLayers (background under foreground) fed one
## cell at a time from NetHackSession's map_glyph signal, drawn with the
## chosen tileset (see Tilesets): it asks the tileset for each tile's region
## rather than reading a tile sheet itself. Tilesets differ in tile size; a
## map cell is one tile of the current tileset, so world positions change
## with it (tile_size_changed).
##
## A tile with still variants (MapTileset.variant_count()) shows, on each
## cell, the variant a stable hash of the cell and the level picks, so a cell
## keeps its picture through redraws, camera moves, saves and tileset
## switches. A cell's atlas coordinates are then the variant's: ask
## tile_at() or MapTileset.tile_at_coords() for the tile, never compute it.
##
## A creature standing on an object or a dungeon feature has it drawn under
## it, on its own layer between the background and the foreground, from the
## engine's map_under (set_under()), the way the object lies on the floor,
## and again as a half-size badge in front of the creature, in the cell's
## lower-right corner with a dark outline, so the creature never hides it.
##
## While the hero rides, the engine reports the hero's own tile and the
## steed's (set_rider()): the cell shows the steed, and hero_tile() is the
## hero's, so the portrait and the Equipment view show the hero.
##
## A creature's variant is carried instead (set_carried_variant()): MapAnimator
## gives the cell a creature walked onto the variant it showed where it was
## first seen, so it keeps its look as it moves.
class_name MapView
extends Node2D

## The tileset changed to one with a different tile size: every world
## position on the map is scaled by new_size / old_size.
signal tile_size_changed(old_size: int, new_size: int)

const MAP_COLUMNS := 80
const MAP_ROWS := 21
## The hero marker's outline, in tiles.
const HERO_MARKER_WIDTH := 0.06
## An under badge's size, as a share of the tile, and its outline's colour.
const BADGE_SCALE := 0.5
const BADGE_OUTLINE := Color(0.05, 0.04, 0.06, 0.9)

var tile_size := 0
var columns := 40
var tile_count := 0
var atlas_texture: Texture2D
## What the map draws with; change it with apply_tileset().
var tileset: MapTileset

var _source: TileSetAtlasSource
var _bg: TileMapLayer
var _under: TileMapLayer
var _fg: TileMapLayer
var _hero_marker: ColorRect
var _hero_cell := Vector2i(-1, -1)
## The level the map shows, as set_level() gave it.
var _level := ""
## Foreground cells showing a carried variant: {cell: [tile, variant]}.
var _carried := {}
var _shadows: MapShadows
## The under badges, over every creature: {cell: Node2D}.
var _badge_layer: Node2D
var _badges := {}
## The hero's own tile and the steed's while the hero rides; -1 otherwise.
var _rider_tile := -1
var _steed_tile := -1


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_to_group(Tilesets.GROUP)
	_use_tileset(tileset if tileset else Tilesets.current())
	var tiles := _new_tile_set()
	_bg = TileMapLayer.new()
	_bg.name = "Background"
	_bg.tile_set = tiles
	add_child(_bg)
	_shadows = MapShadows.new()
	_shadows.setup(self)
	_under = TileMapLayer.new()
	_under.name = "Under"
	_under.tile_set = tiles
	add_child(_under)
	_fg = TileMapLayer.new()
	_fg.name = "Foreground"
	_fg.tile_set = tiles
	add_child(_fg)
	_shadows.add_upper()
	_badge_layer = Node2D.new()
	_badge_layer.name = "UnderBadges"
	# Over the animator's sprites (1: the rider).
	_badge_layer.z_index = 2
	add_child(_badge_layer)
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


## A TileSet with one atlas source on the current tileset's texture.
func _new_tile_set() -> TileSet:
	var tiles := TileSet.new()
	tiles.tile_size = Vector2i(tile_size, tile_size)
	_source = TileSetAtlasSource.new()
	_source.texture = atlas_texture
	_source.texture_region_size = Vector2i(tile_size, tile_size)
	tiles.add_source(_source, 0)
	return tiles


## Draw with `t` from now on. Cells keep their tiles, so an open map
## redraws at once. Tilesets share NetHack's tile order. One of the same
## tile size, where neither has variants, only swaps the texture; otherwise
## the map gets a new TileSet and every cell is placed again, and for
## another tile size tile_size_changed tells the camera.
func apply_tileset(t: MapTileset) -> void:
	if t == null or t == tileset:
		return
	if _source == null:
		tileset = t
		return
	# A running animation's sprites are cut from the old atlas, and its
	# hidden cells use an alternative tile of the old source.
	for c in get_children():
		if c is MapAnimator:
			c.finish_all()
	var old := tileset
	var old_size := tile_size
	var cells := [_layer_tiles(_bg), _layer_tiles(_fg), _layer_tiles(_under)]
	_use_tileset(t)
	if tile_size == old_size and columns == old.columns \
			and not old.has_variants() and not t.has_variants():
		_source.texture = atlas_texture
		_shadows.rescan()
		_rebuild_badges()
		return
	var tiles := _new_tile_set()
	var layers: Array[TileMapLayer] = [_bg, _fg, _under]
	for i in 3:
		layers[i].clear()
		layers[i].tile_set = tiles
		for cell: Vector2i in cells[i]:
			_set_layer_cell(layers[i], cell, cells[i][cell], layers[i] == _fg)
	_shadows.rescan()
	_rebuild_badges()
	_hero_marker.size = Vector2(tile_size, tile_size)
	_hero_marker.position = Vector2(_hero_cell * tile_size)
	_hero_marker.queue_redraw()
	if tile_size != old_size:
		tile_size_changed.emit(old_size, tile_size)


## {cell: NetHack tile} for every cell of `layer`, read with the tileset
## the layer is drawn with now.
func _layer_tiles(layer: TileMapLayer) -> Dictionary:
	var cells := {}
	for cell in layer.get_used_cells():
		cells[cell] = tileset.tile_at_coords(layer.get_cell_atlas_coords(cell))
	return cells


## The level the map shows: any string that names it, the same each time
## the hero is there (the branch and depth). A new one picks every cell's
## variant again.
func set_level(level: String) -> void:
	if level == _level:
		return
	_level = level
	if _source == null or not tileset.has_variants():
		return
	for c in get_children():
		if c is MapAnimator:
			c.finish_all()
	for layer: TileMapLayer in [_bg, _fg, _under]:
		var cells := _layer_tiles(layer)
		for cell: Vector2i in cells:
			if tileset.variant_count(cells[cell]) > 0:
				_set_layer_cell(layer, cell, cells[cell], layer == _fg)


func level() -> String:
	return _level


## The variant of `tile` drawn at `cell` on this level: 0 for the tile's own
## picture, which is all a tile without variants (or with frames and still
## variants, see MapTileset.shows_variants()) ever shows. A variant carried
## to the cell for this tile wins over the cell's own pick.
func variant_at(cell: Vector2i, tile: int) -> int:
	if not tileset or not tileset.shows_variants(tile):
		return 0
	var carried: Variant = _carried.get(cell)
	if carried != null and carried[0] == tile:
		return clampi(carried[1], 0, tileset.variant_count(tile))
	return hashed_variant(cell, tile)


## The variant of `tile` the cell's own hash picks, carried or not.
func hashed_variant(cell: Vector2i, tile: int) -> int:
	if not tileset or not tileset.shows_variants(tile):
		return 0
	return cell_hash(cell, _level) % (tileset.variant_count(tile) + 1)


## Draw `tile` on `cell` as variant `variant` from now on, while the cell's
## foreground holds that tile: a creature carries its look as it moves.
## Redraws the cell now if it holds the tile.
func set_carried_variant(cell: Vector2i, tile: int, variant: int) -> void:
	_carried[cell] = [tile, variant]
	if _fg != null and tile_at(cell) == tile and _fg.get_cell_source_id(cell) >= 0:
		_set_layer_cell(_fg, cell, tile, true)


func clear_carried_variant(cell: Vector2i) -> void:
	_carried.erase(cell)


func clear_carried_variants() -> void:
	_carried.clear()


## A stable, non-negative hash of a cell and a level: the same on every run
## and platform (FNV-1a over the level's bytes and the cell, then mixed).
static func cell_hash(cell: Vector2i, level_name: String) -> int:
	const MASK := 0xFFFFFFFF
	const PRIME := 16777619
	var h := 2166136261
	for b in level_name.to_utf8_buffer():
		h = ((h ^ b) * PRIME) & MASK
	for v: int in [cell.x, cell.y]:
		h = ((h ^ (v & 0xFFFF)) * PRIME) & MASK
	h ^= h >> 16
	h = (h * 0x85ebca6b) & MASK
	h ^= h >> 13
	h = (h * 0xc2b2ae35) & MASK
	h ^= h >> 16
	return h


## Atlas coordinates of a NetHack tile index, from the tileset.
func tile_coords(tile: int) -> Vector2i:
	return tileset.region(tile).position / tile_size


## The NetHack tile drawn at `cell` (the foreground's), or -1.
func tile_at(cell: Vector2i) -> int:
	if _fg == null or cell.x < 0:
		return -1
	return tileset.tile_at_coords(_fg.get_cell_atlas_coords(cell))


## The NetHack tile drawn under `cell`'s (the background's), or -1.
func background_tile_at(cell: Vector2i) -> int:
	if _bg == null or cell.x < 0:
		return -1
	return tileset.tile_at_coords(_bg.get_cell_atlas_coords(cell))


## The NetHack tile drawn under `cell`'s creature, or -1.
func under_tile_at(cell: Vector2i) -> int:
	if _under == null or cell.x < 0 or _under.get_cell_source_id(cell) < 0:
		return -1
	return tileset.tile_at_coords(_under.get_cell_atlas_coords(cell))


## What lies under the creature on (x, y): `tile`, or -1 for nothing.
func set_under(x: int, y: int, tile: int) -> void:
	var cell := Vector2i(x, y)
	_set_layer_cell(_under, cell, tile)
	_set_badge(cell, tile)


## The badge on `cell`, or null where nothing is under a creature.
func under_badge(cell: Vector2i) -> Node2D:
	return _badges.get(cell)


## Show `tile` as the half-size badge in `cell`'s lower-right corner, over
## the creature: the tile ringed by a one-pixel dark outline. -1 removes it.
func _set_badge(cell: Vector2i, tile: int) -> void:
	var old: Node2D = _badges.get(cell)
	if old != null:
		_badges.erase(cell)
		old.queue_free()
	var tex := tileset.tile_texture(tile) if tileset != null and tile >= 0 else null
	if tex == null or _badge_layer == null:
		return
	var badge := Node2D.new()
	badge.set_meta("tile", tile)
	var s := BADGE_SCALE
	badge.position = Vector2(cell * tile_size) + Vector2(tile_size, tile_size) * (1.0 - s)
	badge.scale = Vector2(s, s)
	for d: Vector2 in [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 1)]:
		var o := Sprite2D.new()
		o.texture = tex
		o.centered = false
		# One screen-map pixel, whatever the badge's scale.
		o.position = d / s
		o.modulate = BADGE_OUTLINE
		badge.add_child(o)
	var top := Sprite2D.new()
	top.name = "Tile"
	top.texture = tex
	top.centered = false
	badge.add_child(top)
	_badge_layer.add_child(badge)
	_badges[cell] = badge


func _rebuild_badges() -> void:
	for cell: Vector2i in _badges.keys():
		var tile: int = _badges[cell].get_meta("tile")
		_set_badge(cell, tile)


## The hero rides: `hero_tile` is the hero's own tile, `steed_tile` the
## steed's, which the hero's cell shows. -1 for either: the hero is on foot.
func set_rider(hero_tile: int, steed_tile: int) -> void:
	_rider_tile = hero_tile if steed_tile >= 0 else -1
	_steed_tile = steed_tile if hero_tile >= 0 else -1


## The hero's own tile while riding, or -1 on foot.
func rider_tile() -> int:
	return _rider_tile


## The steed's tile while the hero rides, or -1.
func steed_tile() -> int:
	return _steed_tile


## The hero's own tile: the rider's while riding, else the tile on the
## hero's cell; -1 before the hero is on the map.
func hero_tile() -> int:
	return _rider_tile if _rider_tile >= 0 else tile_at(_hero_cell)


## A texture of one tile, for icons outside the map (the quick-use bar).
func tile_texture(tile: int) -> Texture2D:
	return tileset.tile_texture(tile) if tileset else null


func set_glyph(x: int, y: int, tile: int, bg_tile: int) -> void:
	var cell := Vector2i(x, y)
	_set_layer_cell(_fg, cell, tile, true)
	_set_layer_cell(_bg, cell, bg_tile if bg_tile != tile else -1)
	_shadows.note_cell(cell)


func _set_layer_cell(layer: TileMapLayer, cell: Vector2i, tile: int, foreground := false) -> void:
	if not tileset.has_tile(tile):
		layer.erase_cell(cell)
		return
	var variant := variant_at(cell, tile) if foreground else hashed_variant(cell, tile)
	var coords := tileset.variant_region(tile, variant).position / tile_size
	if not _source.has_tile(coords):
		_source.create_tile(coords)
	layer.set_cell(cell, 0, coords)


func clear_map() -> void:
	_carried.clear()
	_fg.clear()
	_under.clear()
	for cell: Vector2i in _badges.keys():
		_set_badge(cell, -1)
	_bg.clear()
	_shadows.note_cleared()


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


func under_layer() -> TileMapLayer:
	return _under


func shadows() -> MapShadows:
	return _shadows


func _draw_hero_marker() -> void:
	_hero_marker.draw_rect(Rect2(Vector2.ZERO, _hero_marker.size), Color(1, 0.9, 0.3, 0.8), false,
			maxf(1.0, HERO_MARKER_WIDTH * tile_size))
