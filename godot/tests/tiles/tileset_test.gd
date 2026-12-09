## Headless test for the tilesets and the tileset setting.
##
##   godot --headless --path godot -s res://tests/tiles/tileset_test.gd
##
## Checks a sample of each kind of NetHack tile (monster, hero, object, an
## unidentified appearance, dungeon feature, wall, trap, zap, explosion) in
## both tilesets against the sheets they come from; that a tile DawnLike
## does not cover falls back to NetHack's; that objects that look alike in
## NetHack look alike in DawnLike; that the number of tiles DawnLike covers
## has not dropped; Dungeon Crawl at 32 px, its sprites, its coverage, its
## Scale2x fallbacks and its frames (up to eight); Painted at 64 px, every
## dungeon feature and effect drawn from its own sheets, a tile it leaves
## out falling back to NetHack's, and the frames of the terrain the
## animator animates; Lantern at 32 px, every dungeon feature, "other" tile,
## hero, monster, object and effect drawn from its own sheets, look-alike
## objects alike and monsters and objects NetHack tells apart drawn apart,
## its variants and frames on its sheets, and frames for the terrain the
## animator animates; the setting's round trip through user://settings.cfg,
## keeping other sections; that the Settings view, the title screen and
## the game menu reach it and an open map redraws at once; the animation
## setting in the same view; and that the back button closes the view. Needs `scons`
## first (for res://nethack/tiles.*). Exits 0 on pass.
extends SceneTree

## How many NetHack tiles DawnLike covers. Raise it when the map
## covers more; the test fails if it drops.
const MIN_MAPPED := 1451
const SETTINGS := "user://tileset_test/settings.cfg"
const MAP := "res://tilesets/dawnlike/map.json"
## How many NetHack tiles Dungeon Crawl covers. Raise it when the map
## covers more; the test fails if it drops.
const MIN_DCSS_MAPPED := 910
const DCSS_MAP := "res://tilesets/dcss/map.json"
## One tile of each kind Dungeon Crawl draws: monster, hero, weapon, an
## unidentified appearance, fountain, wall, floor, stairs, altar, trap, zap, explosion.
const DCSS_SAMPLES := [
	"giant ant,male", "red dragon,female", "valkyrie,female", "long sword",
	"ruby / gain ability", "fountain", "main walls vertical", "floor of a room",
	"staircase down", "lawful altar", "arrow trap", "fire zap 2 0", "explosion fiery middle center",
]
## Tiles Dungeon Crawl leaves to NetHack.
const DCSS_FALLBACKS := ["egg", "dig beam", "nothing"]
const PAINTED_MAP := "res://tilesets/painted/map.json"
## Kinds of tile Painted draws every one of.
const PAINTED_FULL := ["feature", "effect", "other", "object", "monster", "hero"]
## One tile of each kind of feature, effect, object, monster and hero Painted draws.
const PAINTED_SAMPLES := [
	"stone", "main walls tlcorn", "gehennom walls cross wall", "floor of a room", "dark part of a room",
	"corridor", "horizontal closed door", "staircase up", "ladder down", "lawful altar", "fountain",
	"pool", "molten lava", "tree", "bear trap", "magic portal", "fire zap 2 3", "lightning zap 6 1",
	"explosion frosty top left", "swallow bottom center", "warning 5", "valid position", "unexplored",
	"giant ant,male", "jackal,female", "werewolf,male#2", "Medusa,female", "invisible monster, nogender",
	"archeologist,male", "valkyrie,female", "wizard,female",
	"long sword", "elven mithril-coat", "wooden / adornment", "circular / amulet of ESP", "large box",
	"apple", "ruby / gain ability", "ZELGO MER / enchant armor", "parchment / dig", "glass / light",
	"gold piece", "white / diamond", "boulder", "statue", "heavy iron ball", "iron chain",
	"splash of venom / splash of blinding venom", "strange object", "weapon / generic weapon",
]
## Objects NetHack shows alike: one picture in Painted, so neither gives
## the other away.
const PAINTED_ALIKE := [
	["white / diamond", "white / worthless piece of white glass"],
	["wooden shield / small shield", "wooden shield / shield of drain resistance"],
	["bag / sack", "bag / bag of holding"],
	["Amulet of Yendor / Amulet of Yendor", "Amulet of Yendor / cheap plastic imitation of the Amulet of Yendor"],
	["gray / luckstone", "gray / flint"],
]
## Tiles with animation frames in Painted, and how many.
const PAINTED_FRAMES := {"fountain": 4, "pool": 4, "water": 4, "molten lava": 4, "wall of lava": 4,
		"sink": 2, "fire trap": 3, "magic trap": 4, "jackal,male": 2, "grid bug,female": 2,
		"valkyrie,female": 2, "wizard,male": 2}

