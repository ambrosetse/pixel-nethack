## Lays out the HUD over the map: status at the top, messages under it, and
## the action buttons and quick-use bar at the bottom. Everything is anchored
## to the screen edges, so it follows the window from phone to desktop.
class_name Hud
extends Control

signal action_pressed(action: String)

const ACTIONS := [["search", "Search"], ["rest", "Rest"], ["pickup", "Pick up"]]

var map_touch: MapTouch
var status_bar: StatusBar
var message_log: MessageLog
var quick_bar: QuickBar


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	map_touch = MapTouch.new()
	map_touch.name = "MapTouch"
	add_child(map_touch)

	var margin := MarginContainer.new()
	margin.mouse_filter = Control.MOUSE_FILTER_IGNORE
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 8)
	add_child(margin)
	var column := VBoxContainer.new()
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	margin.add_child(column)

	status_bar = StatusBar.new()
	status_bar.name = "StatusBar"
	column.add_child(status_bar)
	message_log = MessageLog.new()
	message_log.name = "MessageLog"
	message_log.size_flags_vertical = Control.SIZE_EXPAND_FILL
	column.add_child(message_log)

	var bottom := HFlowContainer.new()
	bottom.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bottom.alignment = FlowContainer.ALIGNMENT_CENTER
	column.add_child(bottom)
	var actions := HBoxContainer.new()
	actions.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bottom.add_child(actions)
	for a in ACTIONS:
		actions.add_child(_button(a[1], func(): action_pressed.emit(a[0])))
	actions.add_child(_button("Log", func(): message_log.toggle_log()))
	quick_bar = QuickBar.new()
	quick_bar.name = "QuickBar"
	bottom.add_child(quick_bar)
	_apply_safe_area()
	get_viewport().size_changed.connect(_apply_safe_area)


func _button(text: String, on_press: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(72, 56)
	b.pressed.connect(on_press)
	return b


## Keeps the HUD clear of notches and rounded corners on phones.
func _apply_safe_area() -> void:
	var margin := get_child(1) as MarginContainer
	var safe := DisplayServer.get_display_safe_area()
	var screen := DisplayServer.screen_get_size()
	var view := get_viewport_rect().size
	if safe.size.x <= 0 or screen.x <= 0 or not OS.has_feature("mobile"):
		return
	var scale := view / Vector2(screen)
	margin.add_theme_constant_override("margin_left", 8 + int(safe.position.x * scale.x))
	margin.add_theme_constant_override("margin_top", 8 + int(safe.position.y * scale.y))
	margin.add_theme_constant_override("margin_right", 8 + int((screen.x - safe.end.x) * scale.x))
	margin.add_theme_constant_override("margin_bottom", 8 + int((screen.y - safe.end.y) * scale.y))
