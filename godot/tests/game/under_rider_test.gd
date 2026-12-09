## Headless test for what is under a creature and for riding: MapView's
## under layer (the engine's map_under), and the hero drawn on its steed
## (the engine's hero_changed) on the map, in the HUD portrait and in the
## Equipment view, with and without a paperdoll. Uses the paperdoll test's
## fixture map.
##
##   godot --headless --path godot -s res://tests/game/under_rider_test.gd
##
## Exits 0 on pass.
extends SceneTree

const DIR := "user://under_rider_test"
const FIXTURE := "res://tests/tiles/fixtures/paperdoll.json"
const SIZE := 32
const FRAMES := 14
const ROWS := 10

var failures: PackedStringArray = []
var tiles := {}
var tileset: MapTileset
var plain: MapTileset


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(DIR)
	_run.call_deferred()


func _run() -> void:
	AnimationSettings.settings_path = DIR.path_join("settings.cfg")
	AnimationSettings.reload()
	AnimationSettings.set_mode("on")
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MapTileset.NETHACK_JSON))
	var names: Array = meta["names"]
	for i in names.size():
		if not tiles.has(names[i]):
			tiles[names[i]] = i
	tileset = _fixture_tileset(true)
	plain = _fixture_tileset(false)
	_test_under()
	await _test_rider_map(tileset)
	await _test_rider_map(plain)
	await _test_rider_portrait_and_equipment(tileset)
	await _test_rider_portrait_and_equipment(plain)
	_finish()


# --- helpers --------------------------------------------------------------------

func _check(cond: bool, what: String) -> void:
	print(("  ok   " if cond else "  FAIL ") + what)
	if not cond:
		failures.append(what)


func _fixture_tileset(with_paperdoll: bool) -> MapTileset:
	var sheet := Image.create(FRAMES * SIZE, ROWS * SIZE, false, Image.FORMAT_RGBA8)
	for row in ROWS:
		for f in FRAMES:
			sheet.fill_rect(Rect2i(Vector2i(f, row) * SIZE + Vector2i(row * 3, f), Vector2i(2, 2)),
					Color8(row * 25, f * 18, 200))
	sheet.save_png(DIR.path_join("paperdoll.png"))
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(FIXTURE))
	if not with_paperdoll:
		info.erase("paperdoll")
	var path := DIR.path_join("map%s.json" % ("" if with_paperdoll else "-none"))
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(JSON.stringify(info))
	f.close()
	return MapTileset.from_map("pd" if with_paperdoll else "plain", "Test", "", path)


func _dressed() -> Paperdoll:
	var doll := Paperdoll.new()
	doll.set_inventory([{"letter": "a", "text": "long sword", "tile": tiles["long sword"],
		"glyph": 0, "object_class": 2, "quantity": 1, "worn": true, "slots": ["weapon"]}])
	return doll


func _hero() -> int:
	return tiles["valkyrie,female"]


func _pony() -> int:
	return tiles["pony,female"]


func _new_map(t: MapTileset) -> MapView:
	var map := MapView.new()
	map.tileset = t
	root.add_child(map)
	return map


# --- tests ------------------------------------------------------------------------

