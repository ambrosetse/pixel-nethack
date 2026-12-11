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
## `frame_count()`, `frame_region()` and `frame_texture()`, with their own
## times where the map gives them (`timed_frame()`); some have variants,
## other pictures the map may show for them on some cells: `variant_count()`
## and `variant_region()`, each with frames of its own; and some have frames
## for a creature's walk, attack, hurt and death, and a container's open: `action_count()`,
## `action_texture()` and `action_region()` (docs/GAME_UI.md).
##
## Action frames may be larger than a tile, from a sheet the map gives its
## own cell size ("cell_sizes"): the map draws them centred on the cell. A
## map may also give wall decorations ("decor": a torch, a banner) for the
## terrain animator to draw (`decor_count()`, `decor_region()`, ...).
##
## A map may also give a "paperdoll": a plain body for each role tile and
## gear layers by slot and family, which Paperdoll composes into the hero
## (`has_paperdoll()` and the `paperdoll_*()` readers; docs/GAME_UI.md).
class_name MapTileset
extends Resource

const NETHACK_PNG := "res://nethack/tiles.png"
const NETHACK_JSON := "res://nethack/tiles.json"
## NetHack's atlas upscaled by the build (Scale2x, Scale3x), by factor.
const NETHACK_SCALED_PNG := "res://nethack/tiles_x%d.png"
const SCALED_FACTORS: Array[int] = [2, 3]
## The events a tile may have frames for, under map.json "actions".
const ACTIONS: Array[String] = ["walk", "attack", "hurt", "death", "open"]
## Action frames are packed into textures at most this many pixels a side.
const PAGE_PX := 4096
## The frame lists of a paperdoll set, in the order a composed hero keeps them.
const PAPERDOLL_ACTIONS: Array[String] = ["idle", "walk", "attack", "hurt", "death"]
const _NONE: Array = []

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
## The texture holding every wall decoration frame (map.json "decor"), or null.
var decor_texture: Texture2D

var _mapped := PackedByteArray()
var _icons := {}
## For each frame after the first: its texture, and {tile: region in it}.
var _frame_textures: Array[Texture2D] = []
var _frame_regions: Array[Dictionary] = []
## {tile: [slot, ...]}: the slots in `texture`, after the tiles, holding a
## tile's variants; and {slot: tile}, back again.
var _variants := {}
var _slot_tiles := {}
## {slot: variant number} for each variant's slot.
var _slot_variant := {}
## {tile: true} for tiles with frames whose variants have frames of their own
## (map.json "variant_frames"): the map shows those variants.
var _animated_variants := {}
## {tile: PackedFloat32Array}: each frame's time in seconds (map.json "frame_ms").
var _frame_secs := {}
## {slot: {action: [[Texture2D, Rect2i], ...]}}: a tile's (slot = tile) or a
## variant's action frames.
var _actions := {}
## map.json "paperdoll", read: the drawing order, {role tile: set} bodies,
## {layer: {family: set}} layers, {slot: {object tile: family}} families and
## {family: true} two-handed weapons, each set as _read_paperdoll_set() keeps
## it; and the sheets its cells are cut from.
var _pd_order := PackedStringArray()
var _pd_bodies := {}
var _pd_layers := {}
var _pd_families := {}
var _pd_two_handed := {}
var _pd_sheets: Array[Image] = []
## {sheet index: cell size in px} for sheets whose cells are not tile_size
## (map.json "cell_sizes"); only action frames may come from them.
var _cell_sizes := {}
## {kind: [Rect2i, ...]} frames in decor_texture, and {kind: PackedFloat32Array}
## their times in seconds.
var _decor := {}
var _decor_secs := {}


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


## How many variants `tile` has besides its own picture: 0 for most.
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


## Whether the map shows `tile`'s variants: it has some, and either no frames
## or frames for its variants too ("variant_frames"). A tile with frames and
## still variants only shows variant 0, as before variants could animate.
func shows_variants(tile: int) -> bool:
	return variant_count(tile) > 0 and (_animated_variants.has(tile) or frame_count(tile) < 2)