const LANTERN_MAP := "res://tilesets/lantern/map.json"
## Kinds of tile Lantern draws every one of.
const LANTERN_FULL := ["feature", "other", "monster", "hero", "object", "effect"]
## One tile of each kind Lantern draws: features, "other", heroes, monsters, objects, effects.
const LANTERN_SAMPLES := [
	"stone", "main walls horizontal", "main walls tlcorn", "mines walls tuwall", "gehennom walls cross wall",
	"knox walls vertical", "sokoban walls brcorn", "floor of a room", "dark part of a room", "corridor",
	"lit corridor", "no door", "horizontal closed door", "vertical open door", "staircase up", "ladder down",
	"branch staircase down", "lawful altar", "fountain", "sink", "throne", "grave", "tree", "iron bars",
	"pool", "water", "molten lava", "ice", "air", "cloud", "horizontal open drawbridge", "bear trap",
	"land mine#2", "magic portal", "vibrating square", "valid position", "unexplored", "nothing",
	"valkyrie,female", "wizard,male", "newt,male", "gnome leader,female", "shopkeeper,male",
	"red dragon,male", "werewolf,male#2", "invisible monster, nogender",
	"long sword", "plate mail", "apple", "chest", "ruby / gain ability", "ZELGO MER / enchant armor",
	"glass / light", "wooden / adornment", "white / diamond", "boulder", "statue", "weapon / generic weapon",
	"fire zap 2 0", "lightning zap 6 3", "explosion fiery middle center", "explosion wet top left",
	"swallow top left", "warning 5", "poison cloud",
]
## Objects NetHack shows alike, which Lantern draws as one picture.
const LANTERN_ALIKE := [["bag / sack", "bag / bag of holding"], ["red / ruby", "red / worthless piece of red glass"],
		["conical hat / cornuthaum", "conical hat / dunce cap"], ["lamp / oil lamp", "lamp / magic lamp"]]
## Tiles NetHack tells apart, which Lantern must draw apart: monsters and objects.
const LANTERN_APART := [["jackal,male", "werejackal,male"], ["coyote,male", "jackal,male"],
		["kobold,male", "large kobold,male"], ["kobold leader,male", "kobold shaman,male"],
		["baby red dragon,male", "red dragon,male"], ["Keystone Kop,male", "Kop Kaptain,male"],
		["Kop Sergeant,male", "Kop Lieutenant,male"],
		["ruby / gain ability", "pink / restore ability"], ["oak / nothing", "ebony / striking"],
		["plumed helmet / helmet", "etched helmet / helm of caution"], ["red / ruby", "blue / sapphire"]]
## Tiles with animation frames in Lantern, and how many.
const LANTERN_FRAMES := {"fountain": 4, "pool": 4, "water": 4, "molten lava": 4, "wall of lava": 4,
		"sink": 2, "lawful altar": 2, "fire trap": 3, "magic trap": 4,
		"archeologist,male": 2, "grid bug,female": 2, "floating eye,male": 2, "Cerberus,male": 2}
## Tiles with variants in Lantern, and the fewest each has.
const LANTERN_VARIANTS := {"floor of a room": 4, "dark part of a room": 4, "corridor": 3,
		"main walls horizontal": 3, "main walls vertical": 3, "mines walls tlcorn": 3}

## One tile of each kind DawnLike should draw, by its key in map.json.
const SAMPLES := [
	"giant ant,male", "red dragon,female", "valkyrie,female", "cave dweller,male",
	"werewolf,male#2", "long sword", "ruby / gain ability", "ZELGO MER / enchant armor",
	"glass / light", "white / diamond", "fountain", "main walls vertical", "floor of a room",
	"staircase down", "arrow trap", "fire zap 2 0", "explosion fiery middle center",
	"swallow top left",
]
## Tiles DawnLike leaves to NetHack.
const FALLBACKS := ["egg", "nothing", "unexplored"]

var failures: PackedStringArray = []
var names: Array = []
var map_info: Dictionary


func _initialize() -> void:
	var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(MapTileset.NETHACK_JSON))
	if not meta is Dictionary:
		print("FAIL: %s is missing; run scons first" % MapTileset.NETHACK_JSON)
		quit(1)
		return
	names = meta["names"]
	map_info = JSON.parse_string(FileAccess.get_file_as_string(MAP))
	DirAccess.make_dir_recursive_absolute(SETTINGS.get_base_dir())
	DirAccess.remove_absolute(SETTINGS)
	Tilesets.settings_path = SETTINGS
	Tilesets.reload_setting()
	# Its static vars are set up on first use, which would undo an earlier
	# assignment.
	AnimationSettings.reload()
	AnimationSettings.settings_path = SETTINGS
	_check_nethack()
	_check_dawnlike()
	_check_dcss()
	_check_painted()
	_check_lantern()
	_check_hd()
	_check_frames()
	_check_other_sizes()
	_check_setting()
	_check_views.call_deferred()


