## Headless play-check of the translations: in each of zh_TW, zh_CN, ko and
## ja it opens the title screen, Settings and About, starts a game, and tours
## the HUD, the command panel, the game menu, the hunger help, the Equipment
## view and NetHack's own menus, text windows and prompts (inventory, ^X,
## help, the extended command entry, look, search), reading every piece of
## text on screen. Fails on
## - text still in English, whole or glued to a translation (a run of three or
##   more Latin letters that is not a name, an abbreviation or something the
##   player types: i18n/latin_allowed.txt and i18n/miss_exempt.txt);
## - a character no font of the control can draw (a tofu box);
## - a one-line label or button cut short with an ellipsis;
## - a broken character (U+FFFD), where bytes of a character were cut.
##
## The tour's game has a fixed seed (NETHACK_SEED), so it meets the same level
## and the same events every run. English lines also go to NetHack's miss
## log, user://locale_play_check/<lang>.misses.txt, and the whole message log
## to <lang>.log.txt.
##
##   godot --headless --path godot -s res://tests/i18n/locale_play_check.gd -- [lang...] [--explore N [--role R]]
##
## --explore N also runs, searches, picks up and takes the stairs for N moves
## after the tour (in a new game as role R with a random seed, when given) and reports, but does
## not fail on, the text it meets: what a random level shows differs
## from run to run. Every finding is printed and written to
## user://locale_play_check/<lang>.txt. Exits 0 when the tour found nothing.
extends SceneTree

const DIR := "user://locale_play_check"
const TIMEOUT_SEC := 90.0
## Longer than NetHack's 32-byte name buffer, which cuts it inside a
## character: the welcome and the status line must show it cut whole.
const PLAYER := "エージェント・テストプレイヤー"
## The tour's game seed.
const SEED := 20261210
## Words that stay in Latin letters on purpose, one per line.
const ALLOWED_PATH := "../i18n/latin_allowed.txt"

## What the tour sends, each with the answers to the dialogs it opens: what a
## starting Valkyrie (a long sword, b dagger, c small shield, d food
## rations) can do on the first level.
const TOUR := [
	["i"], ["\u0018"], ["?", "first"], ["#"], [":"], ["20s"], ["x"], ["x"], ["\u0010"],
	["w", "b"], ["w", "a"], ["T"], ["W", "c"], ["d", "b"], [",", "first"], ["e", "d", "y"],
	["E", "-", "text:Elbereth"], ["#pray", "y"], ["#chat", "dir:l"], ["#kick", "dir:h"],
	["#sit"], ["#overview"], ["#conduct"], ["\\"], ["#terrain", "first"], ["#enhance"],
	["#vanquished"], ["#force"], ["#loot", "y"], ["#turn"], ["#monster"], ["#ride", "dir:j"],
	["#wipe"], ["#jump"], ["#untrap", "dir:k"], ["<"], [">"], ["a"], ["q"], ["r"], ["z"],
	["Z"], ["P"], ["R"], ["Q"], ["t", "b", "dir:l"], ["F", "dir:j"], ["+"], ["^", "dir:l"],
	["o", "dir:l"], ["c", "dir:l"], ["#name", "first"], ["O"], ["_"], ["v"], ["#version"],
]

const DIRECTIONS := {
	"h": Vector2i(-1, 0), "l": Vector2i(1, 0), "k": Vector2i(0, -1), "j": Vector2i(0, 1),
	"y": Vector2i(-1, -1), "u": Vector2i(1, -1), "b": Vector2i(-1, 1), "n": Vector2i(1, 1),
}

var langs: PackedStringArray = []
var explore := 0
## The role of the game explored after the tour; the tour is a Valkyrie's.
var explore_role := ""
var lang := ""
var view := ""
## lang -> PackedStringArray of findings
var findings := {}
var explore_findings := {}
var exempt: Array[RegEx] = []
var allowed := {PLAYER: true}
## One pattern for each allowed name or phrase, matched as whole words.
var allowed_rx: Array[RegEx] = []
var seen := {}
var router: Node
var game: Node
var exploring := false


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var i := 0
	while i < args.size():
		if args[i] == "--explore" and i + 1 < args.size():
			explore = int(args[i + 1])
			i += 1
		elif args[i] == "--role" and i + 1 < args.size():
			explore_role = args[i + 1]
			i += 1
		elif args[i] in Language.CODES and args[i] != "en":
			langs.append(args[i])
		i += 1
	if langs.is_empty():
		langs = PackedStringArray(["zh_TW", "zh_CN", "ko", "ja"])
	_load_exempt()
	_remove_dir(DIR)
	DirAccess.make_dir_recursive_absolute(DIR)
	for settings in [Language, DialogStyle, Tilesets, AnimationSettings]:
		settings.settings_path = DIR.path_join("settings.cfg")
	Tilesets.reload_setting()
	AnimationSettings.reload()
	router = root.get_node_or_null("PromptRouter")
	if router != null:
		router.return_to_title = false
	_run.call_deferred()


