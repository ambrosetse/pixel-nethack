## Settings, over the title screen or the game: the language (see Language),
## the tileset the map is drawn with, saved in user://settings.cfg [tiles] and
## applied at once to an open map (see Tilesets), and the animations (see
## AnimationSettings), and the UI style (see DialogStyle). Closes itself.
##
## Other settings add a section with add_section().
class_name SettingsView
extends Control

## Tiles shown beside each tileset choice: a hero, a monster, an item and a
## piece of the dungeon.
const PREVIEW_TILES := ["valkyrie,female", "red dragon,male", "long sword", "fountain",
		"staircase down"]

signal closed
## The interface switched to `code`; the view has laid itself out again.
signal language_changed(code: String)

## Every open Settings view, wherever it was opened from.
const GROUP := "settings_views"

var tileset_buttons := {}
var animation_buttons := {}
var ui_style_buttons := {}
var language_picker: OptionButton
var _col: VBoxContainer


func _ready() -> void:
	add_to_group(GROUP)
	theme = DialogStyle.theme()
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_build()
	var chosen: Button = tileset_buttons.get(Tilesets.current_id())
	if chosen:
		chosen.grab_focus()


func _build() -> void:
	var bg := Panel.new()
	bg.theme_type_variation = "ScreenBackground"
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	var margin := MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	for side in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 16)
	add_child(margin)
	var outer := VBoxContainer.new()
	outer.add_theme_constant_override("separation", 12)
	margin.add_child(outer)
	var title := Label.new()
	title.text = tr("Settings")
	title.add_theme_font_size_override("font_size", 30)
	title.theme_type_variation = "HeaderLabel"
	outer.add_child(title)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	outer.add_child(scroll)
	_col = VBoxContainer.new()
	_col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_col.add_theme_constant_override("separation", 10)
	scroll.add_child(_col)

	_add_language_section()
	_add_tileset_section()
	_add_animation_section()
	_add_ui_style_section()

	var close := PromptDialogBase.make_button(tr("Close"), true)
	close.pressed.connect(close_view)
	outer.add_child(close)


## A heading and an empty box for a group of settings; returns the box.
func add_section(heading: String) -> VBoxContainer:
	var label := Label.new()
	label.text = heading
	label.theme_type_variation = "HeaderLabel"
	_col.add_child(label)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 8)
	_col.add_child(box)
	return box


## Each language listed in its own writing.
func _add_language_section() -> void:
	var box := add_section(tr("Language"))
	language_picker = OptionButton.new()
	language_picker.custom_minimum_size.y = DialogStyle.BUTTON_HEIGHT
	var current := Language.current()
	for code in Language.CODES:
		language_picker.add_item(Language.NATIVE_NAMES[code])
		var i := language_picker.item_count - 1
		language_picker.set_item_metadata(i, code)
		language_picker.set_item_auto_translate_mode(i, Node.AUTO_TRANSLATE_MODE_DISABLED)
		if code == current:
			language_picker.select(i)
	language_picker.item_selected.connect(
			func(i): set_language(str(language_picker.get_item_metadata(i))))
	box.add_child(language_picker)


## Switch the interface to `code` at once, here and in what is underneath
## (through language_changed); NetHack's text follows from the next game.
func set_language(code: String) -> void:
	Language.choose(code)
	language_changed.emit(code)
	for c in get_children():
		remove_child(c)
		c.queue_free()
	tileset_buttons.clear()
	animation_buttons.clear()
	_build()
	language_picker.grab_focus()


