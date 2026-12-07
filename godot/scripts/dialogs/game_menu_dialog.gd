## The in-game menu behind the corner button and the Android back button:
## inventory, help and save. It answers no NetHack request; each choice sends
## NetHack its own command, whose prompts then open their own dialogs.
class_name GameMenuDialog
extends PromptDialogBase

signal chosen(command: String)

## [label, command] for each entry.
static func entries() -> Array:
	return [
		[TranslationServer.translate("Inventory"), "i"], [TranslationServer.translate("Help"), "?"],
		[TranslationServer.translate("Discoveries"), "\\"],
		[TranslationServer.translate("Save and quit"), "S"],
	]


func setup() -> GameMenuDialog:
	max_width = 420.0
	title_label.text = tr("Game")
	for e in entries():
		var b := make_button(e[0])
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.pressed.connect(_choose.bind(e[1]))
		body.add_child(b)
	var anim := make_button(_animation_label())
	anim.name = "AnimationButton"
	anim.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	anim.pressed.connect(func():
		AnimationSettings.set_mode(AnimationSettings.next_mode())
		anim.text = _animation_label())
	body.add_child(anim)
	add_footer_button(tr("Resume"), cancel, true)
	return self


## The animation setting's button text; pressing it moves to the next mode.
static func _animation_label() -> String:
	var mode: String
	match AnimationSettings.mode():
		"reduced": mode = TranslationServer.translate("Reduced")
		"off": mode = TranslationServer.translate("Off")
		_: mode = TranslationServer.translate("On")
	return TranslationServer.translate("Animations: %s") % mode


func _focus_first() -> void:
	body.get_child(1).grab_focus()


func _choose(command: String) -> void:
	if _done:
		return
	finish()
	chosen.emit(command)


func cancel() -> void:
	finish()


func confirm() -> void:
	var f := get_viewport().gui_get_focus_owner()
	if f is Button and f.get_parent() == body:
		f.pressed.emit()
