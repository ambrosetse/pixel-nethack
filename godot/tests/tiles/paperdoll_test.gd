## Headless test for the paperdoll: MapTileset reading map.json "paperdoll",
## Paperdoll composing the hero from it, the hero on the map and the HUD
## portrait. The fixture map (fixtures/paperdoll.json) draws one body and
## nine gear sets; its sheet is made here, each cell marked so a composed
## frame shows which layer and which frame every pixel came from.
##
##   godot --headless --path godot -s res://tests/tiles/paperdoll_test.gd
##
## Exits 0 on pass.
extends SceneTree

const DIR := "user://paperdoll_test"
const FIXTURE := "res://tests/tiles/fixtures/paperdoll.json"
const SIZE := 32
const FRAMES := 14
## Sheet rows: 0 the body, then one per gear set.
const ROW := {"body": 0, "shoes": 1, "leather": 2, "cloak": 3, "cloak_back": 4, "round": 5,
	"hat": 6, "sword": 7, "bigsword": 8, "gloves": 9}
const ROWS := 10
## Every gear cell draws this spot (the last layer drawn shows there) and a
## spot of its own at (row * 3, 0).
const SHARED := Vector2i(17, 17)
## Only the body draws here.
const BODY_ONLY := Vector2i(30, 30)

var failures: PackedStringArray = []
var tiles := {}
var tileset: MapTileset


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(DIR)
	_run.call_deferred()


func _run() -> void:
	_read_tile_names()
	tileset = _fixture_tileset(true)
	_test_reader()
	_test_order_and_frames()
	_test_base()
	_test_two_handed()
	_test_no_family()
	_test_fallbacks()
	_test_cache()
	_test_slots()
	_test_portrait()
	await _test_map()
	_finish()


# --- helpers --------------------------------------------------------------------

func _check(cond: bool, what: String) -> void:
	print(("  ok   " if cond else "  FAIL ") + what)
	if not cond:
		failures.append(what)


func _read_tile_names() -> void:
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MapTileset.NETHACK_JSON))
	var names: Array = meta["names"]
	for i in names.size():
		if not tiles.has(names[i]):
			tiles[names[i]] = i


static func _mark(row: int, frame: int) -> Color:
	return Color8(row * 25, frame * 18, 200)


## The fixture map and its sheet in DIR, read as a tileset; without
## "paperdoll" when `with_paperdoll` is false, with `order` when given.
func _fixture_tileset(with_paperdoll: bool, order: Array = []) -> MapTileset:
	var sheet := Image.create(FRAMES * SIZE, ROWS * SIZE, false, Image.FORMAT_RGBA8)
	for row in ROWS:
		for f in FRAMES:
			var at := Vector2i(f, row) * SIZE
			if row == 0:
				sheet.fill_rect(Rect2i(at, Vector2i(SIZE, SIZE)), _mark(0, f))
			else:
				sheet.fill_rect(Rect2i(at + SHARED, Vector2i(2, 2)), _mark(row, f))
				sheet.fill_rect(Rect2i(at + Vector2i(row * 3, 0), Vector2i(2, 2)), _mark(row, f))
	sheet.save_png(DIR.path_join("paperdoll.png"))
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(FIXTURE))
	if not with_paperdoll:
		info.erase("paperdoll")
	elif not order.is_empty():
		info["paperdoll"]["order"] = order
	var path := DIR.path_join("paperdoll%s.json" % ("-none" if not with_paperdoll
			else "-order" if not order.is_empty() else ""))
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(JSON.stringify(info))
	f.close()
	return MapTileset.from_map("pd" if with_paperdoll else "plain", "Test", "", path)


func _item(letter: String, name: String, slots: Array) -> Dictionary:
	return {"letter": letter, "text": name, "tile": tiles[name], "glyph": 0,
		"object_class": 2, "quantity": 1, "worn": not slots.is_empty(), "slots": slots}


## A full outfit, with the weapon `weapon` (a tile name).
func _outfit(weapon := "long sword") -> Array:
	return [
		_item("a", weapon, ["weapon"]),
		_item("b", "leather armor", ["body"]),
		_item("c", "leather cloak", ["cloak"]),
		_item("d", "wooden shield / small shield", ["shield"]),
		_item("e", "fedora", ["helmet"]),
		_item("f", "walking shoes / low boots", ["boots"]),
		_item("g", "old gloves / leather gloves", ["gloves"]),
		_item("h", "dagger", []),
	]


func _hero() -> int:
	return tiles["valkyrie,female"]


