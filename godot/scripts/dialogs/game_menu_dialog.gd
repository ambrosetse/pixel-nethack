## The in-game menu behind the corner button and the Android back button:
## inventory, equipment, help, settings and save. It answers no NetHack
## request; each choice but Equipment and Settings sends NetHack its own
## command, whose prompts then open their own dialogs.
class_name GameMenuDialog
extends PromptDialogBase

signal chosen(command: String)

## Not a NetHack command: opens the Settings view.
const SETTINGS := "settings"
## Not a NetHack command: opens the Equipment view.
const EQUIPMENT := "equipment"


## [label, command] for each entry.
static func entries() -> Array:
	return [
		[TranslationServer.translate("Inventory"), "i"],
		[TranslationServer.translate("Equipment"), EQUIPMENT],
		[TranslationServer.translate("Help"), "?"],
		[TranslationServer.translate("Discoveries"), "\\"],
		[TranslationServer.translate("Settings"), SETTINGS],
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
	add_footer_button(tr("Resume"), cancel, true)
	return self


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
