## Shared look for every prompt dialog and the title screen: one theme with
## large, touch-sized controls, and item icons from the chosen tileset.
class_name DialogStyle
extends RefCounted

const ROW_HEIGHT := 56
const BUTTON_HEIGHT := 56
const FONT_SIZE := 22
const SMALL_FONT_SIZE := 17
const ICON_SIZE := 32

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

static var _theme: Theme
static var _mono: SystemFont


static func theme() -> Theme:
	if _theme:
		return _theme
	var t := Theme.new()
	t.default_font_size = FONT_SIZE
	t.set_color("font_color", "Label", TEXT)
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
	t.set_constant("separation", "VBoxContainer", 6)
	t.set_constant("separation", "HBoxContainer", 8)
	t.set_constant("h_separation", "GridContainer", 8)
	t.set_constant("v_separation", "GridContainer", 8)
	_theme = t
	return t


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
