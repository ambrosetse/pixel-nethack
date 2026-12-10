## Headless test for the Crypt tileset and the map.json keys it brought:
## "cell_sizes" (64 px action frames from a sheet of their own, drawn
## centred on the cell) and "decor" (the tileset's own wall torch and
## banner). Checks that Crypt loads at 32 px with every tile drawn, its pack
## tiles from crypt.png, every other monster and hero drawn in the packs'
## style on its creature sheets with idle and action frames, a paperdoll
## body for every role and its gear layers, and the rest exactly Lantern's
## (pictures, frames, actions); the pack creatures' idle frames and 64 px
## walk, attack, hurt and death frames played by the animator; its torches and banners
## drawn by the terrain animator; that it is offered and saved like the
## other tilesets, with Lantern still the default; and that the tilesets
## without these keys behave as before.
##
##   godot --headless --path godot -s res://tests/tiles/crypt_test.gd
##
## Needs `scons` first (for res://nethack/tiles.*). Exits 0 on pass.
extends SceneTree

const DIR := "user://crypt_test"
const MAP := "res://tilesets/crypt/map.json"
const CREDIT := "2D Pixel Dungeon Asset Pack v2.0 and Enemy Animations Set by Pixel_Poem (pixel-poem.itch.io), used under the asset licence"
## Tiles from crypt.png, the packs' own and those drawn in their style, one of each kind.
const PACK := ["floor of a room", "main walls horizontal", "main walls tlcorn", "horizontal closed door",
		"staircase down", "spiked pit", "gold piece", "chest", "ruby / gain ability",
		"skeleton,male", "vampire leader,female", "ghost,male", "aligned cleric,male", "cleric,female",
		"fountain", "mines walls tlcorn", "fire zap 2 0", "nothing", "white / diamond",
		"orange / confusion", "ZELGO MER / enchant armor", "explosion fiery middle center",
		"long sword", "apple", "plate mail", "lamp / magic lamp", "weapon / generic weapon"]
## Monsters and heroes drawn in the packs' style, one of several body plans.
const CREATURES := ["newt,male", "wizard,female", "soldier ant,male", "red dragon,male",
		"Death,male", "gnome,male", "floating eye,male", "jackal,female", "valkyrie,male"]
const SKELETON_GLYPH := 9100
const HERO_GLYPH := 9000

var failures: PackedStringArray = []
var names: Array = []
var crypt: MapTileset
var lantern: MapTileset
var info: Dictionary


func _initialize() -> void:
	var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(MapTileset.NETHACK_JSON))
	if not meta is Dictionary:
		print("FAIL: %s is missing; run scons first" % MapTileset.NETHACK_JSON)
		quit(1)
		return
	names = meta["names"]
	DirAccess.make_dir_recursive_absolute(DIR)
	Tilesets.settings_path = DIR.path_join("settings.cfg")
	DirAccess.remove_absolute(Tilesets.settings_path)
	Tilesets.reload_setting()
	AnimationSettings.reload()
	AnimationSettings.settings_path = DIR.path_join("settings.cfg")
	info = JSON.parse_string(FileAccess.get_file_as_string(MAP))
	crypt = Tilesets.get_tileset("crypt")
	lantern = Tilesets.get_tileset("lantern")
	_test_tileset()
	_test_others()
	_test_setting()
	_test_animator.call_deferred()


# --- the tileset ------------------------------------------------------------------