## The variant of its tile that atlas coordinates `coords` draw: 0 for the
## tile's own picture (and for coordinates holding no tile).
func variant_at_coords(coords: Vector2i) -> int:
	if coords.x < 0 or coords.y < 0 or coords.x >= columns:
		return 0
	return int(_slot_variant.get(coords.y * columns + coords.x, 0))


## The slot in `texture` drawing variant `variant` of `tile`: the tile's own
## for 0 or a variant it does not have.
func _slot(tile: int, variant: int) -> int:
	if variant <= 0 or variant > variant_count(tile):
		return tile
	return _variants[tile][variant - 1]


func has_tile(tile: int) -> bool:
	return tile >= 0 and tile < tile_count


## Whether `tile` comes from this tileset's own art (false: NetHack's tile).
func is_mapped(tile: int) -> bool:
	return tile >= 0 and tile < _mapped.size() and _mapped[tile] == 1


## How many animation frames `tile` (or its variant `variant`) has: 1 for a
## still tile (and for no tile), more where the map file gives frames after
## the first. In DawnLike that is most creatures, the fountain, the sink and
## most zap and effect tiles; see docs/GAME_UI.md. A variant has the frames
## "variant_frames" gives it, none without.
func frame_count(tile: int, variant := 0) -> int:
	if not has_tile(tile):
		return 1
	var slot := _slot(tile, variant)
	var n := 1
	for regions in _frame_regions:
		if not regions.has(slot):
			break
		n += 1
	return n


## Region of animation frame `frame` of `tile` (or its variant `variant`), in
## frame_texture(). Frame 0 is variant_region(tile, variant) in `texture`.
## `frame` wraps around frame_count(), so a running counter can be passed as
## it is.
func frame_region(tile: int, frame: int, variant := 0) -> Rect2i:
	var f := posmod(frame, frame_count(tile, variant))
	if f == 0:
		return variant_region(tile, variant)
	return _frame_regions[f - 1][_slot(tile, variant)]


## The texture frame_region(tile, frame, variant) is a region of.
func frame_texture(tile: int, frame: int, variant := 0) -> Texture2D:
	var f := posmod(frame, frame_count(tile, variant))
	return texture if f == 0 else _frame_textures[f - 1]


## The texture holding frame `frame` (1 or more) of every tile and variant
## that has it, laid out as frame_region() says; null when none has that many.
func frames_texture(frame: int) -> Texture2D:
	if frame < 1 or frame > _frame_textures.size():
		return null
	return _frame_textures[frame - 1]


## The frame of `tile` (or its variant) showing `seconds` into its loop, by
## the times map.json "frame_ms" gives; -1 where it gives none, or fewer
## than the frames, and the caller's own timing applies. `count`, when
## given, is frame_count(tile, variant), saving a hot caller the lookup.
func timed_frame(tile: int, seconds: float, variant := 0, count := 0) -> int:
	var times: Variant = _frame_secs.get(tile)
	if times == null:
		return -1
	var secs: PackedFloat32Array = times
	var n := count if count > 0 else frame_count(tile, variant)
	if n < 2 or secs.size() < n:
		return -1
	var total := 0.0
	for i in n:
		total += secs[i]
	if total <= 0.0:
		return -1
	var u := fposmod(seconds, total)
	for i in n:
		u -= secs[i]
		if u < 0.0:
			return i
	return n - 1


## How many frames `tile` (or its variant) has for `action`, one of ACTIONS:
## 0 where the map gives none. A variant without its own list uses the tile's.
func action_count(tile: int, action: String, variant := 0) -> int:
	return _action_list(tile, action, variant).size()


## The texture holding action frame `i` of `tile`; `i` wraps around.
func action_texture(tile: int, action: String, i: int, variant := 0) -> Texture2D:
	var list := _action_list(tile, action, variant)
	return null if list.is_empty() else list[posmod(i, list.size())][0]


