## Autoload `PromptRouter`: opens the dialog for each request a NetHackSession
## makes, and keeps the game saved across app suspends and closes.
##
## Any NetHackSession that enters the tree is attached automatically. Dialogs
## go under a sibling CanvasLayer named `Dialogs` when the session's scene has
## one, otherwise under the router's own layer.
##
## One request, one dialog: NetHack's thread blocks on each request until it
## is answered, so at most one is open. Each dialog answers with its request's
## id, and closes when the bridge reports that id closed (`request_closed`):
## a queued key can answer a request before the player does. A new request,
## `input_requested` or `game_ended` also closes anything still open.
##
## Lifecycle: `launch()` opens the game scene and starts a game. When a phone
## or tablet pauses the app (or it loses focus there), the game is saved with
## NetHack's hangup save and restored when the app comes back; if the OS
## kills the app meanwhile, the title screen offers Continue. A window close
## saves before quitting. "Save and quit" in the game menu sends NetHack's own
## save command.
extends Node

## A dialog opened for a request; `kind` is menu, question, direction, text or
## text_window.
signal dialog_opened(kind: String, dialog: Control)
## The game thread finished (not counting a save for an app suspend).
signal game_finished(game_over: bool, saved: bool)
## A game could not start; `message` is what the title screen shows.
signal start_failed(message: String)

const GAME_SCENES := ["res://scenes/game/game.tscn", "res://scenes/game.tscn"]
const TITLE_SCENE := "res://scenes/title/title.tscn"
const CHARACTER_KEYS := ["role", "race", "gender", "alignment"]
## How long a suspend or close waits for NetHack to finish writing the save.
const SAVE_WAIT_MS := 5000
const WEB_SYNC_FILE := "user://.web_sync"
## Shown when a game cannot start. On a phone the usual cause is a game
## already played in this run of the app, whose engine the system keeps
## loaded.
const START_FAILED_MESSAGE := "The game could not start. Close and reopen the app to play again."

var session: NetHackSession
## The open dialog for the current request, or null.
var current: PromptDialogBase
## The latest inventory, used to name the letters a "which object?" offers.
var inventory: Array = []
## Return to the title screen when a game ends.
var return_to_title := true
## Options of the game being played, used to restore it after a suspend.
var game_options := {}

var _host: Control
var _own_layer: CanvasLayer
var _menu_button: Button
var _game_menu: GameMenuDialog
var _settings: Control
var _awaiting_command := false
var _position_next := false
var _starter: Callable
var _suspended := false
var _ended_while_suspended := false
var _resume_wanted := false
var _quitting := false
var _start_error := ""


func _ready() -> void:
	Language.apply(Language.current())
	get_tree().auto_accept_quit = false
	get_tree().quit_on_go_back = false
	get_tree().node_added.connect(_on_node_added)


func _on_node_added(node: Node) -> void:
	if node is NetHackSession and session == null:
		if node.is_node_ready():
			attach.call_deferred(node)
		else:
			node.ready.connect(_attach_if_free.bind(node), CONNECT_ONE_SHOT)


func _attach_if_free(node: NetHackSession) -> void:
	if session == null and is_instance_valid(node):
		attach(node)


## Route `s`'s requests to dialogs. `layer` overrides where dialogs go.
func attach(s: NetHackSession, layer: CanvasLayer = null) -> void:
	if session == s:
		return
	detach()
	session = s
	inventory = []
	if layer == null and s.get_parent():
		layer = s.get_parent().get_node_or_null("Dialogs") as CanvasLayer
	if layer == null:
		if _own_layer == null:
			_own_layer = CanvasLayer.new()
			_own_layer.layer = 50
			add_child(_own_layer)
		layer = _own_layer
	_host = Control.new()
	_host.name = "PromptDialogs"
	_host.set_anchors_preset(Control.PRESET_FULL_RECT)
	_host.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(_host)
	_add_menu_button()
	s.prompt_requested.connect(_on_prompt)
	s.direction_requested.connect(_on_direction)
	s.text_requested.connect(_on_text)
	s.menu_requested.connect(_on_menu)
	s.text_window_requested.connect(_on_text_window)
	s.request_closed.connect(_on_request_closed)
	s.position_requested.connect(_on_position)
	s.input_requested.connect(_on_input)
	s.inventory_changed.connect(_on_inventory)
	s.game_ended.connect(_on_game_ended)
	s.tree_exiting.connect(detach, CONNECT_ONE_SHOT)


func detach() -> void:
	if session == null:
		return
	for sig in ["prompt_requested", "direction_requested", "text_requested", "menu_requested",
			"text_window_requested", "request_closed", "position_requested", "input_requested",
			"inventory_changed", "game_ended"]:
		for c in session.get_signal_connection_list(sig):
			if c.callable.get_object() == self:
				session.disconnect(sig, c.callable)
	if session.tree_exiting.is_connected(detach):
		session.tree_exiting.disconnect(detach)
	session = null
	current = null
	_game_menu = null
	if is_instance_valid(_host):
		_host.queue_free()
	_host = null