func _test_tileset() -> void:
	print("== Crypt")
	_check(crypt.id == "crypt" and crypt.tile_size == 32 and crypt.tile_count == lantern.tile_count,
			"Crypt loads at 32 px, in NetHack's tile order")
	_check(Tilesets.display_name("crypt") == "Crypt" and Tilesets.credit("crypt") == CREDIT,
			"Crypt credits the packs")
	_check(crypt.mapped_count == crypt.tile_count,
			"every tile is drawn (%d of %d)" % [crypt.mapped_count, crypt.tile_count])
	var sheet := MapTileset._read_png("res://tilesets/crypt/crypt.png")
	for key in PACK:
		var where: Array = info["tiles"][key]
		var i := _index(key)
		_check(int(where[0]) == 0 and _same(_pixels(crypt, i),
				sheet.get_region(Rect2i(Vector2i(int(where[1]), int(where[2])) * 32, Vector2i(32, 32)))),
				"%s is drawn from crypt.png" % key)
	for key in CREATURES:
		var i := _index(key)
		var where: Array = info["tiles"][key]
		var ok := str(info["sheets"][int(where[0])]).begins_with("crypt_creatures") \
				and crypt.frame_count(i) == 4 and not _same(_pixels(crypt, i), _pixels(lantern, i))
		for a in ["walk", "attack", "hurt", "death"]:
			ok = ok and crypt.action_count(i, a) > 0 \
					and crypt.action_region(i, a, 0).size == Vector2i(32, 32)
		_check(ok, "%s is drawn in the packs' style, with 4 idle frames and 32 px actions" % key)
	_check(crypt.has_paperdoll() and crypt.has_paperdoll_body(_index("wizard,male"))
			and crypt.has_paperdoll_body(_index("cleric,male"))
			and crypt.has_paperdoll_body(_index("archeologist,female")),
			"every role has a paperdoll body, the Priest and Archeologist too")
	var fedora := crypt.paperdoll_layer("helmet", "fedora")
	var body := crypt.paperdoll_body(_index("cleric,male"))
	var on_sheets := true
	for set: Dictionary in [fedora, body]:
		for cell: Array in set.get("idle", []):
			on_sheets = on_sheets and str(info["sheets"][int(cell[0])]).begins_with("crypt_creatures")
	_check(not fedora.is_empty() and (fedora["idle"] as Array).size() == 4
			and (fedora["death"] as Array).size() == 3 and on_sheets,
			"the paperdoll's bodies and gear are Crypt's own, in the paperdoll's poses")

	var skel := _index("skeleton,male")
	_check(crypt.frame_count(skel) == 6 and crypt.timed_frame(skel, 0.1) == 0,
			"a skeleton idles through six timed frames")
	var counts := {"walk": 4, "attack": 6, "hurt": 4, "death": 8}
	for a: String in counts:
		_check(crypt.action_count(skel, a) == counts[a] and crypt.action_region(skel, a, 0).size == Vector2i(64, 64),
				"a skeleton has %d %s frames, 64 px" % [counts[a], a])
	_check(crypt.variant_count(skel) == 1 and crypt.shows_variants(skel)
			and crypt.action_count(skel, "attack", 1) > 0
			and crypt.action_region(skel, "attack", 0, 1) != crypt.action_region(skel, "attack", 0),
			"its variant (the scythe) has actions of its own")
	var vamp := _index("vampire,male")
	_check(crypt.action_count(vamp, "death") == 8
			and not _same(_pixels(crypt, vamp), _pixels(crypt, _index("vampire leader,male")))
			and not _same(_pixels(crypt, vamp), _pixels(crypt, _index("vampire mage,male"))),
			"the vampires die in 8 frames and are told apart")
	_check(crypt.frame_count(_index("gold piece")) == 4 and crypt.frame_count(_index("fire trap")) == 4
			and crypt.frame_count(_index("ruby / gain ability")) == 4,
			"coins, flasks and the flamethrower animate")
	_check(not _same(_pixels(crypt, _index("ruby / gain ability")), _pixels(crypt, _index("pink / restore ability"))),
			"potion appearances are drawn apart")
	_check(_same(_pixels(crypt, _index("lamp / oil lamp")), _pixels(crypt, _index("lamp / magic lamp")))
			and not _same(_pixels(crypt, _index("opera cloak / cloak of invisibility")),
					_pixels(crypt, _index("ornamental cope / cloak of magic resistance"))),
			"gear NetHack shows alike is drawn alike, and other appearances apart")
	var corpse := _index("corpse")
	_check(crypt.variant_count(corpse) == 2 and crypt.shows_variants(corpse)
			and crypt.variant_count(_index("egg")) == 2,
			"the corpse and the egg lie in piles as their variants")
	_check(crypt.decor_count("torch") == 4 and crypt.decor_count("banner") == 4
			and crypt.decor_texture != null and crypt.decor_region("torch", 1).size == Vector2i(32, 32),
			"it gives a torch and a banner of four frames")
	_check(crypt.decor_frame("torch", 0.0) == 0 and crypt.decor_frame("torch", 0.13) == 1,
			"decor frames follow their times")


