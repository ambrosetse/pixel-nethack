## The main game scene: drives a NetHackSession, draws its map, follows the
## hero with the camera, and turns taps, buttons and keys into NetHack
## commands. Buttons give the commands of CommandCatalogue; a command that
## needs a map position (travel, jump, farlook...) takes it from the next tap
## on the map, and a prefix that needs a direction (fight, run...) asks for it
## with a DirectionDialog.
##
## While the `Dialogs` CanvasLayer has no children, this script answers
## prompts (menus, yes/no, directions, text entry, text windows) itself, the
## cautious way, and says so in the message log. With a child there, it leaves
## them to whatever that child connected to `session`'s request signals.
extends Node

## A command was sent: `kind` is move, travel, look, farlook, pick (a map
## position for the command NetHack is running), item, key, or the
## CommandCatalogue id of a button; `keys` is what NetHack received ("" for
## a click).
signal command_sent(kind: String, keys: String, cell: Vector2i)
## The game thread finished.
signal game_finished(game_over: bool, saved: bool)

## Passed to NetHackSession.start_game(); see docs/ARCHITECTURE.md.
@export var start_options := {
	"role": "random", "race": "random", "gender": "random", "alignment": "random",
}
## Start a game as soon as the scene is ready.
@export var autostart := true

## NetHack options added to every game: `time` and `showexp` for the status
## bar, and no tips, because the tips describe keyboard controls, and the
## getpos tip would open in the middle of a tap-travel or long press and
## swallow its click.
const HUD_OPTIONS := ["time", "showexp", "!tips"]
## Nodes in this group are asked to close what they show, by
## `close_overlay()`, before the Android back button opens the game menu.
const OVERLAY_GROUP := "closes_on_back"
const DEFAULT_PLAYGROUND := "user://nethack"

const DIRECTION_KEYS := {
	Vector2i(-1, 0): "h", Vector2i(1, 0): "l", Vector2i(0, -1): "k", Vector2i(0, 1): "j",
	Vector2i(-1, -1): "y", Vector2i(1, -1): "u", Vector2i(-1, 1): "b", Vector2i(1, 1): "n",
}
## Instruction lines NetHack prints when a map position is picked. A tap or
## long press answers them with a click, so they are not logged.
const GETPOS_PREFIXES := [
	"Where do you want to travel to?", "(For instructions type a ", "Move cursor to ",
	"Please move the cursor to ", "Pick ",
]
const ARROW_KEYS := {
	KEY_LEFT: "h", KEY_RIGHT: "l", KEY_UP: "k", KEY_DOWN: "j",
	KEY_HOME: "y", KEY_PAGEUP: "u", KEY_END: "b", KEY_PAGEDOWN: "n",
	KEY_KP_4: "h", KEY_KP_6: "l", KEY_KP_8: "k", KEY_KP_2: "j",
	KEY_KP_7: "y", KEY_KP_9: "u", KEY_KP_1: "b", KEY_KP_3: "n", KEY_KP_5: ".",
}

@onready var session: NetHackSession = $Session
@onready var map_view: MapView = $World/Map
@onready var camera: FollowCamera = $World/Camera
@onready var hud: Hud = $Hud/Root
@onready var dialogs: CanvasLayer = $Dialogs

## NetHack is waiting for a command (not a prompt), so map taps may act.
var awaiting_command := false
## NetHack is picking a map position for a command; the next tap gives it.
var picking_position := false
var _position_next := false
var catalogue := CommandCatalogue.new()
var _local_dialog: PromptDialogBase
## The Equipment view while it is open.
var equipment: EquipmentDialog
var _player_name := ""
var _playground := DEFAULT_PLAYGROUND
var _snap_camera := true
var _picking_by_touch := false
## Animates the map from what the session reports; it never sends input.
var animator: MapAnimator
## The hero's equipment and the hero composed from it (map, portrait and
## the Equipment view).
var paperdoll := Paperdoll.new()
## Animates the map's features (fountains, water, lava...) from what it draws.
var terrain: TerrainAnimator
## The branch and depth NetHack last reported, which name the level for
## the map's tile variants.
var _level_fields := {"dungeon": "", "depth": ""}