func is_dialog_open() -> bool:
	return is_instance_valid(current) and not current.is_finished()


# --- requests -> dialogs ------------------------------------------------------------

func _open(kind: String, dialog: PromptDialogBase, request_id: int) -> void:
	_close_stale()
	_awaiting_command = false
	dialog.request_id = request_id
	current = dialog
	_host.add_child(dialog)
	dialog_opened.emit(kind, dialog)


func _close_stale() -> void:
	if is_instance_valid(current) and not current.is_finished():
		current.dismiss()
	current = null
	if is_instance_valid(_game_menu) and not _game_menu.is_finished():
		_game_menu.dismiss()
	_game_menu = null


func _on_prompt(query: String, choices: String, default_key: int, request_id: int) -> void:
	_open("question", QuestionDialog.new().setup(session, query, choices, default_key, inventory),
			request_id)


func _on_direction(query: String, request_id: int) -> void:
	_open("direction", DirectionDialog.new().setup(session, query), request_id)


func _on_text(prompt: String, kind: String, request_id: int) -> void:
	_open("text", TextEntryDialog.new().setup(session, prompt, kind), request_id)


func _on_menu(window: int, prompt: String, how: int, items: Array, request_id: int) -> void:
	_open("menu", MenuDialog.new().setup(session, window, prompt, how, items), request_id)


func _on_text_window(window: int, lines: PackedStringArray, request_id: int) -> void:
	_open("text_window", TextWindowDialog.new().setup(session, window, lines), request_id)


func _on_request_closed(request_id: int) -> void:
	if is_instance_valid(current) and current.request_id == request_id:
		if not current.is_finished():
			current.dismiss()
		current = null


## NetHack's next key is a map position, not a command: the game menu waits.
func _on_position() -> void:
	_position_next = true


func _on_input() -> void:
	_close_stale()
	_awaiting_command = not _position_next
	_position_next = false


func _on_inventory(items: Array) -> void:
	inventory = items


# --- game menu ------------------------------------------------------------------

func _add_menu_button() -> void:
	_menu_button = Button.new()
	_menu_button.text = tr("Menu")
	_menu_button.tooltip_text = tr("Game menu")
	_menu_button.theme = DialogStyle.theme()
	_menu_button.focus_mode = Control.FOCUS_NONE
	_menu_button.custom_minimum_size = Vector2(88, 56)
	_menu_button.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_menu_button.offset_left = -96
	_menu_button.offset_top = 8
	_menu_button.offset_right = -8
	_menu_button.offset_bottom = 64
	_menu_button.pressed.connect(open_game_menu)
	_host.add_child(_menu_button)


## Open the game menu; only while NetHack waits for a command.
func open_game_menu() -> void:
	if session == null or not _awaiting_command or is_dialog_open() or is_instance_valid(_game_menu) \
			or is_instance_valid(_settings):
		return
	_game_menu = GameMenuDialog.new().setup()
	_game_menu.chosen.connect(_on_game_menu_choice)
	_host.add_child(_game_menu)


func _on_game_menu_choice(command: String) -> void:
	_game_menu = null
	if command == GameMenuDialog.SETTINGS:
		open_settings()
		return
	if command == GameMenuDialog.EQUIPMENT:
		var game := session.get_parent() if session else null
		if game and game.has_method("open_equipment"):
			game.open_equipment()
		return
	if session and _awaiting_command and session.is_running():
		_awaiting_command = false
		session.send_keys(command)


## The Settings view over the game; the game waits underneath.
func open_settings() -> void:
	if _host == null or is_instance_valid(_settings):
		return
	_settings = load("res://scenes/settings/settings.tscn").instantiate()
	_host.add_child(_settings)


# --- starting games ---------------------------------------------------------------

## Open the game scene and start a game with `options` (see NetHackSession's
## start_game). Character keys left out are asked by NetHack's own menus.
## `language` defaults to the chosen language; the game's text and data
## files stay in it until the game ends.
func launch(options: Dictionary) -> void:
	game_options = options.duplicate(true)
	if not game_options.has("language"):
		game_options["language"] = Language.current()
	GameText.language = game_options["language"]
	var root := _instantiate_game_scene()
	var tree := get_tree()
	# A game scene with `start_options` and `autostart` would start its own
	# game with them when ready, through its `start()` so it can add what it
	# needs; it gets the same options here.
	var self_starting: bool = "start_options" in root and root.get("autostart") == true
	if "start_options" in root:
		var merged: Dictionary = root.start_options.duplicate(true)
		for k in CHARACTER_KEYS:
			merged.erase(k)
		merged.merge(game_options, true)
		root.start_options = merged
	_starter = root.start if root.has_method("start") else _find_session(root).start_game
	# Started here rather than by the scene, so a failed start is seen.
	var start_with: Dictionary = game_options
	if self_starting:
		root.set("autostart", false)
		start_with = root.start_options
	var old := tree.current_scene
	tree.root.add_child(root)
	tree.current_scene = root
	if old:
		old.queue_free()
	if not _starter.call(start_with):
		_on_start_failed()


