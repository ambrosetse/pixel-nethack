## Screenshots of the Crypt tileset, for reviewing it: a real game started
## with Crypt chosen, and a staged lit room with the pack's creatures,
## objects, traps, torches and banners, a skeleton and a vampire caught in
## their walk, attack, hurt and death frames, a looted chest opening, and
## the Settings view. Needs a display (it renders), so it is not one of the
## headless tests:
##
##   godot --path godot --resolution 1280x720 -s res://tests/game/crypt_screenshots.gd -- <out dir> [game [0|1|2]|room]
##
## "game" writes game-<role>.png (a third argument picks the role: 0 Priest,
## 1 Archeologist, 2 Valkyrie); "room" (the default) the rest.
extends SceneTree

const DIR := "user://crypt_screenshots"
const ROOM := Rect2i(1, 1, 22, 10)
const VIEW := Vector2i(24, 12)
const ROLES := ["Priest", "Archeologist", "Valkyrie"]

var out_dir := ""
var map: MapView
var terrain: TerrainAnimator
var anim: MapAnimator
var game: Node


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	out_dir = args[0] if args.size() > 0 else OS.get_user_data_dir()
	DirAccess.make_dir_recursive_absolute(out_dir)
	DirAccess.make_dir_recursive_absolute(DIR)
	AnimationSettings.settings_path = DIR.path_join("settings.cfg")
	AnimationSettings.reload()
	AnimationSettings.set_mode("on")
	Tilesets.settings_path = DIR.path_join("settings.cfg")
	Tilesets.reload_setting()
	Tilesets.select("crypt")
	if args.size() > 1 and args[1] == "game":
		_game.call_deferred(int(args[2]) if args.size() > 2 else 0)
	else:
		_room.call_deferred()


func _frames(n := 6) -> void:
	for i in n:
		await process_frame


func _shot(file: String) -> void:
	await _frames(3)
	await RenderingServer.frame_post_draw
	var path := out_dir.path_join(file)
	root.get_texture().get_image().save_png(path)
	print("wrote ", path)


# --- a real game ------------------------------------------------------------------

func _game(n: int) -> void:
	var playground := DIR.path_join("game%d" % n)
	game = (load("res://scenes/game/game.tscn") as PackedScene).instantiate()
	game.autostart = false
	root.add_child(game)
	await _frames(2)
	var router := root.get_node_or_null("PromptRouter")
	if router != null:
		router.return_to_title = false
		if router.session != game.session:
			router.attach(game.session)
	var ok: bool = game.start({
		"playground": playground, "name": "Crypt%d" % n, "role": ROLES[n],
		"race": "human", "gender": "female" if n % 2 == 0 else "male", "alignment": "neutral",
		"options": ["!legacy", "!tutorial", "!autopickup"],
	})
	if not ok:
		push_error("crypt_screenshots: the game did not start")
		quit(1)
		return
	# The first request for input, or a few seconds, whichever comes first.
	var asked := [false]
	game.session.input_requested.connect(func(_k = null, _a = null, _b = null): asked[0] = true,
			CONNECT_ONE_SHOT)
	var waited := 0.0
	while not asked[0] and waited < 6.0:
		await create_timer(0.2).timeout
		waited += 0.2
	await create_timer(1.2).timeout
	await _shot("game-%s.png" % ROLES[n].to_lower())
	quit(0)


# --- a staged room ------------------------------------------------------------------

func _tile(tile_name: String) -> int:
	return TerrainAnimator.tile_named(tile_name)


func _put(x: int, y: int, tile_name: String, bg_name := "") -> void:
	var tile := _tile(tile_name)
	map.set_glyph(x, y, tile, _tile(bg_name) if bg_name != "" else -1)
	terrain.note_cell(Vector2i(x, y))