func _check_nethack() -> void:
	print("== NetHack tileset")
	var t := Tilesets.get_tileset("nethack")
	_check(t.tile_count == names.size(), "NetHack's tileset has every tile (%d)" % t.tile_count)
	var atlas := Image.new()
	atlas.load_png_from_buffer(FileAccess.get_file_as_bytes(MapTileset.NETHACK_PNG))
	atlas.convert(Image.FORMAT_RGBA8)
	for key in SAMPLES + FALLBACKS:
		var i := _index(key)
		var r := t.region(i)
		_check(r == Rect2i(Vector2i(i % t.columns, i / t.columns) * t.tile_size, Vector2i(t.tile_size, t.tile_size)),
				"nethack: region of %s is its place in NetHack's atlas" % key)
		_check(_same(_pixels(t, i), atlas.get_region(r)), "nethack: %s is NetHack's tile" % key)
	_check(t.region(-1) == Rect2i() and t.region(t.tile_count) == Rect2i(),
			"nethack: no region outside the tiles")


func _check_dawnlike() -> void:
	print("== DawnLike tileset")
	var d := Tilesets.get_tileset("dawnlike")
	var n := Tilesets.get_tileset("nethack")
	_check(d.id == "dawnlike", "DawnLike loads")
	_check(d.tile_count == n.tile_count and d.tile_size == n.tile_size,
			"DawnLike has NetHack's tile order and size")
	print("  DawnLike draws %d of %d tiles" % [d.mapped_count, d.tile_count])
	_check(d.mapped_count >= MIN_MAPPED,
			"DawnLike covers at least %d tiles (has %d)" % [MIN_MAPPED, d.mapped_count])
	var expected := 0
	for cls: String in map_info["coverage"]:
		expected += int(map_info["coverage"][cls][0])
	_check(d.mapped_count == expected,
			"every tile in map.json was drawn (%d of %d)" % [d.mapped_count, expected])
	var sheets := {}
	for key in SAMPLES:
		var i := _index(key)
		var where: Array = map_info["tiles"].get(key, [])
		if where.is_empty():
			_check(false, "dawnlike: map.json lists %s" % key)
			continue
		var path: String = map_info["sheets"][int(where[0])]
		if not sheets.has(path):
			sheets[path] = MapTileset._read_png(MAP.get_base_dir().path_join(path))
		var sprite: Image = sheets[path].get_region(
				Rect2i(Vector2i(int(where[1]), int(where[2])) * d.tile_size, Vector2i(d.tile_size, d.tile_size)))
		_check(d.is_mapped(i), "dawnlike: %s is drawn from DawnLike" % key)
		_check(_same(_pixels(d, i), sprite), "dawnlike: %s is its sprite from %s" % [key, path])
		_check(not _same(_pixels(d, i), _pixels(n, i)), "dawnlike: %s differs from NetHack's" % key)
	for key in FALLBACKS:
		var i := _index(key)
		_check(not d.is_mapped(i) and _same(_pixels(d, i), _pixels(n, i)),
				"dawnlike: %s falls back to NetHack's tile" % key)
	_check(_same(_pixels(d, _index("whistle / tin whistle")), _pixels(d, _index("whistle / magic whistle"))),
			"dawnlike: the two whistles look alike, as in NetHack")
	_check(not _same(_pixels(d, _index("ruby / gain ability")), _pixels(d, _index("pink / restore ability"))),
			"dawnlike: two potion colours look different")


func _check_dcss() -> void:
	print("== Dungeon Crawl tileset")
	var t := Tilesets.get_tileset("dcss")
	var n := Tilesets.get_tileset("nethack")
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DCSS_MAP))
	_check(t.id == "dcss" and t.tile_size == 32 and t.tile_count == n.tile_count,
			"Dungeon Crawl loads at 32 px, in NetHack's tile order")
	print("  Dungeon Crawl draws %d of %d tiles" % [t.mapped_count, t.tile_count])
	_check(t.mapped_count >= MIN_DCSS_MAPPED,
			"Dungeon Crawl covers at least %d tiles (has %d)" % [MIN_DCSS_MAPPED, t.mapped_count])
	var expected := 0
	for cls: String in info["coverage"]:
		expected += int(info["coverage"][cls][0])
	_check(t.mapped_count == expected,
			"every tile in its map.json was drawn (%d of %d)" % [t.mapped_count, expected])
	var folder := DCSS_MAP.get_base_dir()
	for key in DCSS_SAMPLES:
		var i := _index(key)
		var where: Array = info["tiles"].get(key, [])
		if where.is_empty():
			_check(false, "dcss: map.json lists %s" % key)
			continue
		var path: String = info["sheets"][int(where[0])]
		var sprite := MapTileset._read_png(folder.path_join(path))
		_check(t.is_mapped(i) and sprite != null and sprite.get_size() == Vector2i(32, 32)
				and _same(_pixels(t, i), sprite), "dcss: %s is %s" % [key, path])
	var x2 := MapTileset._read_png(MapTileset.NETHACK_SCALED_PNG % 2)
	for key in DCSS_FALLBACKS:
		var i := _index(key)
		_check(not t.is_mapped(i) and x2 != null and _same(_pixels(t, i), x2.get_region(
				Rect2i(t.atlas_coords(i) * 32, Vector2i(32, 32)))),
				"dcss: %s falls back to NetHack's tile, scaled with Scale2x" % key)
	_check(not _same(_pixels(t, _index("ruby / gain ability")), _pixels(t, _index("pink / restore ability"))),
			"dcss: two potion colours look different")
	_check(_same(_pixels(t, _index("conical hat / cornuthaum")), _pixels(t, _index("conical hat / dunce cap"))),
			"dcss: the two conical hats look alike, as in NetHack")
	for c in [["fountain", 2, 1, "2015/dngn/blue_fountain2.png"],
			["fire vortex,male", 4, 3, "2015/mon/nonliving/fire_vortex4.png"],
			["chaotic altar", 8, 7, "2015/dngn/altars/makhleb_flame8.png"]]:
		var i := _index(c[0])
		var sprite := MapTileset._read_png(folder.path_join(c[3]))
		_check(t.frame_count(i) == c[1] and sprite != null and _same(_frame_pixels(t, i, c[2]), sprite),
				"dcss: %s has %d frames, and frame %d is %s" % [c[0], c[1], c[2], c[3]])
	_check(t.frame_count(_index("long sword")) == 1, "dcss: a long sword has one frame")


