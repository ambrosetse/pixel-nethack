## "In what direction?": a 3x3 compass with self in the middle, plus up and
## down. Keys: vi-keys (hjklyubn), arrows, the numpad, `.` or `s` for self,
## `<` and `>` for up and down; Esc cancels.
class_name DirectionDialog
extends PromptDialogBase

const COMPASS := [
	[Vector2i(-1, -1), "y"], [Vector2i(0, -1), "k"], [Vector2i(1, -1), "u"],
	[Vector2i(-1, 0), "h"], [Vector2i(0, 0), "."], [Vector2i(1, 0), "l"],
	[Vector2i(-1, 1), "b"], [Vector2i(0, 1), "j"], [Vector2i(1, 1), "n"],
]
const KEYS := {
	"h": Vector3i(-1, 0, 0), "l": Vector3i(1, 0, 0), "k": Vector3i(0, -1, 0), "j": Vector3i(0, 1, 0),
	"y": Vector3i(-1, -1, 0), "u": Vector3i(1, -1, 0), "b": Vector3i(-1, 1, 0), "n": Vector3i(1, 1, 0),
	".": Vector3i.ZERO, "s": Vector3i.ZERO, "<": Vector3i(0, 0, -1), ">": Vector3i(0, 0, 1),
}
const KEYCODES := {
	KEY_LEFT: Vector3i(-1, 0, 0), KEY_RIGHT: Vector3i(1, 0, 0),
	KEY_UP: Vector3i(0, -1, 0), KEY_DOWN: Vector3i(0, 1, 0),
	KEY_KP_4: Vector3i(-1, 0, 0), KEY_KP_6: Vector3i(1, 0, 0),
	KEY_KP_8: Vector3i(0, -1, 0), KEY_KP_2: Vector3i(0, 1, 0),
	KEY_KP_7: Vector3i(-1, -1, 0), KEY_KP_9: Vector3i(1, -1, 0),
	KEY_KP_1: Vector3i(-1, 1, 0), KEY_KP_3: Vector3i(1, 1, 0), KEY_KP_5: Vector3i.ZERO,
	KEY_HOME: Vector3i(-1, -1, 0), KEY_PAGEUP: Vector3i(1, -1, 0),
	KEY_END: Vector3i(-1, 1, 0), KEY_PAGEDOWN: Vector3i(1, 1, 0),
}

var buttons := {}   # Vector3i -> Button


func setup(p_session: Object, query: String) -> DirectionDialog:
	session = p_session
	max_width = 420.0
	title_label.text = GameText.t(query)
	var grid := GridContainer.new()
	grid.columns = 3
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	body.add_child(grid)
	for cell in COMPASS:
		var d := Vector3i(cell[0].x, cell[0].y, 0)
		var b := _dir_button(tr("Self") if d == Vector3i.ZERO else "", d, d == Vector3i.ZERO)
		b.tooltip_text = tr("self (.)") if d == Vector3i.ZERO else cell[1]
		if d != Vector3i.ZERO:
			b.add_child(Arrow.new(Vector2(cell[0])))
		grid.add_child(b)
	var updown := HBoxContainer.new()
	updown.alignment = BoxContainer.ALIGNMENT_CENTER
	body.add_child(updown)
	var up := _dir_button(tr("Up  <"), Vector3i(0, 0, -1))
	var down := _dir_button(tr("Down  >"), Vector3i(0, 0, 1))
	up.custom_minimum_size.x = 150
	down.custom_minimum_size.x = 150
	updown.add_child(up)
	updown.add_child(down)
	add_footer_button(tr("Cancel"), cancel)
	return self


func _dir_button(text: String, d: Vector3i, highlight := false) -> Button:
	var b := make_button(text, highlight)
	b.custom_minimum_size = Vector2(88, 88)
	b.pressed.connect(choose.bind(d))
	buttons[d] = b
	return b


func _focus_first() -> void:
	buttons[Vector3i.ZERO].grab_focus()


func choose(d: Vector3i) -> void:
	if _done:
		return
	session.choose_direction(d.x, d.y, d.z, request_id)
	finish()


func cancel() -> void:
	if _done:
		return
	session.answer_prompt(27, request_id)
	finish()


func confirm() -> void:
	var f := get_viewport().gui_get_focus_owner()
	for d in buttons:
		if buttons[d] == f:
			choose(d)
			return


func _key(k: InputEventKey) -> bool:
	if KEYCODES.has(k.keycode):
		choose(KEYCODES[k.keycode])
		return true
	var c := key_char(k)
	if KEYS.has(c):
		choose(KEYS[c])
		return true
	if KEYS.has(c.to_lower()):
		choose(KEYS[c.to_lower()])
		return true
	return false


## A drawn arrow, so the compass needs no arrow glyphs in the font.
class Arrow extends Control:
	var dir: Vector2

	func _init(d: Vector2) -> void:
		dir = d.normalized()
		set_anchors_preset(Control.PRESET_FULL_RECT)
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _notification(what: int) -> void:
		if what == NOTIFICATION_THEME_CHANGED:
			queue_redraw()

	func _draw() -> void:
		var colour := get_theme_color("font_color", "Label")
		var c := size / 2.0
		var r := minf(size.x, size.y) * 0.3
		var side := Vector2(-dir.y, dir.x)
		var tip := c + dir * r
		var base := c - dir * r
		draw_line(base, tip - dir * r * 0.4, colour, 5.0, true)
		draw_colored_polygon(PackedVector2Array([
			tip, tip - dir * r * 0.8 + side * r * 0.55, tip - dir * r * 0.8 - side * r * 0.55,
		]), colour)