func _ready() -> void:
	RenderingServer.set_default_clear_color(Color.BLACK)
	session.map_glyph.connect(_on_map_glyph)
	session.map_cleared.connect(_on_map_cleared)
	session.player_moved.connect(_on_player_moved)
	# An engine built before these signals draws nothing under creatures
	# and the steed alone while riding.
	if session.has_signal("map_under"):
		session.connect("map_under", _on_map_under)
	if session.has_signal("hero_changed"):
		session.connect("hero_changed", _on_hero_changed)
	session.status_changed.connect(_on_status_changed)
	session.conditions_changed.connect(hud.status_bar.set_conditions)
	session.status_flushed.connect(hud.status_bar.refresh)
	session.message.connect(_on_message)
	session.inventory_changed.connect(hud.quick_bar.set_inventory)
	session.inventory_changed.connect(paperdoll.set_inventory)
	session.position_requested.connect(func(): _position_next = true)
	session.input_requested.connect(_on_input_requested)
	session.prompt_requested.connect(_on_prompt)
	session.direction_requested.connect(_on_direction)
	session.text_requested.connect(_on_text)
	session.menu_requested.connect(_on_menu)
	session.text_window_requested.connect(_on_text_window)
	session.game_ended.connect(_on_game_ended)

	hud.quick_bar.map_view = map_view
	hud.status_bar.map_view = map_view
	hud.status_bar.paperdoll = paperdoll
	hud.quick_bar.use_requested.connect(func(keys): _send("item", keys))
	hud.command_pressed.connect(run_command)
	hud.status_bar.hunger_pressed.connect(show_hunger_help)
	hud.pick_cancelled.connect(cancel_pick)
	hud.map_area_changed.connect(_update_view_shift.call_deferred)
	command_sent.connect(func(_k, _keys, _c): hud.close_panel())
	add_to_group(OVERLAY_GROUP)
	hud.map_touch.tapped.connect(func(p): tap_cell(screen_to_cell(p)))
	hud.map_touch.long_pressed.connect(func(p): farlook_cell(screen_to_cell(p)))
	hud.map_touch.dragged.connect(camera.pan_by)
	hud.map_touch.zoomed.connect(camera.zoom_by)
	terrain = TerrainAnimator.new()
	terrain.name = "Terrain"
	map_view.add_child(terrain)
	terrain.setup(map_view)
	animator = MapAnimator.new()
	animator.name = "Animator"
	map_view.add_child(animator)
	animator.attach(session, camera)
	animator.paperdoll = paperdoll
	paperdoll.changed.connect(animator.note_outfit)
	paperdoll.changed.connect(hud.status_bar.show_hero.call_deferred)
	command_sent.connect(animator.note_command)
	camera.fit_to_screen(map_view.tile_size)
	camera.follow(map_view.cell_center(Vector2i(40, 10)), true)
	map_view.tile_size_changed.connect(_on_tile_size_changed)
	_update_view_shift.call_deferred()
	if autostart:
		start(start_options)


func start(options: Dictionary) -> bool:
	var opts := options.duplicate(true)
	var extra: Array = opts.get("options", [])
	opts["options"] = extra + HUD_OPTIONS
	_player_name = str(opts.get("name", ""))
	_playground = str(opts.get("playground", DEFAULT_PLAYGROUND))
	if _player_name != "":
		_load_quick_slots()
	_snap_camera = true
	awaiting_command = false
	return session.start_game(opts)


func _load_quick_slots() -> void:
	var safe := _player_name.validate_filename()
	hud.quick_bar.load_for(_playground.path_join("quickbar-%s.json" % safe))


## NetHack waits for a key: a command, or (after position_requested) a
## map position for the command it is running.
func _on_input_requested() -> void:
	if _position_next:
		_start_pick()
	else:
		_end_pick()
	_position_next = false
	awaiting_command = not picking_position
	_picking_by_touch = false


func _on_message(text: String, _attr: int) -> void:
	if _picking_by_touch and is_getpos_instruction(text):
		return
	# NetHack's keyboard help for picking a position: a tap does it here.
	if text.begins_with(GETPOS_PREFIXES[1]):
		return
	hud.message_log.add_message(GameText.t(text))


static func is_getpos_instruction(text: String) -> bool:
	for prefix in GETPOS_PREFIXES:
		if text.begins_with(prefix):
			return true
	return false


