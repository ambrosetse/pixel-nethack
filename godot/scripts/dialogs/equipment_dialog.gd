## The Equipment view: the hero large, composed in its gear (Paperdoll),
## playing idle, beside every equipment slot with its item's icon and
## inventory text, or "empty". Tapping a slot shows the item's full inventory
## line. It answers no NetHack request and sends no command; Back or Esc
## closes it. With no paperdoll in the tileset, or a polymorphed hero, the
## hero is its own tile.
class_name EquipmentDialog
extends PromptDialogBase

## The hero is drawn at a whole-number scale up to about this many pixels.
const HERO_PX := 192.0
## The hero is never smaller than this, so a cramped screen still shows it.
const HERO_MIN_PX := 96.0
## Idle frame time where neither the body nor the hero tile gives one.
const IDLE_FRAME_SEC := 0.55
const SLOT_LABEL_WIDTH := 200.0
const SCROLL_BAR_WIDTH := 10.0

var paperdoll: Paperdoll
var tileset: MapTileset
var hero_tile := -1
var hero_view: TextureRect
## The whole-number scale the hero is drawn at.
var hero_scale := 1
## The idle frame shown.
var frame := 0
## Shows the full inventory line of the slot last tapped.
var detail: Label
## {slot: Button}, in Paperdoll.SLOTS order.
var rows := {}

var _split: BoxContainer
var _scroll: ScrollContainer
var _list: VBoxContainer
var _look: PaperdollLook
var _hero_frame: AtlasTexture
var _clock := 0.0
var _selected := ""
var _hero_px := HERO_PX


func setup(doll: Paperdoll, p_tileset: MapTileset, p_hero_tile: int) -> EquipmentDialog:
	paperdoll = doll
	tileset = p_tileset
	hero_tile = p_hero_tile
	max_width = 900.0
	title_label.text = tr("Equipment")
	_split = BoxContainer.new()
	_split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_split.add_theme_constant_override("separation", 16)
	body.add_child(_split)
	var stage := CenterContainer.new()
	_split.add_child(stage)
	hero_view = TextureRect.new()
	hero_view.name = "Hero"
	hero_view.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	hero_view.stretch_mode = TextureRect.STRETCH_SCALE
	hero_view.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	stage.add_child(hero_view)
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	# A visible bar in every style, so slots below the fold are seen to be there.
	_scroll.get_v_scroll_bar().custom_minimum_size.x = SCROLL_BAR_WIDTH
	_split.add_child(_scroll)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scroll.add_child(_list)
	for slot in Paperdoll.SLOTS:
		rows[slot] = _make_row(slot)
	detail = Label.new()
	detail.name = "Detail"
	detail.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	detail.text = tr("Tap a slot to read its item.")
	body.add_child(detail)
	add_footer_button(tr("Back"), cancel, true)
	if paperdoll != null:
		paperdoll.changed.connect(refresh)
	refresh()
	return self


## The name shown for `slot`, translated.
static func slot_name(slot: String) -> String:
	match slot:
		"helmet": return TranslationServer.translate("Helmet")
		"amulet": return TranslationServer.translate("Amulet")
		"cloak": return TranslationServer.translate("Cloak")
		"body": return TranslationServer.translate("Body armour")
		"shirt": return TranslationServer.translate("Shirt")
		"weapon": return TranslationServer.translate("Weapon")
		"offhand": return TranslationServer.translate("Second weapon")
		"shield": return TranslationServer.translate("Shield")
		"swap": return TranslationServer.translate("Alternate weapon")
		"quiver": return TranslationServer.translate("Quiver")
		"gloves": return TranslationServer.translate("Gloves")
		"ring_left": return TranslationServer.translate("Left ring")
		"ring_right": return TranslationServer.translate("Right ring")
		"boots": return TranslationServer.translate("Boots")
		"blindfold": return TranslationServer.translate("Blindfold")
		"saddle": return TranslationServer.translate("Saddle")
	return slot


## An item's inventory line as NetHack lists it: its letter, then its text.
static func item_line(item: Dictionary) -> String:
	var text := GameText.t(str(item.get("text", "")))
	var letter := str(item.get("letter", ""))
	return "%s - %s" % [letter, text] if letter != "" else text