func _creature(cell: Vector2i, glyph: int, tile_name: String, flags := 0) -> void:
	map.set_glyph(cell.x, cell.y, _tile(tile_name), _tile("floor of a room"))
	terrain.note_cell(cell)
	anim.note_glyph(cell.x, cell.y, glyph, ("@" if flags else "Z").unicode_at(0), flags)


func _room() -> void:
	var back := ColorRect.new()
	back.color = Color.BLACK
	back.size = Vector2(4000, 4000)
	root.add_child(back)
	map = MapView.new()
	map.tileset = Tilesets.current()
	root.add_child(map)
	var camera := Camera2D.new()
	camera.anchor_mode = Camera2D.ANCHOR_MODE_FIXED_TOP_LEFT
	root.add_child(camera)
	await _frames(2)
	terrain = TerrainAnimator.new()
	map.add_child(terrain)
	terrain.setup(map)
	anim = MapAnimator.new()
	map.add_child(anim)
	anim.setup(map, camera)
	var view := root.get_visible_rect().size
	var s := minf(view.x / (VIEW.x * map.tile_size), view.y / (VIEW.y * map.tile_size))
	map.scale = Vector2(s, s)
	_draw_room()
	var hero := Vector2i(ROOM.position.x + 10, ROOM.position.y + 6)
	_creature(hero, 9000, "cleric,female", MapAnimator.MG_HERO)
	anim.note_hero(hero.x, hero.y)
	anim.note_status("hp_max", "40")
	anim.note_status("hp", "40")
	var o := ROOM.position
	var cast := {Vector2i(3, 2): "skeleton,male", Vector2i(5, 2): "skeleton,female",
			Vector2i(7, 2): "vampire,male", Vector2i(9, 2): "vampire leader,male",
			Vector2i(11, 2): "vampire mage,female", Vector2i(13, 2): "ghost,male",
			Vector2i(15, 2): "shade,male", Vector2i(17, 2): "ghoul,male",
			Vector2i(3, 4): "aligned cleric,male", Vector2i(5, 4): "high cleric,female",
			Vector2i(7, 4): "archeologist,male", Vector2i(9, 4): "shopkeeper,male",
			Vector2i(13, 4): "newt,male", Vector2i(15, 4): "jackal,male"}
	var g := 9200
	for p: Vector2i in cast:
		_creature(o + p, g, cast[p])
		g += 1
	var things := {Vector2i(3, 7): "gold piece", Vector2i(5, 7): "chest", Vector2i(7, 7): "large box",
			Vector2i(13, 7): "ruby / gain ability", Vector2i(14, 7): "pink / restore ability",
			Vector2i(15, 7): "brilliant blue / invisibility", Vector2i(16, 7): "sky blue / hallucination",
			Vector2i(18, 7): "key / skeleton key", Vector2i(19, 7): "candelabrum / Candelabrum of Invocation",
			Vector2i(3, 8): "long sword", Vector2i(5, 8): "apple"}
	for p: Vector2i in things:
		_put(o.x + p.x, o.y + p.y, things[p], "floor of a room")
	_put(o.x + 9, o.y + 8, "arrow trap", "floor of a room")
	_put(o.x + 11, o.y + 8, "spiked pit", "floor of a room")
	_put(o.x + 13, o.y + 8, "fire trap", "floor of a room")
	_put(o.x + 15, o.y + 8, "web", "floor of a room")
	_put(o.x + 18, o.y + 5, "staircase down")
	_put(o.x + 20, o.y + 5, "staircase up")
	_put(o.x + 19, o.y + 2, "fountain")
	anim.commit()
	await create_timer(0.8).timeout
	await _shot("room.png")
	await create_timer(0.35).timeout
	await _shot("room-later.png")

	# A skeleton and a vampire next to the hero, caught in each action.
	for foe_name in ["skeleton,male", "vampire,male"]:
		await _actions(hero, foe_name)

	# The chest under the hero opens when NetHack asks what to do with it.
	map.set_under(hero.x, hero.y, _tile("chest"))
	await _shot("chest-shut.png")
	anim.note_waiting()
	anim.note_question("Do what with the chest?")
	await create_timer(MapAnimator.OPEN_FRAME_SEC * 6).timeout
	await _shot("chest-open.png")

	var settings: Control = load("res://scenes/settings/settings.tscn").instantiate()
	root.add_child(settings)
	await create_timer(0.3).timeout
	await _shot("settings.png")
	quit(0)


