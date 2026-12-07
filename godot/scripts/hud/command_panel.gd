## Every command as an icon grid, in one tab per group. Opened by the dock's
## More button; closes after a command, on Esc or the Android back button, on
## the Close button, or on a tap outside it.
class_name CommandPanel
extends Control

signal chosen(id: String)
signal closed

const BUTTON_SIZE := Vector2(100, 84)
const MAX_SIZE := Vector2(820, 620)

var tabs: TabContainer
var _panel: PanelContainer
var _grids: Array[GridContainer] = []
var _built_for := ""


func _init() -> void:
	name = "CommandPanel"
	visible = false
	mouse_filter = Control.MOUSE_FILTER_STOP
	theme = DialogStyle.theme()


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.45)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	_panel = PanelContainer.new()
	_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(_panel)
	get_viewport().size_changed.connect(_fit)


func _notification(what: int) -> void:
	if what == NOTIFICATION_TRANSLATION_CHANGED:
		_built_for = ""
		if visible:
			_build.call_deferred()


func is_open() -> bool:
	return visible


func open() -> void:
	if _built_for != TranslationServer.get_locale():
		_build()
	visible = true
	_fit()


func close() -> void:
	if not visible:
		return
	visible = false
	closed.emit()


## The button for command `id` in the grid, or null.
func button(id: String) -> CommandButton:
	for g in _grids:
		for b in g.get_children():
			if b is CommandButton and b.entry["id"] == id:
				return b
	return null


## Select the tab of `group` (one of CommandCatalogue.GROUPS).
func show_group(group: String) -> void:
	var i := CommandCatalogue.GROUPS.find(group)
	if i >= 0 and tabs:
		tabs.current_tab = i


func _build() -> void:
	var keep_tab := tabs.current_tab if tabs else 0
	for c in _panel.get_children():
		c.queue_free()
	_grids.clear()
	var column := VBoxContainer.new()
	_panel.add_child(column)
	var head := HBoxContainer.new()
	column.add_child(head)
	var title := Label.new()
	title.text = tr("All commands")
	title.add_theme_color_override("font_color", DialogStyle.HEADER)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	var close_button := PromptDialogBase.make_button(tr("Close"))
	close_button.focus_mode = Control.FOCUS_NONE
	close_button.pressed.connect(close)
	head.add_child(close_button)
	tabs = TabContainer.new()
	tabs.size_flags_vertical = Control.SIZE_EXPAND_FILL
	tabs.focus_mode = Control.FOCUS_NONE
	tabs.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	column.add_child(tabs)
	var catalogue := CommandCatalogue.new()
	var all := catalogue.entries()
	for group in CommandCatalogue.GROUPS:
		var scroll := ScrollContainer.new()
		scroll.name = group
		scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		tabs.add_child(scroll)
		tabs.set_tab_title(tabs.get_tab_count() - 1, catalogue.group_label(group))
		var grid := GridContainer.new()
		grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		scroll.add_child(grid)
		_grids.append(grid)
		for e in all:
			if e["group"] == group:
				var b := CommandButton.new().setup(e, BUTTON_SIZE)
				b.pressed.connect(_choose.bind(str(e["id"])))
				grid.add_child(b)
	tabs.current_tab = clampi(keep_tab, 0, CommandCatalogue.GROUPS.size() - 1)
	_built_for = TranslationServer.get_locale()
	_fit()


func _fit() -> void:
	if _panel == null:
		return
	var vp := get_viewport_rect().size
	var s := Vector2(minf(MAX_SIZE.x, vp.x - 24.0), minf(MAX_SIZE.y, vp.y - 24.0))
	_panel.size = s
	_panel.position = (vp - s) / 2.0
	var columns := maxi(1, int((s.x - 40.0) / (BUTTON_SIZE.x + 8.0)))
	for g in _grids:
		g.columns = columns


func _choose(id: String) -> void:
	close()
	chosen.emit(id)


## A tap outside the panel closes it.
func _gui_input(event: InputEvent) -> void:
	var mb := event as InputEventMouseButton
	if mb and mb.pressed and not _panel.get_global_rect().has_point(mb.global_position):
		accept_event()
		close()


func _input(event: InputEvent) -> void:
	var k := event as InputEventKey
	if visible and k and k.pressed and k.keycode == KEY_ESCAPE:
		get_viewport().set_input_as_handled()
		close()