# --- map and status ------------------------------------------------------------

func _on_map_glyph(x: int, y: int, _glyph: int, tile: int, _ch: int, _color: int,
		_flags: int, _bg_glyph: int, bg_tile: int) -> void:
	map_view.set_glyph(x, y, tile, bg_tile)
	terrain.note_cell(Vector2i(x, y))
	if Vector2i(x, y) == map_view.hero_cell():
		hud.status_bar.show_hero.call_deferred()


func _on_map_under(x: int, y: int, _glyph: int, tile: int) -> void:
	map_view.set_under(x, y, tile)


func _on_hero_changed(_glyph: int, tile: int, _steed_glyph: int, steed_tile: int) -> void:
	map_view.set_rider(tile, steed_tile)
	animator.note_rider()
	hud.status_bar.show_hero.call_deferred()


func _on_map_cleared() -> void:
	map_view.clear_map()
	terrain.note_cleared()
	_snap_camera = true


## Keep the hero in the middle of the map the HUD leaves open.
func _update_view_shift() -> void:
	if not is_inside_tree():
		return
	var area := hud.map_area()
	camera.set_view_shift(area.get_center() - get_viewport().get_visible_rect().size / 2.0)


func _on_player_moved(x: int, y: int) -> void:
	map_view.set_hero(x, y)
	hud.status_bar.show_hero.call_deferred()
	camera.follow(map_view.cell_center(Vector2i(x, y)), _snap_camera)
	_snap_camera = false


## A tileset of another tile size: tiles stay the same size on screen and
## the hero stays in the middle (or the point the camera was on, before
## the hero is on the map).
func _on_tile_size_changed(old_size: int, new_size: int) -> void:
	camera.set_tile_size(new_size)
	var hero := map_view.hero_cell()
	var at := map_view.cell_center(hero) if hero.x >= 0 \
			else camera.position * float(new_size) / old_size
	camera.follow(at, true)


func _on_status_changed(field: String, value: String, _color: int, percent: int) -> void:
	hud.status_bar.set_field(field, value, percent)
	if _level_fields.has(field):
		_level_fields[field] = value
		map_view.set_level("%s/%s" % [_level_fields["dungeon"], _level_fields["depth"]])
	if field == "title" and _player_name == "" and value.contains(" the "):
		_player_name = value.get_slice(" the ", 0).strip_edges()
		_load_quick_slots()


# --- commands ------------------------------------------------------------------

func screen_to_cell(screen_pos: Vector2) -> Vector2i:
	var world := get_viewport().get_canvas_transform().affine_inverse() * screen_pos
	return map_view.world_to_cell(world)


## Tap on the map: one step to an adjacent square, travel to a farther one,
## look here on the hero's own square.
func tap_cell(cell: Vector2i) -> void:
	if picking_position:
		pick_cell(cell)
		return
	if cell.x < 0 or not awaiting_command:
		return
	var hero := map_view.hero_cell()
	var d := cell - hero
	if hero.x < 0:
		return
	if d == Vector2i.ZERO:
		_send("look", ":", cell)
	elif absi(d.x) <= 1 and absi(d.y) <= 1:
		_send("move", DIRECTION_KEYS[d], cell)
	else:
		awaiting_command = false
		_picking_by_touch = true
		session.send_key("_".unicode_at(0))
		session.send_click(cell.x, cell.y, 1)
		command_sent.emit("travel", "_", cell)


## Long press on the map: NetHack's farlook (;) on that square.
func farlook_cell(cell: Vector2i) -> void:
	if picking_position:
		pick_cell(cell)
		return
	if cell.x < 0 or not awaiting_command:
		return
	awaiting_command = false
	_picking_by_touch = true
	session.send_key(";".unicode_at(0))
	session.send_click(cell.x, cell.y, 1)
	command_sent.emit("farlook", ";", cell)


## The position NetHack is picking: a click on that square.
func pick_cell(cell: Vector2i) -> void:
	if cell.x < 0 or not picking_position or not session.is_running():
		return
	_end_pick()
	session.send_click(cell.x, cell.y, 1)
	command_sent.emit("pick", "", cell)


## Give up picking a position: Esc, as on a terminal.
func cancel_pick() -> void:
	if not picking_position:
		return
	_end_pick()
	session.send_key(27)


