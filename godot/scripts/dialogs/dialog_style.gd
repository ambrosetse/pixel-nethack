## The UI style: every screen's look, in one place. Two styles, "classic"
## (flat and dark) and "painted" (carved wood, leather and gold, from the
## pictures tools/ui/painted_art.py draws), the choice saved in
## user://settings.cfg as [ui] style.
##
## Screens never set a colour, font or box of their own: they use theme(),
## hud_theme() and the type variations below, so a switch restyles every open
## screen at once. select() refills both themes in place; controls that use
## them redraw by themselves, and nodes in GROUP are called with
## apply_ui_style() for what a theme cannot carry (a picture to show or hide).
##
## Type variations, defined in both styles:
##   Label: HeaderLabel, MutedLabel, AccentLabel
##   RichTextLabel: TextWindow (NetHack's text pages)
##   Button: AccentButton (the highlighted one), SelectedRow, CommandButton
##   Panel: ScreenBackground (behind a full-screen view)
## and in hud_theme() (the HUD over the map, which in Classic keeps Godot's
## own look):
##   PanelContainer: HudPanel, LogPanel, DockPanel, PortraitFrame
##   ProgressBar: HpBar, PwBar
##   Label: BarLabel, ConditionLabel
class_name DialogStyle
extends RefCounted

const ROW_HEIGHT := 56
const BUTTON_HEIGHT := 56
const FONT_SIZE := 22
const SMALL_FONT_SIZE := 17
const ICON_SIZE := 32

const STYLES := ["classic", "painted"]
const DEFAULT_STYLE := "painted"
const SECTION := "ui"
const KEY := "style"
## Nodes with an apply_ui_style() method, called after a switch.
const GROUP := "ui_style_users"
const ART_DIR := "res://assets/ui/painted/"
const DISPLAY_FONT := "res://assets/fonts/cinzel/Cinzel-Variable.ttf"

## Classic's colours, for the Classic theme. Screens use the themes' type
## variations rather than these, so they follow the chosen style.
const BG := Color("#14161c")
const PANEL := Color("#1f232d")
const PANEL_EDGE := Color("#3a4152")
const ROW := Color("#272c38")
const ROW_HOVER := Color("#323949")
const ACCENT := Color("#4fb3a9")
const ACCENT_DARK := Color("#2b6d67")
const TEXT := Color("#e6e1d6")
const MUTED := Color("#9aa1ad")
const HEADER := Color("#e3b85a")

const PALETTES := {
	"classic": {
		"bg": BG, "text": TEXT, "muted": MUTED, "header": HEADER, "accent": ACCENT,
		"field_text": TEXT,
	},
	"painted": {
		"bg": Color("#1c130e"), "text": Color("#f1e4c6"), "muted": Color("#bfae8e"),
		"header": Color("#ecc65e"), "accent": Color("#eba25a"), "field_text": Color("#3a2614"),
	},
}

## Where the choice is kept.
static var settings_path := "user://settings.cfg"
static var _style := ""
static var _theme: Theme
static var _hud_theme: Theme
static var _mono: SystemFont
static var _display: Font
static var _body: Font
static var _art := {}


## The chosen style: the saved one, or Painted.
## Let `label`, the text of a list row, wrap, and keep `row` tall enough for
## every line: a long item name, or a translated one with no spaces to cut
## at, is shown whole instead of cut short with an ellipsis.
static func wrap_row(row: Control, label: Label) -> void:
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.clip_text = false
	label.text_overrun_behavior = TextServer.OVERRUN_NO_TRIMMING
	label.resized.connect(fit_row.bind(row, label))


## Size `row` to `label`'s lines now; call it after changing the text.
static func fit_row(row: Control, label: Label) -> void:
	if not is_instance_valid(row) or not is_instance_valid(label) or label.size.x <= 1.0:
		return
	var lines := label.get_line_count()
	var want := lines * label.get_line_height() + 12.0
	row.custom_minimum_size.y = maxf(ROW_HEIGHT, want)


static func style_id() -> String:
	if _style == "":
		var cfg := ConfigFile.new()
		var saved := DEFAULT_STYLE
		if cfg.load(settings_path) == OK:
			saved = str(cfg.get_value(SECTION, KEY, DEFAULT_STYLE))
		_style = saved if saved in STYLES else DEFAULT_STYLE
	return _style


