## Headless test for the prompt dialogs and saving.
##
##   godot --headless --path godot -s res://tests/dialogs/prompt_router_test.gd
##
## Every NetHack request is answered only through the dialogs PromptRouter
## opens — key presses and mouse clicks pushed into the viewport, never the
## session's answer methods — so a dialog that fails to answer stalls the run
## and it times out.
##
## Game 1 lets NetHack ask for the role (a pick-one menu), then plays
## i (inventory), #pray (yes/no), #kick (direction), #annotate (text
## entry), #enhance (pick-none menu), e (which object?), D (pick-any
## menus), ? (help: a menu, then a text page), and saves through the game
## menu with NetHack's own save command.
## Game 2 is started from the title screen's Continue, restores that save,
## is suspended as a phone would suspend it, comes back restored again, and
## quits. Exits 0 on pass.
extends SceneTree

const TIMEOUT_SEC := 90.0
const PLAYGROUND := "user://router_test"
## A space, as in many players' names, which NetHack writes as "_" in
## the save file name.
const PLAYER := "Router Test"

var router: Node
var session: NetHackSession
var phase := 1
var steps: Array = []
var step := ""
var elapsed := 0.0
var failures: PackedStringArray = []
var stats := {}
var messages: PackedStringArray = []
var requests := 0
var dialogs := 0
var resumed := false
var title: Control
var probe: KeyProbe


## Stands in for the game scene's keyboard handling, which sends unhandled
## keys to NetHack: while a dialog is open it must see none.
class KeyProbe extends Node:
	var keys := 0

	func _unhandled_key_input(_e: InputEvent) -> void:
		keys += 1


func _initialize() -> void:
	_remove_dir(PLAYGROUND)
	SaveGames.playground = PLAYGROUND
	SaveGames.profile_path = PLAYGROUND.path_join("profile.cfg")
	router = root.get_node("PromptRouter")
	router.return_to_title = false
	router.dialog_opened.connect(_on_dialog)
	probe = KeyProbe.new()
	root.add_child(probe)
	var s := NetHackSession.new()
	root.add_child(s)
	# In a game the router attaches on its own when the session enters the
	# tree; under -s the autoload is not ready yet when _initialize runs.
	if router.session != s:
		router.attach(s)
	_bind(s)
	print("== game 1")
	steps = ["i", "#pray", "#kick", "#annotate", "#enhance", "e", "D", "?", "menu:S"]
	# The role is left out so that NetHack asks for it through a menu.
	var options := {
		"playground": PLAYGROUND, "name": PLAYER, "race": "human", "gender": "female",
		"alignment": "neutral", "options": ["!legacy", "!tutorial", "!autopickup"],
	}
	_check(session.start_game(options), "start_game 1")
	_check(router.session == session, "the router attached to the session")


func _bind(s: NetHackSession) -> void:
	session = s
	session.message.connect(func(text, _a):
		messages.append(text)
		print("  [msg] ", text))
	for sig in ["prompt_requested", "direction_requested", "text_requested", "menu_requested",
			"text_window_requested"]:
		session.connect(sig, _on_request.unbind(session.get_signal_list().filter(
			func(x): return x.name == sig)[0].args.size()))
	session.input_requested.connect(_on_input)
	session.game_ended.connect(_on_game_ended)


## Game 2: back to the title screen, which must offer Continue.
func _continue_from_title() -> void:
	phase = 2
	print("== game 2 (title screen)")
	session.queue_free()
	await process_frame
	_check(router.session == null, "the router let go of the finished session")
	SaveGames.save_profile({"name": PLAYER})
	title = (load("res://scenes/title/title.tscn") as PackedScene).instantiate()
	root.add_child(title)
	current_scene = title
	await process_frame
	_check(title.continue_button.visible, "the title screen offers Continue")
	steps = ["suspend"]
	_click(title.continue_button)
	await process_frame
	_check(router.session != null and router.session != session, "Continue opened a game with a new session")
	_check(not is_instance_valid(title) or title.is_queued_for_deletion(), "the title screen closed")
	if router.session:
		_bind(router.session)