func _run() -> void:
	for code in langs:
		lang = code
		findings[lang] = PackedStringArray()
		explore_findings[lang] = PackedStringArray()
		seen = {}
		print("== ", lang)
		Language.choose(lang)
		await _title_settings_about()
		await _game()
		_write_report()
	_finish()


# --- views outside a game ---------------------------------------------------------------

func _title_settings_about() -> void:
	var title: Control = (load("res://scenes/title/title.tscn") as PackedScene).instantiate()
	root.add_child(title)
	await _frames()
	_read("title", title)
	title.open_settings()
	await _frames()
	_read("settings", title)
	for v in title.find_children("*", "Control", true, false):
		if v.has_method("close_view"):
			v.close_view()
	await _frames()
	var about: Control = (load("res://scenes/about/about.tscn") as PackedScene).instantiate()
	title.add_child(about)
	await _frames()
	_read("about", about)
	title.queue_free()
	await _frames()


# --- a game -----------------------------------------------------------------------------

func _game() -> void:
	game = (load("res://scenes/game/game.tscn") as PackedScene).instantiate()
	game.autostart = false
	root.add_child(game)
	await _frames()
	if router != null and router.session != game.session:
		router.attach(game.session)
	OS.set_environment("NETHACK_I18N_MISSLOG", ProjectSettings.globalize_path(DIR.path_join(lang + ".misses.txt")))
	# The matcher opens the miss log once: each language gets its own.
	CoreText._miss_log = null
	CoreText._miss_seen = {}
	GameText.language = lang
	# The same level and the same events every run, so the tour cannot pass or
	# fail by chance (engine/src/nh_sys.c).
	OS.set_environment("NETHACK_SEED", str(SEED))
	var ok: bool = game.start({
		"playground": DIR.path_join("game-" + lang), "name": PLAYER, "role": "Valkyrie",
		"race": "human", "gender": "female", "alignment": "neutral", "language": lang,
		"options": ["!legacy", "!tutorial", "!autopickup"],
	})
	if not ok:
		_found("game", "the game did not start")
		return
	if not await _command():
		_found("game", "the game never asked for a command")
		return
	_read("hud", game.hud)
	game.hud.open_panel()
	await _frames()
	_read("command panel", game.hud)
	game.hud.close_panel()
	game.show_hunger_help()
	await _frames()
	_read("hunger help", game)
	game.close_overlay()
	game.open_equipment()
	await _frames()
	_read("equipment", game)
	game.close_overlay()
	if router != null:
		router.open_game_menu()
		await _frames()
		_read("game menu", router._host if router._host else root)
		if is_instance_valid(router._game_menu):
			router._game_menu.cancel()
		await _frames()
	for step in TOUR:
		await _nethack(step[0], step.slice(1))
	_read_log()
	if explore > 0 and explore_role != "":
		await _end_game()
		if not await _new_game(explore_role):
			return
	if explore > 0:
		# Run in random directions, search, pick things up, and every so
		# often travel to the down stairs and take them.
		exploring = true
		var runs := "HJKLYUBN"
		for n in explore:
			if not game.session.is_running():
				break
			if n % 30 == 29:
				await _nethack("_", ["keys:>."])
				await _nethack(">", ["y"])
			elif n % 12 == 11:
				await _nethack("10s", [])
			elif n % 9 == 8:
				await _nethack(",", ["first"])
			else:
				await _nethack(runs[randi() % runs.length()], ["y"])
		_read_log()
		exploring = false
	await _end_game()


func _end_game() -> void:
	if game.session.is_running():
		game.session.save_and_exit()
	await _frames(30)
	if router != null:
		router.detach()
	game.queue_free()
	await _frames()


