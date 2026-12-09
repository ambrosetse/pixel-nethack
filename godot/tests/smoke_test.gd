## Headless smoke test for the NetHack bridge.
##
##   godot --headless --path godot -s res://tests/smoke_test.gd
##
## Game 1 starts a fixed character, checks that map glyphs and status arrive,
## plays a few commands that exercise each kind of request (menu, extended
## command + yes/no, direction, text entry), answers one prompt with a queued
## key instead (it must close with request_closed, and a late answer to it must
## be refused), checks the hero's own glyph and the stairs under the hero
## (the hero starts on the up staircase), creates a nested user:// directory mid-game, then saves. Game 2 restores that
## save in the same process and quits, which ends the game. Exits 0 on pass.
extends SceneTree

const TIMEOUT_SEC := 60.0
const PLAYGROUND := "user://smoke_test"

var session: NetHackSession
var phase := 1
var steps: Array = []
var elapsed := 0.0
var failures: PackedStringArray = []
var stats := {}
var messages: PackedStringArray = []
var open_requests := {}
var key_answered_id := -1


func _initialize() -> void:
	_remove_dir(PLAYGROUND)
	session = NetHackSession.new()
	root.add_child(session)
	session.map_glyph.connect(func(x, y, g, tile, _c, _col, _f, _bg, _bt):
		stats["glyph_at"][Vector2i(x, y)] = g
		_count("glyphs")
		if tile >= 0:
			_count("tiled_glyphs"))
	session.status_changed.connect(func(field, value, _c, _p):
		stats["status_" + field] = value)
	stats["glyph_at"] = {}
	stats["under"] = {}
	stats["under_tiles"] = {}
	session.player_moved.connect(func(x, y): stats["player"] = Vector2i(x, y))
	# By name, so the test still loads against an engine without them.
	if session.has_signal("map_under"):
		session.connect("map_under", func(x, y, g, tile):
			stats["under"][Vector2i(x, y)] = [g, tile]
			if tile >= 0:
				stats["under_tiles"][tile] = true)
	if session.has_signal("hero_changed"):
		session.connect("hero_changed", func(g, tile, steed, steed_tile):
			stats["hero"] = [g, tile, steed, steed_tile])
	session.message.connect(func(text, _a):
		messages.append(text)
		print("  [msg] ", text))
	session.inventory_changed.connect(func(items):
		stats["inventory"] = items.size()
		stats["slots"] = _slots_of(items))
	session.input_requested.connect(_on_input)
	session.prompt_requested.connect(_on_prompt)
	session.direction_requested.connect(_on_direction)
	session.text_requested.connect(_on_text)
	session.menu_requested.connect(_on_menu)
	session.text_window_requested.connect(_on_text_window)
	session.request_closed.connect(_on_request_closed)
	session.game_ended.connect(_on_game_ended)
	_start(1)


func _start(p: int) -> void:
	phase = p
	print("== game %d" % p)
	if p == 1:
		steps = ["s", "s", "i", "#pray", "#kick", "#annotate", "save"]
	else:
		steps = ["#quit"]
	var ok := session.start_game({
		"playground": PLAYGROUND,
		"name": "Smoketest",
		"role": "Valkyrie",
		"race": "human",
		"gender": "female",
		"alignment": "neutral",
		"options": ["!legacy", "!tutorial", "!autopickup"],
	})
	_check(ok, "start_game %d returned true" % p)


func _process(delta: float) -> bool:
	elapsed += delta
	if elapsed > TIMEOUT_SEC:
		_check(false, "finished within %d s" % TIMEOUT_SEC)
		return _finish()
	return false