func _check_painted() -> void:
	print("== Painted tileset")
	var t := Tilesets.get_tileset("painted")
	var n := Tilesets.get_tileset("nethack")
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PAINTED_MAP))
	_check(t.id == "painted" and t.tile_size == 64 and t.tile_count == n.tile_count,
			"Painted loads at 64 px, in NetHack's tile order")
	_check(Tilesets.display_name("painted") == "Painted"
			and Tilesets.credit("painted") == "Original art for Pixel Nethack", "Painted is credited as original art")
	var expected := 0
	for cls: String in info["coverage"]:
		var cov: Array = info["coverage"][cls]
		expected += int(cov[0])
		if cls in PAINTED_FULL:
			_check(int(cov[0]) == int(cov[1]), "painted: every %s tile is drawn (%d of %d)" % [cls, cov[0], cov[1]])
	print("  Painted draws %d of %d tiles" % [t.mapped_count, t.tile_count])
	_check(t.mapped_count == expected, "every tile in its map.json was drawn (%d of %d)" % [t.mapped_count, expected])
	var folder := PAINTED_MAP.get_base_dir()
	var sheets := {}
	for key in PAINTED_SAMPLES:
		var i := _index(key)
		var where: Array = info["tiles"].get(key, [])
		if where.is_empty():
			_check(false, "painted: map.json lists %s" % key)
			continue
		var path: String = info["sheets"][int(where[0])]
		if not sheets.has(path):
			sheets[path] = MapTileset._read_png(folder.path_join(path))
		var sprite: Image = sheets[path].get_region(
				Rect2i(Vector2i(int(where[1]), int(where[2])) * 64, Vector2i(64, 64)))
		_check(t.is_mapped(i) and _same(_pixels(t, i), sprite), "painted: %s is its picture on %s" % [key, path])
	# A kind Painted does not draw yet is NetHack's, enlarged to 64 px.
	for key in ["giant ant,male", "long sword"]:
		if info["tiles"].has(key):
			continue
		var i := _index(key)
		var nearest := _pixels(Tilesets.get_tileset("nethack_hd"), i)
		nearest.resize(64, 64, Image.INTERPOLATE_NEAREST)
		_check(not t.is_mapped(i) and _same(_pixels(t, i), nearest),
				"painted: %s falls back to NetHack's tile" % key)
	for key: String in PAINTED_FRAMES:
		var i := _index(key)
		var want: int = PAINTED_FRAMES[key]
		var frames: Array = info["frames"].get(key, [])
		_check(t.frame_count(i) == want and frames.size() == want - 1,
				"painted: %s has %d frames (has %d)" % [key, want, t.frame_count(i)])
		if frames.is_empty():
			continue
		var where: Array = frames[0]
		var path: String = info["sheets"][int(where[0])]
		if not sheets.has(path):
			sheets[path] = MapTileset._read_png(folder.path_join(path))
		_check(_same(_frame_pixels(t, i, 1), sheets[path].get_region(
				Rect2i(Vector2i(int(where[1]), int(where[2])) * 64, Vector2i(64, 64))))
				and not _same(_frame_pixels(t, i, 1), _pixels(t, i)),
				"painted: frame 1 of %s is its own picture" % key)
	# Every feature the terrain animator animates has frames in Painted. A
	# fire explosion ("blast") only casts a halo, nothing over its picture.
	for i in t.tile_count:
		if TerrainAnimator.is_feature(i) and not TerrainAnimator.effect_kind(i) in ["", "blast"]:
			_check(t.frame_count(i) > 1, "painted: %s, which the animator animates, has frames" % names[i])
	_check(t.frame_count(_index("arrow trap")) == 1, "painted: an arrow trap is still")
	for pair: Array in PAINTED_ALIKE:
		_check(_same(_pixels(t, _index(pair[0])), _pixels(t, _index(pair[1]))),
				"painted: %s and %s, which NetHack shows alike, are one picture" % pair)
	_check(not _same(_pixels(t, _index("ruby / gain ability")), _pixels(t, _index("pink / restore ability"))),
			"painted: potions of different colours look different")
	var icon := t.tile_texture(_index("jackal,male"))
	_check(icon != null and icon.get_size() == Vector2(64, 64),
			"painted: a monster's icon for the quick-use bar and dialogs is its 64 px picture")