## Region of action frame `i` of `tile` in action_texture(); `i` wraps around.
func action_region(tile: int, action: String, i: int, variant := 0) -> Rect2i:
	var list := _action_list(tile, action, variant)
	return Rect2i() if list.is_empty() else list[posmod(i, list.size())][1]


func has_actions() -> bool:
	return not _actions.is_empty()


## How many frames the map gives wall decoration `kind` ("torch", "banner"):
## 0 where it gives none, and the terrain animator draws its own.
func decor_count(kind: String) -> int:
	return (_decor.get(kind, _NONE) as Array).size()


## Region of frame `i` of decoration `kind` in decor_texture; `i` wraps around.
func decor_region(kind: String, i: int) -> Rect2i:
	var list: Array = _decor.get(kind, _NONE)
	return Rect2i() if list.is_empty() else list[posmod(i, list.size())]


## The frame of decoration `kind` showing `seconds` into its loop, by its
## times (0.15 s a frame where the map gives none).
func decor_frame(kind: String, seconds: float) -> int:
	var n := decor_count(kind)
	if n < 2:
		return 0
	var secs: PackedFloat32Array = _decor_secs.get(kind, PackedFloat32Array())
	var total := 0.0
	for i in n:
		total += secs[i] if i < secs.size() else 0.15
	var u := fposmod(seconds, maxf(total, 0.001))
	for i in n:
		u -= secs[i] if i < secs.size() else 0.15
		if u < 0.0:
			return i
	return n - 1


func _action_list(tile: int, action: String, variant: int) -> Array:
	var slot := _slot(tile, variant)
	var own: Variant = _actions.get(slot)
	var list: Array = (own as Dictionary).get(action, _NONE) if own != null else _NONE
	if list.is_empty() and slot != tile:
		own = _actions.get(tile)
		if own != null:
			list = (own as Dictionary).get(action, _NONE)
	return list


## Whether the map gives a paperdoll: a body for at least one role tile.
func has_paperdoll() -> bool:
	return not _pd_bodies.is_empty()


## The paperdoll's layers, back to front, as map.json "order" gives them.
func paperdoll_order() -> PackedStringArray:
	return _pd_order


## Whether `tile` is a role tile with a paperdoll body.
func has_paperdoll_body(tile: int) -> bool:
	return _pd_bodies.has(tile)


## The body set of role tile `tile`: {action: [[sheet, col, row], ...]} for
## each of PAPERDOLL_ACTIONS it has, and "frame_ms" (PackedFloat32Array,
## seconds) where given; empty for a tile without one.
func paperdoll_body(tile: int) -> Dictionary:
	return _pd_bodies.get(tile, {})


## The set drawing `family` on layer `layer` (a slot, or "cloak_back"), in
## the shape of paperdoll_body(); empty where the map gives none.
func paperdoll_layer(layer: String, family: String) -> Dictionary:
	var families: Dictionary = _pd_layers.get(layer, {})
	return families.get(family, {})


## The family object tile `object_tile` is drawn as in `slot`; "" for none,
## which draws no layer.
func paperdoll_family(slot: String, object_tile: int) -> String:
	var tiles: Dictionary = _pd_families.get(slot, {})
	return tiles.get(object_tile, "")


## Whether weapon family `family` is held in both hands, hiding the shield.
func paperdoll_two_handed(family: String) -> bool:
	return _pd_two_handed.has(family)


## Draw paperdoll cell `cell` ([sheet, col, row]) into `into` at `at`,
## over what is there (`blend`) or in its place.
func paperdoll_draw(into: Image, cell: Array, at: Vector2i, blend := true) -> void:
	var sheet := _pd_sheets[int(cell[0])]
	if blend:
		into.blend_rect(sheet, _cell_rect(cell), at)
	else:
		into.blit_rect(sheet, _cell_rect(cell), at)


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


