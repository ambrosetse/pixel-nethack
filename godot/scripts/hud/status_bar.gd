## HP and Pw bars plus the bottom-line fields, updated from NetHack's status
## signals. Values collect as they arrive and are shown on status_flushed,
## in English as NetHack sent them; only what is shown is translated. In the
## Painted style a framed portrait of the hero, the hero's tile in the chosen
## tileset (composed in its gear, first idle frame, where the tileset has a
## paperdoll), stands at the left. Beside the bars, a food icon shows
## NetHack's hunger state; tapping it asks for help.
class_name StatusBar
extends PanelContainer

## The hunger indicator was tapped.
signal hunger_pressed
## The hero became Hungry, Weak or Fainting from a lesser state: the toast's text.
signal hunger_alert(text: String)
## The hunger state shown changed; "" is not hungry.
signal hunger_changed(state: String)

## The portrait's side, frame included.
const PORTRAIT_SIZE := 64

## Where the hero's tile is read from; set by the game.
var map_view: MapView
## The hero's equipment, composing the portrait; set by the game.
var paperdoll: Paperdoll
var values := {}
var percents := {}
var conditions: PackedStringArray = []

var _hp_bar: ProgressBar
var _hp_label: Label
var _pw_bar: ProgressBar
var _pw_label: Label
var _fields: Label
var _conditions: Label
var _portrait: PanelContainer
var _portrait_icon: TextureRect
var _hero_tile := -1
var _hunger: Button
var _hunger_tween: Tween
var _hunger_state := ""
var _hunger_seen := false
var _hunger_pulse := 0.0

## The hunger states that raise a toast when the hero gets worse into them.
const HUNGER_ALERTS := ["Hungry", "Weak", "Fainting"]
## How bad each hunger state is; waking from a faint is no worse.
const HUNGER_SEVERITY := {"Satiated": 0, "": 1, "Hungry": 2, "Weak": 3, "Fainting": 4,
		"Fainted": 4, "Starved": 5}


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	theme_type_variation = "HudPanel"
	add_to_group(DialogStyle.GROUP)
	add_to_group(Tilesets.GROUP)
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(row)
	_portrait = PanelContainer.new()
	_portrait.name = "Portrait"
	_portrait.theme_type_variation = "PortraitFrame"
	_portrait.custom_minimum_size = Vector2(PORTRAIT_SIZE, PORTRAIT_SIZE)
	_portrait.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	_portrait.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(_portrait)
	_portrait_icon = TextureRect.new()
	_portrait_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_portrait_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_portrait_icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_portrait_icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_portrait.add_child(_portrait_icon)
	var box := VBoxContainer.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(box)
	var bars := HBoxContainer.new()
	bars.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(bars)
	var hp := _make_bar(tr("HP"), "HpBar")
	_hp_bar = hp[0]
	_hp_label = hp[1]
	bars.add_child(hp[2])
	var pw := _make_bar(tr("Pw"), "PwBar")
	_pw_bar = pw[0]
	_pw_label = pw[1]
	bars.add_child(pw[2])
	_hunger = Button.new()
	_hunger.name = "Hunger"
	_hunger.flat = true
	_hunger.focus_mode = Control.FOCUS_NONE
	_hunger.custom_minimum_size = Vector2(48, 28)
	var food := CommandIcons.texture("food").get_image()
	food.resize(CommandIcons.SIZE * 2, CommandIcons.SIZE * 2, Image.INTERPOLATE_NEAREST)
	_hunger.icon = ImageTexture.create_from_image(food)
	_hunger.add_theme_constant_override("h_separation", 4)
	_hunger.pressed.connect(func(): hunger_pressed.emit())
	bars.add_child(_hunger)
	_fields = Label.new()
	_fields.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(_fields)
	_conditions = Label.new()
	_conditions.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_conditions.theme_type_variation = "ConditionLabel"
	box.add_child(_conditions)
	apply_ui_style()
	refresh()


## Called by DialogStyle.select(): the portrait is the Painted style's.
func apply_ui_style() -> void:
	_portrait.visible = DialogStyle.is_painted()


## Called by Tilesets.select(): the portrait follows the tileset.
func apply_tileset(_tileset: MapTileset) -> void:
	show_hero.call_deferred()


## The hero's NetHack tile, or -1 before the hero is on the map.
func hero_tile() -> int:
	return _hero_tile


## Show the hero in the portrait: the tile on the hero's square, or the
## hero's own tile while riding.
func show_hero() -> void:
	if map_view:
		_hero_tile = map_view.hero_tile()
	var composed: PaperdollLook = null
	if paperdoll != null and map_view != null and _hero_tile >= 0:
		composed = paperdoll.look(map_view.tileset, _hero_tile)
	if composed != null:
		_portrait_icon.texture = composed.icon()
	else:
		_portrait_icon.texture = DialogStyle.tile_icon(_hero_tile) if _hero_tile >= 0 else null


func _make_bar(title: String, variation: String) -> Array:
	var holder := Control.new()
	holder.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	holder.custom_minimum_size = Vector2(0, 22)
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var bar := ProgressBar.new()
	bar.show_percentage = false
	bar.max_value = 100
	bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bar.theme_type_variation = variation
	bar.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	holder.add_child(bar)
	var label := Label.new()
	label.text = title
	label.theme_type_variation = "BarLabel"
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	holder.add_child(label)
	return [bar, label, holder]


func set_field(field: String, value: String, percent: int) -> void:
	values[field] = value.strip_edges()
	percents[field] = percent


func set_conditions(list: PackedStringArray) -> void:
	conditions = list


