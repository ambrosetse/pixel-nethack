## One look for the map: a texture holding a picture for every NetHack tile,
## in NetHack's tile order. The map, the quick-use bar and the dialogs ask
## it for the region of a tile (a NetHack glyph resolves to a tile through
## NetHack's own tilemap; see docs/ARCHITECTURE.md), and never index a sheet
## themselves.
##
## `nethack()` is NetHack's own tiles, at their own size or upscaled.
## `from_map()` draws each tile from another artist's sheets as a map file
## says, at the tile size the map file declares, and keeps NetHack's
## picture, scaled to that size, for any tile the map does not list.
##
## Some tiles have animation frames besides the picture in `texture`:
## `frame_count()`, `frame_region()` and `frame_texture()`; some have still
## variants, other pictures the map may show for them on some cells:
## `variant_count()` and `variant_region()` (docs/GAME_UI.md).
class_name MapTileset
extends Resource

const NETHACK_PNG := "res://nethack/tiles.png"
const NETHACK_JSON := "res://nethack/tiles.json"
## NetHack's atlas upscaled by the build (Scale2x, Scale3x), by factor.
const NETHACK_SCALED_PNG := "res://nethack/tiles_x%d.png"
const SCALED_FACTORS: Array[int] = [2, 3]

## Saved in settings, e.g. "dawnlike".
@export var id := ""
## Shown in the Settings view.
@export var display_name := ""
## Credit line shown under the choice in the Settings view.
@export var credit := ""

var texture: Texture2D
## Side of one tile in `texture`, in pixels.
var tile_size := 0
var columns := 40
var tile_count := 0
## Tiles drawn from this tileset's own sheets rather than NetHack's.
var mapped_count := 0
## The texture holding every tile's second frame (see frame_region()), or
## null if no tile has one.
var frame1_texture: Texture2D
## Whether the map draws soft shadows under walls, creatures and objects
## with this tileset (map.json "shadows").
var shadows := false

var _mapped := PackedByteArray()
var _icons := {}
## For each frame after the first: its texture, and {tile: region in it}.
var _frame_textures: Array[Texture2D] = []
var _frame_regions: Array[Dictionary] = []
## {tile: [slot, ...]}: the slots in `texture`, after the tiles, holding a
## tile's variants; and {slot: tile}, back again.
var _variants := {}
var _slot_tiles := {}


## Texture region of NetHack tile `tile`, or an empty Rect2i if there is none.
func region(tile: int) -> Rect2i:
	if tile < 0 or tile >= tile_count:
		return Rect2i()
	return Rect2i(atlas_coords(tile) * tile_size, Vector2i(tile_size, tile_size))


## The region of `tile` in tile units, for a TileSetAtlasSource on `texture`.
func atlas_coords(tile: int) -> Vector2i:
	return Vector2i(tile % columns, tile / columns)


## The NetHack tile drawn from atlas coordinates `coords` of `texture`: a
## tile's own picture or one of its variants; -1 for neither.
func tile_at_coords(coords: Vector2i) -> int:
	if coords.x < 0 or coords.y < 0 or coords.x >= columns:
		return -1
	var slot := coords.y * columns + coords.x
	if slot < tile_count:
		return slot
	return int(_slot_tiles.get(slot, -1))


## How many still variants `tile` has besides its own picture: 0 for most.
func variant_count(tile: int) -> int:
	var slots: Variant = _variants.get(tile)
	return (slots as Array).size() if slots is Array else 0


## Region in `texture` of variant `variant` of `tile`: 0 is region(tile),
## 1 to variant_count(tile) its variants. Out of range gives region(tile).
func variant_region(tile: int, variant: int) -> Rect2i:
	if variant <= 0 or variant > variant_count(tile):
		return region(tile)
	var slot: int = _variants[tile][variant - 1]
	return Rect2i(Vector2i(slot % columns, slot / columns) * tile_size, Vector2i(tile_size, tile_size))


func has_variants() -> bool:
	return not _variants.is_empty()


func has_tile(tile: int) -> bool:
	return tile >= 0 and tile < tile_count


## Whether `tile` comes from this tileset's own art (false: NetHack's tile).
func is_mapped(tile: int) -> bool:
	return tile >= 0 and tile < _mapped.size() and _mapped[tile] == 1


## How many animation frames `tile` has: 1 for a still tile (and for no
## tile), 2 where the map file gives a second frame. In DawnLike that is
## most creatures, the fountain, the sink and most zap and effect tiles;
## see docs/GAME_UI.md.
func frame_count(tile: int) -> int:
	if not has_tile(tile):
		return 1
	var n := 1
	for regions in _frame_regions:
		if not regions.has(tile):
			break
		n += 1
	return n


## Region of animation frame `frame` of `tile`, in frame_texture(tile, frame).
## Frame 0 is region(tile) in `texture`. `frame` wraps around frame_count(),
## so a running counter can be passed as it is.
func frame_region(tile: int, frame: int) -> Rect2i:
	var f := posmod(frame, frame_count(tile))
	return region(tile) if f == 0 else _frame_regions[f - 1][tile]


