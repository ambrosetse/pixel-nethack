## The always-visible row of the most-used commands (CommandCatalogue.DOCK)
## and the More button that opens every command. Buttons shrink to keep the
## row on one line on a narrow screen.
class_name CommandDock
extends HBoxContainer

signal chosen(id: String)
signal more_pressed

const BUTTON_SIZE := Vector2(70, 64)
const MIN_BUTTON_WIDTH := 48.0
const SEPARATION := 6

var more_button: Button
var _buttons: Array[Button] = []


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	theme = DialogStyle.theme()
	add_theme_constant_override("separation", SEPARATION)
	_build()
	get_viewport().size_changed.connect(_fit)


func _notification(what: int) -> void:
	if what == NOTIFICATION_TRANSLATION_CHANGED and is_node_ready():
		_build.call_deferred()


func button(id: String) -> CommandButton:
	for b in _buttons:
		if b is CommandButton and b.entry["id"] == id:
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


func _fit() -> void:
	var width := get_viewport_rect().size.x - 24.0
	var count := _buttons.size()
	var w := clampf(floorf((width - SEPARATION * (count - 1)) / count), MIN_BUTTON_WIDTH, BUTTON_SIZE.x)
	for b in _buttons:
		b.custom_minimum_size = Vector2(w, BUTTON_SIZE.y)