func _actions(hero: Vector2i, foe_name: String) -> void:
	var label := foe_name.split(",")[0]
	var foe := hero + Vector2i.RIGHT
	var start := foe + Vector2i.RIGHT
	anim.note_waiting()
	_creature(start, 9500, foe_name)
	anim.commit()
	anim.finish_all()
	anim.note_waiting()
	_put(start.x, start.y, "floor of a room")
	anim.note_glyph(start.x, start.y, 2000, ".".unicode_at(0), 0)
	_creature(foe, 9500, foe_name)
	anim.commit()
	await _step("glide", foe, MapAnimator.GLIDE_SEC * 0.5)
	await _shot("%s-walk.png" % label)
	anim.finish_all()

	anim.note_waiting()
	anim.note_message("The %s hits!" % label)
	anim.note_status("hp", "36")
	anim.commit()
	await _step("action", foe, MapAnimator.WINDUP_SEC + MapAnimator.LUNGE_SEC * 0.6)
	await _shot("%s-attack.png" % label)
	anim.finish_all()
	anim.note_status("hp", "40")

	anim.note_waiting()
	anim.note_command("move", "l", foe)
	anim.note_message("You hit the %s." % label)
	anim.commit()
	await _step("action", foe, MapAnimator.WINDUP_SEC + MapAnimator.LUNGE_SEC * 0.4
			+ MapAnimator.RECOIL_SEC * 0.5)
	await _shot("%s-hurt.png" % label)
	anim.finish_all()

	anim.note_waiting()
	anim.note_command("move", "l", foe)
	_put(foe.x, foe.y, "floor of a room")
	anim.note_glyph(foe.x, foe.y, 2000, ".".unicode_at(0), 0)
	anim.note_message("You destroy the %s!" % label)
	anim.commit()
	await _step("death", foe, MapAnimator.WINDUP_SEC + MapAnimator.LUNGE_SEC
			+ MapAnimator.DEATH_FRAME_SEC * 3.5)
	await _shot("%s-death-mid.png" % label)
	await _step("death", foe, MapAnimator.DEATH_FRAME_SEC * 4.0)
	await _shot("%s-death-end.png" % label)
	anim.finish_all()


## Pause the running `kind` animation on `cell` and step it `sec` seconds.
func _step(kind: String, cell: Vector2i, sec: float) -> void:
	for a in anim._active:
		if a.kind == kind and (kind == "death" or cell in a.cells):
			var t: Tween = a.tween
			t.pause()
			t.custom_step(sec)
			return
	push_warning("crypt_screenshots: no %s on %s" % [kind, cell])


func _draw_room() -> void:
	map.clear_map()
	terrain.note_cleared()
	var r := ROOM
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			var top := y == r.position.y
			var bottom := y == r.end.y - 1
			var left := x == r.position.x
			var right := x == r.end.x - 1
			var name := "floor of a room"
			if top and left:
				name = "main walls tlcorn"
			elif top and right:
				name = "main walls trcorn"
			elif bottom and left:
				name = "main walls blcorn"
			elif bottom and right:
				name = "main walls brcorn"
			elif top or bottom:
				name = "main walls horizontal"
			elif left or right:
				name = "main walls vertical"
			_put(x, y, name)
	_put(r.position.x + 8, r.end.y - 1, "horizontal closed door")
	_put(r.end.x - 1, r.position.y + 4, "vertical open door")
	for x in range(r.end.x, r.end.x + 2):
		_put(x, r.position.y + 4, "corridor")
