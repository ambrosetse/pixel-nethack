## Headless test for player names, save names and a game that fails to start.
##
##   godot --headless --path godot -s res://tests/title/save_names_test.gd
##
## Checks NetHack's Windows save-name encoding (called directly, whatever
## the OS), the player-name filter and the title screen applying it as the
## player types, and that a game which cannot start sends the player back to
## the title screen with a message. The failed start is made by keeping a
## game running in another session, since NetHack runs one game at a time.
## Exits 0 on pass.
extends SceneTree

const TIMEOUT_SEC := 30.0
const PLAYGROUND := "user://save_names_test"

var router: Node
var blocker: NetHackSession
var failed_message := ""
var elapsed := 0.0
var failures: PackedStringArray = []
var waiting := false


func _initialize() -> void:
	_remove_dir(PLAYGROUND)
	SaveGames.playground = PLAYGROUND
	SaveGames.profile_path = PLAYGROUND.path_join("profile.cfg")
	router = root.get_node("PromptRouter")
	router.start_failed.connect(func(m): failed_message = m)
	_check_encoding()
	_check_clean_name()
	_check_unix_names()
	_start_failed_game.call_deferred()


func _check_encoding() -> void:
	print("== Windows save names")
	var cases := {
		"Ann Lee": "Ann%20Lee",
		"Adventurer": "Adventurer",
		"a_b-c.d9": "a_b-c.d9",
		"100%": "100%25",
		"Who?/Me!": "Who%3F%2FMe%21",
		"Zoë": "Zo%C3%AB",
		"": "",
	}
	for name in cases:
		_expect(SaveGames.windows_save_stem(name), cases[name], "windows_save_stem(%s)" % name)
	_expect(SaveGames.windows_save_stem("Ann Lee") + SaveGames.WINDOWS_SAVE_EXTENSION,
			"Ann%20Lee.NetHack-saved-game", "Windows save file name")


func _check_clean_name() -> void:
	print("== name filter")
	var cases := {
		"Ann Lee": "Ann Lee",
		"a_b.c9": "a_b.c9",
		"Ann-Lee": "AnnLee",
		"Zoë": "Zo",
		"x/y\\z%!": "xyz",
		"\tTab": "Tab",
		"": "",
	}
	for name in cases:
		_expect(SaveGames.clean_name(name), cases[name], "clean_name(%s)" % name)


## Off Windows the names are matched as before.
func _check_unix_names() -> void:
	if OS.get_name() == "Windows":
		return
	print("== Unix save names")
	_expect(SaveGames.save_stem("Ann Lee.x"), "Ann_Lee_x", "save_stem on %s" % OS.get_name())
	DirAccess.make_dir_recursive_absolute(PLAYGROUND.path_join("save"))
	var f := FileAccess.open(PLAYGROUND.path_join("save/1000Ann_Lee.gz"), FileAccess.WRITE)
	f.close()
	_check(SaveGames.has_save("Ann Lee"), "a Unix save with a user id and suffix is found")
	SaveGames.delete_save("Ann Lee")
	_check(not SaveGames.has_save("Ann Lee"), "the save is deleted")


## Keep a game running elsewhere, then start one from the title screen.
func _start_failed_game() -> void:
	print("== failed start")
	blocker = NetHackSession.new()
	root.add_child(blocker)
	_check(blocker.start_game({
		"playground": PLAYGROUND, "name": "Blocker", "role": "Valkyrie", "race": "human",
		"gender": "female", "alignment": "neutral",
		"options": ["!legacy", "!tutorial", "!autopickup"],
	}), "the blocking game started")
	if router.session == blocker:
		router.detach()

	var title := _open_title()
	_check(title.status_label.text == "", "no message before a failed start")
	title.name_edit.grab_focus()
	title.name_edit.text = ""
	title.name_edit.caret_column = 0
	_type_text("Zoë Q!")
	await process_frame
	_expect(title.name_edit.text, "Zo Q", "the name field strips what it may not use")
	_expect(title.status_label.text, SaveGames.NAME_HINT, "the name field explains why")
	_type_text("-_2")
	await process_frame
	_expect(title.name_edit.text, "Zo Q_2", "a typed minus is stripped, the rest kept")

	title.new_game()
	_expect(failed_message, router.START_FAILED_MESSAGE, "start_failed was emitted")
	waiting = true


## Type `text` into the focused control, one key press per character.
func _type_text(text: String) -> void:
	for c in text:
		var e := InputEventKey.new()
		e.keycode = OS.find_keycode_from_string(c.to_upper())
		e.unicode = c.unicode_at(0)
		e.shift_pressed = c != c.to_lower()
		e.pressed = true
		root.push_input(e)


func _open_title() -> Control:
	var title: Control = (load("res://scenes/title/title.tscn") as PackedScene).instantiate()
	root.add_child(title)
	current_scene = title
	return title


func _process(delta: float) -> bool:
	elapsed += delta
	if elapsed > TIMEOUT_SEC:
		_check(false, "finished within %d s" % TIMEOUT_SEC)
		return _finish()
	if not waiting:
		return false
	var scene := current_scene
	if scene == null or scene.scene_file_path != router.TITLE_SCENE or not scene.is_node_ready():
		return false
	waiting = false
	_check(true, "back on the title screen")
	_expect(scene.status_label.text, router.START_FAILED_MESSAGE, "the title screen shows why")
	_expect(router.take_start_error(), "", "the message is shown once")
	_check(not root.find_children("*", "NetHackSession", true, false).any(
			func(s): return s != blocker), "the dead game scene is gone")
	return _finish()


func _finish() -> bool:
	if is_instance_valid(blocker) and blocker.is_running():
		blocker.save_and_exit()
		var start := Time.get_ticks_msec()
		while blocker.is_running() and Time.get_ticks_msec() - start < 5000:
			OS.delay_msec(10)
	_remove_dir(PLAYGROUND)
	if failures.is_empty():
		print("PASS")
		quit(0)
	else:
		print("FAIL (%d):" % failures.size())
		for f in failures:
			print("  - ", f)
		quit(1)
	return true


func _expect(got: Variant, want: Variant, what: String) -> void:
	_check(got == want, "%s: got %s, want %s" % [what, var_to_str(got), var_to_str(want)])


func _check(ok: bool, what: String) -> void:
	print(("  ok   " if ok else "  FAIL ") + what)
	if not ok:
		failures.append(what)


func _remove_dir(path: String) -> void:
	var dir := DirAccess.open(path)
	if dir == null:
		return
	for d in dir.get_directories():
		_remove_dir(path.path_join(d))
	for f in dir.get_files():
		DirAccess.remove_absolute(path.path_join(f))
	DirAccess.remove_absolute(path)
