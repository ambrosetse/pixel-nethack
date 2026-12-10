## About and licence: NetHack's licence and the third-party notices shipped
## with the app, and where to get the source code NetHack's licence requires us
## to offer. Shown over the title screen; closes itself.
extends Control

const SOURCE_URL := "https://github.com/ambrosetse/pixel-nethack/releases/latest"


func _ready() -> void:
	theme = DialogStyle.theme()
	set_anchors_preset(Control.PRESET_FULL_RECT)
	var bg := Panel.new()
	bg.theme_type_variation = "ScreenBackground"
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	var margin := MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	for side in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 16)
	add_child(margin)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 12)
	margin.add_child(col)

	var title := Label.new()
	title.text = tr("About Pixel Nethack")
	title.add_theme_font_size_override("font_size", 30)
	title.theme_type_variation = "HeaderLabel"
	col.add_child(title)
	var intro := Label.new()
	intro.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	intro.text = tr("A touch-first client for NetHack 5.0. NetHack is copyright the NetHack DevTeam and others, and is distributed under the NetHack General Public License below. The source code of this app, NetHack included, is available from:")
	col.add_child(intro)
	var link := LinkButton.new()
	link.text = SOURCE_URL
	link.uri = SOURCE_URL
	col.add_child(link)
	var notices := Label.new()
	notices.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	notices.text = "%s %s %s %s %s %s %s" % [
		tr("It is built with Godot Engine, godot-cpp and Lua, which are MIT licensed, and shows Chinese, Korean and Japanese in Noto Sans CJK, under the SIL Open Font License; their notices follow NetHack's licence."),
		tr("Its default tiles, Lantern, are original pixel art for Pixel Nethack, drawn by its own scripts, under CC BY-SA 4.0."),
		tr("The DawnLike tiles are by DragonDePlatino and DawnBringer, CC BY 4.0 (opengameart.org); their licence follows too."),
		tr("The Crypt tiles: 2D Pixel Dungeon Asset Pack v2.0 and Enemy Animations Set by Pixel_Poem (pixel-poem.itch.io), used under the asset licence. Where the packs have no picture they use Lantern's."),
		tr("The Dungeon Crawl tiles are from Dungeon Crawl Stone Soup (github.com/crawl/tiles), dedicated to the public domain under CC0 1.0."),
		tr("The Painted style's headings and buttons are set in Cinzel by Natanael Gama, under the SIL Open Font License. Its frames, panels and pictures are original art for Pixel Nethack, under CC BY-SA 4.0. Both licences follow too."),
		tr("Game text translations: ambrosetse/game-nethack-client."),
	]
	col.add_child(notices)

	var text := RichTextLabel.new()
	text.name = "LicenceText"
	text.size_flags_vertical = Control.SIZE_EXPAND_FILL
	text.selection_enabled = true
	text.add_theme_font_override("normal_font", DialogStyle.mono_font())
	text.add_theme_font_size_override("normal_font_size", DialogStyle.SMALL_FONT_SIZE)
	text.text = "%s\n%s" % [Licences.nethack(), Licences.third_party()]
	col.add_child(text)

	var close := PromptDialogBase.make_button(tr("Close"), true)
	close.pressed.connect(queue_free)
	col.add_child(close)
	close.grab_focus()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		queue_free()

