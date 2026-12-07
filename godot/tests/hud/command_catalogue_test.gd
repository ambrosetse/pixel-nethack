## Headless test for the command catalogue, its icons and the command panel.
##
##   godot --headless --path godot -s res://tests/hud/command_catalogue_test.gd
##
## Reads NetHack's own command table (extcmdlist in
## thirdparty/NetHack/src/cmd.c) and fails if a command a player can give in
## a normal game is neither in CommandCatalogue nor in its EXCLUDED list.
## Also checks every entry's words in every language, every icon in both
## tilesets, a live tileset switch, and the panel opening and closing.
## Exits 0 on pass.
extends SceneTree

const CMD_C := "../thirdparty/NetHack/src/cmd.c"
const LANGS := ["zh_TW", "zh_CN", "ko", "ja"]
const SETTINGS := "user://command_catalogue_test/settings.cfg"

var failures: PackedStringArray = []


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(SETTINGS.get_base_dir())
	Tilesets.settings_path = SETTINGS
	Tilesets.reload_setting()
	TranslationServer.set_locale("en")
	var catalogue := CommandCatalogue.new()
	_check_coverage(catalogue)
	_check_entries(catalogue)
	_check_translations()
	_check_icons(catalogue)
	_check_tileset_switch.call_deferred()


func _check_coverage(catalogue: CommandCatalogue) -> void:
	var table := nethack_commands()
	_check(table.size() > 100, "read NetHack's command table (%d commands)" % table.size())
	var player := PackedStringArray()
	for name in table:
		var flags: String = table[name]
		if not flags.contains("WIZMODECMD") and not flags.contains("INTERNALCMD"):
			player.append(name)
	var covered := {}
	for e in catalogue.entries():
		for name in e["nh"]:
			_check(table.has(name), "'%s' (%s) is a NetHack command" % [name, e["id"]])
			_check(not covered.has(name), "'%s' has one button" % name)
			covered[name] = e["id"]
	var missing := PackedStringArray()
	for name in player:
		if not covered.has(name) and not CommandCatalogue.EXCLUDED.has(name):
			missing.append(name)
	_check(missing.is_empty(), "every player command has a button or a reason (missing: %s)"
			% ", ".join(missing))
	for name in CommandCatalogue.EXCLUDED:
		_check(table.has(name), "excluded '%s' is a NetHack command" % name)
		_check(not covered.has(name), "excluded '%s' has no button" % name)
		_check(str(CommandCatalogue.EXCLUDED[name]).length() > 20, "excluded '%s' says why" % name)
	print("  %d player commands: %d with a button, %d excluded" % [player.size(),
			player.size() - CommandCatalogue.EXCLUDED.size(), CommandCatalogue.EXCLUDED.size()])
	for name in ["levelchange", "wizwish", "wizmap", "clicklook"]:
		_check(not covered.has(name), "no button for wizard-mode or internal '%s'" % name)


## name -> its flags text, for every entry of extcmdlist.
static func nethack_commands() -> Dictionary:
	var path := ProjectSettings.globalize_path("res://").path_join(CMD_C)
	var text := FileAccess.get_file_as_string(path)
	var out := {}
	var start := text.find("struct ext_func_tab extcmdlist[] = {")
	if start < 0:
		return out
	var end := text.find("\n};", start)
	var body := text.substr(start, end - start)
	var re := RegEx.create_from_string("\\{\\s*('(?:[^'\\\\]|\\\\.)*'|[A-Za-z_]+\\([^)]*\\)|[A-Z_]+),\\s*\"([^\"]+)\"")
	var matches := re.search_all(body)
	for i in matches.size():
		var m: RegExMatch = matches[i]
		var stop := matches[i + 1].get_start() if i + 1 < matches.size() else body.length()
		out[m.get_string(2)] = body.substr(m.get_end(), stop - m.get_end())
	return out


func _check_entries(catalogue: CommandCatalogue) -> void:
	var ids := {}
	for e in catalogue.entries():
		var id: String = e["id"]
		_check(not ids.has(id), "id '%s' is unique" % id)
		ids[id] = true
		_check(e["group"] in CommandCatalogue.GROUPS, "'%s' is in a group" % id)
		_check(e["label"] != "" and e["desc"] != "", "'%s' has a label and a description" % id)
		match e["kind"]:
			"keys": _check(e["keys"] != "", "'%s' sends keys" % id)
			"ext": _check(e["ext"] != "", "'%s' names its extended command" % id)
			"dir", "local": pass
			_: _check(false, "'%s' has a known kind" % id)
	_check(CommandCatalogue.DOCK.size() >= 8 and CommandCatalogue.DOCK.size() <= 10,
			"the dock has 8-10 commands")
	for id in CommandCatalogue.DOCK:
		_check(ids.has(id), "dock command '%s' is in the catalogue" % id)
	for group in CommandCatalogue.GROUPS:
		var n := catalogue.entries().filter(func(e): return e["group"] == group).size()
		_check(n > 0, "group %s has commands (%d)" % [group, n])
	var eat := catalogue.find("eat")
	_check(eat["keys"] == "e" and eat["icon"] == "tile:food ration", "eat sends e with a food icon")
	_check(catalogue.find("kick")["ext"] == "kick", "kick is #kick")
	_check(catalogue.find("fight")["kind"] == "dir" and catalogue.find("fight")["keys"] == "F",
			"fight asks a direction for F")