func _check_lantern() -> void:
	print("== Lantern tileset")
	var t := Tilesets.get_tileset("lantern")
	var n := Tilesets.get_tileset("nethack")
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(LANTERN_MAP))
	_check(t.id == "lantern" and t.tile_size == 32 and t.tile_count == n.tile_count,
			"Lantern loads at 32 px, in NetHack's tile order")
	_check(Tilesets.display_name("lantern") == "Lantern"
			and Tilesets.credit("lantern") == "Original pixel art for Pixel Nethack",
			"Lantern is credited as original pixel art")
	_check(Tilesets.DEFAULT != "lantern", "Lantern is not the default yet")
	_check(info.get("shadows", false) == true, "Lantern asks for drop shadows")
	var expected := 0
	for cls: String in info["coverage"]:
		var cov: Array = info["coverage"][cls]
		expected += int(cov[0])
		if cls in LANTERN_FULL:
			_check(int(cov[0]) == int(cov[1]), "lantern: every %s tile is drawn (%d of %d)" % [cls, cov[0], cov[1]])
	print("  Lantern draws %d of %d tiles" % [t.mapped_count, t.tile_count])
	_check(t.mapped_count == expected, "every tile in its map.json was drawn (%d of %d)" % [t.mapped_count, expected])
	var folder := LANTERN_MAP.get_base_dir()
	var sheets := {}
	for key in LANTERN_SAMPLES:
		var i := _index(key)
		var where: Array = info["tiles"].get(key, [])
		if where.is_empty():
			_check(false, "lantern: map.json lists %s" % key)
			continue
		var sprite := _lantern_cell(sheets, folder, info, where)
		_check(t.is_mapped(i) and _same(_pixels(t, i), sprite), "lantern: %s is its picture on %s"
				% [key, info["sheets"][int(where[0])]])
	for key: String in LANTERN_FRAMES:
		var i := _index(key)
		var want: int = LANTERN_FRAMES[key]
		var frames: Array = info["frames"].get(key, [])
		_check(t.frame_count(i) == want and frames.size() == want - 1,
				"lantern: %s has %d frames (has %d)" % [key, want, t.frame_count(i)])
		if frames.is_empty():
			continue
		_check(_same(_frame_pixels(t, i, 1), _lantern_cell(sheets, folder, info, frames[0]))
				and not _same(_frame_pixels(t, i, 1), _pixels(t, i)),
				"lantern: frame 1 of %s is its own picture" % key)
	# Every feature the terrain animator animates has frames in Lantern.
	for i in t.tile_count:
		if TerrainAnimator.is_feature(i) and not TerrainAnimator.effect_kind(i) in ["", "blast"]:
			_check(t.frame_count(i) > 1, "lantern: %s, which the animator animates, has frames" % names[i])
	_check(t.frame_count(_index("arrow trap")) == 1, "lantern: an arrow trap is still")
	# Every hero and monster breathes, steps or flaps: two frames.
	var still := 0
	for i in _index("invisible monster, nogender") + 1:
		if t.frame_count(i) != 2:
			still += 1
	_check(still == 0, "lantern: every hero and monster has two frames (%d do not)" % still)
	for pair: Array in LANTERN_APART:
		_check(not _same(_pixels(t, _index(pair[0])), _pixels(t, _index(pair[1]))),
				"lantern: %s and %s are drawn apart" % pair)
	_check(_same(_pixels(t, _index("jackal,male")), _pixels(t, _index("jackal,female"))),
			"lantern: a monster's genders look alike")
	var variants: Dictionary = info.get("variants", {})
	for key: String in LANTERN_VARIANTS:
		var spots: Array = variants.get(key, [])
		_check(spots.size() >= int(LANTERN_VARIANTS[key]),
				"lantern: %s has at least %d variants (has %d)" % [key, LANTERN_VARIANTS[key], spots.size()])
		var base := _lantern_cell(sheets, folder, info, info["tiles"][key])
		var seen := [base.get_data()]
		for spot: Array in spots:
			var pic := _lantern_cell(sheets, folder, info, spot)
			_check(pic.get_size() == Vector2i(32, 32) and not pic.is_invisible() and not pic.get_data() in seen,
					"lantern: a variant of %s is a picture of its own" % key)
			seen.append(pic.get_data())
	for pair: Array in LANTERN_ALIKE:
		_check(_same(_pixels(t, _index(pair[0])), _pixels(t, _index(pair[1]))),
				"lantern: %s and %s look alike, as in NetHack" % pair)
	var icon := t.tile_texture(_index("fountain"))
	_check(icon != null and icon.get_size() == Vector2(32, 32), "lantern: a tile's icon is its 32 px picture")


