## The language of the interface and of the next game's text: English,
## Traditional Chinese, Simplified Chinese, Korean or Japanese. It follows the
## OS locale until the player picks one, and the pick is kept in
## user://settings.cfg under [language].
##
## Interface strings are Godot translations (godot/locale/*.po, built from
## tools/locale_table.txt). NetHack's own text is translated by GameText, in
## the language a game was started in. The bundled CJK font is the fallback of
## every font, so all five languages render on every platform.
class_name Language
extends RefCounted

const CODES: Array[String] = ["en", "zh_TW", "zh_CN", "ko", "ja"]
## Each language in its own writing, as the picker lists it.
const NATIVE_NAMES := {
	"en": "English", "zh_TW": "繁體中文", "zh_CN": "简体中文", "ko": "한국어", "ja": "日本語",
}
const SECTION := "language"
const KEY := "code"
const CJK_FONT := "res://assets/fonts/NotoSansCJK-Regular-subset.otf"

## Where the setting lives; tests point it elsewhere.
static var settings_path := "user://settings.cfg"
static var _cjk: Font


## The language for an OS locale such as "zh_TW", "zh_Hant_HK" or "ko-KR":
## a Chinese script (Hant, Hans) decides first, else Traditional Chinese for
## Taiwan, Hong Kong and Macau and Simplified for any other Chinese; Korean,
## Japanese, else English.
static func from_locale(locale: String) -> String:
	var parts := locale.replace("-", "_").split("_")
	var lang := parts[0].to_lower()
	if lang == "zh":
		var rest := parts.slice(1)
		if rest.has("Hant"):
			return "zh_TW"
		if rest.has("Hans"):
			return "zh_CN"
		for p in rest:
			if p in ["TW", "HK", "MO"]:
				return "zh_TW"
		return "zh_CN"
	if lang in ["ko", "ja"]:
		return lang
	return "en"


## The language the player picked, or "" when they have not.
static func saved() -> String:
	var cfg := ConfigFile.new()
	if cfg.load(settings_path) != OK:
		return ""
	var code := str(cfg.get_value(SECTION, KEY, ""))
	return code if code in CODES else ""


## The language in use: the player's pick, else the OS locale's.
static func current() -> String:
	var code := saved()
	return code if code != "" else from_locale(OS.get_locale())


## Keep `code` as the player's pick and switch the interface to it. Other
## sections of the settings file are kept.
static func choose(code: String) -> void:
	if not code in CODES:
		return
	var cfg := ConfigFile.new()
	cfg.load(settings_path)
	cfg.set_value(SECTION, KEY, code)
	DirAccess.make_dir_recursive_absolute(settings_path.get_base_dir())
	if cfg.save(settings_path) != OK:
		push_warning("cannot save the language to " + settings_path)
	apply(code)


## Switch the interface to `code` now. Controls translate their text again
## when the locale changes; text built with tr() is rebuilt by its owner.
static func apply(code: String) -> void:
	install_fonts()
	TranslationServer.set_locale(code)


## The bundled CJK font, or null when this build has none.
static func cjk_font() -> Font:
	if _cjk == null and ResourceLoader.exists(CJK_FONT):
		_cjk = load(CJK_FONT) as Font
	return _cjk


## `font` with the CJK font as its fallback.
static func with_cjk(font: Font) -> Font:
	var cjk := cjk_font()
	if cjk == null or font == null or font.fallbacks.has(cjk):
		return font
	var fallbacks := font.fallbacks.duplicate()
	fallbacks.append(cjk)
	font.fallbacks = fallbacks
	return font


## Godot's default font keeps Latin text; Chinese, Korean and Japanese come
## from the CJK fallback. Done once; later calls do nothing.
static func install_fonts() -> void:
	var cjk := cjk_font()
	if cjk == null or ThemeDB.fallback_font.fallbacks.has(cjk):
		return
	var font := ThemeDB.fallback_font.duplicate() as Font
	with_cjk(font)
	ThemeDB.get_default_theme().default_font = font
	ThemeDB.fallback_font = font