## A second game, for exploring as `role`.
func _new_game(role: String) -> bool:
	OS.unset_environment("NETHACK_SEED")
	game = (load("res://scenes/game/game.tscn") as PackedScene).instantiate()
	game.autostart = false
	root.add_child(game)
	await _frames()
	if router != null and router.session != game.session:
		router.attach(game.session)
	var ok: bool = game.start({
		"playground": DIR.path_join("explore-" + lang), "name": PLAYER, "role": role,
		"race": "random", "gender": "random", "alignment": "random",
		"language": lang, "options": ["!legacy", "!tutorial", "!autopickup"],
	})
	if not ok or not await _command():
		_found("explore", "the %s game did not start" % role)
		return false
	return true


## Send `keys` (an extended command when it starts with "#" and has more),
## then read every dialog NetHack opens until it asks for the next command.
## Each dialog takes the next of `answers` ("y": that key; "dir:j": that
## direction; "first": the menu's first item; "text:..." that text), and is
## cancelled when there is none.
func _nethack(keys: String, answers: Array) -> void:
	if not game.awaiting_command:
		return
	game.awaiting_command = false
	if keys.begins_with("#") and keys.length() > 1:
		game.session.send_extended_command(keys.substr(1))
	else:
		game.session.send_keys(keys)
	var where := "nethack " + _shown_keys(keys)
	var start := Time.get_ticks_msec()
	var opened := 0
	while Time.get_ticks_msec() - start < TIMEOUT_SEC * 1000:
		await process_frame
		if router != null and router.is_dialog_open():
			await _frames(2)
			if not router.is_dialog_open():
				continue
			_read(where, router.current)
			var answer: String = str(answers[opened]) if opened < answers.size() else ""
			opened += 1
			if opened > 12:
				router.current.dismiss()
			elif not _answer(router.current, answer):
				router.current.cancel()
			continue
		if game.picking_position:
			var pick: String = str(answers[opened]) if opened < answers.size() else ""
			opened += 1
			if pick.begins_with("keys:") and opened <= 2:
				game._end_pick()
				game.session.send_keys(pick.substr(5))
			else:
				game.cancel_pick()
			continue
		if game.awaiting_command:
			await _frames(2)
			return
	_found(where, "no command asked for within %d s" % TIMEOUT_SEC)


func _answer(dialog: Control, answer: String) -> bool:
	if answer == "":
		return false
	if dialog is QuestionDialog:
		(dialog as QuestionDialog).choose(answer.substr(0, 1))
		return true
	if dialog is DirectionDialog and answer.begins_with("dir:"):
		var d: Vector2i = DIRECTIONS.get(answer.substr(4, 1), Vector2i.ZERO)
		(dialog as DirectionDialog).choose(Vector3i(d.x, d.y, 0))
		return true
	if dialog is MenuDialog and answer == "first":
		var menu := dialog as MenuDialog
		for item in menu.items:
			if item.get("selectable", false):
				menu._on_row(int(item.get("index", 0)))
				break
		if not menu.is_finished():
			menu.confirm()
		return true
	if dialog is TextEntryDialog and answer.begins_with("text:"):
		(dialog as TextEntryDialog).line_edit.text = answer.substr(5)
		(dialog as TextEntryDialog).confirm()
		return true
	return false


func _command() -> bool:
	var start := Time.get_ticks_msec()
	while Time.get_ticks_msec() - start < TIMEOUT_SEC * 1000:
		if router != null and router.is_dialog_open():
			router.current.cancel()
		if game.awaiting_command:
			return true
		await process_frame
	return false


func _read_log() -> void:
	var f := FileAccess.open(DIR.path_join(lang + ".log.txt"), FileAccess.WRITE)
	for line in game.hud.message_log.lines:
		_check_text("message log", str(line), null)
		if f != null:
			f.store_line(str(line))


# --- reading what is on screen ----------------------------------------------------------

func _read(where: String, node: Node) -> void:
	view = where
	if node is Control:
		_read_control(node)
	for c in node.find_children("*", "Control", true, false):
		_read_control(c)


func _read_control(c: Control) -> void:
	if not c.is_visible_in_tree():
		return
	var texts := PackedStringArray()
	if c is Label or c is Button or c is LinkButton:
		texts.append(c.text)
	elif c is RichTextLabel:
		texts.append((c as RichTextLabel).get_parsed_text())
	elif c is LineEdit:
		texts.append((c as LineEdit).placeholder_text)
	elif c is OptionButton:
		for i in (c as OptionButton).item_count:
			texts.append((c as OptionButton).get_item_text(i))
	elif c is ItemList:
		for i in (c as ItemList).item_count:
			texts.append((c as ItemList).get_item_text(i))
	if c is OptionButton:
		texts.append((c as OptionButton).text)
	if c.tooltip_text != "":
		texts.append(c.tooltip_text)
	for t in texts:
		_check_text(view, t, c)
	_check_cut(c)


