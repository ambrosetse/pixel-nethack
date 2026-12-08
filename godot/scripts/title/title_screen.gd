## The title screen: Continue (when the player has a saved game), New Game,
## and Quit on desktop. A new game takes a name and either a random character
## or NetHack's own role, race, gender and alignment menus. Settings (the
## language among them) opens over it.
extends Control

var name_edit: LineEdit
var random_check: CheckButton
var continue_button: Button
var new_button: Button
var status_label: Label
var _profile := {}
var _confirm: Control
## The painted landscape behind the title, shown in the Painted style.
var backdrop: TextureRect


func _ready() -> void:
	add_to_group(DialogStyle.GROUP)
	theme = DialogStyle.theme()
	set_anchors_preset(Control.PRESET_FULL_RECT)
	_build()
	var start_error: String = PromptRouter.take_start_error()
	if start_error != "":
		status_label.text = start_error
	_refresh()


func _build() -> void:
	var bg := Panel.new()
	bg.theme_type_variation = "ScreenBackground"
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	backdrop = TextureRect.new()
	backdrop.name = "Backdrop"
	backdrop.set_anchors_preset(Control.PRESET_FULL_RECT)
	backdrop.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	backdrop.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	backdrop.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(backdrop)
	apply_ui_style()
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	var col := VBoxContainer.new()
	col.custom_minimum_size.x = minf(440.0, get_viewport_rect().size.x - 32.0)
	col.add_theme_constant_override("separation", 14)
	center.add_child(col)

	var title := Label.new()
	title.text = tr("Pixel Nethack")
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size", 52)
	title.theme_type_variation = "HeaderLabel"
	col.add_child(title)
	var sub := Label.new()
	sub.text = tr("NetHack 5.0, by touch")
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sub.theme_type_variation = "MutedLabel"
	col.add_child(sub)
	col.add_child(HSeparator.new())

	_profile = SaveGames.load_profile()
	var player := str(_profile.get("name", ""))

	continue_button = PromptDialogBase.make_button(tr("Continue"), true)
	continue_button.pressed.connect(continue_game)
	col.add_child(continue_button)

	name_edit = LineEdit.new()
	name_edit.placeholder_text = tr("Your name")
	name_edit.text = SaveGames.clean_name(player) if player != "" else SaveGames.DEFAULT_NAME
	name_edit.max_length = 30
	name_edit.custom_minimum_size.y = DialogStyle.BUTTON_HEIGHT
	name_edit.virtual_keyboard_enabled = true
	name_edit.text_changed.connect(_on_name_changed)
	name_edit.text_submitted.connect(func(_t): new_game())
	col.add_child(name_edit)
	random_check = CheckButton.new()
	random_check.text = tr("Random character")
	random_check.button_pressed = bool(_profile.get("random", false))
	col.add_child(random_check)
	new_button = PromptDialogBase.make_button(tr("New Game"))
	new_button.pressed.connect(new_game)
	col.add_child(new_button)
	var settings := PromptDialogBase.make_button(tr("Settings"))
	settings.pressed.connect(open_settings)
	col.add_child(settings)
	var about := PromptDialogBase.make_button(tr("About and licence"))
	about.pressed.connect(func(): add_child(load("res://scenes/about/about.tscn").instantiate()))
	col.add_child(about)
	if not OS.has_feature("mobile") and not OS.has_feature("web"):
		var quit := PromptDialogBase.make_button(tr("Quit"))
		quit.pressed.connect(func(): get_tree().quit())
		col.add_child(quit)
	status_label = Label.new()
	status_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	status_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	status_label.theme_type_variation = "MutedLabel"
	status_label.add_theme_font_size_override("font_size", DialogStyle.SMALL_FONT_SIZE)
	col.add_child(status_label)


## Switch language and lay the screen out again in it, keeping what was typed
## and any view open over it.
func set_language(code: String) -> void:
	Language.choose(code)
	relayout()


func relayout() -> void:
	var typed := name_edit.text
	var random := random_check.button_pressed
	var status := status_label.text
	var over: Array[Node] = []
	for c in get_children():
		if c is SettingsView:
			over.append(c)
		else:
			remove_child(c)
			c.queue_free()
	_build()
	for c in over:
		move_child(c, -1)
	name_edit.text = typed
	random_check.button_pressed = random
	status_label.text = status
	_refresh()


## Called by DialogStyle.select(): the theme restyles the rest by itself.
func apply_ui_style() -> void:
	backdrop.texture = DialogStyle.art_texture("title_backdrop") if DialogStyle.is_painted() else null
	backdrop.visible = backdrop.texture != null


## Strip what a player name may not use as it is typed or pasted, and say why.
func _on_name_changed(text: String) -> void:
	var clean := SaveGames.clean_name(text)
	if clean == text:
		return
	var caret := name_edit.caret_column - (text.length() - clean.length())
	name_edit.text = clean
	name_edit.caret_column = clampi(caret, 0, clean.length())
	status_label.text = tr(SaveGames.NAME_HINT)


func open_settings() -> void:
	var view: SettingsView = load("res://scenes/settings/settings.tscn").instantiate()
	view.language_changed.connect(func(_code): relayout())
	add_child(view)


func _refresh() -> void:
	var player := str(_profile.get("name", ""))
	var can_continue := player != "" and SaveGames.has_save(player)
	continue_button.visible = can_continue
	continue_button.text = tr("Continue as %s") % player if can_continue else tr("Continue")
	if can_continue:
		continue_button.grab_focus()
	else:
		new_button.grab_focus()


func continue_game() -> void:
	var player := str(_profile.get("name", ""))
	if player == "" or not SaveGames.has_save(player):
		_refresh()
		return
	PromptRouter.launch({"name": player, "playground": SaveGames.playground})


func new_game() -> void:
	var player := SaveGames.clean_name(name_edit.text).strip_edges()
	if player == "":
		player = SaveGames.DEFAULT_NAME
	if SaveGames.has_save(player):
		_ask_replace(player)
		return
	_start_new(player)


func _start_new(player: String) -> void:
	_profile["name"] = player
	_profile["random"] = random_check.button_pressed
	SaveGames.save_profile(_profile)
	var options := {"name": player, "playground": SaveGames.playground}
	if random_check.button_pressed:
		for k in PromptRouter.CHARACTER_KEYS:
			options[k] = "random"
	PromptRouter.launch(options)


## A new game under a name with a save would restore it; ask before deleting.
func _ask_replace(player: String) -> void:
	if is_instance_valid(_confirm):
		return
	_confirm = ConfirmReplace.new().setup(player, func(yes: bool):
		_confirm = null
		if yes:
			SaveGames.delete_save(player)
			_start_new(player))
	add_child(_confirm)


## A yes/no layer for the title screen itself (not a NetHack prompt).
class ConfirmReplace extends PromptDialogBase:
	var _cb: Callable

	func setup(player: String, cb: Callable) -> ConfirmReplace:
		_cb = cb
		title_label.text = tr("%s already has a saved game. Delete it and start over?") % player
		add_footer_button(tr("Keep it"), cancel)
		add_footer_button(tr("Delete and start"), confirm)
		return self

	func _focus_first() -> void:
		footer.get_child(0).grab_focus()

	func confirm() -> void:
		if not _done:
			finish()
			_cb.call(true)

	func cancel() -> void:
		if not _done:
			finish()
			_cb.call(false)
