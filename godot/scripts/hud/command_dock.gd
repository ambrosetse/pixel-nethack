## The always-visible commands (CommandCatalogue.DOCK) and the More button
## that opens every command.
##
## Where the window shows the canvas at full size or larger, the buttons carry
## an icon over their label in one row. Where it shrinks the canvas (a phone),
## every button is at least TOUCH_PX real pixels square and shows its icon
## alone, its label in the tooltip, wrapping onto a second row when needed.
class_name CommandDock
extends HFlowContainer

signal chosen(id: String)
signal more_pressed

const BUTTON_SIZE := Vector2(70, 64)
## The smallest button side a finger should get, in window pixels.
const TOUCH_PX := 48.0
## Below this window-to-canvas scale the labels would be too small to read.
const LABEL_MIN_SCALE := 0.8
const SEPARATION := 6
## The largest a compact button grows, in canvas units.
const MAX_SIDE := 120.0

var more_button: Button
var compact := false
var _buttons: Array[CommandButton] = []


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	theme = DialogStyle.theme()
	add_theme_constant_override("h_separation", SEPARATION)
	add_theme_constant_override("v_separation", SEPARATION)
	alignment = FlowContainer.ALIGNMENT_CENTER
	add_to_group(DialogStyle.GROUP)
	_build()
	get_viewport().size_changed.connect(_fit)


func _notification(what: int) -> void:
	if what == NOTIFICATION_TRANSLATION_CHANGED and is_node_ready():
		_build.call_deferred()


func button(id: String) -> CommandButton:
	for b in _buttons:
		if b.entry["id"] == id:
			return b
	return null


func _build() -> void:
	for c in get_children():
		c.queue_free()
	_buttons.clear()
	var catalogue := CommandCatalogue.new()
	for id in CommandCatalogue.DOCK:
		var b := CommandButton.new().setup(catalogue.find(id), BUTTON_SIZE)
		b.pressed.connect(func(): chosen.emit(id))
		add_child(b)
		_buttons.append(b)
	more_button = CommandButton.new().setup({
		"id": "more", "label": tr("More"), "hint": "", "desc": tr("Every command, by group"),
		"icon": "more", "badge": "",
	}, BUTTON_SIZE)
	more_button.pressed.connect(func(): more_pressed.emit())
	add_child(more_button)
	_buttons.append(more_button)
	_fit()


## How many window pixels one canvas unit takes.
func window_scale() -> float:
	var canvas := get_viewport_rect().size
	var window := Vector2(get_window().size)
	if canvas.x <= 0 or canvas.y <= 0 or window.x <= 0 or window.y <= 0:
		return 1.0
	return minf(window.x / canvas.x, window.y / canvas.y)


## Called by DialogStyle.select(): the dock's background may take more room.
func apply_ui_style() -> void:
	_fit.call_deferred()


## The width the panel behind the dock (the HUD's DockPanel) takes for its
## margins.
func _panel_margins() -> float:
	var holder := get_parent()
	var panel := holder.get_parent() as PanelContainer if holder else null
	return panel.get_theme_stylebox("panel").get_minimum_size().x if panel else 0.0


func _fit() -> void:
	var width := get_viewport_rect().size.x - 24.0 - _panel_margins()
	var scale := window_scale()
	var count := _buttons.size()
	var one_row := count * BUTTON_SIZE.x + SEPARATION * (count - 1) <= width
	compact = scale < LABEL_MIN_SCALE or not one_row
	var side := BUTTON_SIZE
	if compact:
		var s := clampf(ceilf(TOUCH_PX / scale), BUTTON_SIZE.y, MAX_SIDE)
		side = Vector2(s, s)
	for b in _buttons:
		b.set_compact(compact, side)
	var per_row := clampi(int((width + SEPARATION) / (side.x + SEPARATION)), 1, count)
	# Balanced rows, so a wrap leaves no lone button on the last one.
	var rows := ceili(float(count) / per_row)
	per_row = ceili(float(count) / rows)
	custom_minimum_size.x = per_row * side.x + (per_row - 1) * SEPARATION