func _process(delta: float) -> bool:
	elapsed += delta
	if elapsed > TIMEOUT_SEC:
		_check(false, "finished within %d s (last step: %s)" % [TIMEOUT_SEC, step])
		return _finish()
	return false


func _on_request() -> void:
	requests += 1


func _on_input() -> void:
	if phase == 3 and not resumed:
		resumed = true
		_check(_saw_message("Restoring"), "the game came back restored after the suspend")
	if steps.is_empty():
		return
	step = steps.pop_front()
	print("  > ", step)
	match step:
		"suspend":
			_check(_saw_message("Restoring"), "game 2 restored the save")
			messages.clear()
			_after_frame(func():
				router.suspend()
				_check(not session.is_running(), "suspend wrote the save before returning")
				_check(SaveGames.has_save(PLAYER), "a save file exists after the suspend"))
		"menu:S":
			_after_frame(func():
				_click(router._menu_button)
				_after_frame(func():
					_check(is_instance_valid(router._game_menu), "the game menu opened")
					for b in router._game_menu.body.get_children():
						if b is Button and b.text == "Save and quit":
							_click(b)))
		_:
			if step.begins_with("#"):
				session.send_extended_command(step.substr(1))
			else:
				session.send_keys(step)


func _on_dialog(kind: String, dialog: Control) -> void:
	dialogs += 1
	var tag := kind
	if kind == "menu":
		tag = "menu_how%d" % dialog.how
	_count(tag)
	if step == "i" and kind == "menu" and dialog.title_label.text == "":
		_count("inventory_menu")
	_after_frame(_answer.bind(kind, dialog))


## Answer each dialog the way a player would, mixing taps and keys.
func _answer(kind: String, d: Control) -> void:
	if not is_instance_valid(d) or d.is_finished():
		_check(false, "%s dialog still open when answered" % kind)
		return
	match kind:
		"question":
			var q: String = d.query
			print("  ? %s [%s]" % [q, d.choices])
			if d.any_key and d.choices != "":
				# "What do you want to eat? [d or ?*]": the letters are listed
				# with their inventory names.
				_count("object_question")
				var named := false
				for c in d._buttons:
					named = named or d._buttons[c].text.contains("food ration")
				_check(named, "the object question names the food ration")
				_key(KEY_ESCAPE)
			elif q.contains("pray"):
				_click(d._buttons["n"])                 # tap No
			elif q.begins_with("Really save") or q.begins_with("Really quit"):
				_key(KEY_Y, "y")
			elif q.contains("pick") and d.choices.contains("n"):
				_key(KEY_N, "n")
			else:
				_key(KEY_ESCAPE)
		"direction":
			print("  ? direction: ", d.title_label.text)
			_click(d.buttons[Vector3i(1, 0, 0)])        # tap east
		"text":
			print("  ? text (%s): %s" % [d.kind, d.title_label.text])
			d.line_edit.text = "router test was here"
			_key(KEY_ENTER)
		"text_window":
			_count("text_window_lines", d.text_view.get_line_count())
			print("  ? text window")
			_key(KEY_SPACE)
		"menu":
			_answer_menu(d)


