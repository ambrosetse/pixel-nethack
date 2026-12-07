## The animation setting: `on`, `reduced` or `off`, kept in
## `user://settings.cfg` under `[animation]`. Other sections of that file
## belong to other settings and are kept as they are.
class_name AnimationSettings
extends RefCounted

const MODES := ["on", "reduced", "off"]
const SECTION := "animation"
const KEY := "mode"

## Where the setting is kept (tests point this elsewhere).
static var settings_path := "user://settings.cfg"
static var _mode := ""


static func mode() -> String:
	if _mode == "":
		var cfg := ConfigFile.new()
		var value := "on"
		if cfg.load(settings_path) == OK:
			value = str(cfg.get_value(SECTION, KEY, "on"))
		_mode = value if value in MODES else "on"
	return _mode


static func set_mode(value: String) -> void:
	if not value in MODES:
		push_warning("AnimationSettings: unknown mode %s" % value)
		return
	_mode = value
	var cfg := ConfigFile.new()
	cfg.load(settings_path)
	cfg.set_value(SECTION, KEY, value)
	DirAccess.make_dir_recursive_absolute(settings_path.get_base_dir())
	cfg.save(settings_path)


## The mode after the current one, for a button that cycles through them.
static func next_mode() -> String:
	return MODES[(MODES.find(mode()) + 1) % MODES.size()]


## Read the file again on the next `mode()` call.
static func reload() -> void:
	_mode = ""
