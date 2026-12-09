## Headless test for the Equipment view (EquipmentDialog): every slot in
## Paperdoll.SLOTS order with its item or "empty", a tapped slot's full line,
## the live update on Paperdoll.changed, the hero composed at a whole-number
## scale and idling (and still with animation off), the hero's own tile
## without a paperdoll or while polymorphed, both UI styles on a phone and a
## desktop, the five languages, and opening from the game menu and the Armour
## command without sending NetHack anything. Uses the paperdoll test's
## fixture map.
##
##   godot --headless --path godot -s res://tests/dialogs/equipment_view_test.gd
##
## Exits 0 on pass.
extends SceneTree

const DIR := "user://equipment_view_test"
const FIXTURE := "res://tests/tiles/fixtures/paperdoll.json"
const SIZE := 32
const FRAMES := 14
const ROWS := 10
const SIZES := [Vector2i(720, 1280), Vector2i(1280, 720), Vector2i(1920, 1080)]

var failures: PackedStringArray = []
var tiles := {}
var tileset: MapTileset
var plain: MapTileset


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(DIR)
	var cfg := DIR.path_join("settings.cfg")
	DirAccess.remove_absolute(cfg)
	for settings in [DialogStyle, Tilesets, AnimationSettings]:
		settings.settings_path = cfg
	DialogStyle.reload_setting()
	AnimationSettings.reload()
	TranslationServer.set_locale("en")
	_read_tile_names()
	tileset = _fixture_tileset(true)
	plain = _fixture_tileset(false)

	await _test_slots()
	await _test_live_update()
	await _test_hero()
	await _test_fallbacks()
	await _test_layouts()
	_test_languages()
	await _test_opening()

	DialogStyle.select("classic", self)
	if failures.is_empty():
		print("EQUIPMENT VIEW TEST PASSED")
		quit(0)
	else:
		print("EQUIPMENT VIEW TEST FAILED:")
		for f in failures:
			print("  - ", f)
		quit(1)


# --- helpers --------------------------------------------------------------------

func _check(ok: bool, what: String) -> void:
	print("  %s %s" % ["ok  " if ok else "FAIL", what])
	if not ok:
		failures.append(what)


func _frames(n := 3) -> void:
	for i in n:
		await process_frame


func _read_tile_names() -> void:
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MapTileset.NETHACK_JSON))
	var names: Array = meta["names"]
	for i in names.size():
		if not tiles.has(names[i]):
			tiles[names[i]] = i


## The paperdoll fixture map with a sheet of plain coloured cells, so every
## body and gear frame differs.
func _fixture_tileset(with_paperdoll: bool) -> MapTileset:
	var sheet := Image.create(FRAMES * SIZE, ROWS * SIZE, false, Image.FORMAT_RGBA8)
	for row in ROWS:
		for f in FRAMES:
			var at := Vector2i(f, row) * SIZE
			if row == 0:
				sheet.fill_rect(Rect2i(at, Vector2i(SIZE, SIZE)), Color8(40, f * 18, 200))
			else:
				sheet.fill_rect(Rect2i(at + Vector2i(row * 3, 0), Vector2i(3, 3)), Color8(row * 25, f * 18, 90))
	sheet.save_png(DIR.path_join("paperdoll.png"))
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(FIXTURE))
	if not with_paperdoll:
		info.erase("paperdoll")
	var path := DIR.path_join("paperdoll%s.json" % ("" if with_paperdoll else "-none"))
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(JSON.stringify(info))
	f.close()
	return MapTileset.from_map("ev" if with_paperdoll else "ev-plain", "Test", "", path)


func _item(letter: String, name: String, text: String, slots: Array) -> Dictionary:
	return {"letter": letter, "text": text, "tile": tiles[name], "glyph": 0,
		"object_class": 2, "quantity": 1, "worn": not slots.is_empty(), "slots": slots}


