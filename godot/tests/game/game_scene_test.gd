## Headless test for the game scene (map, HUD and input).
##
##   godot --headless --path godot -s res://tests/game/game_scene_test.gd
##
## Starts the game scene with a fixed character, then checks that glyph
## updates reach the tile map, status updates reach the HUD, a tap on a far
## square sends NetHack's travel command, an adjacent tap moves, a long press
## runs farlook, the action buttons and quick-use bar send their commands, and
## keyboard keys map to vi-keys. Saves and exits 0 on pass.
extends SceneTree

const TIMEOUT_SEC := 60.0
const PLAYGROUND := "user://game_scene_test"

var game: Node
var session: NetHackSession
var steps: Array[Callable] = []
var elapsed := 0.0
var failures: PackedStringArray = []
var messages: PackedStringArray = []
var sent: Array = []
var last_glyph := {}
var status_seen := {}
## Set by input_requested, consumed by the next step.
var request_pending := false
var animations: PackedStringArray = []
var hero_before_step := Vector2i(-1, -1)


func _initialize() -> void:
	_remove_dir(PLAYGROUND)
	AnimationSettings.settings_path = PLAYGROUND.path_join("settings.cfg")
	AnimationSettings.set_mode("on")
	game = (load("res://scenes/game/game.tscn") as PackedScene).instantiate()
	game.autostart = false
	game.ready.connect(_begin)
	root.add_child(game)


func _begin() -> void:
	session = game.session
	# Under -s the PromptRouter autoload may miss the session entering the tree.
	var router := root.get_node_or_null("PromptRouter")
	if router != null:
		router.return_to_title = false
		if router.session != session:
			router.attach(session)
	session.map_glyph.connect(func(x, y, _g, tile, _c, _col, _f, _bg, _bt):
		if tile >= 0:
			last_glyph = {"cell": Vector2i(x, y), "tile": tile})
	session.status_changed.connect(func(field, value, _c, _p): status_seen[field] = value)
	session.message.connect(func(text, _a):
		messages.append(text)
		print("  [msg] ", text))
	game.command_sent.connect(func(kind, keys, cell):
		sent.append({"kind": kind, "keys": keys, "cell": cell})
		print("  > %s %s %s" % [kind, keys, cell]))
	game.animator.animation_started.connect(func(kind): animations.append(kind))
	session.input_requested.connect(_on_input)
	session.game_ended.connect(_on_game_ended)
	steps = [_check_map_and_status, _tap_far, _tap_adjacent, _long_press, _buttons,
			_quick_bar, _save]
	var ok: bool = game.start({
		"playground": PLAYGROUND,
		"name": "Scenetest",
		"role": "Valkyrie",
		"race": "human",
		"gender": "female",
		"alignment": "neutral",
		"options": ["!legacy", "!tutorial", "!autopickup"],
	})
	_check(ok, "game started")
	_check_keys()


func _process(delta: float) -> bool:
	elapsed += delta
	if elapsed > TIMEOUT_SEC:
		var waiting: String = steps[0].get_method() if not steps.is_empty() else "the save"
		_check(false, "finished within %d s (waiting for %s)" % [TIMEOUT_SEC, waiting])
		return _finish()
	# One step per frame, and only while NetHack waits for a command: an
	# input request can be followed by another in the same frame (when NetHack
	# reads a key before the click sent after it is queued), and a step run for
	# the earlier one would find the game busy with the keys the last step sent.
	if request_pending and game.awaiting_command and not steps.is_empty():
		request_pending = false
		steps.pop_front().call()
	return false


func _on_input() -> void:
	request_pending = true


func _check_map_and_status() -> void:
	var map: MapView = game.map_view
	var cells := map.foreground_layer().get_used_cells().size()
	_check(cells > 50, "glyph updates reached the tile map (%d cells)" % cells)
	if not last_glyph.is_empty():
		var at: Vector2i = map.foreground_layer().get_cell_atlas_coords(last_glyph["cell"])
		_check(at == map.tile_coords(last_glyph["tile"]), "a cell shows the tile its glyph named")
	_check(map.hero_cell().x > 0, "hero position reached the map")
	var summary: String = game.hud.status_bar.summary()
	print("  status: ", summary)
	_check(summary.contains("HP %s(%s)" % [status_seen.get("hp"), status_seen.get("hp_max")]),
			"HP reached the HUD")
	_check(summary.contains(str(status_seen.get("level_desc", "?")).strip_edges()),
			"dungeon level reached the HUD")
	_check(status_seen.get("depth", "") == "1" and summary.contains("Dungeons of Doom"),
			"depth and branch reached the HUD")
	_check_quest_location()
	_check(summary.contains("T:"), "turn counter reached the HUD")
	var cam: FollowCamera = game.camera
	_check(cam.position.distance_to(map.cell_center(map.hero_cell())) < 1.0, "camera follows the hero")
	var before := cam.zoom_level()
	cam.zoom_by(1000.0)
	_check(cam.zoom_level() == FollowCamera.MAX_ZOOM, "zoom is clamped")
	cam.set_zoom_level(before)
	# Prove the tap below arrives through the screen-to-cell conversion.
	game.hud.map_touch.tapped.emit(Vector2(-10000, -10000))
	_check(sent.is_empty(), "a tap off the map sends nothing")
	_next_turn()


