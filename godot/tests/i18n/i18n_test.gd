## Headless test for the languages: interface catalogues, game text, data
## files, the language setting and the CJK font.
##
##   godot --headless --path godot -s res://tests/i18n/i18n_test.gd
##
## 1. The core-text matcher on its cases
##    (core_text_cases.txt, on the shipped table and on the fixture), and its
##    speed on the shipped table.
## 2. A sample of NetHack's text from each catalogue area in each language,
##    and what GameText shows for a status condition.
## 3. Every interface catalogue is loaded and translates its strings.
## 4. The OS locale mapping, and the setting saved and read back beside other
##    settings; the title screen's picker switches the interface at once.
## 5. The bundled font has every character the translations use.
## 6. A game started in Japanese gets the translated data files and its
##    messages translate; the next, in English, gets the English files back.
## Exits 0 on pass.
extends SceneTree

const CASES := "res://tests/i18n/core_text_cases.txt"
const FIXTURE := "res://tests/i18n/core_text_fixture.txt"
const SETTINGS := "user://i18n_test/settings.cfg"
const PLAYGROUND := "user://i18n_test/playground"
const TIMEOUT_SEC := 60.0
## [area, English] for each catalogue area; each must translate in every
## language.
const SAMPLES := [
	["names", "a +0 dagger"],
	["names", "2 uncursed food rations"],
	["msg_combat", "You hit the newt."],
	["msg_combat", "You kill the jackal!"],
	["msg_items", "You see here a dagger."],
	["msg_items", "f - an uncursed food ration."],
	["msg_other", "This door is locked."],
	["msg_other", "Never mind."],
	["ui_text", "Who are you?"],
	["status", "Dlvl:3"],
	["status", "Hungry"],
	["status", "The Gnomish Mines"],
	["prompt", "Really save? [yn] (n)"],
]

var failures: PackedStringArray = []
var session: NetHackSession
var phase := 0
var messages: PackedStringArray = []
var elapsed := 0.0
var _router: Node


func _initialize() -> void:
	_router = root.get_node("PromptRouter")
	_router.return_to_title = false
	_remove_dir("user://i18n_test")
	Language.settings_path = SETTINGS
	_check_cases()
	_check_samples()
	_check_catalogues()
	_check_locale_mapping()
	_check_setting()
	_check_font()
	_run_scenes.call_deferred()


## What needs the scene tree running: the title screen, then the games.
func _run_scenes() -> void:
	_check_title_picker()
	_start_game("ja")


# --- 1. matcher ---------------------------------------------------------------

func _check_cases() -> void:
	print("== core-text cases")
	var t0 := Time.get_ticks_msec()
	CoreText.translate("Never mind.", "ja")
	print("  table load and index: %d ms" % (Time.get_ticks_msec() - t0))
	var fixture := CoreText.Matcher.new(_read_catalogue(FIXTURE))
	var n := 0
	for line in FileAccess.get_file_as_string(CASES).split("\n"):
		if line.is_empty() or line.begins_with("#"):
			continue
		var c := line.split("\t")
		if c.size() != 4:
			_check(false, "bad case line %s" % line)
			continue
		var text := _unescape(c[2])
		var want := _unescape(c[3])
		var got := fixture.translate(text, CoreText.lang_index(c[1])) if c[0] == "fixture" \
				else CoreText.translate(text, c[1])
		n += 1
		if got != want:
			_check(false, "[%s %s] %s\n    got  %s\n    want %s" % [c[0], c[1], text, got, want])
	_check(n > 50, "%d matcher cases ran" % n)
	# The shipped table, a mix of lines that translate and lines that do not.
	var lines := ["You hit the newt.", "This door is locked.", "You see here 3 uncursed arrows.",
			"Zyx nothing matches this line at all.", "The jackal bites!", "Welcome to level 4."]
	var t1 := Time.get_ticks_usec()
	var runs := 0
	for i in 50:
		for l in lines:
			CoreText.translate(l + " " if i % 2 else l, CoreText.LANGS[i % 4])
			runs += 1
	var us := float(Time.get_ticks_usec() - t1) / runs
	print("  %.0f us per line on the shipped table" % us)
	_check(us < 5000.0, "a line translates in under 5 ms (%.0f us)" % us)