func _on_input() -> void:
	_count("input_requests")
	if steps.is_empty():
		return
	var step: String = steps.pop_front()
	print("  > ", step)
	if step == "save":
		_check(stats.get("glyphs", 0) > 100, "received map glyphs")
		_check(stats.get("tiled_glyphs", 0) > 100, "glyphs carry tile indices")
		_check(stats.has("status_hp") and stats.has("status_level_desc"), "received status fields")
		_check(stats.get("status_depth") == "1", "received the numeric depth")
		_check(stats.get("status_dungeon") == "The Dungeons of Doom", "received the dungeon name")
		_check(stats.has("player"), "received the player position")
		_check(stats.get("inventory", 0) > 0, "received the inventory")
		var hero: Array = stats.get("hero", [])
		var at: Vector2i = stats.get("player", Vector2i(-1, -1))
		_check(hero.size() == 4 and hero[0] >= 0 and hero[1] >= 0 and hero[2] == -1 and hero[3] == -1,
				"hero_changed gives the hero's glyph and tile, and no steed on foot: %s" % [hero])
		_check(hero.size() == 4 and stats["glyph_at"].get(at, -2) == hero[0],
				"the hero's own glyph is the one on the hero's cell")
		var under: Array = stats["under"].get(at, [])
		_check(under.size() == 2 and under[0] >= 0 and under[1] >= 0,
				"map_under gives the up staircase under the hero: %s" % [under])
		var terrain := _terrain_under()
		_check(terrain.is_empty(), "nothing under a creature is terrain (floor, door, wall...): %s" % [terrain])
		var slots: Dictionary = stats.get("slots", {})
		_check(slots.get("ok", false), "every item's slots are R1 names, empty exactly when unworn")
		_check(slots.get("weapon", 0) == 1 and slots.get("swap", 0) == 1
				and slots.get("shield", 0) == 1 and slots.get("[]", 0) > 0,
				"the Valkyrie's spear, dagger and shield are in weapon, swap and shield; the rest unworn")
		_check(_write_nested(PLAYGROUND.path_join("midgame/a/b")), "Godot can create and write a nested user:// directory mid-game")
		session.save_and_exit()
	elif step.begins_with("#"):
		session.send_extended_command(step.substr(1))
	else:
		session.send_keys(step)


func _on_prompt(query: String, choices: String, default_key: int, request_id: int) -> void:
	_opened(request_id)
	_count("prompts")
	print("  ? ", query, " [", choices, "] #", request_id)
	var answer := default_key
	if query.contains("pray"):
		# Answer with a queued key, as a keyboard would; the UI must learn
		# from request_closed that the prompt is gone.
		key_answered_id = request_id
		session.send_key("n".unicode_at(0))
		return
	if query.begins_with("Really quit"):
		answer = "y".unicode_at(0)
	elif choices.contains("q"):
		answer = "q".unicode_at(0)
	elif choices.contains("n"):
		answer = "n".unicode_at(0)
	session.answer_prompt(answer if answer != 0 else 27, request_id)


func _on_direction(query: String, request_id: int) -> void:
	_opened(request_id)
	_count("directions")
	print("  ? ", query, " -> east")
	session.choose_direction(1, 0, 0, request_id)


func _on_text(prompt: String, kind: String, request_id: int) -> void:
	_opened(request_id)
	_count("text_requests")
	print("  ? ", kind, ": ", prompt)
	session.submit_text("smoke test was here", request_id)


func _on_menu(_window: int, prompt: String, how: int, items: Array, request_id: int) -> void:
	_opened(request_id)
	_count("menus")
	print("  ? menu '%s' how=%d items=%d" % [prompt, how, items.size()])
	session.cancel_menu(request_id)


func _on_text_window(_window: int, lines: PackedStringArray, request_id: int) -> void:
	_opened(request_id)
	_count("text_windows")
	print("  ? text window, %d lines" % lines.size())
	session.dismiss_text_window(request_id)


func _on_request_closed(request_id: int) -> void:
	_check(open_requests.erase(request_id), "request %d closed after it opened" % request_id)
	if request_id == key_answered_id:
		key_answered_id = -1
		_count("key_answered")
		_check(not session.answer_prompt("y".unicode_at(0), request_id),
				"a late answer to a key-answered prompt is refused")