## The 32 px picture at map.json spot [sheet, col, row].
func _lantern_cell(sheets: Dictionary, folder: String, info: Dictionary, where: Array) -> Image:
	var path: String = info["sheets"][int(where[0])]
	if not sheets.has(path):
		sheets[path] = MapTileset._read_png(folder.path_join(path))
	var img: Image = sheets[path].get_region(Rect2i(Vector2i(int(where[1]), int(where[2])) * 32, Vector2i(32, 32)))
	img.convert(Image.FORMAT_RGBA8)
	return img


func _check_hd() -> void:
	print("== HD tilesets")
	for pair in [["dawnlike_hd", "dawnlike"], ["nethack_hd", "nethack"]]:
		var hd := Tilesets.get_tileset(pair[0])
		var base := Tilesets.get_tileset(pair[1])
		_check(hd.id == pair[0], "%s loads" % pair[0])
		_check(hd.tile_size == base.tile_size * 3 and hd.tile_count == base.tile_count,
				"%s has %s's tiles at 3x the size (%d px)" % [pair[0], pair[1], hd.tile_size])
		_check(hd.mapped_count == base.mapped_count,
				"%s maps as many tiles as %s (%d)" % [pair[0], pair[1], hd.mapped_count])
		var smoothed := false
		for key in SAMPLES + FALLBACKS:
			var i := _index(key)
			var small := _pixels(base, i)
			var big := _pixels(hd, i)
			_check(_scale3x_centres(small, big), "%s: %s is %s's tile, upscaled" % [pair[0], key, pair[1]])
			var nearest := small.duplicate() as Image
			nearest.resize(hd.tile_size, hd.tile_size, Image.INTERPOLATE_NEAREST)
			smoothed = smoothed or not _same(nearest, big)
		_check(smoothed, "%s is smoothed by the pixel-art scaler, not just enlarged" % pair[0])
	var ant := _index("giant ant,male")
	var hd := Tilesets.get_tileset("dawnlike_hd")
	_check(hd.frame_count(ant) == 2 and hd.frame_region(ant, 1).size == Vector2i(48, 48),
			"dawnlike_hd: a creature's second frame is upscaled too")
	_check(_scale3x_centres(_frame_pixels(Tilesets.get_tileset("dawnlike"), ant, 1), _frame_pixels(hd, ant, 1)),
			"dawnlike_hd: and it is DawnLike's second frame")


func _check_frames() -> void:
	print("== animation frames")
	var d := Tilesets.get_tileset("dawnlike")
	var ant := _index("giant ant,male")
	var sword := _index("long sword")
	_check(d.frame_count(ant) == 2, "dawnlike: a giant ant has two frames")
	_check(d.frame_region(ant, 0) == d.region(ant) and d.frame_texture(ant, 0) == d.texture,
			"frame 0 is the tile itself")
	_check(d.frame_texture(ant, 1) == d.frame1_texture and d.frame1_texture != null,
			"frame 1 is in frame1_texture")
	var where: Array = map_info["frames"]["giant ant,male"][0]
	var sheet := MapTileset._read_png(MAP.get_base_dir().path_join(map_info["sheets"][int(where[0])]))
	_check(str(map_info["sheets"][int(where[0])]).ends_with("Pest1.png")
			and _same(_frame_pixels(d, ant, 1), sheet.get_region(
				Rect2i(Vector2i(int(where[1]), int(where[2])) * 16, Vector2i(16, 16)))),
			"frame 1 is the ant on DawnLike's Pest1 sheet")
	_check(not _same(_frame_pixels(d, ant, 1), _pixels(d, ant)), "and differs from frame 0")
	_check(d.frame_region(ant, 2) == d.frame_region(ant, 0) and d.frame_region(ant, -1) == d.frame_region(ant, 1),
			"frames wrap around")
	_check(d.frame_count(sword) == 1 and d.frame_region(sword, 1) == d.region(sword)
			and d.frame_texture(sword, 1) == d.texture, "a long sword has one frame")
	_check(d.frame_count(_index("fountain")) == 2 and d.frame_count(_index("sink")) == 2,
			"the fountain and the sink have two frames")
	_check(d.frame_count(_index("arrow trap")) == 1, "a trap has one")
	var n := Tilesets.get_tileset("nethack")
	_check(n.frame_count(ant) == 1 and n.frame1_texture == null, "NetHack's tiles have one frame")
	_check(d.frame_count(-1) == 1 and d.frame_count(d.tile_count) == 1, "a tile number out of range has one frame")


