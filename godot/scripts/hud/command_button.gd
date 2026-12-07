## One command as a button: its icon (and badge) over a short label, with
## the full description and key in the tooltip. Tile icons are redrawn when
## the tileset changes.
class_name CommandButton
extends Button

const LABEL_FONT_SIZE := 13
## Narrow side margins, so a short label fits a small button.
const MARGIN := 2

static var _styles := {}

var entry: Dictionary
var _badge: TextureRect


func setup(p_entry: Dictionary, box: Vector2) -> CommandButton:
	entry = p_entry
	name = "Cmd_" + str(entry["id"])
	auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	focus_mode = Control.FOCUS_NONE
	custom_minimum_size = box
	text = entry["label"]
	tooltip_text = "%s  (%s)\n%s" % [entry["label"], entry["hint"], entry["desc"]] \
			if entry["hint"] != "" else "%s\n%s" % [entry["label"], entry["desc"]]
	clip_text = true
	icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
	expand_icon = true
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_theme_font_size_override("font_size", LABEL_FONT_SIZE)
	for state in ["normal", "hover", "pressed", "disabled", "focus"]:
		add_theme_stylebox_override(state, _style(state))
	add_theme_constant_override("icon_max_width", int(minf(box.x, box.y) * 0.5))
	_badge = TextureRect.new()
	_badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_badge.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_badge.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_badge.texture = CommandIcons.badge(entry["badge"])
	add_child(_badge)
	add_to_group(Tilesets.GROUP)
	_refresh_icon()
	resized.connect(_place_badge)
	return self


static func _style(state: String) -> StyleBox:
	if not _styles.has(state):
		var box := DialogStyle.theme().get_stylebox(state, "Button").duplicate() as StyleBox
		box.content_margin_left = MARGIN
		box.content_margin_right = MARGIN
		box.content_margin_top = 4
		box.content_margin_bottom = 3
		_styles[state] = box
	return _styles[state]


## Icon alone in a `side` square (the label stays in the tooltip), or icon
## over label at the size the button was set up with.
func set_compact(on: bool, side: Vector2) -> void:
	custom_minimum_size = side
	text = "" if on else str(entry["label"])
	var icon_share := 0.62 if on else 0.5
	add_theme_constant_override("icon_max_width", int(minf(side.x, side.y) * icon_share))
	vertical_icon_alignment = VERTICAL_ALIGNMENT_CENTER if on else VERTICAL_ALIGNMENT_TOP


func apply_tileset(_tileset: MapTileset) -> void:
	_refresh_icon.call_deferred()


func _refresh_icon() -> void:
	icon = CommandIcons.texture(entry["icon"])


func _place_badge() -> void:
	var s := roundf(minf(size.x, size.y) * 0.24)
	_badge.size = Vector2(s, s)
	_badge.position = Vector2(size.x * 0.5 + s * 0.4, s * 0.9)
