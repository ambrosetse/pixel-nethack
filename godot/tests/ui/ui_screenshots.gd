## Screenshots of the UI styles, for the docs: the title screen, Settings
## (scrolled to the UI style section), the game's HUD, the inventory menu
## and the Equipment view. Needs a display (it renders), so it is not one of the headless
## tests:
##
##   godot --path godot --resolution 1280x720 -s res://tests/ui/ui_screenshots.gd -- [<out dir> [style...]]
##
## Writes <style>-title.png, <style>-settings.png, <style>-game.png,
## <style>-menu.png and <style>-equipment.png to <out dir> (default: docs/images) for each style
## (default: painted), with the settings and the game kept under
## user://ui_screenshots.
extends SceneTree

const DIR := "user://ui_screenshots"
const TIMEOUT_SEC := 60.0

var out_dir := ""
var styles: PackedStringArray = []


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	out_dir = args[0] if args.size() > 0 else ProjectSettings.globalize_path("res://").path_join("../docs/images")
	styles = PackedStringArray(args.slice(1)) if args.size() > 1 else PackedStringArray(["painted"])
	_run.call_deferred()


func _frames(n := 6) -> void:
	for i in n:
		await process_frame


func _shot(name: String) -> void:
	await _frames()
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	var path := out_dir.path_join(name + ".png")
	img.save_png(path)
	print("wrote ", path)


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)
	_remove_dir(DIR)
	DirAccess.make_dir_recursive_absolute(DIR)
	for settings in [DialogStyle, Tilesets, AnimationSettings]:
		settings.settings_path = DIR.path_join("settings.cfg")
	Tilesets.reload_setting()
	AnimationSettings.reload()
	for style in styles:
		DialogStyle.select(style, self)
		await _title_and_settings(style)
		await _game(style)
	quit(0)


func _title_and_settings(style: String) -> void:
	var title: Control = (load("res://scenes/title/title.tscn") as PackedScene).instantiate()
	root.add_child(title)
	await _shot(style + "-title")
	title.open_settings()
	await _frames()
	# Scrolled to the end, where the UI style section is.
	for scroll in title.find_children("*", "ScrollContainer", true, false):
		scroll.scroll_vertical = 100000
	await _shot(style + "-settings")
	title.queue_free()
	await _frames()


func _game(style: String) -> void:
	var game: Node = (load("res://scenes/game/game.tscn") as PackedScene).instantiate()
	game.autostart = false
	root.add_child(game)
	await _frames()
	var router := root.get_node_or_null("PromptRouter")
	if router:
		router.return_to_title = false
		if router.session != game.session:
			router.attach(game.session)
	game.start({
		"playground": DIR.path_join("game-" + style), "name": "Painter", "role": "Valkyrie",
		"race": "human", "gender": "female", "alignment": "neutral",
		"options": ["!legacy", "!tutorial", "!autopickup"],
	})
	if not await _until(func(): return game.awaiting_command):
		push_error("the game did not ask for a command")
		return
	await _frames(30)
	await _shot(style + "-game")
	game.run_command("inventory")
	if await _until(func(): return router != null and router.is_dialog_open()):
		await _shot(style + "-menu")
		router.current.cancel()
	if await _until(func(): return game.awaiting_command):
		game.run_command("seearmor")
		if is_instance_valid(game.equipment):
			game.equipment.show_slot("weapon")
			await _shot(style + "-equipment")
			game.equipment.cancel()
	game.session.save_and_exit()
	await _frames(30)
	game.queue_free()
	await _frames()


func _until(cond: Callable) -> bool:
	var start := Time.get_ticks_msec()
	while not cond.call():
		if Time.get_ticks_msec() - start > TIMEOUT_SEC * 1000:
			return false
		await process_frame
	return true


func _remove_dir(path: String) -> void:
	var d := DirAccess.open(path)
	if d == null:
		return
	for f in d.get_files():
		d.remove(f)
	for sub in d.get_directories():
		_remove_dir(path.path_join(sub))
	DirAccess.remove_absolute(path)