func _opened(request_id: int) -> void:
	_check(not open_requests.has(request_id), "request %d is new" % request_id)
	open_requests[request_id] = true


func _on_game_ended(status: int, game_over: bool, saved: bool) -> void:
	print("== game %d ended: status=%d game_over=%s saved=%s" % [phase, status, game_over, saved])
	if phase == 1:
		_check(saved and not game_over, "game 1 saved")
		_check(stats.get("menus", 0) >= 1, "a menu was requested")
		_check(stats.get("prompts", 0) >= 1, "a yes/no prompt was requested")
		_check(stats.get("directions", 0) >= 1, "a direction was requested")
		_check(stats.get("text_requests", 0) >= 1, "text entry was requested")
		_check(stats.get("key_answered", 0) == 1, "a queued key closed a prompt")
		_check(open_requests.is_empty(), "every request was closed")
		messages.clear()
		_start(2)
	else:
		_check(_saw_message("Restoring save file"), "game 2 restored the save")
		_check(game_over, "game 2 ended by quitting")
		_check(open_requests.is_empty(), "every request was closed")
		_finish()


func _finish() -> bool:
	if failures.is_empty():
		print("SMOKE TEST PASSED")
		quit(0)
	else:
		print("SMOKE TEST FAILED:\n  - " + "\n  - ".join(failures))
		quit(1)
	return true


## Tile names of what map_under sent that are terrain: floor, corridor,
## doorway, door, wall, bars, tree or liquid, which have no badge.
func _terrain_under() -> PackedStringArray:
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MapTileset.NETHACK_JSON))
	var names: Array = meta["names"]
	var terrain := ["no door", "vertical open door", "horizontal open door",
		"vertical closed door", "horizontal closed door", "iron bars", "tree", "floor of a room",
		"dark part of a room", "corridor", "lit corridor", "ice", "molten lava", "wall of lava",
		"air", "cloud", "water", "stone"]
	var out := PackedStringArray()
	for tile: int in stats["under_tiles"]:
		var name: String = names[tile] if tile < names.size() else "?"
		if name in terrain or name.contains(" walls "):
			out.append(name)
	return out


## {slot name: how many items are in it, "[]": unworn items, "ok": whether
## every item's "slots" is a list of known names, empty exactly when unworn}.
static func _slots_of(items: Array) -> Dictionary:
	var known := ["body", "shirt", "cloak", "helmet", "shield", "gloves", "boots", "weapon",
		"offhand", "swap", "quiver", "ring_left", "ring_right", "amulet", "blindfold", "saddle"]
	var out := {"ok": true}
	for item: Dictionary in items:
		var slots: Variant = item.get("slots")
		if not slots is Array or (slots as Array).is_empty() == bool(item.get("worn")):
			out["ok"] = false
			continue
		if (slots as Array).is_empty():
			out["[]"] = int(out.get("[]", 0)) + 1
		for slot: Variant in slots:
			if not slot in known:
				out["ok"] = false
			out[slot] = int(out.get(slot, 0)) + 1
	return out


func _check(cond: bool, what: String) -> void:
	print(("  ok   " if cond else "  FAIL ") + what)
	if not cond:
		failures.append(what)


func _count(key: String) -> void:
	stats[key] = stats.get(key, 0) + 1


func _saw_message(fragment: String) -> bool:
	for m in messages:
		if m.contains(fragment):
			return true
	return false


func _write_nested(path: String) -> bool:
	if DirAccess.make_dir_recursive_absolute(path) != OK:
		return false
	var f := FileAccess.open(path.path_join("probe.txt"), FileAccess.WRITE)
	if f == null:
		return false
	f.store_string("ok")
	f.close()
	return FileAccess.get_file_as_string(path.path_join("probe.txt")) == "ok"


func _remove_dir(path: String) -> void:
	var dir := DirAccess.open(path)
	if dir == null:
		return
	for sub in dir.get_directories():
		_remove_dir(path.path_join(sub))
	for f in dir.get_files():
		dir.remove(f)
	DirAccess.remove_absolute(path)