func _test_others() -> void:
	print("== the other tilesets as before")
	for id in ["lantern", "dawnlike", "dcss", "nethack"]:
		var t := Tilesets.get_tileset(id)
		_check(t.decor_count("torch") == 0 and t.decor_count("banner") == 0 and t.decor_texture == null,
				"%s gives no decorations" % id)
	var newt := _index("newt,male")
	_check(lantern.action_count(newt, "walk") > 0
			and lantern.action_region(newt, "walk", 0).size == Vector2i(32, 32),
			"Lantern's action frames are still its tile size")


func _test_setting() -> void:
	print("== the setting")
	_check(Tilesets.DEFAULT == "lantern" and Tilesets.current_id() == "lantern", "Lantern is still the default")
	_check("crypt" in Tilesets.ids(), "Crypt is offered in Settings")
	Tilesets.select("crypt")
	Tilesets.reload_setting()
	var cfg := ConfigFile.new()
	cfg.load(Tilesets.settings_path)
	_check(Tilesets.current_id() == "crypt" and cfg.get_value("tiles", "tileset", "") == "crypt",
			"choosing Crypt is saved and read back")
	Tilesets.select("lantern")


# --- the animators ------------------------------------------------------------------

func _test_animator() -> void:
	print("== animation with Crypt")
	AnimationSettings.set_mode("on")
	var map := MapView.new()
	map.tileset = crypt
	root.add_child(map)
	var camera := Camera2D.new()
	root.add_child(camera)
	var anim := MapAnimator.new()
	map.add_child(anim)
	anim.setup(map, camera)
	anim.set_process(false)
	var skel := _index("skeleton,male")
	var floor_tile := _index("floor of a room")
	var hero := Vector2i(20, 8)
	var foe := hero + Vector2i.RIGHT
	map.set_glyph(hero.x, hero.y, _index("valkyrie,female"), floor_tile)
	anim.note_glyph(hero.x, hero.y, HERO_GLYPH, "@".unicode_at(0), MapAnimator.MG_HERO)
	anim.note_hero(hero.x, hero.y)
	anim.note_status("hp_max", "40")
	anim.note_status("hp", "40")
	# A skeleton walks up beside the hero.
	var from := foe + Vector2i.RIGHT
	map.set_glyph(from.x, from.y, skel, floor_tile)
	anim.note_glyph(from.x, from.y, SKELETON_GLYPH, "Z".unicode_at(0), 0)
	anim.commit()
	anim.finish_all()
	anim.note_waiting()
	map.set_glyph(from.x, from.y, floor_tile, -1)
	anim.note_glyph(from.x, from.y, 2000, ".".unicode_at(0), 0)
	map.set_glyph(foe.x, foe.y, skel, floor_tile)
	anim.note_glyph(foe.x, foe.y, SKELETON_GLYPH, "Z".unicode_at(0), 0)
	anim.commit()
	var s := anim.stand_in(foe)
	var glide := _tween(anim, "glide", foe)
	if glide != null:
		glide.custom_step(MapAnimator.GLIDE_SEC * 0.5)
	_check(s != null and s.region_rect.size == Vector2(64, 64) and s.centered and s.scale == Vector2.ONE,
			"a walking skeleton shows a 64 px walk frame, centred, without the hop's squash")
	anim.finish_all()
	_check(anim.stand_in(foe) == null, "and stands on its own 32 px picture after")

	anim.note_waiting()
	anim.note_message("The skeleton hits!")
	anim.note_status("hp", "36")
	anim.commit()
	s = anim.stand_in(foe)
	var frames := _tween(anim, "action", foe)
	if frames != null:
		frames.custom_step((MapAnimator.WINDUP_SEC + MapAnimator.LUNGE_SEC) * 0.5)
	_check(s != null and s.region_rect.size == Vector2(64, 64)
			and s.texture == crypt.action_texture(skel, "attack", 0),
			"its attack plays its 64 px attack frames")
	anim.finish_all()

	anim.note_waiting()
	anim.note_command("move", "l", foe)
	anim.note_message("You hit the skeleton.")
	anim.commit()
	s = anim.stand_in(foe)
	frames = _tween(anim, "action", foe)
	if frames != null:
		frames.custom_step(MapAnimator.WINDUP_SEC + MapAnimator.LUNGE_SEC * 0.4 + MapAnimator.RECOIL_SEC * 0.5)
	_check(s != null and s.region_rect.size == Vector2(64, 64)
			and s.texture == crypt.action_texture(skel, "hurt", 0),
			"a hit plays its hurt frames")
	anim.finish_all()

	anim.note_waiting()
	anim.note_command("move", "l", foe)
	map.set_glyph(foe.x, foe.y, floor_tile, -1)
	anim.note_glyph(foe.x, foe.y, 2000, ".".unicode_at(0), 0)
	anim.note_message("You destroy the skeleton!")
	anim.commit()
	var dead: Sprite2D = null
	for child in anim.get_children():
		if child is Sprite2D and child.get_meta("tile", -1) == skel and not child.is_queued_for_deletion():
			dead = child
	var death := _tween(anim, "death")
	_check(dead != null and death != null, "destroying it plays its death where it stood")
	if death != null:
		death.custom_step(MapAnimator.WINDUP_SEC + MapAnimator.LUNGE_SEC + MapAnimator.DEATH_FRAME_SEC * 7.5)
	_check(dead != null and dead.region_rect.size == Vector2(64, 64)
			and dead.position == map.foreground_layer().map_to_local(foe),
			"through its 64 px death frames, centred on its cell")
	anim.finish_all()

	print("== a chest opens when looted")
	var chest := _index("chest")
	var last := crypt.action_count(chest, "open") - 1
	_check(last == 3, "the chest has four open frames")
	map.set_under(hero.x, hero.y, chest)
	var badge_tile := func() -> AtlasTexture:
		var badge := map.under_badge(hero)
		return badge.get_node("Tile").texture as AtlasTexture if badge != null else null
	var open_last := func() -> bool:
		var t: AtlasTexture = badge_tile.call()
		return t != null and t.atlas == crypt.action_texture(chest, "open", last) \
				and t.region == Rect2(crypt.action_region(chest, "open", last))
	anim.note_waiting()
	anim.note_question("There is a chest here, loot it?")
	_check(badge_tile.call() == crypt.tile_texture(chest), "another question leaves it shut")
	AnimationSettings.set_mode("reduced")
	anim.note_question("Do what with the chest?")
	_check(open_last.call(), "asked what to do with it, it shows open at once (reduced)")
	anim.note_message("You put nothing in.")
	_check(badge_tile.call() == crypt.tile_texture(chest), "and shuts at the next update")
	AnimationSettings.set_mode("on")
	anim.note_waiting()
	anim.note_question("The chest is empty.  Do what with it?")
	await create_timer(MapAnimator.OPEN_FRAME_SEC * (last + 3)).timeout
	_check(open_last.call(), "it opens through its frames and stays open (on)")
	anim.note_message("Never mind.")
	anim.note_waiting()
	anim.note_question("Do what with the chest?")
	anim.note_message("You have a little trouble lifting the lid.")
	await create_timer(MapAnimator.OPEN_FRAME_SEC * (last + 3)).timeout
	_check(badge_tile.call() == crypt.tile_texture(chest),
			"an update during the opening shuts it, and no later frame reopens it")
	AnimationSettings.set_mode("off")
	anim.note_waiting()
	anim.note_question("Do what with the chest?")
	_check(badge_tile.call() == crypt.tile_texture(chest), "with animation off it stays shut")
	AnimationSettings.set_mode("on")
	map.set_under(hero.x, hero.y, _index("large box"))
	anim.note_question("Do what with the large box?")
	_check(map.under_badge(hero).get_node("Tile").texture == crypt.tile_texture(_index("large box")),
			"a box without open frames is left as it is")
	map.set_under(hero.x, hero.y, -1)

	print("== torches and banners")
	var terrain := TerrainAnimator.new()
	map.add_child(terrain)
	terrain.setup(map)
	terrain.set_process(false)
	map.clear_map()
	var wall := _index("main walls horizontal")
	for x in range(0, 30):
		map.set_glyph(x, 2, wall, -1)
		map.set_glyph(x, 3, floor_tile, -1)
	for x in range(0, 30):
		terrain.note_cell(Vector2i(x, 2))
		terrain.note_cell(Vector2i(x, 3))
	var torch := Vector2i(-1, -1)
	var banner := Vector2i(-1, -1)
	for x in range(0, 30):
		if terrain.torch_at(Vector2i(x, 2)):
			torch = Vector2i(x, 2)
		if terrain.banner_at(Vector2i(x, 2)):
			banner = Vector2i(x, 2)
	_check(torch.x >= 0 and terrain.decor_frame("torch", torch) >= 0,
			"a lit room's wall torch is the tileset's own torch")
	_check(banner.x >= 0 and banner != torch and terrain.decor_frame("banner", banner) >= 0,
			"and a banner hangs between the torches")
	var seen := {}
	for i in 40:
		terrain.advance(0.05)
		seen[terrain.decor_frame("torch", torch)] = true
	_check(seen.size() > 1, "the torch flickers through its frames (on)")
	AnimationSettings.set_mode("reduced")
	terrain.advance(0.05)
	_check(terrain.decor_frame("torch", torch) == 0, "and holds still (reduced)")
	AnimationSettings.set_mode("on")
	map.apply_tileset(lantern)
	terrain.apply_tileset(lantern)
	_check(terrain.torch_at(torch) and terrain.decor_frame("torch", torch) == -1
			and not terrain.banner_at(banner),
			"with Lantern the torch is drawn as before, and no banner")
	_finish()