static func is_painted() -> bool:
	return style_id() == "painted"


## Choose a style: saved, keeping the file's other sections, and applied at
## once to every open screen.
static func select(id: String, tree: SceneTree = null) -> void:
	if not id in STYLES:
		push_warning("DialogStyle: no style %s" % id)
		return
	_style = id
	var cfg := ConfigFile.new()
	cfg.load(settings_path)
	cfg.set_value(SECTION, KEY, id)
	DirAccess.make_dir_recursive_absolute(settings_path.get_base_dir())
	var err := cfg.save(settings_path)
	if err != OK:
		push_warning("DialogStyle: cannot save %s (error %d)" % [settings_path, err])
	if _theme:
		_refill(_theme, _dialog_theme_for(id))
	if _hud_theme:
		_refill(_hud_theme, _hud_theme_for(id))
	if tree == null:
		tree = Engine.get_main_loop() as SceneTree
	if tree:
		tree.call_group(GROUP, "apply_ui_style")


## Read the settings file again on the next style_id() call, and restyle the
## themes to match (for tests).
static func reload_setting() -> void:
	_style = ""
	if _theme:
		_refill(_theme, _dialog_theme_for(style_id()))
	if _hud_theme:
		_refill(_hud_theme, _hud_theme_for(style_id()))


## The theme of the title screen, Settings, About, every dialog and the
## command dock and panel.
static func theme() -> Theme:
	if _theme == null:
		_theme = _dialog_theme_for(style_id())
	return _theme


## The theme of the HUD over the map. In Classic it holds only the HUD's
## own variations, so everything else keeps Godot's default look.
static func hud_theme() -> Theme:
	if _hud_theme == null:
		_hud_theme = _hud_theme_for(style_id())
	return _hud_theme


static func _refill(target: Theme, source: Theme) -> void:
	target.clear()
	target.default_font = source.default_font
	target.default_font_size = source.default_font_size
	target.merge_with(source)


static func _dialog_theme_for(id: String) -> Theme:
	var t := Theme.new()
	t.default_font_size = FONT_SIZE
	if id == "painted":
		_fill_painted(t)
	else:
		_fill_classic(t)
	return t


static func _hud_theme_for(id: String) -> Theme:
	var t := Theme.new()
	if id == "painted":
		_fill_painted_hud(t)
	else:
		_fill_classic_hud(t)
	return t


# --- Classic -------------------------------------------------------------------

static func _fill_classic(t: Theme) -> void:
	_label_colours(t, "classic")
	t.set_color("font_color", "Button", TEXT)
	t.set_color("font_hover_color", "Button", TEXT)
	t.set_color("font_pressed_color", "Button", TEXT)
	t.set_color("font_focus_color", "Button", TEXT)
	t.set_color("font_color", "LineEdit", TEXT)
	t.set_stylebox("normal", "Button", box(ROW, PANEL_EDGE))
	t.set_stylebox("hover", "Button", box(ROW_HOVER, PANEL_EDGE))
	t.set_stylebox("pressed", "Button", box(ACCENT_DARK, ACCENT))
	t.set_stylebox("focus", "Button", box(Color(0, 0, 0, 0), ACCENT, 2))
	t.set_stylebox("disabled", "Button", box(BG, PANEL_EDGE))
	t.set_stylebox("normal", "LineEdit", box(BG, ACCENT))
	t.set_stylebox("focus", "LineEdit", box(BG, ACCENT, 2))
	t.set_stylebox("panel", "PanelContainer", box(PANEL, PANEL_EDGE, 2, 10))
	_layout_constants(t)
	_variation(t, "AccentButton", "Button")
	t.set_stylebox("normal", "AccentButton", box(ACCENT_DARK, ACCENT, 2))
	t.set_stylebox("hover", "AccentButton", box(ACCENT_DARK.lightened(0.15), ACCENT, 2))
	_variation(t, "SelectedRow", "Button")
	t.set_stylebox("normal", "SelectedRow", box(ACCENT_DARK, ACCENT, 2))
	t.set_stylebox("hover", "SelectedRow", box(ACCENT_DARK.lightened(0.1), ACCENT, 2))
	_variation(t, "CommandButton", "Button")
	for state in ["normal", "hover", "pressed", "disabled", "focus"]:
		t.set_stylebox(state, "CommandButton", _command_box(t.get_stylebox(state, "Button")))
	_variation(t, "TextWindow", "RichTextLabel")
	t.set_color("default_color", "TextWindow", TEXT)
	_variation(t, "ScreenBackground", "Panel")
	var bg := StyleBoxFlat.new()
	bg.bg_color = BG
	t.set_stylebox("panel", "ScreenBackground", bg)