## Each of `tiles` as the tileset from `source` draws it (a map file, or
## "nethack:N" as Tilesets.CHOICES gives it), one small texture per tile,
## null for a tile it has none for. Reads only the sheets those tiles are on
## and keeps nothing: building a whole tileset holds every sheet and
## animation page, too much to do for a preview of each choice on a phone's
## browser.
static func preview_textures(source: String, tiles: Array[int]) -> Array[Texture2D]:
	var base := _load_nethack()
	var meta: Dictionary = base["meta"]
	var own: int = base["tile_size"]
	var count := int(meta.get("count", 0))
	var size := own
	var info := {}
	if source.begins_with("nethack:"):
		size = own * maxi(1, int(source.substr(8)))
	else:
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(source))
		if parsed is Dictionary and parsed.get("tiles") is Dictionary:
			info = parsed
			size = maxi(1, int(info.get("tile_size", own)))
	var map_tiles: Dictionary = info.get("tiles", {})
	var sheet_paths: Array = info.get("sheets", [])
	var odd_sizes: Variant = info.get("cell_sizes")
	var folder := source.get_base_dir()
	## The map's key for each tile: its name, with "#2", "#3"... on a repeat.
	var keys := {}
	var names: Array = meta.get("names", [])
	var seen := {}
	for i in mini(names.size(), count):
		var tile_name := str(names[i])
		seen[tile_name] = int(seen.get(tile_name, 0)) + 1
		if tiles.has(i):
			keys[i] = tile_name if seen[tile_name] == 1 else "%s#%d" % [tile_name, seen[tile_name]]
	var sheets := {}
	var nethack_image: Image = null
	var cols := maxi(1, int(meta.get("columns", 40)))
	var out: Array[Texture2D] = []
	for tile in tiles:
		if tile < 0 or tile >= count:
			out.append(null)
			continue
		var cell: Image = null
		var where: Variant = map_tiles.get(keys.get(tile, ""))
		if where is Array and (where as Array).size() == 3:
			var s := int(where[0])
			var px := int((odd_sizes as Dictionary).get(str(s), size)) if odd_sizes is Dictionary else size
			var fits := px <= 0 or px == size
			if fits and s >= 0 and s < sheet_paths.size():
				if not sheets.has(s):
					sheets[s] = _read_png(folder.path_join(str(sheet_paths[s])).simplify_path())
				var sheet: Image = sheets[s]
				var rect := Rect2i(Vector2i(int(where[1]), int(where[2])) * size, Vector2i(size, size))
				if sheet != null and Rect2i(Vector2i.ZERO, sheet.get_size()).encloses(rect):
					cell = sheet.get_region(rect)
		if cell == null:
			if nethack_image == null:
				nethack_image = _nethack_at(base, size)
			cell = nethack_image.get_region(Rect2i(Vector2i(tile % cols, tile / cols) * size,
					Vector2i(size, size)))
		out.append(ImageTexture.create_from_image(cell))
	return out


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
## first, and "frame_ms" their times; "actions" a creature's walk, attack,
## hurt and death frames; its "variants" give a tile's variants, more
## pictures the map may show for it, with "variant_frames" and
## "variant_actions" aligned with them; and "shadows": true has the map draw
## soft shadows (docs/GAME_UI.md). Returns null if the map cannot be read.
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
		sheets.append(_read_png(folder.path_join(path).simplify_path()))
	var sizes: Variant = info.get("cell_sizes")
	if sizes is Dictionary:
		for k: Variant in sizes:
			var px := int(sizes[k])
			if str(k).is_valid_int() and px > 0 and px != t.tile_size:
				t._cell_sizes[int(str(k))] = px
	var tiles: Dictionary = info["tiles"]
	var frames := _dict(info, "frames")
	var variants := _dict(info, "variants")
	var frame_ms := _dict(info, "frame_ms")
	var actions := _dict(info, "actions")
	var variant_frames := _dict(info, "variant_frames")
	var variant_actions := _dict(info, "variant_actions")
	## The first slot after the tiles: variants go there, in order.
	var first := ceili(t.tile_count / float(t.columns)) * t.columns
	## {slot: {action: [[sheet, col, row], ...]}}, packed once all are read.
	var action_cells := {}
	t.shadows = info.get("shadows") == true
	## [[tile, [sheet, col, row]], ...] for every variant, in order.
	var extra_stills: Array = []
	var names: Array = meta.get("names", [])
	var seen := {}
	## {tile key: tile}, for the paperdoll's keys.
	var key_tiles := {}
	var reads_paperdoll: bool = info.get("paperdoll") is Dictionary
	## Per frame after the first: [[tile, sheet, col, row], ...].
	var extra: Array[Array] = []
	t._mapped.resize(t.tile_count)
	var size := Vector2i(t.tile_size, t.tile_size)
	for i in mini(names.size(), t.tile_count):
		var tile_name := str(names[i])
		seen[tile_name] = int(seen.get(tile_name, 0)) + 1
		var key := tile_name if seen[tile_name] == 1 else "%s#%d" % [tile_name, seen[tile_name]]
		if reads_paperdoll:
			key_tiles[key] = i
		var where: Variant = tiles.get(key)
		if not t._valid_cell(where, sheets):
			continue
		var dst := t.atlas_coords(i) * t.tile_size
		image.fill_rect(Rect2i(dst, size), Color(0, 0, 0, 0))
		image.blit_rect(sheets[int(where[0])], t._cell_rect(where), dst)
		t._mapped[i] = 1
		t.mapped_count += 1
		t._add_frames(extra, i, frames.get(key), sheets)
		t._read_actions(action_cells, i, actions.get(key), sheets)
		t._read_times(i, frame_ms.get(key))
		var stills: Variant = variants.get(key)
		if not stills is Array:
			continue
		var more_frames: Variant = variant_frames.get(key)
		var more_actions: Variant = variant_actions.get(key)
		if more_frames is Array:
			t._animated_variants[i] = true
		for k in (stills as Array).size():
			if not t._valid_cell(stills[k], sheets):
				continue
			var slot := first + extra_stills.size()
			extra_stills.append([i, stills[k]])
			if more_frames is Array and k < (more_frames as Array).size():
				t._add_frames(extra, slot, more_frames[k], sheets)
			if more_actions is Array and k < (more_actions as Array).size():
				t._read_actions(action_cells, slot, more_actions[k], sheets)
	if not extra_stills.is_empty():
		image = t._add_variants(image, extra_stills, sheets)
	t.texture = ImageTexture.create_from_image(image)
	t._build_frames(extra, sheets)
	t._pack_actions(action_cells, sheets)
	if reads_paperdoll:
		t._read_paperdoll(info["paperdoll"], key_tiles, sheets)
	t._read_decor(_dict(info, "decor"), sheets)
	return t


