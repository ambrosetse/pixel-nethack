## One look for the map: a texture holding a picture for every NetHack tile,
## in NetHack's tile order. The map, the quick-use bar and the dialogs ask
## it for the region of a tile (a NetHack glyph resolves to a tile through
## NetHack's own tilemap; see docs/ARCHITECTURE.md), and never index a sheet
## themselves.
##
## `nethack()` is NetHack's own tiles. `from_map()` draws each tile from
## another artist's sheets as a map file says, and keeps NetHack's picture
## for any tile the map does not list.
class_name MapTileset
extends Resource

const NETHACK_PNG := "res://nethack/tiles.png"
const NETHACK_JSON := "res://nethack/tiles.json"

## Saved in settings, e.g. "dawnlike".
@export var id := ""
## Shown in the Settings view.
@export var display_name := ""
## Credit line shown under the choice in the Settings view.
@export var credit := ""

var texture: Texture2D
var tile_size := 16
var columns := 40
var tile_count := 0
## Tiles drawn from this tileset's own sheets rather than NetHack's.
var mapped_count := 0

var _mapped := PackedByteArray()
var _icons := {}


## Texture region of NetHack tile `tile`, or an empty Rect2i if there is none.
func region(tile: int) -> Rect2i:
	if tile < 0 or tile >= tile_count:
		return Rect2i()
	return Rect2i(atlas_coords(tile) * tile_size, Vector2i(tile_size, tile_size))


## The region of `tile` in tile units, for a TileSetAtlasSource on `texture`.
func atlas_coords(tile: int) -> Vector2i:
	return Vector2i(tile % columns, tile / columns)


func has_tile(tile: int) -> bool:
	return tile >= 0 and tile < tile_count


## Whether `tile` comes from this tileset's own art (false: NetHack's tile).
func is_mapped(tile: int) -> bool:
	return tile >= 0 and tile < _mapped.size() and _mapped[tile] == 1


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


## NetHack's own tiles, as the build makes them.
static func nethack() -> MapTileset:
	var t := MapTileset.new()
	t.id = "nethack"
	t.display_name = "NetHack"
	t.credit = "NetHack's own tiles"
	var base := _load_nethack()
	t._take(base["image"], base["meta"])
	t.mapped_count = t.tile_count
	t._mapped.resize(t.tile_count)
	t._mapped.fill(1)
	t.texture = ImageTexture.create_from_image(base["image"])
	return t


## A tileset drawn from the sheets a map file names (see tools/tilesets/).
## Keys in the map file are NetHack tile names from tiles.json, with "#2",
## "#3"... on a repeated name. Returns null if the map cannot be read.
static func from_map(tileset_id: String, name: String, credit_line: String,
		map_path: String) -> MapTileset:
	var info: Variant = JSON.parse_string(FileAccess.get_file_as_string(map_path))
	if not info is Dictionary or not info.get("tiles") is Dictionary:
		push_error("MapTileset: cannot read %s" % map_path)
		return null
	var base := _load_nethack()
	var image: Image = base["image"]
	var meta: Dictionary = base["meta"]
	var t := MapTileset.new()
	t.id = tileset_id
	t.display_name = name
	t.credit = credit_line
	t._take(image, meta)
	if int(info.get("tile_size", t.tile_size)) != t.tile_size:
		push_error("MapTileset: %s has %s px tiles, NetHack's are %d px" % [
				map_path, info.get("tile_size"), t.tile_size])
		return null
	var folder := map_path.get_base_dir()
	var sheets: Array[Image] = []
	for path: String in info.get("sheets", []):
		sheets.append(_read_png(folder.path_join(path)))
	var tiles: Dictionary = info["tiles"]
	var names: Array = meta.get("names", [])
	var seen := {}
	t._mapped.resize(t.tile_count)
	var size := Vector2i(t.tile_size, t.tile_size)
	for i in mini(names.size(), t.tile_count):
		var tile_name := str(names[i])
		seen[tile_name] = int(seen.get(tile_name, 0)) + 1
		var key := tile_name if seen[tile_name] == 1 else "%s#%d" % [tile_name, seen[tile_name]]
		var where: Variant = tiles.get(key)
		if not where is Array or where.size() != 3:
			continue
		var sheet_index := int(where[0])
		if sheet_index < 0 or sheet_index >= sheets.size() or sheets[sheet_index] == null:
			continue
		var src := Rect2i(Vector2i(int(where[1]), int(where[2])) * t.tile_size, size)
		var dst := t.atlas_coords(i) * t.tile_size
		image.fill_rect(Rect2i(dst, size), Color(0, 0, 0, 0))
		image.blit_rect(sheets[sheet_index], src, dst)
		t._mapped[i] = 1
		t.mapped_count += 1
	t.texture = ImageTexture.create_from_image(image)
	return t


func _take(image: Image, meta: Dictionary) -> void:
	tile_size = int(meta.get("tile_size", 16))
	columns = maxi(1, int(meta.get("columns", 40)))
	tile_count = int(meta.get("count", 0))
	if tile_count <= 0:
		tile_count = columns * (image.get_height() / tile_size)


## NetHack's atlas as an RGBA8 image, and its tiles.json.
static func _load_nethack() -> Dictionary:
	var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(NETHACK_JSON))
	if not meta is Dictionary:
		push_error("MapTileset: cannot read %s; run scons first" % NETHACK_JSON)
		meta = {}
	var image := _read_png(NETHACK_PNG)
	if image == null:
		var size := int(meta.get("tile_size", 16))
		image = Image.create(size, size, false, Image.FORMAT_RGBA8)
	return {"image": image, "meta": meta}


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