## The texture frame_region(tile, frame) is a region of.
func frame_texture(tile: int, frame: int) -> Texture2D:
	var f := posmod(frame, frame_count(tile))
	return texture if f == 0 else _frame_textures[f - 1]


## A texture of one tile, for icons outside the map; null if there is none.
func tile_texture(tile: int) -> Texture2D:
	if not has_tile(tile) or texture == null:
		return null
	if not _icons.has(tile):
		var t := AtlasTexture.new()
		t.atlas = texture
		t.region = Rect2(region(tile))
		_icons[tile] = t
	return _icons[tile]


## NetHack's own tiles, as the build makes them: at their own size, or
## upscaled `factor` times with a pixel-art scaler (2 or 3).
static func nethack(factor := 1) -> MapTileset:
	var t := MapTileset.new()
	t.id = "nethack"
	t.display_name = "NetHack"
	t.credit = "NetHack's own tiles"
	var base := _load_nethack()
	t._take(base["meta"], base["tile_size"])
	var image: Image = base["image"]
	if factor != 1:
		image = _nethack_at(base, t.tile_size * factor)
		t.tile_size *= factor
	t.mapped_count = t.tile_count
	t._mapped.resize(t.tile_count)
	t._mapped.fill(1)
	t.texture = ImageTexture.create_from_image(image)
	return t


## A tileset drawn from the sheets a map file names (see tools/tilesets/).
## Keys in the map file are NetHack tile names from tiles.json, with "#2",
## "#3"... on a repeated name. The map's "tile_size" is the size of its
## sheets' tiles, any size; NetHack's tiles are scaled to it for the tiles
## it leaves out. Its "frames" give a tile's animation frames after the
## first; its "variants" give a tile's still variants, more pictures the map
## may show for it, and "shadows": true has the map draw soft shadows.
## Returns null if the map cannot be read.
static func from_map(tileset_id: String, name: String, credit_line: String,
		map_path: String) -> MapTileset:
	var info: Variant = JSON.parse_string(FileAccess.get_file_as_string(map_path))
	if not info is Dictionary or not info.get("tiles") is Dictionary:
		push_error("MapTileset: cannot read %s" % map_path)
		return null
	var base := _load_nethack()
	var meta: Dictionary = base["meta"]
	var t := MapTileset.new()
	t.id = tileset_id
	t.display_name = name
	t.credit = credit_line
	t._take(meta, base["tile_size"])
	t.tile_size = int(info.get("tile_size", t.tile_size))
	if t.tile_size <= 0:
		push_error("MapTileset: %s has no usable tile_size" % map_path)
		return null
	var image := _nethack_at(base, t.tile_size)
	var folder := map_path.get_base_dir()
	var sheets: Array[Image] = []
	for path: String in info.get("sheets", []):
		sheets.append(_read_png(folder.path_join(path)))
	var tiles: Dictionary = info["tiles"]
	var frames: Dictionary = info.get("frames", {}) if info.get("frames") is Dictionary else {}
	var variants: Dictionary = info.get("variants", {}) if info.get("variants") is Dictionary else {}
	t.shadows = info.get("shadows") == true
	## [[tile, [sheet, col, row]], ...] for every variant, in order.
	var extra_stills: Array = []
	var names: Array = meta.get("names", [])
	var seen := {}
	## Per frame after the first: [[tile, sheet, col, row], ...].
	var extra: Array[Array] = []
	t._mapped.resize(t.tile_count)
	var size := Vector2i(t.tile_size, t.tile_size)
	for i in mini(names.size(), t.tile_count):
		var tile_name := str(names[i])
		seen[tile_name] = int(seen.get(tile_name, 0)) + 1
		var key := tile_name if seen[tile_name] == 1 else "%s#%d" % [tile_name, seen[tile_name]]
		var where: Variant = tiles.get(key)
		if not t._valid_cell(where, sheets):
			continue
		var dst := t.atlas_coords(i) * t.tile_size
		image.fill_rect(Rect2i(dst, size), Color(0, 0, 0, 0))
		image.blit_rect(sheets[int(where[0])], t._cell_rect(where), dst)
		t._mapped[i] = 1
		t.mapped_count += 1
		var stills: Variant = variants.get(key)
		if stills is Array:
			for still: Variant in stills:
				if t._valid_cell(still, sheets):
					extra_stills.append([i, still])
		var more: Variant = frames.get(key)
		if not more is Array:
			continue
		for f in (more as Array).size():
			if not t._valid_cell(more[f], sheets):
				break
			if extra.size() <= f:
				extra.append([])
			extra[f].append([i, more[f]])
	if not extra_stills.is_empty():
		image = t._add_variants(image, extra_stills, sheets)
	t.texture = ImageTexture.create_from_image(image)
	t._build_frames(extra, sheets)
	return t