# --- helpers ------------------------------------------------------------------------

func _tween(anim: MapAnimator, kind: String, cell := Vector2i(-1, -1)) -> Tween:
	for a in anim._active:
		if a.kind == kind and (cell.x < 0 or cell in a.cells):
			var t: Tween = a.tween
			t.pause()
			return t
	return null


func _index(key: String) -> int:
	var seen := {}
	for i in names.size():
		var n: String = names[i]
		seen[n] = int(seen.get(n, 0)) + 1
		var k := n if seen[n] == 1 else "%s#%d" % [n, seen[n]]
		if k == key:
			return i
	_check(false, "NetHack has a tile %s" % key)
	return 0


func _pixels(t: MapTileset, tile: int) -> Image:
	return t.texture.get_image().get_region(t.region(tile))


func _frame_pixels(t: MapTileset, tile: int, frame: int) -> Image:
	return t.frame_texture(tile, frame).get_image().get_region(t.frame_region(tile, frame))


func _same(a: Image, b: Image) -> bool:
	a.convert(Image.FORMAT_RGBA8)
	b.convert(Image.FORMAT_RGBA8)
	return a.get_size() == b.get_size() and a.get_data() == b.get_data()


func _check(ok: bool, what: String) -> void:
	if not ok:
		failures.append(what)
	print(("  ok    " if ok else "  FAIL  ") + what)


func _finish() -> void:
	if failures.is_empty():
		print("CRYPT TEST PASSED")
		quit(0)
	else:
		print("CRYPT TEST FAILED: %d" % failures.size())
		for f in failures:
			print("  " + f)
		quit(1)
