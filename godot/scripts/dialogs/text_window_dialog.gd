## A NetHack text page — help, the end-of-game summary, an engraving, a
## scroll's text — in a scrolling reader with a fixed-width font, because
## NetHack lines its pages up by column. Enter, Space or Esc closes it;
## arrows and Page Up/Down scroll.
class_name TextWindowDialog
extends PromptDialogBase

var window := 0
var text_view: RichTextLabel


func setup(p_session: Object, p_window: int, lines: PackedStringArray) -> TextWindowDialog:
	session = p_session
	window = p_window
	max_width = 980.0
	text_view = RichTextLabel.new()
	text_view.bbcode_enabled = false
	text_view.scroll_active = true
	text_view.selection_enabled = false
	text_view.focus_mode = Control.FOCUS_ALL
	text_view.autowrap_mode = TextServer.AUTOWRAP_OFF
	text_view.add_theme_font_override("normal_font", DialogStyle.mono_font())
	text_view.add_theme_font_size_override("normal_font_size", DialogStyle.SMALL_FONT_SIZE)
	text_view.add_theme_color_override("default_color", DialogStyle.TEXT)
	text_view.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	text_view.text = GameText.page(lines)
	text_view.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(text_view)
	add_footer_button(tr("Close"), confirm, true)
	_line_count = lines.size()
	return self


var _line_count := 0


func _fit_height(max_height: float) -> void:
	var want := _line_count * (DialogStyle.SMALL_FONT_SIZE + 6) + 12
	text_view.custom_minimum_size.y = clampf(want, 60.0, maxf(60.0, max_height - 110.0))


func _focus_first() -> void:
	text_view.grab_focus()


func _key(k: InputEventKey) -> bool:
	var bar := text_view.get_v_scroll_bar()
	match k.keycode:
		KEY_SPACE:
			confirm()
		KEY_DOWN, KEY_J:
			bar.value += DialogStyle.SMALL_FONT_SIZE * 2
		KEY_UP, KEY_K:
			bar.value -= DialogStyle.SMALL_FONT_SIZE * 2
		KEY_PAGEDOWN, KEY_GREATER:
			bar.value += bar.page
		KEY_PAGEUP, KEY_LESS:
			bar.value -= bar.page
		_:
			return false
	return true


func confirm() -> void:
	if _done:
		return
	session.dismiss_text_window(request_id)
	finish()


func cancel() -> void:
	confirm()