## `image` with rows added below its tiles holding each variant, one slot
## each, starting on the row after the last tile.
func _add_variants(image: Image, stills: Array, sheets: Array[Image]) -> Image:
	var first := ceili(tile_count / float(columns)) * columns
	var rows := ceili((first + stills.size()) / float(columns))
	var out := Image.create(columns * tile_size, rows * tile_size, false, Image.FORMAT_RGBA8)
	out.blit_rect(image, Rect2i(Vector2i.ZERO, image.get_size()), Vector2i.ZERO)
	for n in stills.size():
		var tile: int = stills[n][0]
		var slot := first + n
		out.blit_rect(sheets[int(stills[n][1][0])], _cell_rect(stills[n][1]),
				Vector2i(slot % columns, slot / columns) * tile_size)
		if not _variants.has(tile):
			_variants[tile] = []
		_variants[tile].append(slot)
		_slot_tiles[slot] = tile
	return out


func _valid_cell(where: Variant, sheets: Array[Image]) -> bool:
	if not where is Array or (where as Array).size() != 3:
		return false
	var sheet_index := int(where[0])
	return sheet_index >= 0 and sheet_index < sheets.size() and sheets[sheet_index] != null


func _cell_rect(where: Array) -> Rect2i:
	return Rect2i(Vector2i(int(where[1]), int(where[2])) * tile_size, Vector2i(tile_size, tile_size))


## One texture per frame after the first, holding just the tiles that have
## that frame, packed `columns` to a row. from_map() gives a tile frame k+1
## only if it has frame k, so frame_count() can stop at the first without.
func _build_frames(extra: Array[Array], sheets: Array[Image]) -> void:
	for cells in extra:
		var regions := {}
		var rows := ceili(cells.size() / float(columns))
		var image := Image.create(columns * tile_size, maxi(1, rows) * tile_size, false, Image.FORMAT_RGBA8)
		for n in cells.size():
			var tile: int = cells[n][0]
			var where: Array = cells[n][1]
			var dst := Vector2i(n % columns, n / columns) * tile_size
			image.blit_rect(sheets[int(where[0])], _cell_rect(where), dst)
			regions[tile] = Rect2i(dst, Vector2i(tile_size, tile_size))
		_frame_textures.append(ImageTexture.create_from_image(image))
		_frame_regions.append(regions)
	frame1_texture = _frame_textures[0] if not _frame_textures.is_empty() else null


func _take(meta: Dictionary, base_tile_size: int) -> void:
	tile_size = base_tile_size
	columns = maxi(1, int(meta.get("columns", 40)))
	tile_count = int(meta.get("count", 0))


## NetHack's atlas as an RGBA8 image, its tiles.json, and its tile size.
static func _load_nethack() -> Dictionary:
	var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(NETHACK_JSON))
	if not meta is Dictionary:
		push_error("MapTileset: cannot read %s; run scons first" % NETHACK_JSON)
		meta = {}
	var image := _read_png(NETHACK_PNG)
	var cols := maxi(1, int(meta.get("columns", 40)))
	if image == null:
		image = Image.create(cols, 1, false, Image.FORMAT_RGBA8)
	var size := int(meta.get("tile_size", image.get_width() / cols))
	if int(meta.get("count", 0)) <= 0:
		meta["count"] = cols * (image.get_height() / maxi(1, size))
	return {"image": image, "meta": meta, "tile_size": size}


## NetHack's atlas with `size` px tiles: its own, or the copy the build
## upscaled with Scale2x / Scale3x. A size the build made no copy for is
## the nearest smaller copy enlarged by repeating pixels (or shrunk, below
## NetHack's own size), so the tiles still line up.
static func _nethack_at(base: Dictionary, size: int) -> Image:
	var own: int = base["tile_size"]
	var image: Image = base["image"]
	if size == own:
		return image.duplicate()
	var best := 1
	for f in SCALED_FACTORS:
		if own * f <= size and f > best:
			best = f
	if best > 1:
		var scaled := _read_png(NETHACK_SCALED_PNG % best)
		if scaled != null:
			image = scaled
		else:
			best = 1
	if own * best == size:
		return image
	var meta: Dictionary = base["meta"]
	var cols := maxi(1, int(meta.get("columns", 40)))
	var rows := image.get_height() / (own * best)
	var out := image.duplicate() as Image
	out.resize(cols * size, rows * size, Image.INTERPOLATE_NEAREST)
	return out


## A PNG read as plain bytes (the files are imported with "keep", so they
## ship as they are), converted to RGBA8 so sheets can be blitted together.
static func _read_png(path: String) -> Image:
	var bytes := FileAccess.get_file_as_bytes(path)
	var image := Image.new()
	if bytes.is_empty() or image.load_png_from_buffer(bytes) != OK:
		push_error("MapTileset: cannot read %s" % path)
		return null
	image.convert(Image.FORMAT_RGBA8)
	return image