func _start_pick() -> void:
	picking_position = true
	awaiting_command = false
	hud.close_panel()
	hud.show_pick_banner(true)


func _end_pick() -> void:
	picking_position = false
	hud.show_pick_banner(false)


## Run the button command `id` from CommandCatalogue; only while NetHack
## waits for a command.
func run_command(id: String) -> void:
	var e := catalogue.find(id)
	if e.is_empty():
		return
	if e["kind"] == "local":
		if id == "log":
			hud.message_log.toggle_log()
		elif id == "seearmor":
			open_equipment()
		return
	if not awaiting_command or not session.is_running() or is_instance_valid(_local_dialog):
		return
	match e["kind"]:
		"keys":
			_send(id, e["keys"])
		"ext":
			awaiting_command = false
			session.send_extended_command(e["ext"])
			command_sent.emit(id, "#" + str(e["ext"]), Vector2i(-1, -1))
		"dir":
			_ask_direction(e)


## A prefix command NetHack follows with a direction key: ask for the
## direction here, then send both.
func _ask_direction(e: Dictionary) -> void:
	if is_instance_valid(_local_dialog) and not _local_dialog.is_finished():
		return
	hud.close_panel()
	_local_dialog = DirectionDialog.new().setup(LocalAnswer.new(_send_direction.bind(e)),
			"In what direction?")
	_local_dialog.name = "CommandDirection"
	dialogs.add_child(_local_dialog)


## The hunger indicator was tapped: what its state means, with Eat and Close.
func show_hunger_help() -> void:
	if is_instance_valid(_local_dialog) and not _local_dialog.is_finished():
		return
	hud.close_panel()
	var dialog := HungerDialog.new().setup(hud.status_bar, awaiting_command and session.is_running())
	dialog.name = "HungerHelp"
	dialog.eat_chosen.connect(func():
		_local_dialog = null
		run_command("eat"))
	_local_dialog = dialog
	dialogs.add_child(dialog)


func _send_direction(d: Vector3i, e: Dictionary) -> void:
	_local_dialog = null
	var key := "."
	if d.z < 0:
		key = "<"
	elif d.z > 0:
		key = ">"
	elif d.x != 0 or d.y != 0:
		key = DIRECTION_KEYS[Vector2i(d.x, d.y)]
	var hero := map_view.hero_cell()
	var cell := hero + Vector2i(d.x, d.y) if hero.x >= 0 and d.z == 0 else Vector2i(-1, -1)
	_send(str(e["id"]), str(e["keys"]) + key, cell)


## Open the Equipment view over the game. It sends NetHack nothing, so the
## game waits underneath as it was.
func open_equipment() -> void:
	if is_instance_valid(equipment) and not equipment.is_finished():
		return
	hud.close_panel()
	var tile := map_view.hero_tile()
	equipment = EquipmentDialog.new().setup(paperdoll, map_view.tileset, tile)
	equipment.name = "Equipment"
	dialogs.add_child(equipment)


## Close what this scene shows over the map (the Equipment view, a direction
## asked here, the command panel, a position pick); false when there was
## nothing.
func close_overlay() -> bool:
	if is_instance_valid(equipment) and not equipment.is_finished():
		equipment.cancel()
		equipment = null
		return true
	if is_instance_valid(_local_dialog) and not _local_dialog.is_finished():
		_local_dialog.cancel()
		_local_dialog = null
		return true
	if hud.is_panel_open():
		hud.close_panel()
		return true
	if picking_position:
		cancel_pick()
		return true
	return false


func _send(kind: String, keys: String, cell := Vector2i(-1, -1)) -> void:
	if not awaiting_command or not session.is_running():
		return
	awaiting_command = false
	session.send_keys(keys)
	command_sent.emit(kind, keys, cell)


## Desktop keyboard: keys go straight to NetHack (vi-keys as typed; arrows,
## numpad and Home/End/PgUp/PgDn become vi-keys, Shift runs).
func _unhandled_key_input(event: InputEvent) -> void:
	var k := event as InputEventKey
	if k == null or not k.pressed or not session.is_running():
		return
	var code := key_code_for(k)
	if code > 0:
		awaiting_command = false
		session.send_key(code)
		command_sent.emit("key", char(code), Vector2i(-1, -1))
		get_viewport().set_input_as_handled()