## A map file with 32 px tiles, and one with 24 px tiles (no upscaled
## NetHack atlas for that size).
func _check_other_sizes() -> void:
	print("== other tile sizes")
	var folder := SETTINGS.get_base_dir()
	var ant := _index("giant ant,male")
	var sword := _index("long sword")
	var n := Tilesets.get_tileset("nethack")
	for size in [32, 24]:
		var sheet := Image.create(size * 2, size, false, Image.FORMAT_RGBA8)
		sheet.fill_rect(Rect2i(0, 0, size, size), Color.RED)
		sheet.fill_rect(Rect2i(size, 0, size, size), Color.BLUE)
		sheet.set_pixel(1, 2, Color.WHITE)
		sheet.save_png(folder.path_join("sheet%d.png" % size))
		var map_path := folder.path_join("map%d.json" % size)
		var f := FileAccess.open(map_path, FileAccess.WRITE)
		f.store_string(JSON.stringify({"tile_size": size, "sheets": ["sheet%d.png" % size],
				"tiles": {"giant ant,male": [0, 0, 0]}, "frames": {"giant ant,male": [[0, 1, 0]]}}))
		f.close()
		var t := MapTileset.from_map("t%d" % size, "Test", "", map_path)
		_check(t != null and t.tile_size == size and t.mapped_count == 1,
				"a map with %d px tiles loads" % size)
		if t == null:
			continue
		_check(t.region(sword).size == Vector2i(size, size), "%d px: regions are %d px" % [size, size])
		_check(_same(_pixels(t, ant), sheet.get_region(Rect2i(0, 0, size, size))),
				"%d px: a mapped tile is its sprite" % size)
		_check(t.frame_count(ant) == 2 and _same(_frame_pixels(t, ant, 1), sheet.get_region(Rect2i(size, 0, size, size))),
				"%d px: its second frame is the map's frame" % size)
		var fallback := _pixels(t, sword)
		if size == 32:
			var x2 := MapTileset._read_png(MapTileset.NETHACK_SCALED_PNG % 2)
			_check(x2 != null and _same(fallback, x2.get_region(Rect2i(Vector2i(sword % n.columns, sword / n.columns) * size,
					Vector2i(size, size)))), "32 px: NetHack's tile is scaled with Scale2x for a tile the map leaves out")
		else:
			var nearest := _pixels(n, sword)
			nearest.resize(size, size, Image.INTERPOLATE_NEAREST)
			_check(_same(fallback, nearest), "24 px: NetHack's tile is enlarged to fit a tile the map leaves out")


## An open map switched to the 32 px map file of _check_other_sizes().
func _check_size_switch() -> void:
	var folder := SETTINGS.get_base_dir()
	var ant := _index("giant ant,male")
	var map := MapView.new()
	root.add_child(map)
	map.set_glyph(10, 5, ant, -1)
	var t32 := MapTileset.from_map("t32", "Test", "", folder.path_join("map32.json"))
	var sizes: Array = []
	map.tile_size_changed.connect(func(a, b): sizes.append([a, b]))
	var before := map.tile_size
	map.apply_tileset(t32)
	_check(map.tile_size == 32 and map.foreground_layer().tile_set.tile_size == Vector2i(32, 32)
			and map.background_layer().tile_set == map.foreground_layer().tile_set,
			"an open map takes a tileset of another size")
	_check(sizes == [[before, 32]], "and says so")
	_check(map.foreground_layer().get_cell_atlas_coords(Vector2i(10, 5)) == t32.atlas_coords(ant)
			and map.foreground_layer().tile_set.get_source(0).texture == t32.texture,
			"a cell keeps its tile at the new size")
	_check(map.cell_center(Vector2i(1, 1)) == Vector2(48, 48), "cells are 32 px apart")
	map.queue_free()


## Scale3x keeps every source pixel at the centre of its 3x3 block.
func _scale3x_centres(small: Image, big: Image) -> bool:
	if big.get_size() != small.get_size() * 3:
		return false
	for y in small.get_height():
		for x in small.get_width():
			var a := small.get_pixel(x, y)
			var b := big.get_pixel(x * 3 + 1, y * 3 + 1)
			if a != b and not (a.a == 0 and b.a == 0):
				return false
	return true


func _check_setting() -> void:
	print("== setting")
	_check(Tilesets.current_id() == "dawnlike_hd", "DawnLike HD is the default")
	var other := ConfigFile.new()
	other.set_value("animation", "mode", "reduced")
	other.save(SETTINGS)
	Tilesets.select("nethack")
	var cfg := ConfigFile.new()
	_check(cfg.load(SETTINGS) == OK, "settings.cfg was written")
	_check(cfg.get_value("tiles", "tileset", "") == "nethack", "[tiles] tileset = nethack saved")
	_check(cfg.get_value("animation", "mode", "") == "reduced", "other sections are kept")
	Tilesets.reload_setting()
	_check(Tilesets.current_id() == "nethack", "the choice is read back after a restart")
	_check(Tilesets.current().id == "nethack", "current() follows the choice")
	cfg.set_value("tiles", "tileset", "no-such-tileset")
	cfg.save(SETTINGS)
	Tilesets.reload_setting()
	_check(Tilesets.current_id() == Tilesets.DEFAULT, "an unknown saved tileset gives the default")
	Tilesets.select("dawnlike_hd")