func _make_row(slot: String) -> Button:
	var row := Button.new()
	row.name = slot
	row.custom_minimum_size.y = DialogStyle.ROW_HEIGHT
	row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.pressed.connect(show_slot.bind(slot))
	var hb := HBoxContainer.new()
	hb.set_anchors_preset(Control.PRESET_FULL_RECT)
	hb.offset_left = 12
	hb.offset_right = -8
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(hb)
	var name_label := Label.new()
	name_label.text = slot_name(slot)
	name_label.custom_minimum_size.x = SLOT_LABEL_WIDTH
	name_label.theme_type_variation = "AccentLabel"
	name_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	name_label.clip_text = true
	name_label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	hb.add_child(name_label)
	var icon := TextureRect.new()
	icon.name = "Icon"
	icon.custom_minimum_size = Vector2(DialogStyle.ICON_SIZE, DialogStyle.ICON_SIZE)
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	icon.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hb.add_child(icon)
	var text := Label.new()
	text.name = "Text"
	text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	text.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	text.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	text.clip_text = true
	hb.add_child(text)
	_list.add_child(row)
	return row


## Show what is in each slot now, and the hero in it.
func refresh() -> void:
	if _done:
		return
	for slot in Paperdoll.SLOTS:
		var item := _item(slot)
		var row: Button = rows[slot]
		var icon := row.find_child("Icon", true, false) as TextureRect
		var text := row.find_child("Text", true, false) as Label
		if item.is_empty():
			icon.texture = null
			text.text = tr("empty")
			text.modulate = Color(1, 1, 1, 0.55)
		else:
			icon.texture = tileset.tile_texture(int(item.get("tile", -1))) if tileset != null else null
			text.text = GameText.t(str(item.get("text", "")))
			text.modulate = Color.WHITE
	if _selected != "":
		show_slot(_selected)
	_look = paperdoll.look(tileset, hero_tile) if paperdoll != null and hero_tile >= 0 else null
	if _look != null:
		_hero_frame = AtlasTexture.new()
		_hero_frame.atlas = _look.texture
		_show_frame(frame)
		hero_view.texture = _hero_frame
	else:
		_hero_frame = null
		hero_view.texture = tileset.tile_texture(hero_tile) if tileset != null and hero_tile >= 0 else null
	_size_hero()


func _item(slot: String) -> Dictionary:
	return paperdoll.item_in(slot) if paperdoll != null else {}


## Tapping a slot: its item's full inventory line, or that it is empty.
func show_slot(slot: String) -> void:
	_selected = slot
	var item := _item(slot)
	detail.text = "%s: %s" % [slot_name(slot), item_line(item) if not item.is_empty() else tr("empty")]


func _process(delta: float) -> void:
	if _done or _look == null:
		return
	_clock += delta
	var n := _look.count("idle")
	var f := 0
	if AnimationSettings.mode() != "off" and n > 1:
		f = _look.timed_idle(_clock)
		if f < 0 and tileset != null:
			f = tileset.timed_frame(hero_tile, _clock, 0, n)
		if f < 0:
			f = posmod(floori(_clock / IDLE_FRAME_SEC), n)
	if f != frame:
		_show_frame(f)


func _show_frame(f: int) -> void:
	frame = f
	if _hero_frame != null and _look != null:
		_hero_frame.region = Rect2(_look.region("idle", f))


## The hero at the largest whole-number scale that fits.
func _size_hero() -> void:
	var tex := hero_view.texture
	var tile := tex.get_size() if tex != null else Vector2(32, 32)
	var side := maxf(1.0, maxf(tile.x, tile.y))
	hero_scale = maxi(1, floori(_hero_px / side))
	hero_view.custom_minimum_size = tile * hero_scale


func _fit_height(max_height: float) -> void:
	var vp := get_viewport_rect().size
	# Side by side where the screen is wider than tall, the hero on top on a
	# phone held upright.
	_split.vertical = vp.x < vp.y
	var chrome := 200.0
	_hero_px = clampf(max_height - chrome - 2.0 * DialogStyle.ROW_HEIGHT, HERO_MIN_PX, HERO_PX)
	_size_hero()
	var room := max_height - chrome
	if _split.vertical:
		room -= hero_view.custom_minimum_size.y + 16.0
	var want := Paperdoll.SLOTS.size() * (DialogStyle.ROW_HEIGHT + 6)
	_scroll.custom_minimum_size.y = clampf(want, 60.0, maxf(60.0, room))


func _focus_first() -> void:
	(rows[Paperdoll.SLOTS[0]] as Button).grab_focus()


func cancel() -> void:
	finish()


func confirm() -> void:
	var f := get_viewport().gui_get_focus_owner()
	if f is Button and rows.values().has(f):
		f.pressed.emit()
	else:
		cancel()
