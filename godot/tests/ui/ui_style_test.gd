## Headless test for the UI styles (DialogStyle).
##
##   godot --headless --path godot -s res://tests/ui/ui_style_test.gd
##
## Checks that Painted is the default and a saved Classic or Painted is kept, that the choice is saved in
## [ui] style and read back, that choosing Painted in Settings restyles the
## title screen, Settings, an open dialog and the HUD at once and back again,
## that every Painted picture loads, that the HUD and a menu dialog fit a
## phone in portrait (720x1280) and landscape (1280x720) in both styles with
## no control off-screen, overlapping another, or smaller than in Classic,
## and that the hero's portrait shows the hero's tile and follows a tileset
## change. Exits 0 on pass.
extends SceneTree

const DIR := "user://ui_style_test"
const SIZES := [Vector2i(720, 1280), Vector2i(1280, 720)]

var failures: PackedStringArray = []


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(DIR)
	var cfg_path := DIR.path_join("settings.cfg")
	DirAccess.remove_absolute(cfg_path)
	for settings in [DialogStyle, Tilesets, AnimationSettings]:
		settings.settings_path = cfg_path
	Tilesets.reload_setting()
	AnimationSettings.reload()
	DialogStyle.reload_setting()

	_check_setting(cfg_path)
	_check_art()
	await _check_switch()
	for size in SIZES:
		for style in DialogStyle.STYLES:
			await _check_layout(size, style)
	_compare_touch_targets()
	await _check_portrait()
	DialogStyle.select("classic", self)

	if failures.is_empty():
		print("UI STYLE TEST PASSED")
		quit(0)
	else:
		print("UI STYLE TEST FAILED:")
		for f in failures:
			print("  - ", f)
		quit(1)


func _check(ok: bool, what: String) -> void:
	print("  %s %s" % ["ok  " if ok else "FAIL", what])
	if not ok:
		failures.append(what)


func _frames(n := 3) -> void:
	for i in n:
		await process_frame


# --- the setting -------------------------------------------------------------

func _check_setting(cfg_path: String) -> void:
	_check(DialogStyle.style_id() == "painted", "Painted is the default")
	DialogStyle.select("classic", self)
	DialogStyle.reload_setting()
	_check(DialogStyle.style_id() == "classic", "a saved Classic is kept")
	DialogStyle.select("painted", self)
	var cfg := ConfigFile.new()
	cfg.load(cfg_path)
	_check(cfg.get_value("ui", "style", "") == "painted", "the choice is saved as [ui] style")
	DialogStyle.reload_setting()
	_check(DialogStyle.style_id() == "painted", "a saved choice is read back")
	cfg.set_value("ui", "style", "no such style")
	cfg.save(cfg_path)
	DialogStyle.reload_setting()
	_check(DialogStyle.style_id() == "painted", "an unknown saved style gives Painted")
	DialogStyle.select("painted", self)
	Tilesets.select("nethack", self)
	cfg.load(cfg_path)
	_check(cfg.get_value("ui", "style", "") == "painted" and cfg.get_value("tiles", "tileset", "") == "nethack",
			"the style and the tileset keep each other's settings")
	DialogStyle.select("classic", self)
	Tilesets.select(Tilesets.DEFAULT, self)


func _check_art() -> void:
	var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(DialogStyle.ART_DIR + "painted.json"))
	_check(meta is Dictionary and meta.size() >= 15, "painted.json lists the Painted pictures")
	if not meta is Dictionary:
		return
	var missing: PackedStringArray = []
	for name: String in meta:
		var t := DialogStyle.art_texture(name)
		if t == null or t.get_width() <= 0:
			missing.append(name)
	_check(missing.is_empty(), "every Painted picture loads %s" % [missing])
	_check(DialogStyle.display_font() is FontVariation
			and (DialogStyle.display_font() as FontVariation).base_font != null,
			"the display font loads")
	_check(DialogStyle.display_font().fallbacks.has(Language.cjk_font()),
			"the display font falls back to the CJK font")
	_check(DialogStyle.display_font().has_char("A".unicode_at(0)), "the display font draws Latin")


# --- switching ---------------------------------------------------------------

