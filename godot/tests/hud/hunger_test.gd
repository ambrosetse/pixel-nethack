## Headless test for the hunger indicator in the status bar.
##
##   godot --headless --path godot -s res://tests/hud/hunger_test.gd
##
## Checks each hunger state's colour, word and pulse under every animation
## mode, that the conditions line no longer shows hunger, that the toast
## fires once per change into Hungry, Weak or Fainting, the help dialog in
## every language, and all of it in both UI styles. Eat sending NetHack's
## eat command is checked with a running game in game/game_scene_test.gd.
## Exits 0 on pass.
extends SceneTree

const SETTINGS := "user://hunger_test/settings.cfg"
const LANGS := ["en", "zh_TW", "zh_CN", "ko", "ja"]
const STATES := ["Satiated", "", "Hungry", "Weak", "Fainting", "Fainted", "Starved"]

var failures: PackedStringArray = []


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(SETTINGS.get_base_dir())
	AnimationSettings.settings_path = SETTINGS
	DialogStyle.settings_path = SETTINGS
	Tilesets.settings_path = SETTINGS
	Tilesets.reload_setting()
	TranslationServer.set_locale("en")
	_check_look()
	_run.call_deferred()


func _run() -> void:
	for style in DialogStyle.STYLES:
		await _check_hud(style)
	await _check_dialog()
	AnimationSettings.set_mode("on")
	TranslationServer.set_locale("en")
	if failures.is_empty():
		print("PASS hunger_test")
		quit(0)
	else:
		for f in failures:
			printerr("FAIL: ", f)
		quit(1)


func _check(ok: bool, what: String) -> void:
	if not ok:
		failures.append(what)
		printerr("  FAIL ", what)


func _frames(n := 3) -> void:
	for i in n:
		await process_frame


func _check_look() -> void:
	var want := {
		"Satiated": [0.0, 0.0], "": [0.0, 0.0], "Hungry": [0.0, 0.0], "Weak": [1.6, 3.2],
		"Fainting": [0.6, 1.2], "Fainted": [0.6, 1.2], "Starved": [0.0, 0.0],
	}
	for state in STATES:
		var on := StatusBar.hunger_look(state, "on")
		_check(is_equal_approx(on["pulse"], want[state][0]), "'%s' pulses %s s" % [state, want[state][0]])
		_check(is_equal_approx(StatusBar.hunger_look(state, "reduced")["pulse"], want[state][1]),
				"'%s' pulses %s s when reduced" % [state, want[state][1]])
		_check(StatusBar.hunger_look(state, "off")["pulse"] == 0.0, "'%s' does not pulse when off" % state)
		_check(on["word"] == state, "'%s' shows its word" % state)
	var c := func(s: String) -> Color: return StatusBar.hunger_look(s, "on")["colour"]
	_check(c.call("Satiated").g > c.call("Satiated").r, "Satiated is green")
	_check(c.call("").a < 1.0, "Not hungry is dimmed")
	_check(c.call("").a > 0.3, "Not hungry is still visible")
	var amber: Color = c.call("Hungry")
	var orange: Color = c.call("Weak")
	var red: Color = c.call("Fainting")
	_check(amber.r > amber.b and amber.g > orange.g and orange.g > red.g, "Hungry amber, Weak orange, Fainting red")
	_check(c.call("Fainted") == red and c.call("Starved") == red, "Fainted and Starved are red")