## Read map.json "decor": {kind: {"frames": [[sheet, col, row], ...],
## "frame_ms": [...]}}, packing every frame into decor_texture.
func _read_decor(decor: Dictionary, sheets: Array[Image]) -> void:
	var cells: Array = []
	var kinds: Array = []
	for kind: Variant in decor:
		var entry: Variant = decor[kind]
		if not entry is Dictionary or not entry.get("frames") is Array:
			continue
		var list: Array = []
		for cell: Variant in entry["frames"]:
			if not _valid_cell(cell, sheets):
				break
			list.append(cell)
		if list.is_empty():
			continue
		kinds.append([str(kind), list])
		cells.append_array(list)
		var ms: Variant = entry.get("frame_ms")
		if ms is Array:
			var secs := PackedFloat32Array()
			for v: Variant in ms:
				secs.append(maxf(0.0, float(v) / 1000.0) if v is float or v is int else 0.0)
			_decor_secs[str(kind)] = secs
	if cells.is_empty():
		return
	var image := Image.create(cells.size() * tile_size, tile_size, false, Image.FORMAT_RGBA8)
	var n := 0
	for k: Array in kinds:
		var regions: Array = []
		for cell: Array in k[1]:
			var dst := Vector2i(n * tile_size, 0)
			image.blit_rect(sheets[int(cell[0])], _cell_rect(cell), dst)
			regions.append(Rect2i(dst, Vector2i(tile_size, tile_size)))
			n += 1
		_decor[k[0]] = regions
	decor_texture = ImageTexture.create_from_image(image)