func _check_views() -> void:
	print("== views")
	_check_size_switch()
	var map := MapView.new()
	root.add_child(map)
	_check(map.tileset.id == "dawnlike_hd", "a new map draws with the chosen tileset")
	var tile := _index("giant ant,male")
	map.set_glyph(10, 5, tile, -1)
	var coords := map.foreground_layer().get_cell_atlas_coords(Vector2i(10, 5))
	_check(coords == map.tile_coords(tile), "a cell shows the region the tileset gives")

	var view: SettingsView = load("res://scenes/settings/settings.tscn").instantiate()
	root.add_child(view)
	_check(view.tileset_buttons.keys() == Array(Tilesets.ids()),
			"the Settings view offers every tileset, HD ones included")
	_check(view.tileset_buttons["dawnlike_hd"].button_pressed, "the Settings view shows the choice")
	view.tileset_buttons["nethack"].pressed.emit()
	_check(map.tileset.id == "nethack" and map.tile_size == Tilesets.get_tileset("nethack").tile_size,
			"choosing in the Settings view redraws the open map, at the new tile size")
	_check(map.foreground_layer().tile_set.get_source(0).texture == Tilesets.get_tileset("nethack").texture,
			"the map's atlas is NetHack's now")
	_check(map.foreground_layer().get_cell_atlas_coords(Vector2i(10, 5)) == coords,
			"the cell keeps its tile")
	var cfg := ConfigFile.new()
	cfg.load(SETTINGS)
	_check(cfg.get_value("tiles", "tileset", "") == "nethack", "the Settings view saved the choice")
	_check(DialogStyle.tile_icon(tile).atlas == Tilesets.get_tileset("nethack").texture,
			"dialog icons follow the choice")
	view.tileset_buttons["painted"].pressed.emit()
	var painted := Tilesets.get_tileset("painted")
	var saddle := CommandIcons.tile_number("saddle")
	var sword := _index("long sword")
	_check(painted.is_mapped(saddle) and painted.is_mapped(sword), "Painted draws the saddle and the long sword")
	var icon := CommandIcons.texture("tile:saddle") as AtlasTexture
	_check(icon != null and icon.atlas == painted.texture and Rect2i(icon.region) == painted.region(saddle),
			"command icons draw objects from Painted when it is chosen")
	_check(DialogStyle.tile_icon(sword).atlas == painted.texture
			and Rect2i(DialogStyle.tile_icon(sword).region) == painted.region(sword),
			"inventory menu icons draw objects from Painted")
	_check((map.tile_texture(sword) as AtlasTexture).atlas == painted.texture,
			"quick-bar icons (the map's tile textures) draw objects from Painted")
	view.tileset_buttons["dawnlike"].pressed.emit()
	_check(map.tileset.id == "dawnlike", "and back to DawnLike")
	_check(view.animation_buttons.keys() == AnimationSettings.MODES,
			"the Settings view offers every animation setting")
	_check(view.animation_buttons[AnimationSettings.mode()].button_pressed,
			"and shows the current one")
	view.animation_buttons["off"].pressed.emit()
	cfg = ConfigFile.new()
	cfg.load(SETTINGS)
	_check(AnimationSettings.mode() == "off" and cfg.get_value("animation", "mode", "") == "off"
			and cfg.get_value("tiles", "tileset", "") == "dawnlike",
			"choosing an animation setting saves it beside the tileset")
	view.close_view()

	var title: Control = load("res://scenes/title/title.tscn").instantiate()
	root.add_child(title)
	var found := false
	for b in title.find_children("*", "Button", true, false):
		if b.text == "Settings":
			b.pressed.emit()
			found = true
	_check(found, "the title screen has a Settings button")
	_check(not title.find_children("*", "SettingsView", true, false).is_empty() \
			or _has_settings_child(title), "it opens the Settings view")
	root.get_node("PromptRouter").notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	var open := title.find_children("*", "SettingsView", true, false).filter(
			func(v): return not v.is_queued_for_deletion())
	_check(open.is_empty(), "the back button on the title screen closes Settings, not the app")
	var menu := GameMenuDialog.new().setup()
	root.add_child(menu)
	var labels := []
	for b in menu.find_children("*", "Button", true, false):
		labels.append(b.text)
	_check(not labels.any(func(t): return t.begins_with("Animations")),
			"the animation setting lives in Settings, not the game menu")
	menu.queue_free()
	var has_entry := false
	for e in GameMenuDialog.entries():
		has_entry = has_entry or e[1] == GameMenuDialog.SETTINGS
	_check(has_entry, "the game menu has a Settings entry")
	_finish()


func _has_settings_child(node: Node) -> bool:
	for c in node.get_children():
		if c is SettingsView:
			return true
	return false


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
		print("TILESET TEST PASSED")
		quit(0)
	else:
		print("TILESET TEST FAILED: %d" % failures.size())
		quit(1)
