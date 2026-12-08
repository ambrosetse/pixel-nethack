## Base for every prompt dialog: a full-screen modal layer with a centred
## panel. Each dialog answers its NetHack request exactly once, through the
## session's answer methods, then emits `answered` and frees itself.
##
## Keys: subclasses get every key press first through `_key()`; Esc cancels
## and Enter confirms unless the subclass took the key.
class_name PromptDialogBase
extends Control

signal answered

var session: Object
## The bridge's id for the request this dialog answers; every answer names it.
var request_id := -1
var panel: PanelContainer
var body: VBoxContainer
var title_label: Label
var footer: HBoxContainer
var _done := false
## The widest the panel grows, in pixels.
var max_width := 760.0


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	theme = DialogStyle.theme()
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.55)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(dim)
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)
	panel = PanelContainer.new()
	center.add_child(panel)
	body = VBoxContainer.new()
	panel.add_child(body)
	title_label = Label.new()
	title_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	title_label.theme_type_variation = "HeaderLabel"
	body.add_child(title_label)
	footer = HBoxContainer.new()
	footer.alignment = BoxContainer.ALIGNMENT_END


func _ready() -> void:
	add_to_group(DialogStyle.GROUP)
	body.add_child(footer)
	title_label.visible = title_label.text != ""
	get_viewport().size_changed.connect(_fit)
	_fit()
	_focus_first()


func _fit() -> void:
	var vp := get_viewport_rect().size
	var w := minf(max_width, vp.x - 24.0)
	panel.custom_minimum_size.x = w
	title_label.custom_minimum_size.x = w - 40.0
	# Subclasses budget for Classic's panel margins; a style with deeper
	# ones takes the difference off the scrolling area.
	var margins := panel.get_theme_stylebox("panel").get_minimum_size().y
	_fit_height(vp.y - 24.0 - maxf(0.0, margins - CLASSIC_PANEL_MARGINS))


## The panel's top and bottom content margins in the Classic style.
const CLASSIC_PANEL_MARGINS := 12.0


## Called by DialogStyle.select(): the panel's margins may have changed.
func apply_ui_style() -> void:
	if is_inside_tree():
		_fit.call_deferred()


## Subclasses with a scrolling area size it here.
func _fit_height(_max_height: float) -> void:
	pass


## Subclasses give the first control focus here, so keyboard users start there.
func _focus_first() -> void:
	pass


func _input(event: InputEvent) -> void:
	if _done or not is_visible_in_tree():
		return
	var k := event as InputEventKey
	if k == null:
		return
	if not k.pressed:
		if not _for_focused_control(k):
			get_viewport().set_input_as_handled()
		return
	if not _key(k):
		match k.keycode:
			KEY_ESCAPE:
				cancel()
			KEY_ENTER, KEY_KP_ENTER:
				confirm()
			_:
				if _for_focused_control(k):
					return
	# The dialog is modal: no other key reaches the game's own keyboard
	# handling, which would send it to NetHack as a command.
	get_viewport().set_input_as_handled()


## Keys left to the focused control: arrows and Tab move focus or scroll, and
## a text field takes what is typed into it.
func _for_focused_control(k: InputEventKey) -> bool:
	var f := get_viewport().gui_get_focus_owner()
	if f and is_ancestor_of(f) and (f is LineEdit or f is TextEdit):
		return true
	return k.keycode in [KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_TAB, KEY_PAGEUP,
			KEY_PAGEDOWN, KEY_HOME, KEY_END]


## What the focused control did not use goes no further either.
func _unhandled_key_input(_event: InputEvent) -> void:
	if not _done and is_visible_in_tree():
		get_viewport().set_input_as_handled()


## Handle a key press; return true when it was used.
func _key(_k: InputEventKey) -> bool:
	return false


## Esc, the Cancel button and the Android back button.
func cancel() -> void:
	pass


## Enter and the OK button.
func confirm() -> void:
	pass


## Call once after answering the session; the dialog goes away.
func finish() -> void:
	if _done:
		return
	_done = true
	answered.emit()
	queue_free()


## Close without answering: the bridge has moved on (the game ended, or a
## queued key answered the request).
func dismiss() -> void:
	_done = true
	queue_free()


func is_finished() -> bool:
	return _done


func add_footer_button(text: String, action: Callable, highlight := false) -> Button:
	var b := make_button(text, highlight)
	b.pressed.connect(action)
	footer.add_child(b)
	return b


static func make_button(text: String, highlight := false) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(110, DialogStyle.BUTTON_HEIGHT)
	if highlight:
		b.theme_type_variation = "AccentButton"
	return b


## The printable character of a key press, or "" when it has none.
static func key_char(k: InputEventKey) -> String:
	if k.unicode > 31 and k.unicode < 127 and not k.ctrl_pressed and not k.alt_pressed:
		return char(k.unicode)
	return ""