func _check_switch() -> void:
	root.size = Vector2i(1280, 720)
	var title: Control = (load("res://scenes/title/title.tscn") as PackedScene).instantiate()
	root.add_child(title)
	await _frames()
	title.open_settings()
	await _frames()
	var settings: SettingsView = get_nodes_in_group(SettingsView.GROUP)[0]
	var dialog := MenuDialog.new().setup(null, 1, "Pick an item", MenuDialog.PICK_ONE, _menu_items(4))
	root.add_child(dialog)
	var hud := Hud.new()
	var holder := Control.new()
	holder.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(holder)
	holder.add_child(hud)
	await _frames()

	_check(settings.ui_style_buttons.size() == 2, "Settings has a UI style section with Classic and Painted")
	_check(settings.ui_style_buttons["classic"].button_pressed, "Settings shows Classic chosen")
	_check(not _is_painted(title, dialog, settings, hud), "everything starts Classic")
	settings.ui_style_buttons["painted"].emit_signal("pressed")
	await _frames()
	_check(DialogStyle.style_id() == "painted", "the Painted button chooses Painted")
	_check(_all_painted(title, dialog, settings, hud), "one switch restyles title, Settings, a dialog and the HUD")
	_check(title.backdrop.visible and title.backdrop.texture != null, "the title shows its painted backdrop")
	_check(hud.status_bar.find_child("Portrait", true, false) as Control and (hud.status_bar.find_child("Portrait", true, false) as Control).visible,
			"the HUD shows the hero's portrait frame")
	_check(dialog.title_label.get_theme_font("font") == DialogStyle.display_font(),
			"dialog headings use the display font")
	settings.ui_style_buttons["classic"].emit_signal("pressed")
	await _frames()
	_check(not _is_painted(title, dialog, settings, hud), "switching back restyles them Classic again")
	_check(not title.backdrop.visible, "the backdrop goes away in Classic")
	_check(not (hud.status_bar.find_child("Portrait", true, false) as Control).visible, "so does the portrait")
	_check(dialog.title_label.get_theme_color("font_color") == DialogStyle.HEADER,
			"Classic headings keep Classic's colour")
	for n in [title, dialog, holder]:
		n.queue_free()
	await _frames()


## Panels and buttons drawn from the Painted art, rather than flat boxes.
func _painted_box(c: Control, item: String, type: String) -> bool:
	return c.get_theme_stylebox(item, type) is StyleBoxTexture


func _is_painted(title: Control, dialog: PromptDialogBase, settings: Control, hud: Hud) -> bool:
	return _painted_box(dialog.panel, "panel", "PanelContainer") or _painted_box(title, "normal", "Button") \
			or _painted_box(settings.get_child(0), "panel", "ScreenBackground") \
			or _painted_box(hud.status_bar, "panel", "HudPanel")


func _all_painted(title: Control, dialog: PromptDialogBase, settings: Control, hud: Hud) -> bool:
	var parts := {
		"dialog panel": _painted_box(dialog.panel, "panel", "PanelContainer"),
		"title buttons": _painted_box(title, "normal", "Button"),
		"settings background": _painted_box(settings.get_child(0), "panel", "ScreenBackground"),
		"status bar": _painted_box(hud.status_bar, "panel", "HudPanel"),
		"HP bar": _painted_box(hud.status_bar, "fill", "HpBar"),
		"dock": _painted_box(_find(hud, "DockPanel"), "panel", "DockPanel"),
		"dock buttons": _painted_box(hud.command_dock.more_button, "normal", "CommandButton"),
		"quick bar": _painted_box(hud.quick_bar, "normal", "Button"),
	}
	var ok := true
	for k in parts:
		if not parts[k]:
			print("    not painted: ", k)
			ok = false
	return ok


func _find(n: Node, node_name: String) -> Control:
	return n.find_child(node_name, true, false) as Control


func _menu_items(n: int) -> Array:
	var items := []
	items.append({"index": 0, "text": "Weapons", "selectable": false, "attr": 1})
	for i in n:
		items.append({"index": i + 1, "text": "item number %d with a long name" % (i + 1),
				"selectable": true, "accelerator": "abcdefghijklmnopqrstuvwxyz".unicode_at(i % 26),
				"tile": -1, "attr": 0})
	return items


# --- layout ------------------------------------------------------------------

## Control path -> size, per screen size, in Classic.
var _classic_sizes := {}
var _painted_sizes := {}


func _check_layout(size: Vector2i, style: String) -> void:
	DialogStyle.select(style, self)
	root.size = size
	await _frames()
	var view := Rect2(Vector2.ZERO, Vector2(root.get_visible_rect().size))
	var where := "%s at %dx%d" % [style, size.x, size.y]

	var holder := Control.new()
	holder.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(holder)
	var hud := Hud.new()
	holder.add_child(hud)
	await _frames(4)
	var buttons := _buttons(hud)
	_check(buttons.size() >= 10, "%s: the HUD has its buttons (%d)" % [where, buttons.size()])
	_check_inside(buttons, view, "%s: HUD" % where)
	_check_no_overlap(buttons, "%s: HUD" % where)
	_check(view.encloses(hud.status_bar.get_global_rect().grow(-0.5)), "%s: the status bar is on screen" % where)
	var area := hud.map_area()
	_check(area.size.y > view.size.y * 0.3, "%s: the map keeps room (%d px)" % [where, area.size.y])
	_record(buttons, size, style, "hud")
	holder.queue_free()

	var dialog := MenuDialog.new().setup(null, 1, "What do you want to use?", MenuDialog.PICK_ANY, _menu_items(30))
	root.add_child(dialog)
	await _frames(4)
	_check(view.encloses(dialog.panel.get_global_rect().grow(-0.5)), "%s: the menu panel is on screen" % where)
	var footer := _buttons(dialog.footer)
	_check(footer.size() >= 2, "%s: the menu has its footer buttons" % where)
	_check_inside(footer, view, "%s: menu footer" % where)
	_check_no_overlap(footer, "%s: menu footer" % where)
	var rows := _buttons(dialog.body).filter(func(b): return not footer.has(b))
	var short := rows.filter(func(b): return b.size.y < DialogStyle.ROW_HEIGHT - 0.5)
	_check(not rows.is_empty() and short.is_empty(), "%s: menu rows are at least %d px" % [where, DialogStyle.ROW_HEIGHT])
	_record(footer, size, style, "menu")
	dialog.queue_free()
	await _frames()