## Read map.json "paperdoll" (docs/GAME_UI.md). Keys naming no tile, and
## sets without a usable idle frame, are left out.
func _read_paperdoll(pd: Dictionary, key_tiles: Dictionary, sheets: Array[Image]) -> void:
	for layer: Variant in pd.get("order", []):
		_pd_order.append(str(layer))
	for key: Variant in _dict(pd, "bodies"):
		var set := _read_paperdoll_set(pd["bodies"][key], sheets)
		if key_tiles.has(key) and not set.is_empty():
			_pd_bodies[key_tiles[key]] = set
	for layer: Variant in _dict(pd, "layers"):
		var families: Variant = pd["layers"][layer]
		if not families is Dictionary:
			continue
		var sets := {}
		for family: Variant in families:
			var set := _read_paperdoll_set(families[family], sheets)
			if not set.is_empty():
				sets[str(family)] = set
		_pd_layers[str(layer)] = sets
	for slot: Variant in _dict(pd, "families"):
		var objects: Variant = pd["families"][slot]
		if not objects is Dictionary:
			continue
		var by_tile := {}
		for key: Variant in objects:
			if key_tiles.has(key) and objects[key] is String:
				by_tile[key_tiles[key]] = objects[key]
		_pd_families[str(slot)] = by_tile
	for family: Variant in pd.get("two_handed", []):
		_pd_two_handed[str(family)] = true
	if not _pd_bodies.is_empty():
		_pd_sheets = _paperdoll_sheets(sheets)


## `sheets` with only the ones the paperdoll's sets draw from: the others
## stay null, so a tileset keeps no more sheets than its paperdoll needs.
func _paperdoll_sheets(sheets: Array[Image]) -> Array[Image]:
	var kept: Array[Image] = []
	kept.resize(sheets.size())
	var sets: Array = _pd_bodies.values()
	for families: Dictionary in _pd_layers.values():
		sets.append_array(families.values())
	for set: Dictionary in sets:
		for action in PAPERDOLL_ACTIONS:
			for cell: Array in set.get(action, _NONE):
				kept[int(cell[0])] = sheets[int(cell[0])]
	return kept


## One paperdoll set: each action's cells up to the first unusable one, and
## "frame_ms" in seconds; empty without an idle frame.
func _read_paperdoll_set(entry: Variant, sheets: Array[Image]) -> Dictionary:
	if not entry is Dictionary:
		return {}
	var set := {}
	for action in PAPERDOLL_ACTIONS:
		var cells: Array = []
		var list: Variant = entry.get(action)
		if list is Array:
			for cell: Variant in list:
				if not _valid_cell(cell, sheets):
					break
				cells.append(cell)
		set[action] = cells
	if (set["idle"] as Array).is_empty():
		return {}
	var ms: Variant = entry.get("frame_ms")
	if ms is Array and not (ms as Array).is_empty():
		var secs := PackedFloat32Array()
		for v: Variant in ms:
			secs.append(maxf(0.0, float(v) / 1000.0) if v is float or v is int else 0.0)
		set["frame_ms"] = secs
	return set


static func _dict(info: Dictionary, key: String) -> Dictionary:
	return info[key] if info.get(key) is Dictionary else {}


## Add the frames after the first of `slot` (a tile, or a variant's slot) to
## `extra`, frame by frame, up to the first that is not a usable cell.
func _add_frames(extra: Array[Array], slot: int, more: Variant, sheets: Array[Image]) -> void:
	if not more is Array:
		return
	for f in (more as Array).size():
		if not _valid_cell(more[f], sheets):
			break
		if extra.size() <= f:
			extra.append([])
		extra[f].append([slot, more[f]])


## `tile`'s frame times, one per frame in milliseconds, kept in seconds.
func _read_times(tile: int, ms: Variant) -> void:
	if not ms is Array or (ms as Array).is_empty():
		return
	var secs := PackedFloat32Array()
	for v: Variant in ms:
		secs.append(maxf(0.0, float(v) / 1000.0) if v is float or v is int else 0.0)
	_frame_secs[tile] = secs