func _check_hud(style: String) -> void:
	DialogStyle.select(style, self)
	AnimationSettings.set_mode("on")
	root.size = Vector2i(1280, 720)
	var hud := Hud.new()
	root.add_child(hud)
	await _frames()
	var bar := hud.status_bar
	var button := bar.hunger_button()
	var toasts: PackedStringArray = []
	bar.hunger_alert.connect(func(t): toasts.append(t))
	var where := "%s:" % style
	_check(button != null and button.is_visible_in_tree(), "%s the indicator is shown" % where)
	var icon := button.icon
	_check(icon != null and icon.get_image().get_pixelv(Vector2i(2, 20)) == CommandIcons.PALETTE["w"],
			"%s the indicator has the drawn food icon, at twice its size" % where)
	for id in Tilesets.ids():
		Tilesets.select(id, self)
		await _frames(2)
		_check(button.icon == icon, "%s the icon is the same in the %s tileset" % [where, id])
	Tilesets.select(Tilesets.ids()[0], self)
	_check(button.size.x >= 40.0 and button.size.y >= 22.0, "%s the tap target is at least 40x22 (%s)" % [where, button.size])
	var hp_bar := bar.find_children("*", "ProgressBar", true, false)[0] as Control
	_check(button.get_parent() == hp_bar.get_parent().get_parent(), "%s the indicator sits beside the HP and Pw bars" % where)

	_put(bar, "", ["Blind"], "Burdened")
	_check(button.text == "", "%s no word when not hungry" % where)
	_check(bar.summary().contains("Burdened") and bar.summary().contains(GameText.condition("Blind")),
			"%s the conditions line keeps the other conditions" % where)
	for state in ["Satiated", "Hungry", "Weak", "Fainting", "Fainted", "Starved"]:
		_put(bar, state, ["Blind"], "Burdened")
		_check(button.text == state, "%s '%s' shows its word" % [where, state])
		_check(not bar.summary().split(" | ")[3].contains(state), "%s the conditions line leaves out '%s'" % [where, state])
		_check(button.get_theme_color("icon_normal_color") == StatusBar.hunger_look(state, "on")["colour"],
				"%s '%s' colours the icon" % [where, state])
	_check(toasts.size() == 3, "%s Hungry, Weak and Fainting toasted once each (%s)" % [where, toasts])

	toasts.clear()
	for state in ["", "Hungry", "Hungry", "Weak", "Weak", "Fainting", "Fainting", "", "Satiated"]:
		_put(bar, state)
	_check(toasts == PackedStringArray(["Hunger: Hungry", "Hunger: Weak", "Hunger: Fainting"]),
			"%s one toast per change into Hungry, Weak and Fainting (%s)" % [where, toasts])
	var overlay := hud.message_log.get_child(0)
	var shown := overlay.get_children().slice(-3).map(func(l): return l.text)
	_check(shown == Array(toasts) and hud.message_log.lines.is_empty(),
			"%s the toasts show over the map and stay out of the log" % where)
	toasts.clear()
	for state in ["Weak", "Hungry", "Fainting", "Fainted", "Fainting"]:
		_put(bar, state)
	_check(toasts == PackedStringArray(["Hunger: Weak", "Hunger: Fainting"]),
			"%s no toast on recovering or on waking from a faint (%s)" % [where, toasts])

	_put(bar, "Weak")
	_check(is_equal_approx(bar.hunger_pulse(), 1.6), "%s Weak pulses" % where)
	await _frames(20)
	_check(button.modulate.a < 1.0, "%s the pulse fades the indicator" % where)
	AnimationSettings.set_mode("reduced")
	_put(bar, "Weak")
	_check(is_equal_approx(bar.hunger_pulse(), 3.2), "%s Weak pulses slower when reduced" % where)
	AnimationSettings.set_mode("off")
	_put(bar, "Fainting")
	_check(bar.hunger_pulse() == 0.0 and button.modulate.a == 1.0, "%s no pulse when animations are off" % where)

	var taps := [0]
	bar.hunger_pressed.connect(func(): taps[0] += 1)
	button.pressed.emit()
	_check(taps[0] == 1, "%s tapping the indicator asks for help" % where)

	for size in [Vector2i(400, 800), Vector2i(800, 400)]:
		root.size = size
		await _frames()
		var view := Rect2(Vector2.ZERO, Vector2(root.get_visible_rect().size))
		_check(view.encloses(button.get_global_rect().grow(-0.5)), "%s the indicator is on screen at %s" % [where, size])
	root.size = Vector2i(1280, 720)
	hud.queue_free()
	await _frames()


func _put(bar: StatusBar, hunger: String, conds := [], cap := "") -> void:
	bar.set_field("hunger", hunger, 0)
	bar.set_field("cap", cap, 0)
	bar.set_conditions(PackedStringArray(conds))
	bar.refresh()


func _check_dialog() -> void:
	var hud := Hud.new()
	root.add_child(hud)
	await _frames()
	var bar := hud.status_bar
	for lang in LANGS:
		TranslationServer.set_locale(lang)
		for state in STATES:
			_put(bar, state)
			var d := HungerDialog.new().setup(bar)
			var eats := [0]
			d.eat_chosen.connect(func(): eats[0] += 1)
			root.add_child(d)
			await process_frame
			var where := "%s %s:" % [lang, state if state != "" else "Not hungry"]
			_check(d.text_label.text == HungerDialog.explanation(state) and d.text_label.text != "",
					"%s the dialog explains the state" % where)
			if lang != "en":
				_check(d.text_label.text != TranslationServer.get_translation_object("en").get_message(HungerDialog.explanation(state)) \
						and _non_ascii(d.text_label.text) and _non_ascii(d.title_label.text),
						"%s the dialog is translated" % where)
			var buttons := d.footer.get_children()
			_check(buttons.size() == 2 and buttons[0].text == tr("Close") and buttons[1].text == tr("Eat"),
					"%s the dialog has Close and Eat" % where)
			if state == "Hungry":
				buttons[1].pressed.emit()
				_check(eats[0] == 1 and d.is_finished(), "%s Eat asks to eat and closes" % where)
			else:
				buttons[0].pressed.emit()
				_check(eats[0] == 0 and d.is_finished(), "%s Close closes without eating" % where)
			await process_frame
	TranslationServer.set_locale("en")

	_put(bar, "Hungry")
	var open := HungerDialog.new().setup(bar)
	root.add_child(open)
	await process_frame
	_put(bar, "Weak")
	_check(open.title_label.text == "Hunger: Weak" and open.text_label.text == HungerDialog.explanation("Weak"),
			"the open dialog follows the state (%s)" % open.title_label.text)
	open.cancel()

	var busy := HungerDialog.new().setup(bar, false)
	var eats := [0]
	busy.eat_chosen.connect(func(): eats[0] += 1)
	root.add_child(busy)
	await process_frame
	var eat: Button = busy.footer.get_child(1)
	busy.confirm()
	_check(eat.disabled and eats[0] == 0 and not busy.is_finished(),
			"Eat is disabled while NetHack is not waiting for a command")
	busy.cancel()
	hud.queue_free()
	await _frames()


func _non_ascii(s: String) -> bool:
	for i in s.length():
		if s.unicode_at(i) > 0x7F:
			return true
	return false
