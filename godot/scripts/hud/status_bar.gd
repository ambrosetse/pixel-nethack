## HP and Pw bars plus the bottom-line fields, updated from NetHack's status
## signals. Values collect as they arrive and are shown on status_flushed,
## in English as NetHack sent them; only what is shown is translated.
class_name StatusBar
extends PanelContainer

var values := {}
var percents := {}
var conditions: PackedStringArray = []

var _hp_bar: ProgressBar
var _hp_label: Label
var _pw_bar: ProgressBar
var _pw_label: Label
var _fields: Label
var _conditions: Label


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0, 0, 0, 0.6)
	style.set_content_margin_all(6)
	add_theme_stylebox_override("panel", style)
	var box := VBoxContainer.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(box)
	var bars := HBoxContainer.new()
	bars.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(bars)
	var hp := _make_bar(tr("HP"), Color(0.8, 0.15, 0.15))
	_hp_bar = hp[0]
	_hp_label = hp[1]
	bars.add_child(hp[2])
	var pw := _make_bar(tr("Pw"), Color(0.2, 0.4, 0.9))
	_pw_bar = pw[0]
	_pw_label = pw[1]
	bars.add_child(pw[2])
	_fields = Label.new()
	_fields.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(_fields)
	_conditions = Label.new()
	_conditions.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_conditions.add_theme_color_override("font_color", Color(1, 0.75, 0.3))
	box.add_child(_conditions)
	refresh()


func _make_bar(title: String, colour: Color) -> Array:
	var holder := Control.new()
	holder.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	holder.custom_minimum_size = Vector2(0, 22)
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var bar := ProgressBar.new()
	bar.show_percentage = false
	bar.max_value = 100
	bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var fill := StyleBoxFlat.new()
	fill.bg_color = colour
	bar.add_theme_stylebox_override("fill", fill)
	var back := StyleBoxFlat.new()
	back.bg_color = Color(0.15, 0.15, 0.15)
	bar.add_theme_stylebox_override("background", back)
	bar.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	holder.add_child(bar)
	var label := Label.new()
	label.text = title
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
	var flags: PackedStringArray = []
	for key in ["hunger", "cap"]:
		if str(values.get(key, "")) != "":
			flags.append(GameText.t(str(values[key])))
	for c in conditions:
		flags.append(GameText.condition(c))
	_conditions.text = " ".join(flags)
	_conditions.visible = not flags.is_empty()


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
	var pct: int = percents.get(key, -1)
	if pct < 0 and v.is_valid_int() and m.is_valid_int() and int(m) > 0:
		pct = int(100.0 * int(v) / int(m))
	bar.value = clampi(pct, 0, 100)
	label.text = "%s %s(%s)" % [title, v, m]


## The text shown, for tests.
func summary() -> String:
	return "%s | %s | %s | %s" % [_hp_label.text, _pw_label.text, _fields.text, _conditions.text]