func _pixel(look: PaperdollLook, frame: int, at: Vector2i) -> Color:
	return look.image.get_pixelv(Vector2i(frame * SIZE, 0) + at)


## Whether gear set `row` is drawn in strip frame `frame` with that frame's cell.
func _drawn(look: PaperdollLook, frame: int, row: int) -> bool:
	return _pixel(look, frame, Vector2i(row * 3, 0)).is_equal_approx(_mark(row, frame))


func _dressed(items: Array) -> Paperdoll:
	var doll := Paperdoll.new()
	doll.set_inventory(items)
	return doll


# --- tests ------------------------------------------------------------------------

func _test_reader() -> void:
	_check(tileset != null and tileset.has_paperdoll(), "the fixture map has a paperdoll")
	_check(tileset.paperdoll_order() == PackedStringArray(["cloak_back", "boots", "body", "gloves",
			"cloak", "shield", "helmet", "weapon"]), "the order is read as given")
	_check(tileset.has_paperdoll_body(_hero()) and not tileset.has_paperdoll_body(0),
			"a body is read for its role tile and no other")
	var body := tileset.paperdoll_body(_hero())
	var counts := []
	for action in MapTileset.PAPERDOLL_ACTIONS:
		counts.append((body[action] as Array).size())
	_check(counts == [4, 4, 2, 1, 3], "the body has idle 4, walk 4, attack 2, hurt 1, death 3")
	_check(body.get("frame_ms") is PackedFloat32Array and is_equal_approx(body["frame_ms"][0], 0.4),
			"the body's frame_ms is read in seconds")
	_check(tileset.paperdoll_family("weapon", tiles["long sword"]) == "sword"
			and tileset.paperdoll_family("weapon", tiles["dagger"]) == ""
			and tileset.paperdoll_family("body", tiles["ring mail"]) == "",
			"families map object tiles; an unlisted or empty one has none")
	_check(tileset.paperdoll_two_handed("bigsword") and not tileset.paperdoll_two_handed("sword"),
			"two_handed lists the families that hide the shield")
	_check(not tileset.paperdoll_layer("cloak_back", "cloak").is_empty(),
			"a cloak_back set is read under layers")


func _test_order_and_frames() -> void:
	var look := _dressed(_outfit()).look(tileset, _hero())
	_check(look != null and look.count("idle") == 4 and look.count("walk") == 4
			and look.count("attack") == 2 and look.count("hurt") == 1 and look.count("death") == 3,
			"the composed hero has every frame of the body")
	var aligned := true
	for frame in FRAMES:
		if not _pixel(look, frame, BODY_ONLY).is_equal_approx(_mark(0, frame)):
			aligned = false
		for row in range(1, ROWS):
			if row == ROW["bigsword"] or row == ROW["round"]:
				continue
			if not _drawn(look, frame, row):
				aligned = false
	_check(aligned, "every frame is the body's frame with the same frame of each layer")
	_check(_drawn(look, 0, ROW["round"]), "a one-handed weapon keeps the shield")
	_check(_pixel(look, 5, SHARED).is_equal_approx(_mark(ROW["sword"], 5)),
			"the weapon, last in the order, is drawn over everything")
	var items := _outfit()
	items[0]["slots"] = []
	items[4]["slots"] = []
	look = _dressed(items).look(tileset, _hero())
	_check(_pixel(look, 2, SHARED).is_equal_approx(_mark(ROW["round"], 2)),
			"without weapon and helmet the shield is on top")
	items = [_item("c", "leather cloak", ["cloak"]), _item("b", "leather armor", ["body"])]
	look = _dressed(items).look(tileset, _hero())
	_check(_pixel(look, 0, SHARED).is_equal_approx(_mark(ROW["cloak"], 0))
			and _drawn(look, 0, ROW["cloak_back"]) and _drawn(look, 0, ROW["leather"]),
			"the cloak draws its back behind the body armour and its front over it")
	_check(look.region("walk", 1) == Rect2i(5 * SIZE, 0, SIZE, SIZE)
			and look.region("idle", 5) == look.region("idle", 1),
			"regions follow the strip; a frame number wraps")