func _instantiate_game_scene() -> Node:
	for path in GAME_SCENES:
		if ResourceLoader.exists(path):
			return (load(path) as PackedScene).instantiate()
	# No game scene yet: a bare one, so dialogs and saves still work.
	var root := Node.new()
	root.name = "Game"
	var s := NetHackSession.new()
	s.name = "Session"
	root.add_child(s)
	var layer := CanvasLayer.new()
	layer.name = "Dialogs"
	root.add_child(layer)
	return root


func _find_session(node: Node) -> NetHackSession:
	if node is NetHackSession:
		return node
	for c in node.get_children():
		var s := _find_session(c)
		if s:
			return s
	return null


func _restart() -> void:
	if not _suspended:
		return
	_suspended = false
	_ended_while_suspended = false
	_resume_wanted = false
	var ok := false
	if _starter.is_valid():
		ok = _starter.call(game_options)
	elif session:
		ok = session.start_game(game_options)
	if not ok:
		_on_start_failed()


## A game did not start: say so and go back to the title screen, rather than
## leave the player on a game scene with no game.
func _on_start_failed() -> void:
	_close_stale()
	_awaiting_command = false
	_suspended = false
	_start_error = tr(START_FAILED_MESSAGE)
	start_failed.emit(_start_error)
	if ResourceLoader.exists(TITLE_SCENE):
		get_tree().change_scene_to_file.call_deferred(TITLE_SCENE)


## The message for the last game that failed to start, once; "" if none.
func take_start_error() -> String:
	var message := _start_error
	_start_error = ""
	return message


# --- saving -----------------------------------------------------------------------

func _notification(what: int) -> void:
	var mobile := OS.has_feature("mobile")
	match what:
		NOTIFICATION_APPLICATION_PAUSED:
			suspend()
		NOTIFICATION_APPLICATION_FOCUS_OUT:
			if mobile:
				suspend()
		NOTIFICATION_APPLICATION_RESUMED:
			resume()
		NOTIFICATION_APPLICATION_FOCUS_IN:
			if mobile:
				resume()
		NOTIFICATION_WM_CLOSE_REQUEST:
			save_and_quit()
		NOTIFICATION_WM_GO_BACK_REQUEST:
			if session == null:
				if not SettingsView.close_open(get_tree()):
					get_tree().quit()
			elif is_dialog_open():
				current.cancel()
			elif _close_overlay():
				pass
			elif is_instance_valid(_settings):
				_settings.close_view()
			elif is_instance_valid(_game_menu):
				_game_menu.cancel()
			else:
				open_game_menu()


## Something the game scene shows over the map (the command panel, a
## direction it asked for itself) closes before the back button does more.
func _close_overlay() -> bool:
	for n in get_tree().get_nodes_in_group("closes_on_back"):
		if n.has_method("close_overlay") and n.close_overlay():
			return true
	return false


## Save the running game now (NetHack's hangup save) and restore it on
## `resume()`. Blocks until the save is written, because a paused app may be
## killed without further notice.
func suspend() -> void:
	if session == null or not session.is_running() or _suspended:
		return
	_suspended = true
	_ended_while_suspended = false
	_resume_wanted = false
	_close_stale()
	session.save_and_exit()
	_wait_for_thread()


func resume() -> void:
	if not _suspended:
		return
	_resume_wanted = true
	if _ended_while_suspended:
		_restart.call_deferred()


## Save and leave the app (window close, or Android's close request).
func save_and_quit() -> void:
	_quitting = true
	if session and session.is_running():
		_close_stale()
		session.save_and_exit()
		_wait_for_thread()
	get_tree().quit()


## On the web, user:// lives in memory and is copied to IndexedDB after Godot
## closes a file it wrote there. NetHack writes its save with C stdio, which
## Godot does not see: closing a file of Godot's own makes the save survive a
## page reload.
static func sync_web_storage() -> void:
	var f := FileAccess.open(WEB_SYNC_FILE, FileAccess.WRITE)
	if f:
		f.store_string(str(Time.get_unix_time_from_system()))
		f.close()


func _wait_for_thread() -> void:
	var start := Time.get_ticks_msec()
	while session.is_running() and Time.get_ticks_msec() - start < SAVE_WAIT_MS:
		OS.delay_msec(10)


func _on_game_ended(_status: int, game_over: bool, saved: bool) -> void:
	if OS.has_feature("web"):
		sync_web_storage()
	_close_stale()
	_awaiting_command = false
	if _quitting:
		return
	if _suspended and not game_over:
		_ended_while_suspended = true
		if _resume_wanted:
			_restart.call_deferred()
		return
	_suspended = false
	game_finished.emit(game_over, saved)
	if return_to_title and ResourceLoader.exists(TITLE_SCENE):
		get_tree().change_scene_to_file.call_deferred(TITLE_SCENE)