func _check_translations() -> void:
	var english := CommandCatalogue.new().entries()
	var groups_en := CommandCatalogue.GROUPS.map(func(g): return CommandCatalogue.new().group_label(g))
	for lang in LANGS:
		TranslationServer.set_locale(lang)
		var c := CommandCatalogue.new()
		var translated := c.entries()
		var untranslated := PackedStringArray()
		for i in english.size():
			for field in ["label", "desc"]:
				if translated[i][field] == english[i][field]:
					untranslated.append("%s.%s" % [english[i]["id"], field])
		for i in CommandCatalogue.GROUPS.size():
			if c.group_label(CommandCatalogue.GROUPS[i]) == groups_en[i]:
				untranslated.append("group " + CommandCatalogue.GROUPS[i])
		for msgid in ["More", "All commands", "Tap the map to choose a position"]:
			if TranslationServer.translate(msgid) == msgid:
				untranslated.append(msgid)
		_check(untranslated.is_empty(), "%s: every label and description translated %s"
				% [lang, untranslated])
	TranslationServer.set_locale("en")


func _check_icons(catalogue: CommandCatalogue) -> void:
	for name in CommandIcons.ICONS:
		var rows: Array = CommandIcons.ICONS[name]
		_check(rows.size() == CommandIcons.SIZE and rows.all(func(r): return r.length() == CommandIcons.SIZE),
				"icon %s is %dx%d" % [name, CommandIcons.SIZE, CommandIcons.SIZE])
	for name in CommandIcons.BADGES:
		var rows: Array = CommandIcons.BADGES[name]
		_check(rows.size() == CommandIcons.BADGE_SIZE
				and rows.all(func(r): return r.length() == CommandIcons.BADGE_SIZE),
				"badge %s is %dx%d" % [name, CommandIcons.BADGE_SIZE, CommandIcons.BADGE_SIZE])
	for e in catalogue.entries():
		var icon: String = e["icon"]
		if icon.begins_with("tile:"):
			var n := CommandIcons.tile_number(icon.substr(5))
			_check(n >= 0, "'%s' names a NetHack tile (%s)" % [e["id"], icon])
			for id in Tilesets.ids():
				_check(Tilesets.get_tileset(id).tile_texture(n) != null,
						"'%s' has its tile in %s" % [e["id"], id])
		else:
			_check(CommandIcons.texture(icon) != null, "'%s' has a drawn icon (%s)" % [e["id"], icon])
		if e["badge"] != "":
			_check(CommandIcons.badge(e["badge"]) != null, "'%s' has its badge" % e["id"])


## A button's tile icon follows a tileset change.
func _check_tileset_switch() -> void:
	Tilesets.select("dawnlike", self)
	var b := CommandButton.new().setup(CommandCatalogue.new().find("eat"), Vector2(64, 64))
	root.add_child(b)
	var before := (b.icon as AtlasTexture).atlas
	Tilesets.select("nethack", self)
	await process_frame
	await process_frame
	var after := (b.icon as AtlasTexture).atlas
	_check(before != after and after == Tilesets.get_tileset("nethack").texture,
			"a tile icon follows a tileset change")
	Tilesets.select("dawnlike", self)
	b.queue_free()
	_check_panel()


func _check_panel() -> void:
	var panel := CommandPanel.new()
	root.add_child(panel)
	var chosen := []
	panel.chosen.connect(func(id): chosen.append(id))
	await process_frame
	_check(not panel.is_open(), "the panel starts closed")
	panel.open()
	_check(panel.is_open(), "the panel opens")
	_check(panel.tabs.get_tab_count() == CommandCatalogue.GROUPS.size(), "one tab per group")
	var count := 0
	for e in CommandCatalogue.new().entries():
		if panel.button(e["id"]) != null:
			count += 1
	_check(count == CommandCatalogue.new().entries().size(), "every command has a button in the panel")
	var b := panel.button("pray")
	_check(b != null and b.tooltip_text.contains("#pray") and b.tooltip_text.contains("pray to the gods"),
			"a tooltip names the command and its key")
	_key(KEY_ESCAPE)
	_check(not panel.is_open(), "Esc closes the panel")
	panel.open()
	await process_frame
	var outside := InputEventMouseButton.new()
	outside.button_index = MOUSE_BUTTON_LEFT
	outside.pressed = true
	outside.position = Vector2(1, 1)
	outside.global_position = Vector2(1, 1)
	panel._gui_input(outside)
	_check(not panel.is_open(), "a tap outside closes the panel")
	panel.open()
	panel.button("look").pressed.emit()
	_check(chosen == ["look"] and not panel.is_open(), "a command closes the panel and is sent")
	panel.queue_free()
	_finish()


func _key(code: Key) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.pressed = true
	root.push_input(e)


func _finish() -> void:
	if failures.is_empty():
		print("COMMAND CATALOGUE TEST PASSED")
		quit(0)
	else:
		print("COMMAND CATALOGUE TEST FAILED:\n  - " + "\n  - ".join(failures))
		quit(1)


func _check(cond: bool, what: String) -> void:
	if not cond:
		print("  FAIL " + what)
		failures.append(what)