func _outfit(weapon := "long sword") -> Array:
	return [
		_item("a", weapon, "a +1 %s (weapon in hand)" % weapon, ["weapon"]),
		_item("b", "leather armor", "an uncursed +0 leather armor (being worn)", ["body"]),
		_item("c", "leather cloak", "a +0 leather cloak (being worn)", ["cloak"]),
		_item("d", "wooden shield / small shield", "a +0 small shield (being worn)", ["shield"]),
		_item("e", "fedora", "a +0 fedora (being worn)", ["helmet"]),
		_item("f", "walking shoes / low boots", "a +0 pair of low boots (being worn)", ["boots"]),
		_item("g", "wooden / adornment", "a wooden ring (on left hand)", ["ring_left"]),
		_item("h", "circular / amulet of ESP", "a circular amulet (being worn)", ["amulet"]),
		_item("i", "dagger", "a dagger", []),
	]


func _hero() -> int:
	return tiles["valkyrie,female"]


func _dressed(items: Array) -> Paperdoll:
	var doll := Paperdoll.new()
	doll.set_inventory(items)
	return doll


func _open(doll: Paperdoll, ts: MapTileset, hero: int) -> EquipmentDialog:
	var view := EquipmentDialog.new().setup(doll, ts, hero)
	root.add_child(view)
	await _frames()
	return view


func _row_text(view: EquipmentDialog, slot: String) -> String:
	return (view.rows[slot].find_child("Text", true, false) as Label).text


func _row_icon(view: EquipmentDialog, slot: String) -> Texture2D:
	return (view.rows[slot].find_child("Icon", true, false) as TextureRect).texture


# --- tests ------------------------------------------------------------------------

func _test_slots() -> void:
	print("== slots")
	var doll := _dressed(_outfit())
	var view := await _open(doll, tileset, _hero())
	var order: Array[String] = []
	for row in view.rows.values()[0].get_parent().get_children():
		order.append(str(row.name))
	_check(order == Paperdoll.SLOTS, "every slot is listed, in Paperdoll.SLOTS order")
	_check(Paperdoll.SLOTS.has("ring_left") and Paperdoll.SLOTS.has("ring_right")
			and Paperdoll.SLOTS.has("amulet"), "rings and the amulet are slots")
	_check(_row_text(view, "weapon") == "a +1 long sword (weapon in hand)",
			"a filled slot shows the item's inventory text")
	_check(_row_icon(view, "weapon") == tileset.tile_texture(tiles["long sword"]),
			"a filled slot shows the item's icon")
	_check(_row_text(view, "ring_left") == "a wooden ring (on left hand)"
			and _row_text(view, "amulet") == "a circular amulet (being worn)",
			"the ring and the amulet are listed")
	var empty := ["gloves", "ring_right", "quiver", "swap", "offhand", "shirt", "blindfold", "saddle"]
	var all_empty := true
	for slot in empty:
		all_empty = all_empty and _row_text(view, slot) == "empty" and _row_icon(view, slot) == null
	_check(all_empty, "every empty slot says empty, with no icon")
	view.rows["weapon"].pressed.emit()
	_check(view.detail.text == "Weapon: a - a +1 long sword (weapon in hand)",
			"tapping a slot shows the item's full inventory line: " + view.detail.text)
	view.rows["gloves"].pressed.emit()
	_check(view.detail.text == "Gloves: empty", "tapping an empty slot says it is empty")
	_check(not view.is_finished(), "tapping a slot does not close the view")
	view.cancel()
	_check(view.is_finished(), "Back closes the view")
	await _frames()

	view = await _open(doll, tileset, _hero())
	var esc := InputEventKey.new()
	esc.keycode = KEY_ESCAPE
	esc.pressed = true
	root.push_input(esc)
	await _frames()
	_check(not is_instance_valid(view) or view.is_finished(), "Escape closes the view")


