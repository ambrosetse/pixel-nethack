## NetHack's single-key questions: yes/no, ynq and their kin, shown as one
## button per choice with the default highlighted; and the "which object?"
## questions (`What do you want to eat? [fg or ?*]`), which NetHack asks with
## no fixed choices — those list the letters it offers, named from the
## inventory, plus `?` and `*` for NetHack's own fuller lists.
##
## Keys: any choice's key answers; Enter takes the focused or default
## choice; Esc cancels (NetHack turns it into q, n or the default).
class_name QuestionDialog
extends PromptDialogBase


var query := ""
## The keys offered, in order. Empty with `any_key` true: any key will do.
var choices := ""
var accepted := ""
var default_key := 0
var any_key := false

var _buttons := {}   # key char -> Button
var _scroll: ScrollContainer
var _list: Container


func setup(p_session: Object, p_query: String, p_choices: String, p_default: int,
		inventory: Array = []) -> QuestionDialog:
	session = p_session
	query = p_query
	default_key = p_default
	accepted = p_choices
	choices = p_choices.get_slice("\u001b", 0)
	any_key = p_choices == ""
	title_label.text = GameText.t(query)
	if any_key:
		choices = object_choices(query)
	var names := {}
	for it in inventory:
		var letter = it.get("letter", "")
		if letter is int:
			letter = char(letter) if letter > 0 else ""
		if str(letter) != "":
			names[str(letter)] = it
	if any_key and choices != "":
		_build_object_list(names)
	else:
		_build_buttons()
	add_footer_button(tr("Cancel"), cancel)
	if any_key and choices == "":
		add_footer_button(tr("Continue"), func(): choose(" "), true)
	return self


func _build_buttons() -> void:
	var row := HFlowContainer.new()
	row.alignment = FlowContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("h_separation", 10)
	row.add_theme_constant_override("v_separation", 10)
	body.add_child(row)
	_list = row
	for i in choices.length():
		var c := choices[i]
		var label := choice_name(c)
		var b := make_button(label if label == c else "%s  (%s)" % [label, c],
				c.unicode_at(0) == default_key)
		b.custom_minimum_size.x = 140
		b.pressed.connect(choose.bind(c))
		row.add_child(b)
		_buttons[c] = b


func _build_object_list(names: Dictionary) -> void:
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	body.add_child(_scroll)
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scroll.add_child(list)
	_list = list
	for i in choices.length():
		var c := choices[i]
		var b := Button.new()
		b.custom_minimum_size.y = DialogStyle.ROW_HEIGHT
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		var it: Dictionary = names.get(c, {})
		var named := GameText.t(str(it["text"])) if it.has("text") else choice_name(c)
		b.text = "%s   %s" % [c, named if named != c else ""]
		if not it.is_empty():
			b.icon = DialogStyle.tile_icon(int(it.get("tile", -1)))
			b.expand_icon = true
			b.add_theme_constant_override("icon_max_width", DialogStyle.ICON_SIZE)
			b.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		b.pressed.connect(choose.bind(c))
		list.add_child(b)
		_buttons[c] = b


func _fit_height(max_height: float) -> void:
	if _scroll:
		var want := _buttons.size() * (DialogStyle.ROW_HEIGHT + 6)
		_scroll.custom_minimum_size.y = clampf(want, 60.0, maxf(60.0, max_height - 160.0))


func _focus_first() -> void:
	var d := char(default_key) if default_key > 0 else ""
	if _buttons.has(d):
		_buttons[d].grab_focus()
	elif not _buttons.is_empty():
		_buttons.values()[0].grab_focus()


func choose(c: String) -> void:
	if _done:
		return
	session.answer_prompt(c.unicode_at(0), request_id)
	finish()


func cancel() -> void:
	if _done:
		return
	session.answer_prompt(27, request_id)
	finish()


func confirm() -> void:
	var f := get_viewport().gui_get_focus_owner()
	for c in _buttons:
		if _buttons[c] == f:
			choose(c)
			return
	if default_key > 0:
		choose(char(default_key))
	elif any_key and choices == "":
		choose(" ")


func _key(k: InputEventKey) -> bool:
	var c := key_char(k)
	if c == "" or (c == " " and not any_key):
		return false
	if any_key or accepted.contains(c):
		choose(c)
		return true
	return false


## What the button for choice key `c` says, or `c` itself.
static func choice_name(c: String) -> String:
	match c:
		"y": return TranslationServer.translate("Yes")
		"n": return TranslationServer.translate("No")
		"q": return TranslationServer.translate("Quit")
		"a": return TranslationServer.translate("All")
		"?": return TranslationServer.translate("List choices")
		"*": return TranslationServer.translate("Show everything")
		"-": return TranslationServer.translate("Nothing (bare hands)")
		"$": return TranslationServer.translate("Gold")
	return c


## The object letters a "which object?" question offers, from the bracket at
## its end: `[- abcf-h or ?*]` gives `-abcfgh?*`.
static func object_choices(q: String) -> String:
	var open := q.rfind("[")
	var close := q.rfind("]")
	if open < 0 or close < open:
		return ""
	var inner := q.substr(open + 1, close - open - 1)
	var extra := ""
	var or_at := inner.find(" or ")
	if or_at >= 0:
		extra = inner.substr(or_at + 4).strip_edges()
		inner = inner.substr(0, or_at)
	var out := ""
	var i := 0
	inner = inner.strip_edges()
	while i < inner.length():
		var c := inner[i]
		if c == " ":
			i += 1
			continue
		if i + 2 < inner.length() and inner[i + 1] == "-" and inner[i + 2] != " " and c != "-":
			for code in range(c.unicode_at(0), inner.unicode_at(i + 2) + 1):
				out += char(code)
			i += 3
			continue
		out += c
		i += 1
	for j in extra.length():
		if extra[j] != " " and not out.contains(extra[j]):
			out += extra[j]
	return out
