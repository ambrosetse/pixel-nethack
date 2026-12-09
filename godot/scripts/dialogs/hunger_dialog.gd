## What the hunger indicator's state means, opened by tapping it. It answers
## no NetHack request: Eat asks the game to send the eat command, Close and
## Esc just close it.
class_name HungerDialog
extends PromptDialogBase

signal eat_chosen

var text_label: Label


## The explanation of a hunger state; `state` is NetHack's hunger field, ""
## when not hungry.
static func explanation(state: String) -> String:
	match state:
		"Satiated":
			return TranslationServer.translate("You have eaten more than you need. Eating much more now could make you choke.")
		"Hungry":
			return TranslationServer.translate("You are hungry. Eat soon, before you grow weak.")
		"Weak":
			return TranslationServer.translate("You are weak from hunger and losing strength. Eat now.")
		"Fainting", "Fainted":
			return TranslationServer.translate("You are fainting from hunger and can pass out, helpless. Eat at once.")
		"Starved":
			return TranslationServer.translate("You have starved.")
	return TranslationServer.translate("You are not hungry. Eat when the indicator says Hungry.")


func setup(state: String) -> HungerDialog:
	max_width = 480.0
	title_label.text = tr("Hunger: %s") % (GameText.t(state) if state != "" else tr("Not hungry"))
	text_label = Label.new()
	text_label.text = explanation(state)
	text_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	text_label.custom_minimum_size.x = 280
	body.add_child(text_label)
	add_footer_button(tr("Close"), cancel)
	add_footer_button(tr("Eat"), _eat, true)
	return self


func _focus_first() -> void:
	footer.get_child(1).grab_focus()


func _eat() -> void:
	if _done:
		return
	finish()
	eat_chosen.emit()


func cancel() -> void:
	finish()


func confirm() -> void:
	_eat()
