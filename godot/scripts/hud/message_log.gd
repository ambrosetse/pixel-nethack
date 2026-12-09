## NetHack's messages: the newest few shown briefly over the map, and a
## scrollable log of recent ones opened with the Log button.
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
	# The overlay sits over the map's top rows, so taps go through it to the
	# map; the Log button opens the full log.
	_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_overlay.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	add_child(_overlay)

	_panel = PanelContainer.new()
	_panel.theme_type_variation = "LogPanel"
	_panel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_panel.visible = false
	add_child(_panel)
	var box := VBoxContainer.new()
	_panel.add_child(box)
	var close := Button.new()
	close.text = tr("Close log")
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


## Show `text` over the map like a new message, without adding it to the log.
func toast(text: String) -> void:
	_show_in_overlay(text)


func _show_in_overlay(text: String) -> void:
	var label := Label.new()
	label.text = text
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_color_override("font_outline_color", Color.BLACK)
	label.add_theme_constant_override("outline_size", 4)
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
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