func _tap_far() -> void:
	var hero: Vector2i = game.map_view.hero_cell()
	var target := Vector2i(hero.x + (6 if hero.x < 40 else -6), hero.y)
	messages.clear()
	game.hud.map_touch.tapped.emit(_screen_pos(target))
	var last: Dictionary = sent.back() if not sent.is_empty() else {}
	_check(last.get("kind") == "travel" and last.get("cell") == target,
			"a tap on a far square sends travel to it")


func _tap_adjacent() -> void:
	_check(_saw("Where do you want to travel to?"), "NetHack ran its travel command")
	var logged := "\n".join(game.hud.message_log.lines)
	_check(not logged.contains("Where do you want to travel to?")
			and not logged.contains("(For instructions type"),
			"tap-travel's position instructions stay out of the message log")
	var hero: Vector2i = game.map_view.hero_cell()
	var target := hero + Vector2i(0, 1)
	hero_before_step = hero
	animations.clear()
	game.hud.map_touch.tapped.emit(_screen_pos(target))
	var last: Dictionary = sent.back()
	_check(last.get("kind") == "move" and last.get("keys") == "j", "an adjacent tap moves one step")


func _long_press() -> void:
	var hero: Vector2i = game.map_view.hero_cell()
	if MapAnimator.chebyshev(hero, hero_before_step) == 1:
		_check("glide" in animations, "the hero's step glides")
	else:
		print("  (the step was blocked; glide not checked)")
	messages.clear()
	game.hud.map_touch.long_pressed.emit(_screen_pos(hero))
	var last: Dictionary = sent.back()
	_check(last.get("kind") == "farlook" and last.get("cell") == hero, "a long press sends farlook")


func _buttons() -> void:
	_check(not messages.is_empty(), "farlook answered in the message log")
	game.hud.action_pressed.emit("search")
	_check(sent.back().get("keys") == "s", "the search button sends s")


func _quick_bar() -> void:
	_check_touch_on_hud()
	var bar: QuickBar = game.hud.quick_bar
	var picked := ""
	for item in bar.inventory:
		if ItemCommands.command_for(item) != "":
			picked = str(item["letter"])
			break
	_check(picked != "", "the inventory has a usable item")
	bar.assign(2, picked)
	var expected := ItemCommands.command_for(bar.item_for_letter(picked)) + picked
	_check(bar.keys_for_slot(2) == expected, "slot 3 sends %s" % expected)
	_check(FileAccess.file_exists(bar.save_path), "quick slots saved for this game")
	_check(ItemCommands.command_for({"object_class": ItemCommands.POTION}) == "q", "potions are quaffed")
	_check(ItemCommands.command_for({"object_class": ItemCommands.WAND}) == "z", "wands are zapped")
	_check(ItemCommands.command_for({"object_class": ItemCommands.WEAPON, "text": "8 daggers",
			"quantity": 8}) == "t", "stacked daggers are thrown")
	_next_turn()


func _save() -> void:
	session.save_and_exit()


func _check_keys() -> void:
	var cases := [[KEY_LEFT, false, "h"], [KEY_UP, true, "K"], [KEY_KP_3, false, "n"],
			[KEY_KP_5, false, "."], [KEY_PAGEUP, false, "u"]]
	for c in cases:
		var k := InputEventKey.new()
		k.keycode = c[0]
		k.shift_pressed = c[1]
		k.pressed = true
		_check(game.key_code_for(k) == c[2].unicode_at(0), "key %s -> %s" % [OS.get_keycode_string(c[0]), c[2]])
	var y := InputEventKey.new()
	y.keycode = KEY_Y
	y.unicode = "y".unicode_at(0)
	y.pressed = true
	_check(game.key_code_for(y) == "y".unicode_at(0), "vi-keys pass through")
	_check(game.key_code_for(_key(KEY_Q, "q", true, false)) == 17, "Ctrl-Q stays a control key")
	_check(game.key_code_for(_key(KEY_Q, "@", true, true)) == "@".unicode_at(0),
			"AltGr (Ctrl+Alt) sends the typed character")
	_check(game.key_code_for(_key(KEY_5, "[", false, true, KEY_5)) == "[".unicode_at(0),
			"an Option-composed character is sent as typed")
	_check(game.key_code_for(_key(KEY_F, "f", false, true, KEY_F)) == (0x80 | "f".unicode_at(0)),
			"Alt+letter stays a meta key")
	_check(game.is_getpos_instruction("(For instructions type a '?')")
			and not game.is_getpos_instruction("You see here a dagger."),
			"only position instructions are filtered")