## The NetHack key for a Godot key event, or 0 when it has none.
static func key_code_for(k: InputEventKey) -> int:
	var kc := k.keycode
	if ARROW_KEYS.has(kc):
		var s: String = ARROW_KEYS[kc]
		return (s.to_upper() if k.shift_pressed else s).unicode_at(0)
	match kc:
		KEY_ESCAPE:
			return 27
		KEY_ENTER, KEY_KP_ENTER:
			return 13
		KEY_BACKSPACE:
			return 8
		KEY_TAB:
			return 9
	var u := k.unicode
	var printable := u >= 32 and u <= 126
	# AltGr arrives as Ctrl+Alt, and macOS Option composes characters such as
	# `[`; either way the typed character is what the player meant.
	if printable and k.alt_pressed and (k.ctrl_pressed or _is_composed(k)):
		return u
	if k.ctrl_pressed and kc >= KEY_A and kc <= KEY_Z:
		return kc - KEY_A + 1
	if not printable:
		return 0
	if k.alt_pressed:
		return 0x80 | u
	return u


## The modifiers produced a character other than the one on the key, ignoring
## case, as Option does on macOS.
static func _is_composed(k: InputEventKey) -> bool:
	if k.key_label <= 0 or k.key_label > 126:
		return false
	return char(k.unicode).to_upper() != char(k.key_label).to_upper()


# --- prompts: answered here while Dialogs has no children ----------------------

func _has_dialog_host() -> bool:
	return dialogs.get_child_count() > 0


func _on_prompt(query: String, choices: String, default_key: int, request_id: int) -> void:
	awaiting_command = false
	if _has_dialog_host():
		return
	var answer := default_key
	if answer == 0:
		answer = "n".unicode_at(0) if choices.contains("n") else 27
	hud.message_log.add_message("%s [%s] -> %s" % [query, choices, char(answer) if answer != 27 else "ESC"])
	session.answer_prompt(answer, request_id)


func _on_direction(query: String, request_id: int) -> void:
	awaiting_command = false
	if _has_dialog_host():
		return
	hud.message_log.add_message(query + " " + tr("(cancelled: no direction dialog yet)"))
	session.answer_prompt(27, request_id)


func _on_text(prompt: String, _kind: String, request_id: int) -> void:
	awaiting_command = false
	if _has_dialog_host():
		return
	hud.message_log.add_message(prompt + " " + tr("(cancelled: no text dialog yet)"))
	session.cancel_text(request_id)


func _on_menu(_window: int, prompt: String, how: int, items: Array, request_id: int) -> void:
	awaiting_command = false
	if _has_dialog_host():
		return
	if how == 0:
		for item in items:
			hud.message_log.add_message(str(item.get("text", "")))
	else:
		hud.message_log.add_message(prompt + " " + tr("(cancelled: no menu dialog yet)"))
	session.cancel_menu(request_id)


func _on_text_window(_window: int, lines: PackedStringArray, request_id: int) -> void:
	awaiting_command = false
	if _has_dialog_host():
		return
	for line in lines:
		hud.message_log.add_message(line)
	session.dismiss_text_window(request_id)


func _on_game_ended(_status: int, game_over: bool, saved: bool) -> void:
	awaiting_command = false
	_end_pick()
	if is_instance_valid(_local_dialog):
		_local_dialog.dismiss()
	_local_dialog = null
	if is_instance_valid(equipment):
		equipment.dismiss()
	equipment = null
	hud.close_panel()
	if game_over:
		hud.quick_bar.forget_game()
	game_finished.emit(game_over, saved)


## Stands in for the session under a DirectionDialog opened here: the
## direction goes to `on_choice` instead of answering a NetHack request.
class LocalAnswer extends RefCounted:
	var _on_choice: Callable

	func _init(on_choice: Callable) -> void:
		_on_choice = on_choice

	func choose_direction(dx: int, dy: int, dz := 0, _request_id := -1) -> bool:
		_on_choice.call(Vector3i(dx, dy, dz))
		return true

	## Esc or Cancel: nothing is sent.
	func answer_prompt(_key: int, _request_id := -1) -> bool:
		return true