func _test_live_update() -> void:
	print("== live update")
	var doll := _dressed(_outfit())
	var view := await _open(doll, tileset, _hero())
	var before := (view.hero_view.texture as AtlasTexture).atlas
	view.rows["weapon"].pressed.emit()
	var items := _outfit("two-handed sword")
	items.append(_item("j", "old gloves / leather gloves", "a pair of old gloves (being worn)", ["gloves"]))
	doll.set_inventory(items)
	await _frames()
	_check(_row_text(view, "weapon") == "a +1 two-handed sword (weapon in hand)",
			"a new weapon shows at once")
	_check(_row_text(view, "gloves") == "a pair of old gloves (being worn)",
			"a slot filled since opening shows its item")
	_check(view.detail.text.contains("two-handed sword"), "the tapped slot's line follows the change")
	var after := (view.hero_view.texture as AtlasTexture).atlas
	_check(after != before and after == doll.look(tileset, _hero()).texture,
			"the hero follows the change")
	doll.set_inventory([])
	await _frames()
	_check(_row_text(view, "weapon") == "empty", "taking it all off empties every slot")
	view.cancel()
	await _frames()


func _test_hero() -> void:
	print("== hero")
	AnimationSettings.set_mode("on")
	var doll := _dressed(_outfit())
	var view := await _open(doll, tileset, _hero())
	var look := doll.look(tileset, _hero())
	var shown := view.hero_view.texture as AtlasTexture
	_check(shown != null and shown.atlas == look.texture and shown.region == Rect2(look.region("idle", 0)),
			"the view shows the composed hero, idle frame 0")
	_check(view.hero_scale >= 2 and view.hero_view.custom_minimum_size == Vector2(SIZE, SIZE) * view.hero_scale,
			"the hero is drawn large at a whole-number scale (%dx)" % view.hero_scale)
	_check(view.hero_view.texture_filter == CanvasItem.TEXTURE_FILTER_NEAREST, "the hero is drawn crisp")
	var seen := {}
	for i in 40:
		view._process(0.1)
		seen[view.frame] = true
	_check(seen.size() == look.count("idle"), "the hero plays every idle frame (%d)" % seen.size())
	_check(shown.region == Rect2(look.region("idle", view.frame)), "the shown frame is the idle frame")
	AnimationSettings.set_mode("reduced")
	seen.clear()
	for i in 40:
		view._process(0.1)
		seen[view.frame] = true
	_check(seen.size() > 1, "with animation reduced the hero still idles, as every creature does")
	AnimationSettings.set_mode("off")
	seen.clear()
	for i in 40:
		view._process(0.1)
		seen[view.frame] = true
	_check(seen.keys() == [0], "with animation off the hero stands still on idle frame 0")
	AnimationSettings.set_mode("on")
	view.cancel()
	await _frames()


func _test_fallbacks() -> void:
	print("== fallbacks")
	var doll := _dressed(_outfit())
	var view := await _open(doll, plain, _hero())
	_check(view.hero_view.texture == plain.tile_texture(_hero()),
			"with no paperdoll the view shows the hero's own tile")
	_check(_row_text(view, "weapon") == "a +1 long sword (weapon in hand)",
			"with no paperdoll the slots are still listed")
	view.cancel()
	await _frames()
	var monster: int = tiles["jackal,male"]
	view = await _open(doll, tileset, monster)
	_check(view.hero_view.texture == tileset.tile_texture(monster),
			"a polymorphed hero is shown as its own tile")
	view.cancel()
	await _frames()


