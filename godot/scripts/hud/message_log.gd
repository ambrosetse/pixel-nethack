## NetHack's messages: the newest few shown briefly over the map, and a
## scrollable log of recent ones opened from the overlay or the Log button.
class_name MessageLog
extends Control

const MAX_LINES := 300
const OVERLAY_LINES := 4
const OVERLAY_SEC := 4.0

var lines: PackedStringArray = []

var _overlay: VBoxContainer
var _panel: PanelContainer
var _scroll: ScrollContainer
var _log_label: Label


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_overlay = VBoxContainer.new()
	_overlay.mouse_filter = Control.MOUSE_FILTER_STOP
	_overlay.gui_input.connect(_on_overlay_input)
	_overlay.minimum_size_changed.connect(_fit_overlay)
	_overlay.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	add_child(_overlay)

	_panel = PanelContainer.new()
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0, 0, 0, 0.85)
	style.set_content_margin_all(8)
	_panel.add_theme_stylebox_override("panel", style)
	_panel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_panel.visible = false
	add_child(_panel)
	var box := VBoxContainer.new()
	_panel.add_child(box)
	var close := Button.new()
	close.text = "Close log"
	close.focus_mode = Control.FOCUS_NONE
	close.size_flags_horizontal = Control.SIZE_SHRINK_END
	close.pressed.connect(hide_log)
	box.add_child(close)
	_scroll = ScrollContainer.new()
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	box.add_child(_scroll)
	_log_label = Label.new()
	_log_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_log_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scroll.add_child(_log_label)


func add_message(text: String) -> void:
	if text.strip_edges() == "":
		return
	lines.append(text)
	if lines.size() > MAX_LINES:
		lines = lines.slice(lines.size() - MAX_LINES)
	_show_in_overlay(text)
	if _panel.visible:
		_refresh_log()


func _show_in_overlay(text: String) -> void:
	var label := Label.new()
	label.text = text
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_color_override("font_outline_color", Color.BLACK)
	label.add_theme_constant_override("outline_size", 4)
	label.mouse_filter = Control.MOUSE_FILTER_PASS
	_overlay.add_child(label)
	while _overlay.get_child_count() > OVERLAY_LINES:
		_drop_overlay_line(_overlay.get_child(0))
	var tween := label.create_tween()
	tween.tween_interval(OVERLAY_SEC)
	tween.tween_property(label, "modulate:a", 0.0, 0.6)
	tween.tween_callback(_drop_overlay_line.bind(label))


func _drop_overlay_line(label: Node) -> void:
	if label.get_parent() != _overlay:
		return
	_overlay.remove_child(label)
	label.queue_free()


## A container grows to fit its children but never shrinks back on its own,
## and the overlay takes taps, so it is cut back to its lines whenever they change.
func _fit_overlay() -> void:
	_overlay.set_deferred("size", Vector2(_overlay.size.x, 0))


func show_log() -> void:
	_panel.visible = true
	_overlay.visible = false
	_refresh_log()


func hide_log() -> void:
	_panel.visible = false
	_overlay.visible = true


func toggle_log() -> void:
	if _panel.visible:
		hide_log()
	else:
		show_log()


func is_log_open() -> bool:
	return _panel.visible


func _refresh_log() -> void:
	_log_label.text = "\n".join(lines)
	await get_tree().process_frame
	_scroll.scroll_vertical = int(_scroll.get_v_scroll_bar().max_value)


func _on_overlay_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		show_log()
		_overlay.accept_event()