func _test_base() -> void:
	var placed := _fixture_tileset(true, ["cloak_back", "base", "boots", "body", "gloves", "cloak",
			"shield", "helmet", "weapon"])
	var items := [_item("c", "leather cloak", ["cloak"])]
	var look := _dressed(items).look(placed, _hero())
	var back := Vector2i(ROW["cloak_back"] * 3, 0)
	_check(look != null and _pixel(look, 0, back).is_equal_approx(_mark(0, 0))
			and _pixel(look, 3, SHARED).is_equal_approx(_mark(ROW["cloak"], 3)),
			"\"base\" in the order draws the body over the layers before it, under those after")
	look = _dressed(items).look(tileset, _hero())
	_check(_drawn(look, 0, ROW["cloak_back"]),
			"without \"base\" in the order the body is drawn first")


func _test_two_handed() -> void:
	var look := _dressed(_outfit("two-handed sword")).look(tileset, _hero())
	_check(not _drawn(look, 0, ROW["round"]) and _drawn(look, 0, ROW["bigsword"]),
			"a two-handed weapon hides the shield")


func _test_no_family() -> void:
	var items := _outfit("dagger")
	items[1] = _item("b", "ring mail", ["body"])
	var look := _dressed(items).look(tileset, _hero())
	_check(not _drawn(look, 0, ROW["sword"]) and not _drawn(look, 0, ROW["leather"])
			and _drawn(look, 0, ROW["round"]),
			"an item with no family draws no layer")
	var bare := _dressed([]).look(tileset, _hero())
	_check(bare != null and bare.image.get_pixelv(SHARED).is_equal_approx(_mark(0, 0)),
			"with nothing worn the hero is the plain body")


func _test_fallbacks() -> void:
	var doll := _dressed(_outfit())
	_check(doll.look(tileset, 0) == null, "a polymorphed hero (no role tile) is not composed")
	var plain := _fixture_tileset(false)
	_check(plain != null and not plain.has_paperdoll() and doll.look(plain, _hero()) == null,
			"a tileset without a paperdoll is not composed")
	_check(doll.hero_texture(plain, _hero()) == plain.tile_texture(_hero()),
			"without a paperdoll the hero texture is the hero's own tile")


func _test_cache() -> void:
	var doll := _dressed(_outfit())
	var first := doll.look(tileset, _hero())
	for i in 5:
		doll.look(tileset, _hero())
	_check(doll.compositions == 1, "asking again does not compose again")
	doll.set_inventory(_outfit("two-handed sword"))
	var second := doll.look(tileset, _hero())
	_check(second != first and doll.compositions == 2, "a new outfit is composed once")
	doll.set_inventory(_outfit())
	_check(doll.look(tileset, _hero()) == first and doll.compositions == 2,
			"an outfit worn before comes from the cache")
	var items := _outfit()
	items[7]["text"] = "a +1 dagger"
	doll.set_inventory(items)
	_check(doll.look(tileset, _hero()) == first and doll.compositions == 2,
			"a change that draws nothing new composes nothing")


func _test_slots() -> void:
	var doll := Paperdoll.new()
	var changes := [0]
	doll.changed.connect(func(): changes[0] += 1)
	var items := _outfit()
	items.append(_item("i", "dagger", ["swap"]))
	doll.set_inventory(items)
	var slots := doll.slot_items()
	_check(slots.size() == 8 and str(slots["weapon"]["letter"]) == "a"
			and str(slots["swap"]["letter"]) == "i" and doll.item_in("ring_left").is_empty(),
			"slot_items maps each filled slot to its item")
	doll.set_inventory(items)
	_check(changes[0] == 1, "the same slots again is no change")
	items[1]["slots"] = []
	doll.set_inventory(items)
	_check(changes[0] == 2 and not doll.slot_items().has("body"), "taking off armour is a change")


func _test_portrait() -> void:
	var map := MapView.new()
	map.tileset = tileset
	root.add_child(map)
	var bar := StatusBar.new()
	root.add_child(bar)
	var doll := _dressed(_outfit())
	bar.map_view = map
	bar.paperdoll = doll
	map.set_glyph(10, 5, _hero(), -1)
	map.set_hero(10, 5)
	bar.show_hero()
	var look := doll.look(tileset, _hero())
	var shown := bar._portrait_icon.texture as AtlasTexture
	_check(shown != null and shown.atlas == look.texture
			and shown.region == Rect2(look.region("idle", 0)),
			"the portrait shows the composed hero's first idle frame")
	doll.set_inventory(_outfit("two-handed sword"))
	bar.show_hero()
	shown = bar._portrait_icon.texture as AtlasTexture
	_check(shown != null and shown.atlas == doll.look(tileset, _hero()).texture,
			"the portrait follows an equipment change")
	map.set_glyph(10, 5, 0, -1)
	bar.show_hero()
	_check(bar._portrait_icon.texture == DialogStyle.tile_icon(0),
			"a polymorphed hero's portrait is its own tile")
	bar.queue_free()
	map.queue_free()