func _test_layouts() -> void:
	print("== styles and sizes")
	var doll := _dressed(_outfit())
	for style in DialogStyle.STYLES:
		DialogStyle.select(style, self)
		for size in SIZES:
			root.size = size
			await _frames()
			var view := await _open(doll, tileset, _hero())
			await _frames(4)
			var where := "%s at %dx%d" % [style, size.x, size.y]
			var screen := Rect2(Vector2.ZERO, Vector2(root.get_visible_rect().size))
			_check(screen.encloses(view.panel.get_global_rect().grow(-0.5)), "%s: the view is on screen" % where)
			var hero_rect := view.hero_view.get_global_rect()
			_check(screen.encloses(hero_rect.grow(-0.5)) and hero_rect.size.x >= 2 * SIZE,
					"%s: the hero shows, large (%dx)" % [where, view.hero_scale])
			var first: Button = view.rows[Paperdoll.SLOTS[0]]
			_check(first.is_visible_in_tree() and screen.encloses(first.get_global_rect().grow(-0.5)),
					"%s: the slot list shows" % where)
			var bar := view.find_children("*", "VScrollBar", true, false)
			_check(not bar.is_empty() and bar[0].is_visible_in_tree() and bar[0].size.x >= 8,
					"%s: a scroll bar shows there are more slots" % where)
			_check(not hero_rect.intersects(first.get_global_rect().grow(-1.0)),
					"%s: the hero and the list do not overlap" % where)
			var footer_rect := view.footer.get_global_rect()
			_check(screen.encloses(footer_rect.grow(-0.5)), "%s: Back is on screen" % where)
			view.cancel()
			await _frames()
	root.size = Vector2i(1280, 720)


func _test_languages() -> void:
	print("== languages")
	var expect := {"en": "Helmet", "ja": "兜", "ko": "투구", "zh_CN": "头盔", "zh_TW": "頭盔"}
	for code in expect:
		TranslationServer.set_locale(code)
		var all := true
		for slot in Paperdoll.SLOTS:
			var shown := EquipmentDialog.slot_name(slot)
			all = all and shown != "" and shown != slot and (code == "en" or shown != _english(slot))
		_check(EquipmentDialog.slot_name("helmet") == expect[code] and all,
				"%s: every slot name is translated" % code)
		_check(code == "en" or TranslationServer.translate("Equipment") != "Equipment",
				"%s: the view's title is translated" % code)
	TranslationServer.set_locale("en")


func _english(slot: String) -> String:
	var keep := TranslationServer.get_locale()
	TranslationServer.set_locale("en")
	var s := EquipmentDialog.slot_name(slot)
	TranslationServer.set_locale(keep)
	return s


func _test_opening() -> void:
	print("== opening")
	var has_entry := false
	for e in GameMenuDialog.entries():
		has_entry = has_entry or e[1] == GameMenuDialog.EQUIPMENT
	_check(has_entry, "the game menu has Equipment")
	var armour := CommandCatalogue.new().find("seearmor")
	_check(armour["kind"] == "local", "the Armour command is the interface's own")
	_check(armour["hint"] == "", "the Armour button's tooltip names no key")

	var game: Node = (load("res://scenes/game/game.tscn") as PackedScene).instantiate()
	game.autostart = false
	root.add_child(game)
	await _frames()
	var sent := []
	game.command_sent.connect(func(kind, keys, _cell): sent.append([kind, keys]))
	game.awaiting_command = true
	game.paperdoll.set_inventory(_outfit())
	game.run_command("seearmor")
	await _frames()
	var view: EquipmentDialog = game.equipment
	_check(is_instance_valid(view) and view.is_inside_tree(), "the Armour command opens the Equipment view")
	if is_instance_valid(view):
		_check(_row_text(view, "weapon") == "a +1 long sword (weapon in hand)",
				"the view lists the game's equipment")
		for slot in Paperdoll.SLOTS:
			view.rows[slot].pressed.emit()
		_check(game.close_overlay() and view.is_finished(), "the back button closes it")
	await _frames()
	var router := root.get_node_or_null("PromptRouter")
	if router:
		router.attach(game.session)
		router._on_game_menu_choice(GameMenuDialog.EQUIPMENT)
		await _frames()
		_check(is_instance_valid(game.equipment) and not game.equipment.is_finished(),
				"the game menu's Equipment opens the view")
		if is_instance_valid(game.equipment):
			game.equipment.cancel()
	_check(sent.is_empty() and game.awaiting_command, "the view sent NetHack nothing: %s" % [sent])
	game.queue_free()
	await _frames()
