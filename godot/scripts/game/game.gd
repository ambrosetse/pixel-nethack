## The main game scene: drives a NetHackSession, draws its map, follows the
## hero with the camera, and turns taps, buttons and keys into NetHack
## commands.
##
## Prompts (menus, yes/no, directions, text entry, text windows) are answered
## by a dialog host that a later layer adds under the `Dialogs` CanvasLayer
## and connects to `session`'s request signals. Until one is there, a stand-in
## answers each prompt the cautious way and says so in the message log.
extends Node

## A command was sent: `kind` is move, travel, look, farlook, search, rest,
## pickup, item or key; `keys` is what NetHack received ("" for a click).
signal command_sent(kind: String, keys: String, cell: Vector2i)
## The game thread finished.
signal game_finished(game_over: bool, saved: bool)

## Passed to NetHackSession.start_game(); see docs/ARCHITECTURE.md.
@export var start_options := {
	"role": "random", "race": "random", "gender": "random", "alignment": "random",
}
## Start a game as soon as the scene is ready.
@export var autostart := true

## NetHack options the HUD needs, added to every game.
const HUD_OPTIONS := ["time", "showexp"]
const DEFAULT_PLAYGROUND := "user://nethack"

const DIRECTION_KEYS := {
	Vector2i(-1, 0): "h", Vector2i(1, 0): "l", Vector2i(0, -1): "k", Vector2i(0, 1): "j",
	Vector2i(-1, -1): "y", Vector2i(1, -1): "u", Vector2i(-1, 1): "b", Vector2i(1, 1): "n",
}
const ACTION_KEYS := {"search": "s", "rest": "20.", "pickup": ","}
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
var _player_name := ""
var _playground := DEFAULT_PLAYGROUND
var _snap_camera := true


func _ready() -> void:
	RenderingServer.set_default_clear_color(Color.BLACK)
	session.map_glyph.connect(_on_map_glyph)
	session.map_cleared.connect(_on_map_cleared)
	session.player_moved.connect(_on_player_moved)
	session.status_changed.connect(_on_status_changed)
	session.conditions_changed.connect(hud.status_bar.set_conditions)
	session.status_flushed.connect(hud.status_bar.refresh)
	session.message.connect(func(text, _attr): hud.message_log.add_message(text))
	session.inventory_changed.connect(hud.quick_bar.set_inventory)
	session.input_requested.connect(func(): awaiting_command = true)
	session.prompt_requested.connect(_on_prompt)
	session.direction_requested.connect(_on_direction)
	session.text_requested.connect(_on_text)
	session.menu_requested.connect(_on_menu)
	session.text_window_requested.connect(_on_text_window)
	session.game_ended.connect(_on_game_ended)

	hud.quick_bar.map_view = map_view
	hud.quick_bar.use_requested.connect(func(keys): _send("item", keys))
	hud.action_pressed.connect(func(action): _send(action, ACTION_KEYS[action]))
	hud.map_touch.tapped.connect(func(p): tap_cell(screen_to_cell(p)))
	hud.map_touch.long_pressed.connect(func(p): farlook_cell(screen_to_cell(p)))
	hud.map_touch.dragged.connect(camera.pan_by)
	hud.map_touch.zoomed.connect(camera.zoom_by)
	camera.fit_to_screen(map_view.tile_size)
	camera.follow(map_view.cell_center(Vector2i(40, 10)), true)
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


# --- map and status ------------------------------------------------------------

func _on_map_glyph(x: int, y: int, _glyph: int, tile: int, _ch: int, _color: int,
		_flags: int, _bg_glyph: int, bg_tile: int) -> void:
	map_view.set_glyph(x, y, tile, bg_tile)


func _on_map_cleared() -> void:
	map_view.clear_map()
	_snap_camera = true


func _on_player_moved(x: int, y: int) -> void:
	map_view.set_hero(x, y)
	camera.follow(map_view.cell_center(Vector2i(x, y)), _snap_camera)
	_snap_camera = false


func _on_status_changed(field: String, value: String, _color: int, percent: int) -> void:
	hud.status_bar.set_field(field, value, percent)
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
		session.send_key("_".unicode_at(0))
		session.send_click(cell.x, cell.y, 1)
		command_sent.emit("travel", "_", cell)


## Long press on the map: NetHack's farlook (;) on that square.
func farlook_cell(cell: Vector2i) -> void:
	if cell.x < 0 or not awaiting_command:
		return
	awaiting_command = false
	session.send_key(";".unicode_at(0))
	session.send_click(cell.x, cell.y, 1)
	command_sent.emit("farlook", ";", cell)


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
	if k.ctrl_pressed and kc >= KEY_A and kc <= KEY_Z:
		return kc - KEY_A + 1
	var u := k.unicode
	if u <= 0 or u > 126:
		return 0
	if k.alt_pressed:
		return 0x80 | u
	return u


# --- prompts: stand-in until a dialog host is attached ---------------------------

func _has_dialog_host() -> bool:
	return dialogs.get_child_count() > 0


func _on_prompt(query: String, choices: String, default_key: int) -> void:
	awaiting_command = false
	if _has_dialog_host():
		return
	var answer := default_key
	if answer == 0:
		answer = "n".unicode_at(0) if choices.contains("n") else 27
	hud.message_log.add_message("%s [%s] -> %s" % [query, choices, char(answer) if answer != 27 else "ESC"])
	session.answer_prompt(answer)


func _on_direction(query: String) -> void:
	awaiting_command = false
	if _has_dialog_host():
		return
	hud.message_log.add_message(query + " (cancelled: no direction dialog yet)")
	session.answer_prompt(27)


func _on_text(prompt: String, _kind: String) -> void:
	awaiting_command = false
	if _has_dialog_host():
		return
	hud.message_log.add_message(prompt + " (cancelled: no text dialog yet)")
	session.cancel_text()


func _on_menu(_window: int, prompt: String, how: int, items: Array) -> void:
	awaiting_command = false
	if _has_dialog_host():
		return
	if how == 0:
		for item in items:
			hud.message_log.add_message(str(item.get("text", "")))
	else:
		hud.message_log.add_message(prompt + " (cancelled: no menu dialog yet)")
	session.cancel_menu()


func _on_text_window(_window: int, lines: PackedStringArray) -> void:
	awaiting_command = false
	if _has_dialog_host():
		return
	for line in lines:
		hud.message_log.add_message(line)
	session.dismiss_text_window()


func _on_game_ended(_status: int, game_over: bool, saved: bool) -> void:
	awaiting_command = false
	if game_over:
		hud.quick_bar.forget_game()
	game_finished.emit(game_over, saved)