func _test_under() -> void:
	print("== under")
	var map := _new_map(tileset)
	var floor_tile: int = tiles["floor of a room"]
	var dagger: int = tiles["dagger"]
	var stairs: int = tiles["staircase down"]
	var hero := Vector2i(10, 5)
	var monster := Vector2i(12, 5)
	var kids := map.get_children()
	_check(kids.find(map.background_layer()) < kids.find(map.under_layer())
			and kids.find(map.under_layer()) < kids.find(map.foreground_layer()),
			"the under layer is drawn between the background and the foreground")
	map.set_glyph(hero.x, hero.y, _hero(), floor_tile)
	map.set_hero(hero.x, hero.y)
	map.set_under(hero.x, hero.y, dagger)
	_check(map.under_tile_at(hero) == dagger and map.tile_at(hero) == _hero()
			and map.background_tile_at(hero) == floor_tile,
			"an object under the hero is drawn under it, over the floor")
	var badge := map.under_badge(hero)
	var ts := float(map.tile_size)
	_check(badge != null and badge.get_meta("tile") == dagger
			and badge.scale == Vector2(0.5, 0.5)
			and badge.position == Vector2(hero) * ts + Vector2(ts, ts) * 0.5,
			"the object also shows as a half-size badge in the cell's lower-right corner")
	var top := badge.get_node("Tile") as Sprite2D if badge != null else null
	_check(top != null and top.texture == tileset.tile_texture(dagger)
			and badge.get_child_count() == 5,
			"the badge is the object's tile ringed by an outline")
	var layer := badge.get_parent() as Node2D if badge != null else null
	_check(layer != null and layer.z_index > 1, "badges draw over creatures and the rider")
	map.set_glyph(monster.x, monster.y, _pony(), floor_tile)
	map.set_under(monster.x, monster.y, stairs)
	_check(map.under_tile_at(monster) == stairs and map.tile_at(monster) == _pony(),
			"a dungeon feature under a monster is drawn under it")
	_check(map.under_badge(monster) != null, "a dungeon feature under a monster has a badge too")
	# Stepping off: the engine prints the object on the cell and sends nothing under it.
	map.set_glyph(hero.x, hero.y, dagger, floor_tile)
	map.set_under(hero.x, hero.y, -1)
	_check(map.under_tile_at(hero) == -1 and map.tile_at(hero) == dagger,
			"stepping off leaves the object on the floor and nothing under")
	_check(map.under_badge(hero) == null, "stepping off removes the badge")
	map.set_under(monster.x, monster.y, -1)
	_check(map.under_tile_at(monster) == -1, "a cleared under draws nothing")
	map.set_under(monster.x, monster.y, stairs)
	map.apply_tileset(plain)
	_check(map.under_tile_at(monster) == stairs, "the under layer keeps its tiles through a tileset change")
	_check(map.under_badge(monster) != null
			and (map.under_badge(monster).get_node("Tile") as Sprite2D).texture == plain.tile_texture(stairs),
			"the badge follows a tileset change")
	map.clear_map()
	_check(map.under_tile_at(monster) == -1 and map.under_badge(monster) == null,
			"a cleared map has nothing under and no badge")
	map.queue_free()


func _test_rider_map(t: MapTileset) -> void:
	var composed := t.has_paperdoll()
	print("== rider on the map, %s" % ("paperdoll" if composed else "no paperdoll"))
	AnimationSettings.set_mode("on")
	var map := _new_map(t)
	var anim := MapAnimator.new()
	map.add_child(anim)
	anim.setup(map)
	var doll := _dressed()
	anim.paperdoll = doll
	var cell := Vector2i(10, 5)
	var flags := MapAnimator.MG_HERO | MapAnimator.MG_RIDDEN
	map.set_glyph(cell.x, cell.y, _pony(), -1)
	anim.note_glyph(cell.x, cell.y, 5000, "u".unicode_at(0), flags)
	anim.note_hero(cell.x, cell.y)
	map.set_hero(cell.x, cell.y)
	anim.commit()
	anim.note_waiting(true)
	anim.note_rider()
	_check(anim.rider() == null or not anim.rider().visible,
			"with no hero report the steed is drawn alone, as before")
	map.set_rider(_hero(), _pony())
	anim.note_rider()
	var r := anim.rider()
	_check(r != null and r.visible, "riding: the rider is drawn")
	_check(map.tile_at(cell) == _pony()
			and map.foreground_layer().get_cell_source_id(cell) < MapAnimator.HERO_SOURCE,
			"riding: the cell still shows the steed, not a composed hero")
	var look := doll.look(t, _hero())
	if composed:
		_check(r.texture == look.texture and r.region_rect == Rect2(look.region("idle", 0)),
				"riding: the rider is the composed hero")
	else:
		_check(look == null and r.texture == t.frame_texture(_hero(), 0)
				and r.region_rect == Rect2(t.frame_region(_hero(), 0)),
				"riding, no paperdoll: the rider is the hero's own tile")
	var at := map.foreground_layer().map_to_local(cell)
	_check(r.position.y < at.y and r.position.y > at.y - SIZE * 0.5,
			"the rider sits above the steed's back")
	_check(not r.flip_h and r.position.x > at.x and r.position.x - at.x < SIZE * 0.25,
			"the rider sits toward the rear of a left-facing steed, so its head shows")
	_check(r.position.y - SIZE * 0.5 >= at.y + SIZE * 0.5 - SIZE * 1.5,
			"steed and rider stay within 1.5 tiles of height")
	_check(r.z_index > 0, "the rider is drawn over the steed")
	var regions := {}
	for i in 60:
		anim._process(0.05)
		regions[r.region_rect] = true
	var frames := look.count("idle") if look != null else t.frame_count(_hero())
	_check(regions.size() == mini(frames, 4) or (frames <= 1 and regions.size() == 1),
			"the rider plays its idle (%d frames seen of %d)" % [regions.size(), frames])
	AnimationSettings.set_mode("off")
	anim._process(0.05)
	var still := r.region_rect
	_check(still == Rect2(look.region("idle", 0) if look != null else t.frame_region(_hero(), 0)),
			"with animation off the rider stands on its first frame")
	AnimationSettings.set_mode("on")
	# A walk: the steed's sprite carries the rider with it.
	var to := cell + Vector2i(1, 0)
	map.set_glyph(cell.x, cell.y, -1, -1)
	anim.note_glyph(cell.x, cell.y, -1, 32, 0)
	map.set_glyph(to.x, to.y, _pony(), -1)
	anim.note_glyph(to.x, to.y, 5000, "u".unicode_at(0), flags)
	anim.note_hero(to.x, to.y)
	map.set_hero(to.x, to.y)
	anim.commit()
	var steed := anim.stand_in(to)
	_check(steed != null, "the steed walks to its new cell")
	await process_frame
	anim._process(0.0)
	if steed != null and is_instance_valid(steed):
		_check(absf(r.position.x - steed.position.x) < SIZE * 0.25 and r.position.y < steed.position.y,
				"mid-walk the rider rides the steed's sprite")
		_check(r.flip_h == steed.flip_h, "the rider faces the way the steed walks")
		_check(r.position.x < steed.position.x, "facing right, the rider sits to the left, the steed's rear")
	await create_timer(0.3).timeout
	anim._process(0.0)
	at = map.foreground_layer().map_to_local(to)
	_check(absf(r.position.x - at.x) < SIZE * 0.25 and r.position.y < at.y,
			"after the walk the rider is on the new cell")
	# A hit flashes the pair.
	anim._flash(to)
	var flashes := r.get_children().size()
	_check(flashes == 1, "a flash on the steed flashes the rider too")
	await create_timer(0.4).timeout
	_check(r.get_child_count() == 0, "the rider's flash ends with the steed's")
	# Dismounting.
	map.set_rider(-1, -1)
	anim.note_rider()
	_check(not r.visible, "dismounted: the hero is drawn alone again")
	map.set_glyph(to.x, to.y, _hero(), -1)
	anim.note_glyph(to.x, to.y, 9000, "@".unicode_at(0), MapAnimator.MG_HERO)
	anim._process(0.05)
	_check(not r.visible and map.tile_at(to) == _hero(), "dismounted: the cell shows the hero")
	map.queue_free()