func _add_tileset_section() -> void:
	var box := add_section(tr("Tiles"))
	var group := ButtonGroup.new()
	var preview := _preview_tiles()
	for id in Tilesets.ids():
		var b := Button.new()
		b.name = "Tileset_" + id
		b.toggle_mode = true
		b.button_group = group
		b.custom_minimum_size.y = DialogStyle.BUTTON_HEIGHT + 24
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.button_pressed = id == Tilesets.current_id()
		b.pressed.connect(choose_tileset.bind(id))
		var row := HBoxContainer.new()
		row.set_anchors_preset(Control.PRESET_FULL_RECT)
		row.offset_left = 12
		row.offset_right = -12
		row.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(row)
		var text := VBoxContainer.new()
		text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		text.alignment = BoxContainer.ALIGNMENT_CENTER
		text.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(text)
		var name_label := Label.new()
		name_label.text = tr(Tilesets.display_name(id))
		text.add_child(name_label)
		var credit := Label.new()
		credit.text = tr(Tilesets.credit(id))
		credit.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		credit.theme_type_variation = "MutedLabel"
		credit.add_theme_font_size_override("font_size", DialogStyle.SMALL_FONT_SIZE)
		text.add_child(credit)
		var tileset := Tilesets.get_tileset(id)
		for tile in preview:
			var icon := TextureRect.new()
			icon.texture = tileset.tile_texture(tile)
			icon.custom_minimum_size = Vector2(DialogStyle.ICON_SIZE, DialogStyle.ICON_SIZE)
			icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			icon.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
			row.add_child(icon)
		box.add_child(b)
		tileset_buttons[id] = b


func _add_animation_section() -> void:
	var box := add_section(tr("Animations"))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	box.add_child(row)
	var group := ButtonGroup.new()
	for mode in AnimationSettings.MODES:
		var b := PromptDialogBase.make_button(_mode_label(mode))
		b.name = "Animation_" + mode
		b.toggle_mode = true
		b.button_group = group
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.button_pressed = mode == AnimationSettings.mode()
		b.pressed.connect(AnimationSettings.set_mode.bind(mode))
		row.add_child(b)
		animation_buttons[mode] = b


static func _mode_label(mode: String) -> String:
	match mode:
		"reduced": return TranslationServer.translate("Reduced")
		"off": return TranslationServer.translate("Off")
	return TranslationServer.translate("On")


## Classic or Painted: saved, and every open screen restyled at once.
func _add_ui_style_section() -> void:
	ui_style_buttons = {}
	var box := add_section(tr("UI style"))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	box.add_child(row)
	var group := ButtonGroup.new()
	for id in DialogStyle.STYLES:
		var b := PromptDialogBase.make_button(tr("Painted style") if id == "painted" else tr("Classic style"))
		b.name = "UiStyle_" + id
		b.toggle_mode = true
		b.button_group = group
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.button_pressed = id == DialogStyle.style_id()
		b.pressed.connect(DialogStyle.select.bind(id, get_tree()))
		row.add_child(b)
		ui_style_buttons[id] = b


## Close the most recently opened Settings view, if one is open.
static func close_open(tree: SceneTree) -> bool:
	var views := tree.get_nodes_in_group(GROUP).filter(
			func(v): return not v.is_queued_for_deletion())
	if views.is_empty():
		return false
	views[-1].close_view()
	return true


## Choose a tileset: saved, and any open map redraws with it.
func choose_tileset(id: String) -> void:
	Tilesets.select(id, get_tree())
	var b: Button = tileset_buttons.get(id)
	if b and not b.button_pressed:
		b.set_pressed_no_signal(true)


func close_view() -> void:
	if is_queued_for_deletion():
		return
	closed.emit()
	queue_free()


## NetHack tile indices of PREVIEW_TILES, from the tile names the build writes.
static func _preview_tiles() -> Array[int]:
	var out: Array[int] = []
	var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(MapTileset.NETHACK_JSON))
	if not meta is Dictionary:
		return out
	var names: Array = meta.get("names", [])
	for n in PREVIEW_TILES:
		var i := names.find(n)
		if i >= 0:
			out.append(i)
	return out


## Esc or the back button closes. Over a game, no other key reaches the
## map: the view sits in the game's Dialogs layer, so it sees unhandled keys
## before the game does (the GUI has already had the ones it uses).
func _unhandled_key_input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	get_viewport().set_input_as_handled()
	if event.is_action_pressed("ui_cancel"):
		close_view()