func _test_map() -> void:
	AnimationSettings.settings_path = DIR.path_join("settings.cfg")
	AnimationSettings.reload()
	AnimationSettings.set_mode("on")
	var map := MapView.new()
	map.tileset = tileset
	root.add_child(map)
	var anim := MapAnimator.new()
	map.add_child(anim)
	anim.setup(map)
	var doll := _dressed(_outfit())
	anim.paperdoll = doll
	doll.changed.connect(anim.note_outfit)
	var layer := map.foreground_layer()
	var cell := Vector2i(10, 5)
	map.set_glyph(cell.x, cell.y, _hero(), -1)
	anim.note_glyph(cell.x, cell.y, 9000, "@".unicode_at(0), MapAnimator.MG_HERO)
	var src := layer.get_cell_source_id(cell)
	_check(src >= MapAnimator.HERO_SOURCE and src < MapAnimator.HERO_SOURCE + 4,
			"the hero's cell is drawn from the composed hero at once")
	_check(map.tile_at(cell) == _hero(), "the hero's cell still reports the hero's tile")
	var look := doll.look(tileset, _hero())
	_check(_cell_matches(layer, cell, look),
			"the cell shows the composed idle frame it is on")
	var seen := {}
	for i in 40:
		anim.update_idle(0.05)
		seen[layer.get_cell_source_id(cell)] = true
		if not _cell_matches(layer, cell, look):
			seen["wrong"] = true
	_check(seen.size() >= 3 and not seen.has("wrong"), "the composed hero idles through its frames")
	var before := doll.compositions
	for i in 40:
		anim.update_idle(0.05)
	_check(doll.compositions == before, "idling composes nothing")
	doll.set_inventory(_outfit("two-handed sword"))
	look = doll.look(tileset, _hero())
	_check(_cell_matches(layer, cell, look), "an equipment change shows on the map at once")
	AnimationSettings.set_mode("off")
	anim.update_idle(0.05)
	_check(layer.get_cell_source_id(cell) == MapAnimator.HERO_SOURCE and _cell_matches(layer, cell, look),
			"with animation off the hero stands composed on its first frame")
	AnimationSettings.set_mode("on")
	_check(anim._act(cell, "attack", 0.0, 0.2), "the composed hero has attack frames to play")
	var s: Sprite2D = anim._stand_ins.get(cell)
	await process_frame
	await process_frame
	_check(s != null and s.texture == look.texture
			and s.region_rect in [Rect2(look.region("attack", 0)), Rect2(look.region("attack", 1))],
			"the attack sprite plays the composed attack frames")
	await create_timer(0.3).timeout
	_check(not anim._stand_ins.has(cell) and _cell_matches(layer, cell, look),
			"after the attack the cell shows the composed hero again")
	map.set_glyph(cell.x, cell.y, 0, -1)
	anim.note_glyph(cell.x, cell.y, 9001, "@".unicode_at(0), MapAnimator.MG_HERO)
	anim.update_idle(0.05)
	src = layer.get_cell_source_id(cell)
	_check(src < MapAnimator.HERO_SOURCE, "a polymorphed hero is drawn from the map's own atlas")
	map.queue_free()


## Whether `cell` draws, at its atlas coordinates, one of `look`'s idle frames.
func _cell_matches(layer: TileMapLayer, cell: Vector2i, look: PaperdollLook) -> bool:
	var src := layer.get_cell_source_id(cell)
	if src < MapAnimator.HERO_SOURCE:
		return false
	var source := layer.tile_set.get_source(src) as TileSetAtlasSource
	var region := source.get_tile_texture_region(layer.get_cell_atlas_coords(cell))
	var drawn := source.texture.get_image().get_region(region)
	var want := look.image.get_region(look.region("idle", src - MapAnimator.HERO_SOURCE))
	return drawn.get_data() == want.get_data()


func _finish() -> void:
	DirAccess.remove_absolute(AnimationSettings.settings_path)
	for name in ["paperdoll.png", "paperdoll.json", "paperdoll-none.json", "paperdoll-order.json"]:
		DirAccess.remove_absolute(DIR.path_join(name))
	DirAccess.remove_absolute(DIR)
	if failures.is_empty():
		print("PAPERDOLL TEST PASSED")
		quit(0)
	else:
		print("PAPERDOLL TEST FAILED: ", ", ".join(failures))
		quit(1)