static func _fill_classic_hud(t: Theme) -> void:
	_variation(t, "HudPanel", "PanelContainer")
	t.set_stylebox("panel", "HudPanel", _flat(Color(0, 0, 0, 0.6), 6))
	_variation(t, "LogPanel", "PanelContainer")
	t.set_stylebox("panel", "LogPanel", _flat(Color(0, 0, 0, 0.85), 8))
	_variation(t, "DockPanel", "PanelContainer")
	t.set_stylebox("panel", "DockPanel", StyleBoxEmpty.new())
	_variation(t, "HpBar", "ProgressBar")
	t.set_stylebox("fill", "HpBar", _flat(Color(0.8, 0.15, 0.15)))
	t.set_stylebox("background", "HpBar", _flat(Color(0.15, 0.15, 0.15)))
	_variation(t, "PwBar", "ProgressBar")
	t.set_stylebox("fill", "PwBar", _flat(Color(0.2, 0.4, 0.9)))
	t.set_stylebox("background", "PwBar", _flat(Color(0.15, 0.15, 0.15)))
	_variation(t, "BarLabel", "Label")
	_variation(t, "ConditionLabel", "Label")
	t.set_color("font_color", "ConditionLabel", Color(1, 0.75, 0.3))
	_variation(t, "PortraitFrame", "PanelContainer")
	t.set_stylebox("panel", "PortraitFrame", StyleBoxEmpty.new())


# --- Painted -------------------------------------------------------------------

