## Lays out the HUD over the map: status at the top, messages under it, and
## the command dock and quick-use bar at the bottom, with the panel of every
## command over it all. Everything is anchored to the screen edges, so it
## follows the window from phone to desktop.
class_name Hud
extends Control

## A command button was pressed: a CommandCatalogue id.
signal command_pressed(id: String)
## The Cancel on the "choose a position" banner.
signal pick_cancelled
## The open map between the status bar and the bottom row changed size.
signal map_area_changed

## Kept clear at the top right for the game's Menu button, which the dialog
## layer draws there.
const MENU_CORNER := Vector2(96, 56)

var map_touch: MapTouch
var status_bar: StatusBar
var message_log: MessageLog
var quick_bar: QuickBar
var command_dock: CommandDock
var command_panel: CommandPanel
var pick_banner: PanelContainer
var _bottom: Control


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	theme = DialogStyle.hud_theme()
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

	var top := HBoxContainer.new()
	top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.add_child(top)
	status_bar = StatusBar.new()
	status_bar.name = "StatusBar"
	status_bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(status_bar)
	var corner := Control.new()
	corner.name = "MenuCorner"
	corner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	corner.custom_minimum_size = MENU_CORNER
	top.add_child(corner)
	message_log = MessageLog.new()
	message_log.name = "MessageLog"
	message_log.size_flags_vertical = Control.SIZE_EXPAND_FILL
	column.add_child(message_log)
	status_bar.hunger_alert.connect(message_log.toast)
	pick_banner = _make_pick_banner()
	column.add_child(pick_banner)

	# The dock's background: nothing in Classic, a stone slab in Painted.
	var dock_panel := PanelContainer.new()
	dock_panel.name = "DockPanel"
	dock_panel.theme_type_variation = "DockPanel"
	dock_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.add_child(dock_panel)
	var bottom := HFlowContainer.new()
	bottom.name = "Bottom"
	bottom.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bottom.alignment = FlowContainer.ALIGNMENT_CENTER
	dock_panel.add_child(bottom)
	_bottom = dock_panel
	command_dock = CommandDock.new()
	command_dock.name = "CommandDock"
	command_dock.chosen.connect(func(id): command_pressed.emit(id))
	command_dock.more_pressed.connect(open_panel)
	bottom.add_child(command_dock)
	quick_bar = QuickBar.new()
	quick_bar.name = "QuickBar"
	bottom.add_child(quick_bar)
	command_panel = CommandPanel.new()
	command_panel.chosen.connect(func(id): command_pressed.emit(id))
	add_child(command_panel)
	_apply_safe_area()
	get_viewport().size_changed.connect(_apply_safe_area)
	# Moved as well as resized: in Painted the dock can move without changing size.
	dock_panel.item_rect_changed.connect(func(): map_area_changed.emit())
	status_bar.item_rect_changed.connect(func(): map_area_changed.emit())


func open_panel() -> void:
	command_panel.open()


func close_panel() -> void:
	command_panel.close()


func is_panel_open() -> bool:
	return command_panel.is_open()


## Shows or hides the banner that asks for a tap on the map.
func show_pick_banner(on: bool) -> void:
	pick_banner.visible = on


## The screen rectangle the map is seen through: below the status bar and
## above the bottom row. The camera keeps the hero in the middle of it.
func map_area() -> Rect2:
	var top := status_bar.get_global_rect().end.y
	var bottom := _bottom.get_global_rect().position.y
	var view := get_viewport_rect().size
	if bottom <= top:
		return Rect2(Vector2.ZERO, view)
	return Rect2(0, top, view.x, bottom - top)


func _make_pick_banner() -> PanelContainer:
	var banner := PanelContainer.new()
	banner.name = "PickBanner"
	banner.theme = DialogStyle.theme()
	banner.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	banner.visible = false
	var row := HBoxContainer.new()
	banner.add_child(row)
	var label := Label.new()
	label.text = tr("Tap the map to choose a position")
	row.add_child(label)
	var cancel := PromptDialogBase.make_button(tr("Cancel"))
	cancel.focus_mode = Control.FOCUS_NONE
	cancel.pressed.connect(func(): pick_cancelled.emit())
	row.add_child(cancel)
	return banner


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