# --- 2. game text samples --------------------------------------------------------

func _check_samples() -> void:
	print("== game text samples")
	for lang in CoreText.LANGS:
		GameText.language = lang
		for s in SAMPLES:
			var got := GameText.t(s[1])
			print("  %s %-10s %s -> %s" % [lang, s[0], s[1], got])
			_check(got != s[1] and _non_ascii(got), "%s %s translates: %s" % [lang, s[0], s[1]])
		_check(GameText.t("Zyx no row for this.") == "Zyx no row for this.",
				"%s: untranslated text stays English" % lang)
		_check(GameText.condition("Conf") != "Conf" and _non_ascii(GameText.condition("Conf")),
				"%s: a status condition translates" % lang)
		var page := GameText.page(PackedStringArray(["This door is locked.", "", "Zyx stays."]))
		_check(page.split("\n").size() == 3 and page.ends_with("Zyx stays.") and _non_ascii(page),
				"%s: a text window translates line by line" % lang)
	GameText.language = "en"
	_check(GameText.t("This door is locked.") == "This door is locked.", "English shows NetHack's text")
	_check(GameText.condition("Conf") == "Conf", "English keeps NetHack's condition names")


# --- 3. interface catalogues ------------------------------------------------------

func _check_catalogues() -> void:
	print("== interface catalogues")
	var loaded := TranslationServer.get_loaded_locales()
	for code in Language.CODES:
		_check(loaded.has(code), "%s catalogue loaded" % code)
	var expect := {"zh_TW": "取消", "zh_CN": "取消", "ko": "취소", "ja": "キャンセル", "en": "Cancel"}
	for code in expect:
		var catalogue := TranslationServer.get_translation_object(code)
		_check(catalogue != null and catalogue.get_message("Cancel") == expect[code],
				"%s: Cancel is %s" % [code, expect[code]])
		if code == "en" or catalogue == null:
			continue
		for abbrev in GameText.CONDITIONS:
			var full: String = GameText.CONDITIONS[abbrev]
			if catalogue.get_message(full) == "":
				_check(false, "%s: condition %s has no translation" % [code, full])
	TranslationServer.set_locale("ja")
	var anim: String = SettingsView._mode_label("reduced")
	TranslationServer.set_locale("en")
	_check(anim == "控えめ", "the Settings view's animation choices translate: " + anim)


# --- 4. language setting -----------------------------------------------------------

func _check_locale_mapping() -> void:
	print("== OS locale mapping")
	var cases := {
		"zh_TW": "zh_TW", "zh_HK": "zh_TW", "zh_MO": "zh_TW", "zh_Hant": "zh_TW",
		"zh_Hant_HK": "zh_TW", "zh_Hans_HK": "zh_CN", "zh_Hant_CN": "zh_TW", "zh-TW": "zh_TW", "zh_CN": "zh_CN", "zh_Hans": "zh_CN",
		"zh_SG": "zh_CN", "zh": "zh_CN", "ko": "ko", "ko_KR": "ko", "ja_JP": "ja", "ja": "ja",
		"en_US": "en", "fr_FR": "en", "": "en", "jv": "en",
	}
	for locale in cases:
		_expect(Language.from_locale(locale), cases[locale], "locale '%s'" % locale)


