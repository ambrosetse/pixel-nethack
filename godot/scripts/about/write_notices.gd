## Writes Licences.third_party() to the file named after "--", for the
## release archives to carry beside NetHack's LICENSE:
##   godot --headless --path godot -s res://scripts/about/write_notices.gd -- <file>
extends SceneTree


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 1:
		printerr("usage: -s res://scripts/about/write_notices.gd -- <file>")
		quit(2)
		return
	var f := FileAccess.open(args[0], FileAccess.WRITE)
	if f == null:
		printerr("cannot write %s: %s" % [args[0], error_string(FileAccess.get_open_error())])
		quit(1)
		return
	f.store_string(Licences.third_party())
	f.close()
	quit(0)