static func _fill_painted(t: Theme) -> void:
	var p: Dictionary = PALETTES["painted"]
	_label_colours(t, "painted")
	var display := display_font()
	for type in ["Button", "OptionButton", "CheckButton", "LinkButton"]:
		t.set_color("font_color", type, p["text"])
		t.set_color("font_hover_color", type, Color("#fff4dc"))
		t.set_color("font_pressed_color", type, p["header"])
		t.set_color("font_focus_color", type, p["text"])
		t.set_color("font_disabled_color", type, p["muted"].darkened(0.2))
		t.set_color("font_outline_color", type, Color(0.08, 0.04, 0.02))
		t.set_constant("outline_size", type, 3)
	t.set_font("font", "Button", display)
	t.set_font("font", "HeaderLabel", display)
	for type in ["HeaderLabel", "MutedLabel"]:
		t.set_color("font_outline_color", type, Color(0.08, 0.04, 0.02))
		t.set_constant("outline_size", type, 4)
	t.set_font("font", "TabContainer", display)
	for state in ["normal", "hover", "pressed", "disabled", "focus"]:
		t.set_stylebox(state, "Button", art("button_" + state))
	t.set_stylebox("normal", "LineEdit", art("field"))
	t.set_stylebox("focus", "LineEdit", art("button_focus"))
	t.set_stylebox("read_only", "LineEdit", art("field"))
	t.set_color("font_color", "LineEdit", p["field_text"])
	t.set_color("font_placeholder_color", "LineEdit", Color(p["field_text"], 0.55))
	t.set_color("caret_color", "LineEdit", p["field_text"])
	t.set_color("selection_color", "LineEdit", Color("#d9a74a80"))
	t.set_stylebox("panel", "PanelContainer", art("panel"))
	t.set_stylebox("panel", "PopupMenu", art("panel"))
	t.set_color("font_color", "PopupMenu", p["text"])
	t.set_color("font_hover_color", "PopupMenu", Color("#fff4dc"))
	t.set_stylebox("hover", "PopupMenu", art("button_hover"))
	t.set_color("default_color", "RichTextLabel", p["text"])
	_variation(t, "TextWindow", "RichTextLabel")
	t.set_stylebox("panel", "TabContainer", StyleBoxEmpty.new())
	t.set_stylebox("tab_selected", "TabContainer", art("button_hover"))
	t.set_stylebox("tab_hovered", "TabContainer", art("button_hover"))
	t.set_stylebox("tab_unselected", "TabContainer", art("button_pressed"))
	t.set_stylebox("tab_focus", "TabContainer", art("button_focus"))
	t.set_color("font_selected_color", "TabContainer", p["header"])
	t.set_color("font_unselected_color", "TabContainer", p["muted"])
	t.set_color("font_hovered_color", "TabContainer", p["text"])
	var line := StyleBoxLine.new()
	line.color = Color(p["header"], 0.7)
	line.thickness = 2
	t.set_stylebox("separator", "HSeparator", line)
	var grabber := _flat(Color(p["header"], 0.75))
	grabber.set_corner_radius_all(4)
	t.set_stylebox("grabber", "VScrollBar", grabber)
	t.set_stylebox("grabber_highlight", "VScrollBar", _flat(p["header"]))
	t.set_stylebox("scroll", "VScrollBar", _flat(Color(0, 0, 0, 0.35)))
	_layout_constants(t)
	_variation(t, "AccentButton", "Button")
	t.set_stylebox("normal", "AccentButton", art("button_accent"))
	t.set_stylebox("hover", "AccentButton", art("button_accent_hover"))
	_variation(t, "SelectedRow", "Button")
	t.set_stylebox("normal", "SelectedRow", art("button_accent"))
	t.set_stylebox("hover", "SelectedRow", art("button_accent_hover"))
	_variation(t, "CommandButton", "Button")
	for state in ["normal", "hover", "pressed", "disabled", "focus"]:
		t.set_stylebox(state, "CommandButton", _command_box(art("button_" + state)))
	# Command labels are small: the body font reads better there.
	t.set_font("font", "CommandButton", body_font())
	_variation(t, "ScreenBackground", "Panel")
	var bg := art("screen_background")
	bg.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE
	bg.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_TILE
	t.set_stylebox("panel", "ScreenBackground", bg)


static func _fill_painted_hud(t: Theme) -> void:
	var p: Dictionary = PALETTES["painted"]
	t.set_color("font_color", "Label", p["text"])
	for state in ["normal", "hover", "pressed", "disabled", "focus"]:
		t.set_stylebox(state, "Button", art("button_" + state))
	t.set_color("font_color", "Button", p["text"])
	t.set_color("font_hover_color", "Button", Color("#fff4dc"))
	t.set_color("font_pressed_color", "Button", p["header"])
	t.set_color("font_outline_color", "Button", Color(0.08, 0.04, 0.02))
	t.set_constant("outline_size", "Button", 3)
	t.set_stylebox("panel", "PopupMenu", art("panel"))
	t.set_color("font_color", "PopupMenu", p["text"])
	t.set_stylebox("hover", "PopupMenu", art("button_hover"))
	_variation(t, "HudPanel", "PanelContainer")
	t.set_stylebox("panel", "HudPanel", art("hud_panel"))
	_variation(t, "LogPanel", "PanelContainer")
	t.set_stylebox("panel", "LogPanel", art("panel"))
	_variation(t, "DockPanel", "PanelContainer")
	t.set_stylebox("panel", "DockPanel", art("dock"))
	for bar in [["HpBar", "bar_fill_hp"], ["PwBar", "bar_fill_pw"]]:
		_variation(t, bar[0], "ProgressBar")
		t.set_stylebox("fill", bar[0], art(bar[1]))
		t.set_stylebox("background", bar[0], art("bar_frame"))
	_variation(t, "BarLabel", "Label")
	t.set_color("font_outline_color", "BarLabel", Color(0.06, 0.03, 0.02))
	t.set_constant("outline_size", "BarLabel", 4)
	_variation(t, "ConditionLabel", "Label")
	t.set_color("font_color", "ConditionLabel", p["accent"])
	_variation(t, "PortraitFrame", "PanelContainer")
	t.set_stylebox("panel", "PortraitFrame", art("portrait_frame"))