func refresh() -> void:
	_set_bar(_hp_bar, _hp_label, tr("HP"), "hp", "hp_max")
	_set_bar(_pw_bar, _pw_label, tr("Pw"), "energy", "energy_max")
	var parts: PackedStringArray = []
	_append_location(parts)
	_append(parts, tr("AC:"), "ac")
	if values.has("xp_level"):
		var xl: String = tr("XL:") + str(values["xp_level"])
		if str(values.get("exp_points", "")) != "":
			xl += "/" + str(values["exp_points"])
		parts.append(xl)
	_append(parts, "$", "gold")
	_append(parts, tr("T:"), "time")
	_fields.text = "   ".join(parts)
	_show_hunger()
	var flags: PackedStringArray = []
	if str(values.get("cap", "")) != "":
		flags.append(GameText.t(str(values["cap"])))
	for c in conditions:
		flags.append(GameText.condition(c))
	_conditions.text = " ".join(flags)
	_conditions.visible = not flags.is_empty()
	show_hero()


## How a hunger state looks under an animation mode: its colour, the word
## shown beside the icon ("" when not hungry), and the pulse's period in
## seconds (0 for none). `state` is NetHack's hunger field: "" is not hungry.
static func hunger_look(state: String, mode: String) -> Dictionary:
	var colour := Color(DialogStyle.MUTED, 0.75)
	var pulse := 0.0
	match state:
		"Satiated":
			colour = Color("#7cc47a")
		"Hungry":
			colour = Color("#e8b33c")
		"Weak":
			colour = Color("#f07c2c")
			pulse = 1.6
		"Fainting", "Fainted":
			colour = Color("#e8423a")
			pulse = 0.6
		"Starved":
			colour = Color("#e8423a")
	if mode == "off":
		pulse = 0.0
	elif mode == "reduced":
		pulse *= 2.0
	return {"colour": colour, "word": GameText.t(state) if state != "" else "", "pulse": pulse}


## The hunger state shown: NetHack's field, "" when not hungry.
func hunger_state() -> String:
	return _hunger_state


## The indicator, for tests.
func hunger_button() -> Button:
	return _hunger


## The indicator's pulse period in seconds, 0 when it does not pulse.
func hunger_pulse() -> float:
	return _hunger_pulse


func _show_hunger() -> void:
	var state := str(values.get("hunger", ""))
	var worse: bool = HUNGER_SEVERITY.get(state, 1) > HUNGER_SEVERITY.get(_hunger_state, 1)
	if worse and _hunger_seen and state in HUNGER_ALERTS:
		hunger_alert.emit(tr("Hunger: %s") % GameText.t(state))
	var changed := state != _hunger_state
	_hunger_state = state
	_hunger_seen = _hunger_seen or values.has("hunger")
	if changed:
		hunger_changed.emit(state)
	var look := hunger_look(state, AnimationSettings.mode())
	_hunger.text = look["word"]
	_hunger.tooltip_text = tr("Hunger")
	var colour: Color = look["colour"]
	for item in ["icon_normal_color", "icon_hover_color", "icon_pressed_color",
			"icon_hover_pressed_color", "icon_focus_color", "font_color", "font_hover_color",
			"font_pressed_color", "font_hover_pressed_color", "font_focus_color"]:
		_hunger.add_theme_color_override(item, colour)
	if look["pulse"] != _hunger_pulse:
		_hunger_pulse = look["pulse"]
		if _hunger_tween:
			_hunger_tween.kill()
			_hunger_tween = null
		_hunger.modulate.a = 1.0
		if _hunger_pulse > 0.0:
			_hunger_tween = _hunger.create_tween().set_loops()
			_hunger_tween.tween_property(_hunger, "modulate:a", 0.4, _hunger_pulse / 2.0)
			_hunger_tween.tween_property(_hunger, "modulate:a", 1.0, _hunger_pulse / 2.0)


## Branch, NetHack's own level name, and the depth when that name does not
## already give it (the Quest shows "Home n", the Endgame a plane name).
func _append_location(parts: PackedStringArray) -> void:
	var branch := str(values.get("dungeon", ""))
	if branch.begins_with("The "):
		branch = branch.substr(4)
	if branch != "":
		parts.append(GameText.t(branch))
	var desc := str(values.get("level_desc", ""))
	var depth := str(values.get("depth", ""))
	if desc != "":
		parts.append(GameText.t(desc))
	if depth != "" and desc.replace(" ", "") != "Dlvl:" + depth:
		parts.append(tr("Depth:") + depth)


func _append(parts: PackedStringArray, prefix: String, key: String) -> void:
	var v := str(values.get(key, ""))
	if v != "":
		# The gold field arrives as "<symbol>:<amount>"; keep the amount.
		if key == "gold" and v.contains(":"):
			v = v.get_slice(":", 1)
		parts.append(prefix + v)


func _set_bar(bar: ProgressBar, label: Label, title: String, key: String, max_key: String) -> void:
	var v := str(values.get(key, "?"))
	var m := str(values.get(max_key, "?"))
	# NetHack sends a percentage only with its hitpointbar option on, and 0
	# without it; work it out from the values then.
	var pct: int = percents.get(key, -1)
	if pct <= 0 and v.is_valid_int() and m.is_valid_int() and int(m) > 0:
		pct = int(100.0 * int(v) / int(m))
	bar.value = clampi(pct, 0, 100)
	label.text = "%s %s(%s)" % [title, v, m]


## The text shown, for tests.
func summary() -> String:
	return "%s | %s | %s | %s" % [_hp_label.text, _pw_label.text, _fields.text, _conditions.text]
