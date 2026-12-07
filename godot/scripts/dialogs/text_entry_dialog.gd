## NetHack's line input (getlin): engrave text, names, wishes, `#` extended
## commands. The line edit takes focus, which raises the on-screen keyboard
## on phones and tablets. Enter submits, Esc cancels.
class_name TextEntryDialog
extends PromptDialogBase

var kind := "getlin"
var line_edit: LineEdit


func setup(p_session: Object, prompt: String, p_kind: String) -> TextEntryDialog:
	session = p_session
	kind = p_kind
	title_label.text = GameText.t(prompt) if prompt != "#" else tr("Extended command")
	line_edit = LineEdit.new()
	line_edit.custom_minimum_size.y = DialogStyle.BUTTON_HEIGHT
	line_edit.virtual_keyboard_enabled = true
	line_edit.virtual_keyboard_type = LineEdit.KEYBOARD_TYPE_DEFAULT
	line_edit.keep_editing_on_text_submit = false
	line_edit.max_length = 255
	if kind == "extcmd":
		line_edit.placeholder_text = tr("pray, loot, offer…")
	line_edit.text_submitted.connect(func(_t): confirm())
	body.add_child(line_edit)
	add_footer_button(tr("Cancel"), cancel)
	add_footer_button(tr("OK"), confirm, true)
	return self


func _focus_first() -> void:
	line_edit.grab_focus()
	line_edit.edit()


func confirm() -> void:
	if _done:
		return
	session.submit_text(line_edit.text, request_id)
	_hide_keyboard()
	finish()


func cancel() -> void:
	if _done:
		return
	session.cancel_text(request_id)
	_hide_keyboard()
	finish()


func _hide_keyboard() -> void:
	if DisplayServer.has_feature(DisplayServer.FEATURE_VIRTUAL_KEYBOARD):
		DisplayServer.virtual_keyboard_hide()