func _check_setting() -> void:
	print("== language setting")
	_expect(Language.saved(), "", "nothing saved yet")
	_expect(Language.current(), Language.from_locale(OS.get_locale()), "the OS locale decides")
	var other := ConfigFile.new()
	other.set_value("tiles", "set", "kept")
	DirAccess.make_dir_recursive_absolute(SETTINGS.get_base_dir())
	other.save(SETTINGS)
	Language.choose("zh_CN")
	_expect(Language.saved(), "zh_CN", "the pick is saved")
	_expect(Language.current(), "zh_CN", "the pick wins over the OS locale")
	_expect(TranslationServer.get_locale(), "zh_CN", "the interface switched")
	var cfg := ConfigFile.new()
	cfg.load(SETTINGS)
	_expect(cfg.get_value("language", "code", ""), "zh_CN", "settings.cfg [language] code")
	_expect(cfg.get_value("tiles", "set", ""), "kept", "other sections are kept")
	Language.choose("xx")
	_expect(Language.saved(), "zh_CN", "an unknown language is refused")
	Language.choose("en")


func _check_title_picker() -> void:
	print("== language picker in Settings, over the title screen")
	var title: Control = (load("res://scenes/title/title.tscn") as PackedScene).instantiate()
	root.add_child(title)
	title.name_edit.text = "Typed"
	_check(title.find_children("*", "OptionButton", true, false).is_empty(),
			"the title screen has no language picker of its own")
	title.open_settings()
	var view: SettingsView = title.find_children("*", "SettingsView", true, false)[0]
	var picker := view.language_picker
	_expect(picker.item_count, 5, "five languages listed")
	_expect(picker.get_item_text(picker.selected), "English", "English is selected")
	view.set_language("ko")
	_expect(title.new_button.text, "새 게임", "New Game is Korean at once")
	_check(is_instance_valid(view) and view.get_parent() == title and not view.is_queued_for_deletion(),
			"Settings stays open over the title")
	_expect(view.language_picker.get_item_text(view.language_picker.selected), "한국어",
			"the picker shows Korean")
	_expect((view.find_children("*", "Label", true, false)[0] as Label).text, "설정",
			"the Settings view is Korean at once")
	_expect(title.name_edit.text, "Typed", "the typed name is kept")
	_expect(Language.saved(), "ko", "the pick is saved")
	view.set_language("en")
	_expect(title.new_button.text, "New Game", "and back to English")
	view.close_view()
	title.queue_free()


# --- 5. font -----------------------------------------------------------------------

func _check_font() -> void:
	print("== CJK font")
	var font := Language.cjk_font()
	_check(font != null, "the CJK font loads")
	if font == null:
		return
	Language.install_fonts()
	_check(ThemeDB.fallback_font.fallbacks.has(font), "it is the fallback of the default font")
	_check(DialogStyle.mono_font().fallbacks.has(font), "and of the text windows' fixed-width font")
	var text := PackedStringArray()
	for code in Language.CODES:
		text.append(FileAccess.get_file_as_string("res://locale/%s.po" % code))
	text.append(FileAccess.get_file_as_string(CoreText.TABLE_PATH))
	# Latin-1 punctuation, dashes, arrows and the rest draw from the default
	# font or, failing that, from the CJK font.
	var latin: Font = ThemeDB.fallback_font
	while latin is FontVariation and (latin as FontVariation).base_font != null:
		latin = (latin as FontVariation).base_font
	var missing := {}
	var checked := {}
	for t in text:
		for i in t.length():
			var c := t.unicode_at(i)
			if c <= 0x7E or c == 0xA0 or checked.has(c):
				continue
			checked[c] = true
			if not font.has_char(c) and not latin.has_char(c):
				missing[c] = true
	_check(missing.is_empty(), "the fonts have all %d non-ASCII characters the catalogues use (missing: %s)"
			% [checked.size(), "".join(missing.keys().map(func(c): return "U+%04X" % c))])


# --- 6. a game in Japanese, then English ------------------------------------------------

func _start_game(lang: String) -> void:
	phase += 1
	print("== game %d in %s" % [phase, lang])
	messages = []
	elapsed = 0.0
	session = NetHackSession.new()
	root.add_child(session)
	if _router.session != session:
		_router.attach(session)
	session.message.connect(func(text, _a): messages.append(text))
	session.input_requested.connect(_on_input, CONNECT_ONE_SHOT)
	var ok := session.start_game({
		"playground": PLAYGROUND, "name": "Itest%d" % phase, "role": "Valkyrie",
		"race": "human", "gender": "female", "alignment": "neutral", "language": lang,
		"options": ["!legacy", "!tutorial", "!autopickup"],
	})
	_check(ok, "start_game in %s" % lang)
	if not ok:
		_finish()


