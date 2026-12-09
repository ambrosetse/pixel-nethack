## Headless test for the game scene (map, HUD and input).
##
##   godot --headless --path godot -s res://tests/game/game_scene_test.gd
##
## Starts the game scene with a fixed character, then checks that glyph
## updates reach the tile map, status updates reach the HUD, a tap on a far
## square sends NetHack's travel command, an adjacent tap moves, a long press
## runs farlook, the dock, the command panel and the quick-use bar send their
## commands, a direction, an item and a map position are given by mouse after
## a command, and keyboard keys map to vi-keys. Saves and exits 0 on pass.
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
var router: Node
## Follow-ups answered by mouse: direction, item.
var answered := {}


func _initialize() -> void:
	_remove_dir(PLAYGROUND)
	AnimationSettings.settings_path = PLAYGROUND.path_join("settings.cfg")
	AnimationSettings.set_mode("on")
	Tilesets.settings_path = PLAYGROUND.path_join("settings.cfg")
	Tilesets.reload_setting()
	game = (load("res://scenes/game/game.tscn") as PackedScene).instantiate()
	game.autostart = false
	game.ready.connect(_begin)
	root.add_child(game)


func _begin() -> void:
	session = game.session
	# Under -s the PromptRouter autoload may miss the session entering the tree.
	router = root.get_node_or_null("PromptRouter")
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
	if router != null:
		router.dialog_opened.connect(_on_dialog)
	steps = [_check_map_and_status, _tap_far, _tap_adjacent, _long_press, _buttons,
			_quick_bar, _panel_opens_and_closes, _panel_command, _kick_direction, _eat_item, _hunger_help,
			_fight_prefix, _travel_from_panel, _pick_position, _save]
	var ok: bool = game.start({
		"playground": PLAYGROUND,
		"name": "Scenetest",
		"role": "Valkyrie",
		"race": "human",
		"gender": "female",
		"alignment": "neutral",
		# verbose off: a position pick must be seen without its instruction line.
		"options": ["!legacy", "!tutorial", "!autopickup", "!verbose"],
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
	if request_pending and (game.awaiting_command or game.picking_position) and not steps.is_empty():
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
	_check(status_seen.has("hunger") and game.hud.status_bar.hunger_state() == str(status_seen["hunger"]).strip_edges(),
			"the hunger field reached the indicator")
	var cam: FollowCamera = game.camera
	_check(cam.position.distance_to(map.cell_center(map.hero_cell())) < 1.0, "camera follows the hero")
	# The zoom checks below are of free zoom. The default, Lantern, is 32 px
	# and zooms in whole steps (map_look_test), and a headless window's
	# stretch leaves it a single step, so they run on a 48 px set.
	Tilesets.select("dawnlike_hd", self)
	var before := cam.zoom_level()
	cam.zoom_by(1000.0)
	_check(is_equal_approx(cam.zoom_level() * map.tile_size, FollowCamera.MAX_TILE_PIXELS),
			"zoom is clamped")
	cam.zoom_by(0.0001)
	_check(is_equal_approx(cam.zoom_level() * map.tile_size, FollowCamera.MIN_TILE_PIXELS),
			"both ways")
	cam.set_zoom_level(before)
	_check_tile_size_switch()
	# Prove the tap below arrives through the screen-to-cell conversion.
	game.hud.map_touch.tapped.emit(Vector2(-10000, -10000))
	_check(sent.is_empty(), "a tap off the map sends nothing")
	_next_turn()


## Switch to a tileset of another tile size on the open map and back: the
## map is placed again, tiles keep their size on screen and the camera
## stays on the hero.
func _check_tile_size_switch() -> void:
	var map: MapView = game.map_view
	var cam: FollowCamera = game.camera
	var short_side := minf(game.get_viewport().get_visible_rect().size.x,
			game.get_viewport().get_visible_rect().size.y)
	var on_screen := cam.zoom_level() * map.tile_size
	cam.fit_to_screen(map.tile_size)
	_check(is_equal_approx(short_side / (cam.zoom_level() * map.tile_size), FollowCamera.START_TILES_ACROSS),
			"the game starts with %d tiles across the screen's short side" % FollowCamera.START_TILES_ACROSS)
	cam.set_zoom_level(on_screen / map.tile_size)
	var first := Tilesets.current_id()
	var hero := map.hero_cell()
	var cell: Vector2i = last_glyph["cell"]
	var tile: int = last_glyph["tile"]
	for id in ["nethack", "dawnlike_hd", first]:
		Tilesets.select(id, self)
		var size := Tilesets.get_tileset(id).tile_size
		_check(map.tile_size == size and map.foreground_layer().tile_set.tile_size == Vector2i(size, size),
				"%s: the map draws %d px tiles" % [id, size])
		_check(map.foreground_layer().get_cell_atlas_coords(cell) == map.tile_coords(tile),
				"%s: a cell keeps its tile" % id)
		_check(is_equal_approx(cam.zoom_level() * map.tile_size, on_screen),
				"%s: tiles keep their size on screen" % id)
		_check(cam.position.distance_to(map.cell_center(hero)) < 1.0, "%s: the camera stays on the hero" % id)
		_check(map.world_to_cell(map.to_global(map.cell_center(hero))) == hero,
				"%s: a point on the hero's square is that square" % id)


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
	game.hud.command_pressed.emit("search")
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


## The dock's More opens the panel; Esc, the back button and a dock press
## close or skip it without sending anything; the dock sends its command.
func _panel_opens_and_closes() -> void:
	var hud: Hud = game.hud
	var before := sent.size()
	hud.command_dock.more_button.pressed.emit()
	_check(hud.is_panel_open(), "More opens the command panel")
	_key_press(KEY_ESCAPE)
	_check(not hud.is_panel_open() and sent.size() == before, "Esc closes the panel and sends nothing")
	hud.command_dock.more_button.pressed.emit()
	router._notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	_check(not hud.is_panel_open() and not is_instance_valid(router._game_menu),
			"the back button closes the panel, not opening the game menu")
	var labels := PackedStringArray()
	for id in CommandCatalogue.DOCK:
		labels.append(hud.command_dock.button(id).entry["label"])
	_check(labels.size() >= 8 and labels.size() <= 10, "the dock shows %d commands: %s" % [labels.size(), labels])
	var cam: FollowCamera = game.camera
	var area: Rect2 = hud.map_area()
	_check(area.size.y > 0 and cam.offset.is_equal_approx(
			-(area.get_center() - game.get_viewport().get_visible_rect().size / 2.0) / cam.zoom.x),
			"the camera keeps the hero in the middle of the open map")
	hud.command_dock.button("search").pressed.emit()
	_check(sent.back().get("kind") == "search" and sent.back().get("keys") == "s",
			"the dock's Search sends s")


func _panel_command() -> void:
	var hud: Hud = game.hud
	hud.command_dock.more_button.pressed.emit()
	hud.command_panel.button("look").pressed.emit()
	_check(sent.back().get("kind") == "look" and sent.back().get("keys") == ":",
			"the panel's Look here sends :")
	_check(not hud.is_panel_open(), "the panel closes after a command")


## #kick asks a direction: answered by tapping the dialog's east button.
func _kick_direction() -> void:
	game.hud.command_dock.more_button.pressed.emit()
	game.hud.command_panel.button("kick").pressed.emit()
	_check(sent.back().get("keys") == "#kick", "the panel's Kick sends #kick")


## e asks which item: answered by tapping the food ration.
func _eat_item() -> void:
	_check(answered.get("direction", false), "the kick direction was answered by mouse")
	_check(sent.back().get("keys") == "#kick", "nothing was sent while the direction was asked")
	game.hud.command_dock.button("eat").pressed.emit()
	_check(sent.back().get("keys") == "e", "the dock's Eat sends e")


## The hunger indicator's help: Close sends nothing, Eat sends e.
func _hunger_help() -> void:
	var before := sent.size()
	game.hud.status_bar.hunger_button().pressed.emit()
	var d := game.dialogs.get_node_or_null("HungerHelp") as HungerDialog
	_check(d != null, "tapping the hunger indicator opens its help")
	if d == null:
		_next_turn()
		return
	d.footer.get_child(0).pressed.emit()
	_check(sent.size() == before and d.is_finished(), "the help's Close sends nothing")
	game.hud.status_bar.hunger_button().pressed.emit()
	d = game.dialogs.get_children().filter(func(n): return n is HungerDialog and not n.is_finished())[0]
	d.footer.get_child(1).pressed.emit()
	_check(sent.size() == before + 1 and sent.back().get("kind") == "eat" and sent.back().get("keys") == "e",
			"the help's Eat sends e")


## Fight is NetHack's F prefix: the direction is asked here, then F and the key go.
func _fight_prefix() -> void:
	_check(answered.get("item", false), "the item to eat was answered by mouse")
	game.hud.command_dock.more_button.pressed.emit()
	game.hud.command_panel.button("fight").pressed.emit()
	var d := game.dialogs.get_node_or_null("CommandDirection") as DirectionDialog
	_check(d != null, "Fight asks for a direction")
	if d == null:
		_next_turn()
		return
	var before := sent.size()
	game.hud.command_dock.button("search").pressed.emit()
	_check(sent.size() == before, "the dock sends nothing while the direction is asked")
	d.buttons[Vector3i(-1, 0, 0)].pressed.emit()
	_check(sent.back().get("kind") == "fight" and sent.back().get("keys") == "Fh",
			"the direction tapped sends F and h")


func _travel_from_panel() -> void:
	game.hud.command_dock.more_button.pressed.emit()
	game.hud.command_panel.button("travel").pressed.emit()
	_check(sent.back().get("keys") == "_", "the panel's Travel sends _")


## NetHack waits for a position: the banner shows, the dock is idle, and a
## tap on the map gives the position.
func _pick_position() -> void:
	_check(game.picking_position and not game.awaiting_command,
			"NetHack is picking a position (seen with verbose off)")
	_check(game.hud.pick_banner.visible, "the banner asks for a tap on the map")
	var logged := "\n".join(game.hud.message_log.lines)
	_check(logged.contains("Where do you want to travel to?") and not logged.contains("(For instructions"),
			"the question is logged, the keyboard instructions are not")
	var before := sent.size()
	game.hud.command_dock.button("search").pressed.emit()
	_check(sent.size() == before, "the dock sends nothing while a position is picked")
	var hero: Vector2i = game.map_view.hero_cell()
	var target := Vector2i(hero.x + (4 if hero.x < 40 else -4), hero.y)
	game.hud.map_touch.tapped.emit(_screen_pos(target))
	_check(sent.back().get("kind") == "pick" and sent.back().get("cell") == target,
			"a tap on the map gives NetHack the position")
	_check(not game.picking_position and not game.hud.pick_banner.visible, "the banner goes away")


## Answer what a command asked, by mouse, as a player would.
func _on_dialog(kind: String, d: Control) -> void:
	process_frame.connect(_answer.bind(kind, d), CONNECT_ONE_SHOT)


func _answer(kind: String, d: Control) -> void:
	if not is_instance_valid(d) or d.is_finished():
		return
	match kind:
		"direction":
			var before := sent.size()
			game.hud.command_dock.button("search").pressed.emit()
			if sent.size() == before:
				answered["direction"] = true
			d.buttons[Vector3i(1, 0, 0)].pressed.emit()
		"question":
			for c in d._buttons:
				if d._buttons[c].text.contains("food ration"):
					answered["item"] = true
					d._buttons[c].pressed.emit()
					return
			if d._buttons.has("n"):
				d._buttons["n"].pressed.emit()
			else:
				d.cancel()
		_:
			d.cancel()


func _key_press(code: Key) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.pressed = true
	root.push_input(e)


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
		game.hud.command_pressed.emit("search")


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