func _buttons(n: Node) -> Array:
	var out := []
	for c in n.find_children("*", "BaseButton", true, false):
		if c.is_visible_in_tree():
			out.append(c)
	return out


func _check_inside(buttons: Array, view: Rect2, where: String) -> void:
	var outside := buttons.filter(func(b): return not view.encloses(b.get_global_rect().grow(-0.5)))
	_check(outside.is_empty(), "%s: every control on screen %s" % [where, outside.map(func(b): return b.name)])


func _check_no_overlap(buttons: Array, where: String) -> void:
	var hits := []
	for i in buttons.size():
		for j in range(i + 1, buttons.size()):
			var a: Control = buttons[i]
			var b: Control = buttons[j]
			if a.is_ancestor_of(b) or b.is_ancestor_of(a):
				continue
			if a.get_global_rect().grow(-0.5).intersects(b.get_global_rect().grow(-0.5)):
				hits.append("%s/%s" % [a.name, b.name])
	_check(hits.is_empty(), "%s: no control overlaps another %s" % [where, hits])


func _record(buttons: Array, size: Vector2i, style: String, screen: String) -> void:
	var into: Dictionary = _classic_sizes if style == "classic" else _painted_sizes
	for i in buttons.size():
		# Unnamed buttons get new names each time: the tree order identifies them.
		into["%s %s button %d" % [size, screen, i]] = buttons[i].size


func _compare_touch_targets() -> void:
	var smaller := []
	for k in _classic_sizes:
		if not _painted_sizes.has(k):
			smaller.append(k + " (missing)")
			continue
		var c: Vector2 = _classic_sizes[k]
		var p: Vector2 = _painted_sizes[k]
		if p.x < c.x - 0.5 or p.y < c.y - 0.5:
			smaller.append("%s %s < %s" % [k, p, c])
	_check(not _classic_sizes.is_empty() and smaller.is_empty(),
			"no Painted touch target is smaller than in Classic %s" % [smaller])


# --- the portrait ------------------------------------------------------------

func _check_portrait() -> void:
	root.size = Vector2i(1280, 720)
	DialogStyle.select("painted", self)
	var game: Node = (load("res://scenes/game/game.tscn") as PackedScene).instantiate()
	game.autostart = false
	root.add_child(game)
	await _frames()
	var names: Array = JSON.parse_string(FileAccess.get_file_as_string(MapTileset.NETHACK_JSON))["names"]
	var hero := names.find("valkyrie,female")
	_check(hero >= 0, "NetHack's tile list names the hero tile")
	var map: MapView = game.map_view
	map.set_glyph(5, 5, hero, -1)
	map.set_hero(5, 5)
	var bar: StatusBar = game.hud.status_bar
	bar.refresh()
	await _frames()
	var icon: TextureRect = bar.find_child("Portrait", true, false).get_child(0)
	_check(bar.hero_tile() == hero, "the portrait shows the hero's tile")
	var chosen := Tilesets.current()
	_check(_same_tile(icon.texture, _expected_portrait(game, chosen, hero)),
			"in the chosen tileset (%s, %s)" % [Tilesets.current_id(),
			"composed" if chosen.has_paperdoll_body(hero) else "own tile"])
	Tilesets.select("nethack", self)
	await _frames()
	var plain := Tilesets.get_tileset("nethack")
	_check(not plain.has_paperdoll_body(hero)
			and _same_tile(icon.texture, plain.tile_texture(hero)),
			"and follows a tileset change, to a set without a paperdoll: the hero's own tile")
	Tilesets.select(Tilesets.DEFAULT, self)
	game.queue_free()
	await _frames()


## What the portrait should show: the hero composed in the game's paperdoll
## where the tileset has a body for the hero's tile, else the hero's own tile.
func _expected_portrait(game: Node, tileset: MapTileset, hero: int) -> Texture2D:
	var doll: Paperdoll = game.paperdoll
	return doll.hero_texture(tileset, hero) if tileset.has_paperdoll_body(hero) \
			else tileset.tile_texture(hero)


func _same_tile(a: Texture2D, b: Texture2D) -> bool:
	if a is AtlasTexture and b is AtlasTexture:
		return a.atlas == b.atlas and a.region == b.region
	return a == b and a != null
