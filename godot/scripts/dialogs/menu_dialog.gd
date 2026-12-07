## NetHack menus: pick none (a list to read), pick one, or pick any. Also the
## inventory, which NetHack 5.0 shows as a pick-one menu.
##
## Touch: tap a row; a selected row of several things (pick any) shows a
## count box. Keyboard: an item's letter picks it, digits before a letter set
## its count, a group letter (such as `)` for weapons) toggles the group,
## `.` or `,` select all, `-` select none, `@` inverts, Enter or Space accept,
## Esc cancels.
class_name MenuDialog
extends PromptDialogBase

const PICK_NONE := 0
const PICK_ONE := 1
const PICK_ANY := 2
const AUTO_LETTERS := "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"

var window := 0
var how := PICK_NONE
var items: Array = []
## Item `index` -> count, for the selected items; -1 means all of them.
var selected := {}

var _rows := {}          # item index -> Button
var _count_boxes := {}   # item index -> SpinBox
var _max_counts := {}    # item index -> how many the item text says there are
var _letters := {}       # letter -> item index
var _groups := {}        # group letter -> Array of item indices
var _count_buf := ""
var _scroll: ScrollContainer
var _list: VBoxContainer
var _status: Label
var _first_row: Button


func setup(p_session: Object, p_window: int, prompt: String, p_how: int, p_items: Array) -> MenuDialog:
	session = p_session
	window = p_window
	how = p_how
	items = p_items
	title_label.text = GameText.t(prompt)
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(_scroll)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scroll.add_child(_list)
	_assign_letters()
	for item in items:
		_add_row(item)
	_build_footer()
	_refresh()
	return self


func _assign_letters() -> void:
	var used := {}
	for item in items:
		var acc := int(item.get("accelerator", 0))
		if acc > 0:
			used[acc] = true
	var next := 0
	for item in items:
		if not item.get("selectable", false):
			continue
		var acc := int(item.get("accelerator", 0))
		if acc == 0:
			while next < AUTO_LETTERS.length() and used.has(AUTO_LETTERS.unicode_at(next)):
				next += 1
			if next < AUTO_LETTERS.length():
				acc = AUTO_LETTERS.unicode_at(next)
				next += 1
		var idx := int(item.get("index", 0))
		if acc > 0 and not _letters.has(char(acc)):
			_letters[char(acc)] = idx
		var g := int(item.get("group_accelerator", 0))
		if g > 0:
			_groups.get_or_add(char(g), []).append(idx)
		item["_letter"] = char(acc) if acc > 0 else ""


func _add_row(item: Dictionary) -> void:
	var idx := int(item.get("index", 0))
	var text := str(item.get("text", ""))
	if not item.get("selectable", false):
		var l := Label.new()
		l.text = GameText.t(text)
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		if int(item.get("attr", 0)) != 0:
			l.add_theme_color_override("font_color", DialogStyle.HEADER)
			l.custom_minimum_size.y = 40
			l.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
		_list.add_child(l)
		return
	var row := Button.new()
	row.custom_minimum_size.y = DialogStyle.ROW_HEIGHT
	row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.focus_mode = Control.FOCUS_ALL if how != PICK_NONE else Control.FOCUS_NONE
	var hb := HBoxContainer.new()
	hb.set_anchors_preset(Control.PRESET_FULL_RECT)
	hb.offset_left = 12
	hb.offset_right = -8
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(hb)
	var letter := Label.new()
	letter.text = item["_letter"]
	letter.custom_minimum_size.x = 26
	letter.add_theme_color_override("font_color", DialogStyle.ACCENT)
	letter.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	hb.add_child(letter)
	var icon := TextureRect.new()
	icon.custom_minimum_size = Vector2(DialogStyle.ICON_SIZE, DialogStyle.ICON_SIZE)
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	icon.texture = DialogStyle.tile_icon(int(item.get("tile", -1)))
	icon.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hb.add_child(icon)
	var label := Label.new()
	label.text = GameText.t(text)
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	label.clip_text = true
	hb.add_child(label)
	var n := _leading_number(text)
	if how == PICK_ANY and n > 1:
		_max_counts[idx] = n
		var spin := SpinBox.new()
		spin.min_value = 1
		spin.max_value = n
		spin.value = n
		spin.custom_minimum_size = Vector2(120, 44)
		spin.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		spin.visible = false
		spin.value_changed.connect(func(v): _set_count(idx, int(v)))
		hb.add_child(spin)
		_count_boxes[idx] = spin
		# The row's children ignore the mouse; the count box must not.
		spin.mouse_filter = Control.MOUSE_FILTER_STOP
		hb.mouse_filter = Control.MOUSE_FILTER_PASS
	row.pressed.connect(func(): _on_row(idx))
	_rows[idx] = row
	if _first_row == null:
		_first_row = row
	if item.get("preselected", false) and how != PICK_NONE:
		selected[idx] = -1
	_list.add_child(row)