func _check_text(where: String, text: String, c: Control) -> void:
	for line in text.split("\n"):
		var s := " ".join(line.strip_edges().split(" ", false))
		if s.is_empty():
			continue
		var key := where + "|" + s
		if seen.has(key):
			continue
		seen[key] = true
		# Licences are shown as written: only their glyphs are checked.
		var english := _english_words(s) if c == null or c.name != "LicenceText" else PackedStringArray()
		if s.contains("\uFFFD"):
			_found(where, "broken character (U+FFFD) in: %s" % s)
		if not english.is_empty():
			var mixed := _has_cjk(s)
			_found(where, "%s: %s   [%s]" % ["half-translated" if mixed else "English", s, ", ".join(english)])
		if c != null:
			var lacking := _missing_glyphs(s, c)
			if lacking != "":
				_found(where, "no glyph for %s in: %s" % [lacking, s])


## Words of three or more Latin letters left once the exempt lines, the
## allowed words, placeholders and URLs are set aside.
func _english_words(s: String) -> PackedStringArray:
	for rx in exempt:
		if rx.search(s) != null:
			return PackedStringArray()
	var out := PackedStringArray()
	var stripped := s
	# What the game quotes stays as written: a scroll's label 「ZELGO MER」,
	# a worn engraving 「||bcr tn」. A quote with a word of four or more
	# small letters is a sentence, and is checked.
	# Korean quotes a label in apostrophes, which English also uses in
	# words ("don't"), so only capitals count there.
	var quoted := RegEx.create_from_string(r"[「“]([^」”]*)[」”]")
	for m in quoted.search_all(stripped):
		if RegEx.create_from_string(r"[a-z]{4,}").search(m.get_string(1)) == null:
			stripped = stripped.replace(m.get_string(), " ")
	stripped = RegEx.create_from_string(r"'[A-Z0-9 .]+'").sub(stripped, " ", true)
	for url in [r"(?:https?://)?[A-Za-z0-9.-]+\.(?:com|org|net|io)(?:/[^\s，、）)]*)?", r"#[a-z]+"]:
		var rx := RegEx.create_from_string(url)
		stripped = rx.sub(stripped, " ", true)
	# The keys a prompt offers ("[abcde or ?*]", "[$a%B]"): letters in
	# NetHack's order, not words.
	var keys := RegEx.create_from_string(r"\[([^\]]*)\]")
	for m in keys.search_all(stripped):
		for token in m.get_string(1).split(" ", false):
			if _is_key_list(token):
				stripped = stripped.replace(token, " ")
	for rx in allowed_rx:
		stripped = rx.sub(stripped, " ", true)
	var words := RegEx.create_from_string(r"[A-Za-z][A-Za-z0-9_']*[A-Za-z0-9]")
	for m in words.search_all(stripped):
		var w := m.get_string()
		if w.length() < 3:
			continue
		# Roman numerals and units (II, III, IV, km)
		if RegEx.create_from_string(r"^[IVXLC]+$").search(w) != null:
			continue
		out.append(w)
	return out


func _rx_escape(s: String) -> String:
	var out := ""
	for i in s.length():
		var c := s[i]
		out += ("\\" + c) if "\\^$.|?*+()[]{}/-".contains(c) else c
	return out


func _is_key_list(token: String) -> bool:
	var last := -1
	for i in token.length():
		var c := token.unicode_at(i)
		if (c >= 65 and c <= 90) or (c >= 97 and c <= 122):
			if c <= last:
				return false
			last = c
	return true


func _has_cjk(s: String) -> bool:
	for i in s.length():
		if s.unicode_at(i) >= 0x2E80:
			return true
	return false


func _missing_glyphs(s: String, c: Control) -> String:
	var font: Font = c.get_theme_font("normal_font") if c is RichTextLabel else c.get_theme_font("font")
	if font == null:
		font = ThemeDB.fallback_font
	var out := ""
	for i in s.length():
		var ch := s.unicode_at(i)
		if ch <= 0x20 or ch == 0xA0 or ch == 0x200B:
			continue
		if not _font_has(font, ch, 0) and out.find(char(ch)) < 0:
			out += char(ch)
	return out