func _key(code: Key, typed: String, ctrl: bool, alt: bool, label: Key = KEY_NONE) -> InputEventKey:
	var k := InputEventKey.new()
	k.keycode = code
	k.key_label = label
	k.unicode = typed.unicode_at(0)
	k.ctrl_pressed = ctrl
	k.alt_pressed = alt
	k.pressed = true
	return k


func _check_quest_location() -> void:
	var bar := StatusBar.new()
	root.add_child(bar)
	bar.set_field("level_desc", "Home 1", -1)
	bar.set_field("dungeon", "The Quest", -1)
	bar.set_field("depth", "14", -1)
	bar.refresh()
	_check(bar.summary().contains("Quest   Home 1   Depth:14"), "the Quest shows branch and depth")
	bar.set_field("level_desc", "Dlvl:3", -1)
	bar.set_field("dungeon", "The Gnomish Mines", -1)
	bar.set_field("depth", "3", -1)
	bar.refresh()
	_check(bar.summary().contains("Gnomish Mines   Dlvl:3   AC") or bar.summary().contains("Gnomish Mines   Dlvl:3 |"),
			"depth is not repeated when Dlvl already gives it")
	bar.queue_free()


func _check_touch_on_hud() -> void:
	var menu := _find_button(game.dialogs, "Menu")
	_check(menu != null, "the dialog layer shows the Menu button")
	if menu != null:
		var status_rect: Rect2 = game.hud.status_bar.get_global_rect()
		var log_rect: Rect2 = game.hud.message_log.get_global_rect()
		_check(not menu.get_global_rect().intersects(status_rect)
				and not menu.get_global_rect().intersects(log_rect),
				"the Menu button covers neither the status bar nor the messages")
	var touch: MapTouch = game.hud.map_touch
	var bar: QuickBar = game.hud.quick_bar
	var on_button := bar.get_child(0) as Control
	var hit: bool = touch._over_hud_control(on_button.get_global_rect().get_center())
	_check(hit, "a touch on a HUD button is the button's")
	# The message area is open map unless the full log is open, and the overlay
	# lines shown there let taps through, so the point is the map's at any time.
	var log: MessageLog = game.hud.message_log
	if log.is_log_open():
		log.hide_log()
	log.add_message("A message shown over the map while the touch lands.")
	var area := log.get_global_rect()
	var under_overlay := Vector2(area.get_center().x, area.position.y + 8)
	_check(not touch._over_hud_control(under_overlay) and not touch._over_hud_control(area.get_center()),
			"a touch on the open map is the map's, even under the message overlay")


func _next_turn() -> void:
	# A step that sent nothing waits for the next command request.
	if game.awaiting_command:
		game.hud.action_pressed.emit("search")


func _on_game_ended(_status: int, game_over: bool, saved: bool) -> void:
	_check(saved and not game_over, "game saved")
	_check(FileAccess.file_exists(game.hud.quick_bar.save_path), "quick slots kept for the saved game")
	_finish()


func _screen_pos(cell: Vector2i) -> Vector2:
	var map: MapView = game.map_view
	return game.get_viewport().get_canvas_transform() * map.to_global(map.cell_center(cell))


func _saw(fragment: String) -> bool:
	for m in messages:
		if m.contains(fragment):
			return true
	return false


func _finish() -> bool:
	if failures.is_empty():
		print("GAME SCENE TEST PASSED")
		quit(0)
	else:
		print("GAME SCENE TEST FAILED:\n  - " + "\n  - ".join(failures))
		quit(1)
	return true


func _check(cond: bool, what: String) -> void:
	print(("  ok   " if cond else "  FAIL ") + what)
	if not cond:
		failures.append(what)


func _remove_dir(path: String) -> void:
	var dir := DirAccess.open(path)
	if dir == null:
		return
	for sub in dir.get_directories():
		_remove_dir(path.path_join(sub))
	for f in dir.get_files():
		dir.remove(f)
	DirAccess.remove_absolute(path)


func _find_button(node: Node, text: String) -> Button:
	for child in node.get_children():
		if child is Button and (child as Button).text == text:
			return child
		var found := _find_button(child, text)
		if found != null:
			return found
	return null