# --- shared --------------------------------------------------------------------

static func _label_colours(t: Theme, id: String) -> void:
	var p: Dictionary = PALETTES[id]
	t.set_color("font_color", "Label", p["text"])
	_variation(t, "HeaderLabel", "Label")
	t.set_color("font_color", "HeaderLabel", p["header"])
	_variation(t, "MutedLabel", "Label")
	t.set_color("font_color", "MutedLabel", p["muted"])
	_variation(t, "AccentLabel", "Label")
	t.set_color("font_color", "AccentLabel", p["accent"])


static func _layout_constants(t: Theme) -> void:
	t.set_constant("separation", "VBoxContainer", 6)
	t.set_constant("separation", "HBoxContainer", 8)
	t.set_constant("h_separation", "GridContainer", 8)
	t.set_constant("v_separation", "GridContainer", 8)


static func _variation(t: Theme, name: String, base: String) -> void:
	t.set_type_variation(name, base)


## A command button's box: the button's own, with narrow side margins so a
## short label fits a small button.
static func _command_box(from: StyleBox) -> StyleBox:
	var b := from.duplicate() as StyleBox
	b.content_margin_left = 2
	b.content_margin_right = 2
	b.content_margin_top = 4
	b.content_margin_bottom = 3
	return b


static func _flat(colour: Color, margin := -1) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = colour
	if margin >= 0:
		s.set_content_margin_all(margin)
	return s


static func box(bg: Color, edge: Color, width := 1, radius := 8) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.border_color = edge
	s.set_border_width_all(width)
	s.set_corner_radius_all(radius)
	s.content_margin_left = 12
	s.content_margin_right = 12
	s.content_margin_top = 6
	s.content_margin_bottom = 6
	return s


## A nine-patch of the Painted art, with the margins painted.json gives it.
static func art(name: String) -> StyleBoxTexture:
	var meta := _art_meta()
	var m: Dictionary = meta.get(name, {})
	var s := StyleBoxTexture.new()
	s.texture = art_texture(name)
	var margins: Array = m.get("margins", [0, 0, 0, 0])
	var content: Array = m.get("content", [0, 0, 0, 0])
	for i in 4:
		s.set_texture_margin(i as Side, margins[i])
		s.set_content_margin(i as Side, content[i])
	return s


## A picture of the Painted art (the title backdrop, say).
static func art_texture(name: String) -> Texture2D:
	var path := ART_DIR + name + ".png"
	return load(path) as Texture2D if ResourceLoader.exists(path) else null


static func _art_meta() -> Dictionary:
	if _art.is_empty():
		var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(ART_DIR + "painted.json"))
		if data is Dictionary:
			_art = data
	return _art


## The Painted style's display face for headings and buttons, with the
## interface's own font behind it, for the scripts Cinzel does not cover
## (Chinese, Korean and Japanese among them).
static func display_font() -> Font:
	if _display == null:
		var v := FontVariation.new()
		v.base_font = load(DISPLAY_FONT) as Font
		v.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 700}
		var fallbacks: Array[Font] = [ThemeDB.fallback_font]
		v.fallbacks = fallbacks
		Language.with_cjk(v)
		_display = v
	return _display


## The interface's own font with the CJK one behind it, where the Painted
## style wants body text inside a control that would get the display face.
static func body_font() -> Font:
	if _body == null:
		var v := FontVariation.new()
		v.base_font = ThemeDB.fallback_font
		Language.with_cjk(v)
		_body = v
	return _body


## Fixed-width font for text windows, whose layout NetHack aligns by column;
## Chinese, Korean and Japanese come from the bundled CJK font.
static func mono_font() -> Font:
	if _mono == null:
		_mono = SystemFont.new()
		_mono.font_names = PackedStringArray(["DejaVu Sans Mono", "Menlo", "Consolas",
				"Roboto Mono", "Droid Sans Mono", "monospace"])
		Language.with_cjk(_mono)
	return _mono


## The icon for NetHack tile `tile` in the chosen tileset, or null when
## there is none.
static func tile_icon(tile: int) -> Texture2D:
	return Tilesets.current().tile_texture(tile)