func _font_has(font: Font, ch: int, depth: int) -> bool:
	if font == null or depth > 4:
		return false
	if font is FontVariation:
		var base := (font as FontVariation).base_font
		if _font_has(base, ch, depth + 1):
			return true
	elif font.has_char(ch):
		return true
	for f in font.fallbacks:
		if _font_has(f, ch, depth + 1):
			return true
	return false


## A one-line label or button whose text is wider than the control and is
## cut with an ellipsis, and a wrapped label with more lines than it shows.
func _check_cut(c: Control) -> void:
	var text := ""
	var trims := false
	if c is Label:
		var l := c as Label
		if l.autowrap_mode != TextServer.AUTOWRAP_OFF and l.max_lines_visible > 0 \
				and l.get_line_count() > l.max_lines_visible:
			_found(view, "cut short in %s (%d of %d lines): %s"
					% [c.name, l.max_lines_visible, l.get_line_count(), l.text])
			return
		text = l.text
		trims = l.autowrap_mode == TextServer.AUTOWRAP_OFF and (l.clip_text
				or l.text_overrun_behavior != TextServer.OVERRUN_NO_TRIMMING)
	elif c is Button:
		var b := c as Button
		text = b.text
		trims = b.autowrap_mode == TextServer.AUTOWRAP_OFF and (b.clip_text
				or b.text_overrun_behavior != TextServer.OVERRUN_NO_TRIMMING)
	if not trims or text.is_empty() or text.contains("\n") or c.size.x <= 1.0:
		return
	var font := c.get_theme_font("font")
	var size := c.get_theme_font_size("font_size")
	var room := c.size.x
	if c is Button:
		var style := c.get_theme_stylebox("normal")
		if style:
			room -= style.get_margin(SIDE_LEFT) + style.get_margin(SIDE_RIGHT)
		var icon := (c as Button).icon
		if icon:
			room -= icon.get_width() + c.get_theme_constant("h_separation")
	if font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x > room + 1.0:
		_found(view, "cut short in %s (%.0f px): %s" % [c.name, c.size.x, text])


func _found(where: String, what: String) -> void:
	var line := "%s: %s" % [where, what]
	if exploring:
		explore_findings[lang].append(line)
	else:
		findings[lang].append(line)
	print("  ", "(reported) " if exploring else "", line)


# --- output -----------------------------------------------------------------------------

func _write_report() -> void:
	var f := FileAccess.open(DIR.path_join(lang + ".txt"), FileAccess.WRITE)
	if f == null:
		return
	for line in findings[lang]:
		f.store_line(line)
	for line in explore_findings[lang]:
		f.store_line("(reported) " + line)


func _finish() -> void:
	var total := 0
	for code in langs:
		var n: int = findings[code].size()
		total += n
		print("%s: %d findings, %d reported" % [code, n, explore_findings[code].size()])
	print("report: ", ProjectSettings.globalize_path(DIR))
	if total == 0:
		print("PASS")
		quit(0)
	else:
		print("FAIL (%d)" % total)
		quit(1)


# --- helpers ----------------------------------------------------------------------------

func _load_exempt() -> void:
	var words := FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join(ALLOWED_PATH))
	for line in words.split("\n"):
		if not line.strip_edges().is_empty() and not line.begins_with("#"):
			allowed[line.strip_edges()] = true
	# Longest first, so a phrase is set aside before a name inside it.
	var phrases: Array = allowed.keys()
	phrases.sort_custom(func(a, b): return a.length() > b.length())
	for phrase in phrases:
		allowed_rx.append(RegEx.create_from_string(
				"(?<![A-Za-z0-9_])%s(?:'s)?(?![A-Za-z0-9_])" % _rx_escape(phrase)))
	var path := ProjectSettings.globalize_path("res://").path_join("../i18n/miss_exempt.txt")
	var text := FileAccess.get_file_as_string(path)
	for line in text.split("\n"):
		if line.strip_edges().is_empty() or line.begins_with("#"):
			continue
		var rx := RegEx.create_from_string(line)
		if rx.is_valid():
			exempt.append(rx)


func _shown_keys(keys: String) -> String:
	var out := ""
	for i in keys.length():
		var ch := keys.unicode_at(i)
		out += ("^" + char(ch + 64)) if ch < 32 else char(ch)
	return out


func _frames(n := 6) -> void:
	for i in n:
		await process_frame


func _remove_dir(path: String) -> void:
	var d := DirAccess.open(path)
	if d == null:
		return
	for f in d.get_files():
		d.remove(f)
	for sub in d.get_directories():
		_remove_dir(path.path_join(sub))
	DirAccess.remove_absolute(path)