func _on_input() -> void:
	var help := FileAccess.get_file_as_string(PLAYGROUND.path_join("help"))
	var english := FileAccess.get_file_as_string("res://nethack/dat/help")
	var installed := FileAccess.get_file_as_string(PLAYGROUND.path_join("manifest.txt"))
	if phase == 1:
		_check(_non_ascii(help) and help != english, "the playground has the Japanese help file")
		_check(installed.contains("language ja"), "the playground records its language")
		# Both sides read empty when a file is missing, so each must also be
		# Japanese text of its own.
		var ja_quest := FileAccess.get_file_as_string("res://nethack/dat/i18n/ja/quest.lua")
		_check(_non_ascii(ja_quest), "the build staged the Japanese quest text")
		_check(FileAccess.get_file_as_string(PLAYGROUND.path_join("quest.lua")) == ja_quest,
				"the Japanese quest text is installed")
		var ja_data := FileAccess.get_file_as_bytes("res://nethack/dat/i18n/ja/data")
		_check(_non_ascii(ja_data.get_string_from_utf8()), "the build staged the Japanese encyclopedia")
		var data := FileAccess.get_file_as_bytes(PLAYGROUND.path_join("data"))
		_check(data == ja_data, "the Japanese encyclopedia is installed")
		GameText.language = "ja"
		var shown := 0
		for m in messages:
			var t := GameText.t(m)
			print("  %s -> %s" % [m, t])
			if t != m:
				shown += 1
		GameText.language = "en"
		_check(shown > 0, "the game's opening messages translate (%d of %d)" % [shown, messages.size()])
	else:
		_check(help == english, "the next game, in English, has the English help file")
		_check(not installed.contains("language"), "and the playground records no language")
	session.save_and_exit()
	var start := Time.get_ticks_msec()
	while session.is_running() and Time.get_ticks_msec() - start < 5000:
		OS.delay_msec(10)
	_router.detach()
	session.queue_free()
	# the freed session lets go of the engine at the end of the frame
	await process_frame
	await process_frame
	if phase == 1:
		_start_game("en")
	else:
		_finish()


func _process(delta: float) -> bool:
	elapsed += delta
	if phase > 0 and elapsed > TIMEOUT_SEC:
		_check(false, "game %d reached its first command in time" % phase)
		_finish()
	return false


func _finish() -> void:
	if is_instance_valid(session) and session.is_running():
		session.save_and_exit()
	# The playground is left for the next run to remove: the game thread made
	# it the process's working directory.
	if failures.is_empty():
		print("PASS")
		quit(0)
	else:
		print("FAIL (%d):" % failures.size())
		for f in failures:
			print("  - ", f)
		quit(1)


# --- helpers --------------------------------------------------------------------------

func _non_ascii(s: String) -> bool:
	for i in s.length():
		if s.unicode_at(i) > 127:
			return true
	return false


func _read_catalogue(path: String) -> Array:
	var rows := []
	for line in FileAccess.get_file_as_string(path).split("\n"):
		if line.strip_edges().is_empty() or line.begins_with("#"):
			continue
		var cols := line.split("|")
		if cols.size() != 5:
			continue
		var row := [" ".join(cols[0].split(" ", false))]
		for k in range(1, 5):
			row.append(cols[k].strip_edges())
		rows.append(row)
	return rows


func _unescape(s: String) -> String:
	var out := ""
	var i := 0
	while i < s.length():
		if s[i] == "\\" and i + 1 < s.length():
			var n := s[i + 1]
			out += "\n" if n == "n" else ("\t" if n == "t" else n)
			i += 2
		else:
			out += s[i]
			i += 1
	return out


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