func _test_rider_portrait_and_equipment(t: MapTileset) -> void:
	var composed := t.has_paperdoll()
	print("== rider in the portrait and the Equipment view, %s" %
			("paperdoll" if composed else "no paperdoll"))
	var map := _new_map(t)
	var bar := StatusBar.new()
	root.add_child(bar)
	var doll := _dressed()
	bar.map_view = map
	bar.paperdoll = doll
	var cell := Vector2i(10, 5)
	map.set_glyph(cell.x, cell.y, _pony(), -1)
	map.set_hero(cell.x, cell.y)
	map.set_rider(_hero(), _pony())
	bar.show_hero()
	_check(map.hero_tile() == _hero() and bar.hero_tile() == _hero(),
			"riding: the hero's tile is the rider's, not the steed's")
	var look := doll.look(t, _hero())
	if composed:
		var shown := bar._portrait_icon.texture as AtlasTexture
		_check(shown != null and shown.atlas == look.texture,
				"riding: the portrait shows the composed hero")
	else:
		_check(bar._portrait_icon.texture == DialogStyle.tile_icon(_hero()),
				"riding, no paperdoll: the portrait shows the hero's own tile")
	var view := EquipmentDialog.new().setup(doll, t, map.hero_tile())
	root.add_child(view)
	await process_frame
	_check(view.hero_tile == _hero(), "riding: the Equipment view shows the hero")
	if composed:
		var hv := view.hero_view.texture as AtlasTexture
		_check(hv != null and hv.atlas == look.texture,
				"riding: the Equipment view draws the composed hero")
	else:
		_check(view.hero_view.texture == t.tile_texture(_hero()),
				"riding, no paperdoll: the Equipment view draws the hero's own tile")
	view.queue_free()
	map.set_rider(-1, -1)
	map.set_glyph(cell.x, cell.y, _hero(), -1)
	bar.show_hero()
	_check(map.hero_tile() == _hero(), "dismounted: the hero's tile is the cell's again")
	map.set_glyph(cell.x, cell.y, _pony(), -1)
	_check(map.hero_tile() == _pony(), "on foot the hero's tile is the cell's, a polymorph included")
	bar.queue_free()
	map.queue_free()


func _finish() -> void:
	DirAccess.remove_absolute(AnimationSettings.settings_path)
	for name in ["paperdoll.png", "map.json", "map-none.json"]:
		DirAccess.remove_absolute(DIR.path_join(name))
	DirAccess.remove_absolute(DIR)
	if failures.is_empty():
		print("UNDER RIDER TEST PASSED")
		quit(0)
	else:
		print("UNDER RIDER TEST FAILED: ", ", ".join(failures))
		quit(1)
