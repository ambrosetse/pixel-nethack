## Quick-use slots, each holding an inventory letter. Tapping a
## slot uses the item with the command for its class. In assign mode, tapping
## a slot picks the item for it from the current inventory.
## Slots are saved per game: one file per character in the playground,
## removed when that game ends for good.
class_name QuickBar
extends HBoxContainer

signal use_requested(keys: String)

const SLOT_COUNT := 5

var slots: Array = ["", "", "", "", ""]
var inventory: Array = []
var save_path := ""
var map_view: MapView

var _buttons: Array[Button] = []
var _assign: Button
var _picker: PopupMenu
var _picking_slot := -1


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_to_group(Tilesets.GROUP)
	for i in SLOT_COUNT:
		var b := Button.new()
		b.custom_minimum_size = Vector2(56, 56)
		b.focus_mode = Control.FOCUS_NONE
		b.expand_icon = true
		b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		b.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
		b.pressed.connect(_on_slot_pressed.bind(i))
		add_child(b)
		_buttons.append(b)
	_assign = Button.new()
	_assign.text = tr("Set")
	_assign.toggle_mode = true
	_assign.focus_mode = Control.FOCUS_NONE
	_assign.custom_minimum_size = Vector2(56, 56)
	_assign.tooltip_text = tr("Assign items to quick slots")
	add_child(_assign)
	_picker = PopupMenu.new()
	_picker.id_pressed.connect(_on_picked)
	add_child(_picker)
	_refresh()


func is_assigning() -> bool:
	return _assign.button_pressed


func set_assigning(on: bool) -> void:
	_assign.button_pressed = on


func set_inventory(items: Array) -> void:
	inventory = items
	_refresh()


func item_for_letter(letter: String) -> Dictionary:
	for item in inventory:
		if str(item.get("letter", "")) == letter:
			return item
	return {}


func assign(slot: int, letter: String) -> void:
	slots[slot] = letter
	_save()
	_refresh()


## The keys a slot sends, or "" when it is empty or has no quick use.
func keys_for_slot(slot: int) -> String:
	var letter: String = slots[slot]
	if letter == "":
		return ""
	var item := item_for_letter(letter)
	if item.is_empty():
		return ""
	var cmd := ItemCommands.command_for(item)
	return "" if cmd == "" else cmd + letter


func _on_slot_pressed(slot: int) -> void:
	if is_assigning():
		_open_picker(slot)
		return
	var keys := keys_for_slot(slot)
	if keys != "":
		use_requested.emit(keys)


func _open_picker(slot: int) -> void:
	_picking_slot = slot
	_picker.clear()
	_picker.add_item(tr("(empty slot)"), 0)
	for item in inventory:
		var letter := str(item.get("letter", ""))
		if letter != "" and ItemCommands.command_for(item) != "":
			_picker.add_item("%s - %s" % [letter, GameText.t(str(item.get("text", "")))],
					letter.unicode_at(0))
	var b := _buttons[slot]
	_picker.popup(Rect2i(Vector2i(b.global_position) + Vector2i(0, -8), Vector2i.ZERO))


func _on_picked(id: int) -> void:
	if _picking_slot < 0:
		return
	assign(_picking_slot, "" if id == 0 else char(id))
	_picking_slot = -1
	set_assigning(false)


## Called by Tilesets.select(): redraw the icons in the new tileset.
func apply_tileset(_tileset: MapTileset) -> void:
	_refresh.call_deferred()


func _refresh() -> void:
	for i in _buttons.size():
		var b := _buttons[i]
		var letter: String = slots[i]
		var item := item_for_letter(letter) if letter != "" else {}
		b.text = letter
		b.icon = map_view.tile_texture(int(item.get("tile", -1))) if map_view and not item.is_empty() else null
		b.tooltip_text = GameText.t(str(item.get("text", ""))) if not item.is_empty() else tr("Empty slot")
		b.modulate = Color(1, 1, 1, 1 if not item.is_empty() or letter == "" else 0.4)


# --- persistence -------------------------------------------------------------

func load_for(path: String) -> void:
	save_path = path
	slots = ["", "", "", "", ""]
	if FileAccess.file_exists(path):
		var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
		if data is Array:
			for i in mini(SLOT_COUNT, data.size()):
				slots[i] = str(data[i])
	_refresh()


func forget_game() -> void:
	if save_path != "" and FileAccess.file_exists(save_path):
		DirAccess.remove_absolute(save_path)
	slots = ["", "", "", "", ""]
	_refresh()


func _save() -> void:
	if save_path == "":
		return
	DirAccess.make_dir_recursive_absolute(save_path.get_base_dir())
	var f := FileAccess.open(save_path, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(slots))
