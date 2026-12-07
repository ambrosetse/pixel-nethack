## The in-game menu behind the corner button and the Android back button:
## inventory, help, settings and save. It answers no NetHack request; each
## choice but Settings sends NetHack its own command, whose prompts then open
## their own dialogs.
class_name GameMenuDialog
extends PromptDialogBase

signal chosen(command: String)

## Not a NetHack command: opens the Settings view.
const SETTINGS := "settings"
const ENTRIES := [
	["Inventory", "i"], ["Help", "?"], ["Discoveries", "\\"], ["Settings", SETTINGS],
	["Save and quit", "S"],
]


func setup() -> GameMenuDialog:
	max_width = 420.0
	title_label.text = "Game"
	for e in ENTRIES:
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
	add_footer_button("Resume", cancel, true)
	return self


## The animation setting's button text; pressing it moves to the next mode.
static func _animation_label() -> String:
	return "Animations: %s" % AnimationSettings.mode().capitalize()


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