## `slot`'s action lists from one "actions" entry, each up to the first cell
## that is not usable; an empty list counts as none.
func _read_actions(into: Dictionary, slot: int, entry: Variant, sheets: Array[Image]) -> void:
	if not entry is Dictionary:
		return
	for action in ACTIONS:
		var list: Variant = entry.get(action)
		if not list is Array:
			continue
		var cells: Array = []
		for cell: Variant in list:
			if not _valid_cell(cell, sheets, true):
				break
			cells.append(cell)
		if cells.is_empty():
			continue
		if not into.has(slot):
			into[slot] = {}
		into[slot][action] = cells


## Pack every action frame into textures at most PAGE_PX a side, each sheet
## cell once however many tiles use it, and give each slot its
## [texture, region] lists. Frames of each cell size share pages of their own.
func _pack_actions(cells_of: Dictionary, sheets: Array[Image]) -> void:
	## {cell size: [cell, ...]} in first-use order, and {cell key: index there}.
	var order := {}
	var index := {}
	for slot in cells_of:
		for action in cells_of[slot]:
			for cell: Array in cells_of[slot][action]:
				var key := _cell_key(cell)
				if not index.has(key):
					var size := _cell_px(int(cell[0]))
					if not order.has(size):
						order[size] = []
					index[key] = (order[size] as Array).size()
					order[size].append(cell)
	if order.is_empty():
		return
	## {cell size: [[texture, region], ...]} aligned with order[size].
	var placed := {}
	for size: int in order:
		var list: Array = order[size]
		var out: Array = []
		var cols := maxi(1, PAGE_PX / size)
		var per_page := cols * cols
		var page := 0
		while page * per_page < list.size():
			var count := mini(per_page, list.size() - page * per_page)
			var rows := ceili(count / float(cols))
			var image := Image.create(mini(count, cols) * size, rows * size, false, Image.FORMAT_RGBA8)
			var at: Array[Rect2i] = []
			for n in count:
				var cell: Array = list[page * per_page + n]
				var dst := Vector2i(n % cols, n / cols) * size
				image.blit_rect(sheets[int(cell[0])], _cell_rect(cell), dst)
				at.append(Rect2i(dst, Vector2i(size, size)))
			var tex := ImageTexture.create_from_image(image)
			for r in at:
				out.append([tex, r])
			page += 1
		placed[size] = out
	for slot in cells_of:
		var lists := {}
		for action in cells_of[slot]:
			var frames: Array = []
			for cell: Array in cells_of[slot][action]:
				frames.append(placed[_cell_px(int(cell[0]))][index[_cell_key(cell)]])
			lists[action] = frames
		_actions[slot] = lists


static func _cell_key(cell: Array) -> String:
	return "%d,%d,%d" % [int(cell[0]), int(cell[1]), int(cell[2])]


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
		_slot_variant[slot] = (_variants[tile] as Array).size()
	return out


## Whether `where` is [sheet, col, row] on a sheet that loaded. Only action
## frames (`any_size`) may come from a sheet with cells of another size.
func _valid_cell(where: Variant, sheets: Array[Image], any_size := false) -> bool:
	if not where is Array or (where as Array).size() != 3:
		return false
	var sheet_index := int(where[0])
	if sheet_index < 0 or sheet_index >= sheets.size() or sheets[sheet_index] == null:
		return false
	return any_size or not _cell_sizes.has(sheet_index)


## The side of one cell of sheet `sheet`, in pixels.
func _cell_px(sheet: int) -> int:
	return int(_cell_sizes.get(sheet, tile_size))


func _cell_rect(where: Array) -> Rect2i:
	var px := _cell_px(int(where[0]))
	return Rect2i(Vector2i(int(where[1]), int(where[2])) * px, Vector2i(px, px))


## One texture per frame after the first, holding just the slots (tiles and
## variants) that have that frame, packed `columns` to a row. from_map() gives
## a slot frame k+1 only if it has frame k, so frame_count() can stop at the
## first without.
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
