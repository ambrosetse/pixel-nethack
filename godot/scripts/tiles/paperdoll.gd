## The hero's equipment, from the inventory's "slots", and the hero composed
## from it: the tileset's body for the hero's role tile with one gear layer
## per visible slot whose item has a family (map.json "paperdoll";
## docs/GAME_UI.md). The map, the portrait and the Equipment view share one.
##
## look() is null, and the hero is drawn as its own tile, where the tileset
## has no paperdoll or the hero's tile has no body (a polymorphed hero).
## Looks are cached per outfit: an outfit is composed once.
class_name Paperdoll
extends RefCounted

## The slots or the outfit changed: the composed hero may look different.
signal changed

## Every slot the engine reports (R1), in the order the Equipment view lists them.
const SLOTS: Array[String] = ["helmet", "amulet", "cloak", "body", "shirt", "weapon", "offhand",
	"shield", "swap", "quiver", "gloves", "ring_left", "ring_right", "boots", "blindfold", "saddle"]
## The slots drawn on the hero.
const DRAWN_SLOTS: Array[String] = ["boots", "body", "shirt", "gloves", "cloak", "shield",
	"helmet", "weapon"]
## A layer drawn from another slot's item: the back of the cloak.
const LAYER_SLOT := {"cloak_back": "cloak"}
## The entry of "order" where the body is drawn; without it, the body is first.
const BASE := "base"
## Looks kept at most; the cache starts again past this.
const CACHE_MAX := 64

## How many looks have been composed, cached ones not counted.
var compositions := 0

## {slot: inventory item} for each filled slot.
var _slots := {}
var _signature := ""
var _cache := {}
var _cache_tileset: MapTileset
## The last look() asked for, so a caller every frame costs a comparison.
var _last_query := []
var _last_look: PaperdollLook


## The inventory as NetHackSession reports it: each item's "slots" fill the
## slots. Emits `changed` when what is in them changed.
func set_inventory(items: Array) -> void:
	var slots := {}
	for item: Variant in items:
		if not item is Dictionary:
			continue
		for slot: Variant in item.get("slots", []):
			slots[str(slot)] = item
	var parts := PackedStringArray()
	for slot in SLOTS:
		if slots.has(slot):
			var it: Dictionary = slots[slot]
			parts.append("%s=%s/%d/%s" % [slot, it.get("letter", ""), int(it.get("tile", -1)),
					it.get("text", "")])
	var signature := ";".join(parts)
	_slots = slots
	if signature != _signature:
		_signature = signature
		changed.emit()


## {slot: inventory item} for every filled slot, rings and amulet included.
func slot_items() -> Dictionary:
	return _slots.duplicate()


## The inventory item in `slot`, or an empty Dictionary.
func item_in(slot: String) -> Dictionary:
	return _slots.get(slot, {})


## The hero composed for role tile `hero_tile` in `tileset`'s paperdoll, in
## the current outfit; null to draw the hero's own tile.
func look(tileset: MapTileset, hero_tile: int) -> PaperdollLook:
	if tileset == null or not tileset.has_paperdoll_body(hero_tile):
		return null
	var query := [tileset, hero_tile, _signature]
	if query == _last_query:
		return _last_look
	_last_query = query
	_last_look = _look(tileset, hero_tile)
	return _last_look


func _look(tileset: MapTileset, hero_tile: int) -> PaperdollLook:
	if tileset != _cache_tileset:
		_cache.clear()
		_cache_tileset = tileset
	var layers := outfit_layers(tileset)
	var key := "%d|%s" % [hero_tile, ";".join(layers)]
	var cached: Variant = _cache.get(key)
	if cached != null:
		return cached
	if _cache.size() >= CACHE_MAX:
		_cache.clear()
	var made := _compose(tileset, hero_tile, layers, key)
	_cache[key] = made
	compositions += 1
	return made


## The composed hero's first idle frame, else `hero_tile`'s own picture.
func hero_texture(tileset: MapTileset, hero_tile: int) -> Texture2D:
	var made := look(tileset, hero_tile)
	if made != null:
		return made.icon()
	return tileset.tile_texture(hero_tile) if tileset != null else null


## The layers the outfit draws, back to front, as "layer:family": one per
## entry of the paperdoll's order whose slot holds an item with a family
## and a set for it, and BASE where the body is drawn (first, where the
## order does not place it). A two-handed weapon draws no shield; a shirt shows
## only without body armour or a cloak over it.
func outfit_layers(tileset: MapTileset) -> PackedStringArray:
	var families := {}
	for slot in DRAWN_SLOTS:
		var item: Dictionary = _slots.get(slot, {})
		if item.is_empty():
			continue
		var family := tileset.paperdoll_family(slot, int(item.get("tile", -1)))
		if family != "":
			families[slot] = family
	if families.has("weapon") and tileset.paperdoll_two_handed(families["weapon"]):
		families.erase("shield")
	if families.has("body") or families.has("cloak"):
		families.erase("shirt")
	var out := PackedStringArray()
	var order := tileset.paperdoll_order()
	if not BASE in order:
		out.append(BASE)
	for layer in order:
		if layer == BASE:
			out.append(BASE)
			continue
		var slot: String = LAYER_SLOT.get(layer, layer)
		if not families.has(slot):
			continue
		if tileset.paperdoll_layer(layer, families[slot]).is_empty():
			continue
		out.append("%s:%s" % [layer, families[slot]])
	return out


## One strip holding every body frame: frame k of the body and of each
## layer, drawn in the order `layers` gives.
func _compose(tileset: MapTileset, hero_tile: int, layers: PackedStringArray,
		key: String) -> PaperdollLook:
	var body := tileset.paperdoll_body(hero_tile)
	var sets: Array[Dictionary] = []
	for entry in layers:
		if entry == BASE:
			sets.append(body)
			continue
		var parts := entry.split(":", true, 1)
		sets.append(tileset.paperdoll_layer(parts[0], parts[1]))
	var size := tileset.tile_size
	var spans := {}
	var total := 0
	for action in MapTileset.PAPERDOLL_ACTIONS:
		var n := (body.get(action, []) as Array).size()
		spans[action] = [total, n]
		total += n
	var strip := Image.create(maxi(1, total) * size, size, false, Image.FORMAT_RGBA8)
	for action in MapTileset.PAPERDOLL_ACTIONS:
		var cells: Array = body.get(action, [])
		for i in cells.size():
			var at := Vector2i((int(spans[action][0]) + i) * size, 0)
			for set in sets:
				var own: Array = set.get(action, [])
				if i < own.size():
					tileset.paperdoll_draw(strip, own[i], at)
	return PaperdollLook.new(strip, spans, size, key, body.get("frame_ms", PackedFloat32Array()))