func _build_footer() -> void:
	if how == PICK_ANY:
		_status = Label.new()
		_status.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_status.add_theme_color_override("font_color", DialogStyle.MUTED)
		_status.add_theme_font_size_override("font_size", DialogStyle.SMALL_FONT_SIZE)
		footer.add_child(_status)
		add_footer_button(tr("All"), select_all)
		add_footer_button(tr("None"), select_none)
		add_footer_button(tr("Cancel"), cancel)
		add_footer_button(tr("OK"), confirm, true)
	elif how == PICK_ONE:
		add_footer_button(tr("Cancel"), cancel)
	else:
		add_footer_button(tr("Close"), confirm, true)


func _fit_height(max_height: float) -> void:
	var rows := _list.get_child_count()
	var want := rows * (DialogStyle.ROW_HEIGHT + 6)
	var chrome := 140.0 if title_label.text != "" else 90.0
	_scroll.custom_minimum_size.y = clampf(want, 60.0, maxf(60.0, max_height - chrome))


func _focus_first() -> void:
	if _first_row and how != PICK_NONE:
		_first_row.grab_focus()


# --- choosing -------------------------------------------------------------------

func _on_row(idx: int, count := -1) -> void:
	if how == PICK_NONE or _done:
		return
	if how == PICK_ONE:
		selected = {idx: count}
		confirm()
		return
	if selected.has(idx) and count < 0:
		selected.erase(idx)
	else:
		selected[idx] = count
		if _count_boxes.has(idx):
			_count_boxes[idx].set_value_no_signal(_max_counts[idx] if count < 0 else count)
	_refresh()


func _set_count(idx: int, value: int) -> void:
	selected[idx] = -1 if value >= int(_max_counts.get(idx, 0)) else value
	_refresh()


func select_all() -> void:
	for idx in _rows:
		if not selected.has(idx):
			selected[idx] = -1
	_refresh()


func select_none() -> void:
	selected.clear()
	_refresh()


func invert() -> void:
	for idx in _rows:
		if selected.has(idx):
			selected.erase(idx)
		else:
			selected[idx] = -1
	_refresh()


func _refresh() -> void:
	for idx in _rows:
		var on := selected.has(idx)
		var row: Button = _rows[idx]
		if on:
			row.add_theme_stylebox_override("normal", DialogStyle.box(DialogStyle.ACCENT_DARK, DialogStyle.ACCENT, 2))
			row.add_theme_stylebox_override("hover", DialogStyle.box(DialogStyle.ACCENT_DARK.lightened(0.1), DialogStyle.ACCENT, 2))
		else:
			row.remove_theme_stylebox_override("normal")
			row.remove_theme_stylebox_override("hover")
		if _count_boxes.has(idx):
			_count_boxes[idx].visible = on
	if _status:
		_status.text = tr("%d selected") % selected.size()


func confirm() -> void:
	if _done:
		return
	if how == PICK_NONE:
		session.cancel_menu(request_id)
		finish()
		return
	if how == PICK_ONE and selected.is_empty():
		var f := get_viewport().gui_get_focus_owner()
		for idx in _rows:
			if _rows[idx] == f:
				selected[idx] = -1
	if selected.is_empty():
		cancel()
		return
	var indices := []
	var counts := []
	for idx in _ordered_selection():
		indices.append(idx)
		counts.append(selected[idx])
	session.choose_menu_items(indices, counts, request_id)
	finish()


func cancel() -> void:
	if _done:
		return
	session.cancel_menu(request_id)
	finish()


func _ordered_selection() -> Array:
	var out := []
	for item in items:
		var idx := int(item.get("index", 0))
		if selected.has(idx):
			out.append(idx)
	return out


func _key(k: InputEventKey) -> bool:
	# Typing into a count box goes to the box.
	var f := get_viewport().gui_get_focus_owner()
	if f is LineEdit:
		return false
	var c := key_char(k)
	if c == "":
		return false
	if c == " ":
		confirm()
		return true
	if how == PICK_NONE:
		return false
	if c >= "0" and c <= "9":
		_count_buf += c
		return true
	if _letters.has(c):
		var count := int(_count_buf) if _count_buf != "" else -1
		_count_buf = ""
		if how == PICK_ANY and count > 0 and selected.has(_letters[c]):
			selected.erase(_letters[c])
		_on_row(_letters[c], count)
		return true
	_count_buf = ""
	if how != PICK_ANY:
		return false
	if _groups.has(c):
		var all_on := true
		for idx in _groups[c]:
			all_on = all_on and selected.has(idx)
		for idx in _groups[c]:
			if all_on:
				selected.erase(idx)
			else:
				selected[idx] = -1
		_refresh()
		return true
	match c:
		".", ",":
			select_all()
		"-":
			select_none()
		"@":
			invert()
		_:
			return false
	return true


static func _leading_number(text: String) -> int:
	var digits := ""
	for i in text.length():
		var ch := text[i]
		if ch >= "0" and ch <= "9":
			digits += ch
		else:
			break
	return int(digits) if digits != "" and text.substr(digits.length(), 1) == " " else 0