func _answer_menu(d: MenuDialog) -> void:
	print("  ? menu '%s' how=%d items=%d" % [d.title_label.text, d.how, d.items.size()])
	if d.how == MenuDialog.PICK_NONE or step == "i":
		var before := probe.keys
		_key(KEY_X, "x")
		_check(probe.keys == before and not d.is_finished(),
				"a key the dialog does not use stays in the dialog")
		_key(KEY_ESCAPE)
		return
	if d.how == MenuDialog.PICK_ONE:
		for item in d.items:
			if str(item.text).contains("Valkyrie"):
				_type(item["_letter"])                  # the role's letter
				return
		_click(d._rows[d._rows.keys()[0]])              # tap the first choice
		return
	# Pick any: the drop menus. Choose one row by its letter (all types
	# first, then the first item), check the selection count, then accept
	# with the OK button.
	var first: Dictionary = {}
	for item in d.items:
		if item.get("selectable", false) and (first.is_empty() or str(item.text).contains("All types")):
			first = item
	if first.is_empty():
		_key(KEY_ESCAPE)
		return
	_type(first["_letter"])
	_after_frame(func():
		_check(d.selected.size() == 1, "a pick-any menu counts one selection")
		_check(d._status.text == "1 selected", "the selection count shows")
		for b in d.footer.get_children():
			if b is Button and b.text == "OK":
				_click(b))


func _on_game_ended(status: int, game_over: bool, saved: bool) -> void:
	print("== game %d ended: status=%d game_over=%s saved=%s" % [phase, status, game_over, saved])
	if phase == 1:
		_check(saved and not game_over, "game 1 saved with NetHack's save command")
		_check(SaveGames.has_save(PLAYER), "a save file exists")
		_check(_saw_message("drop"), "the pick-any menu dropped an item")
		for tag in ["question", "direction", "text", "text_window", "menu_how0", "menu_how1",
				"menu_how2", "inventory_menu", "object_question"]:
			_check(stats.get(tag, 0) >= 1, "a %s dialog was shown and answered" % tag)
		messages.clear()
		_continue_from_title.call_deferred()
	elif phase == 2:
		_check(saved and not game_over, "the suspend saved the game")
		phase = 3
		steps = ["#quit"]
		router.resume()
	else:
		_check(game_over, "game 2 ended by quitting")
		_check(requests == dialogs, "one dialog per request (%d requests, %d dialogs)" % [requests, dialogs])
		_finish()


func _finish() -> bool:
	if failures.is_empty():
		print("ROUTER TEST PASSED")
		quit(0)
	else:
		print("ROUTER TEST FAILED:\n  - " + "\n  - ".join(failures))
		quit(1)
	return true


# --- input helpers -------------------------------------------------------------------

func _after_frame(f: Callable) -> void:
	process_frame.connect(f, CONNECT_ONE_SHOT)


func _key(code: Key, text := "") -> void:
	for pressed in [true, false]:
		var e := InputEventKey.new()
		e.keycode = code
		e.physical_keycode = code
		e.unicode = text.unicode_at(0) if text != "" else 0
		e.pressed = pressed
		root.push_input(e)


func _type(c: String) -> void:
	var code := OS.find_keycode_from_string(c.to_upper())
	var e := InputEventKey.new()
	e.keycode = code
	e.unicode = c.unicode_at(0)
	e.shift_pressed = c != c.to_lower()
	e.pressed = true
	root.push_input(e)


## A tap on `b`. Headless windows are a fixed 64x64 pixels, too small to
## hit-test a real layout, so this checks the button could be tapped and
## presses it the way a released touch does.
func _click(b: Control) -> void:
	_check(b.is_visible_in_tree() and not b.disabled and b.mouse_filter != Control.MOUSE_FILTER_IGNORE,
			"'%s' can be tapped" % b.text)
	b.pressed.emit()


func _check(cond: bool, what: String) -> void:
	print(("  ok   " if cond else "  FAIL ") + what)
	if not cond:
		failures.append(what)


func _count(key: String, n := 1) -> void:
	stats[key] = stats.get(key, 0) + n


func _saw_message(fragment: String) -> bool:
	for m in messages:
		if m.containsn(fragment):
			return true
	return false


func _remove_dir(path: String) -> void:
	var dir := DirAccess.open(path)
	if dir == null:
		return
	for sub in dir.get_directories():
		_remove_dir(path.path_join(sub))
	for f in dir.get_files():
		dir.remove(f)
	DirAccess.remove_absolute(path)
