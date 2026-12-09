## Icons for the command buttons. "tile:<name>" icons are NetHack tiles,
## looked up by name in NetHack's tiles.json and drawn from the chosen
## tileset, so they follow a tileset change. Every other icon, and the
## badges, are drawn here: 12x12 (badges 7x7) pixel grids made for this
## project, one character per pixel in the colours of PALETTE.
class_name CommandIcons
extends RefCounted

const SIZE := 12
const BADGE_SIZE := 7
const TILES_JSON := "res://nethack/tiles.json"

const PALETTE := {
	"w": Color("#e6e1d6"), "g": Color("#9aa1ad"), "a": Color("#4fb3a9"), "y": Color("#e3b85a"),
	"r": Color("#d0574e"), "b": Color("#6a9fd8"), "o": Color("#a0703c"), "k": Color("#14161c"),
}

const ICONS := {
	"move": [
		"............", "..ww........", ".wwww.......", ".wwww.......", ".wwww.......",
		"..ww...ww...", "..ww..wwww..", "......wwww..", "......wwww..", ".......ww...",
		".......ww...", "............"],
	"run": [
		"............", ".w....w.....", ".ww...ww....", "..ww...ww...", "...ww...ww..",
		"....ww...ww.", "....ww...ww.", "...ww...ww..", "..ww...ww...", ".ww...ww....",
		".w....w.....", "............"],
	"rush": [
		"............", "............", "a...a...a...", ".a...a...a..", "..a...a...a.",
		"...a...a...a", "...a...a...a", "..a...a...a.", ".a...a...a..", "a...a...a...",
		"............", "............"],
	"careful": [
		"............", "..ww........", ".wwww.......", ".wwww.......", ".wwww.......",
		"..ww........", "..ww...aaaa.", "......a....a", "......a.aa.a", "......a....a",
		".......aaaa.", "............"],
	"travel": [
		"...ayy......", "...ayyyy....", "...ayyyyyy..", "...ayyyy....", "...ayy......",
		"...a........", "...a........", "...a........", "...a........", "..ggg.......",
		".ggggg......", "............"],
	"jump": [
		"............", "....wwww....", "..ww....ww..", ".w........w.", "w..........w",
		"w........www", "..........w.", "............", "............", "gg........gg",
		"gg........gg", "............"],
	"teleport": [
		"............", "....aaaa....", "..aa....a...", ".a..aaa..a..", ".a.a...a.a..",
		".a.a.w.a.a..", ".a.a..a..a..", ".a..aa..a...", "..a....a....", "...aaaa.....",
		"............", "............"],
	"search": [
		"...wwww.....", "..w....w....", ".w......w...", ".w......w...", ".w......w...",
		".w......w...", "..w....w....", "...wwwwoo...", ".......ooo..", "........ooo.",
		".........oo.", "............"],
	"rest": [
		"............", ".......wwww.", "..........w.", ".........w..", "........w...",
		".......wwww.", ".wwww.......", "....w.......", "...w........", "..w.........",
		".wwww.......", "............"],
	"wait": [
		"..wwwwwwww..", "...w....w...", "...wyyyyw...", "....wyyw....", ".....ww.....",
		".....ww.....", "....w..w....", "...w....w...", "...w.yy.w...", "...wyyyyw...",
		"..wwwwwwww..", "............"],
	"fight": [
		"w..........w", ".w........w.", "..w......w..", "...w....w...", "....w..w....",
		".....ww.....", ".....ww.....", "....w..w....", "..oo....oo..", ".oo......oo.",
		"o..........o", "............"],
	"kick": [
		"....oooo....", "....oooo....", "....oooo....", "....oooo....", "....oooo....",
		"....oooo....", "....ooooooo.", "....oooooooo", "....oooooooo", "...........w",
		"..........ww", ".........www"],
	"chat": [
		"............", ".wwwwwwwwww.", "w..........w", "w.ww.ww.ww.w", "w..........w",
		"w..........w", ".wwwwwwwwww.", "..ww........", "..w.........", ".w..........",
		"............", "............"],
	"engrave": [
		"..........gg", ".........ggg", "........ggg.", ".......ggg..", "......ggg...",
		".....ooo....", "....ooo.....", "...ooo......", "...oo.......", "............",
		"w.ww.www.ww.", "............"],
	"here": [
		"............", ".wwwwwwwww..", ".w.......w..", ".w.aaaaa.w..", ".w.......w..",
		".w.aaaaa.w..", ".w.......w..", ".w.aaaaa.w..", ".wwwwwwwww..", ".....y......",
		"....yyy.....", ".....y......"],
	"there": [
		"............", ".wwwwwwwww..", ".w.......w..", ".w.aaaaa.w..", ".w.......w..",
		".w.aaaaa.w..", ".w.......w..", ".wwwwwwwww..", "........y...", ".........y..",
		"..yyyyyyyyy.", ".........y.."],
	"repeat": [
		"............", "...wwwww....", "..w.....w.a.", ".w.......waa", ".w.......aaa",
		".w..........", ".w..........", ".w.......w..", "..w.....w...", "...wwwww....",
		"............", "............"],
	"pickup": [
		".....aa.....", "....aaaa....", "...aaaaaa...", "..aa.aa.aa..", ".....aa.....",
		".....aa.....", ".....aa.....", "............", ".oooooooooo.", ".o........o.",
		".oooooooooo.", "............"],
	"drop": [
		".....aa.....", ".....aa.....", ".....aa.....", "..aa.aa.aa..", "...aaaaaa...",
		"....aaaa....", ".....aa.....", "............", ".oooooooooo.", ".o........o.",
		".oooooooooo.", "............"],
	"adjust": [
		"............", ".www....ggg.", "w...w..g....", "wwwww..g....", "w...w...ggg.",
		"............", "..a......a..", ".aaaaaaaaaa.", "..a......a..", "............",
		"............", "............"],
	"call": [
		"............", "....wwwwwww.", "...w......w.", "..w.oo....w.", ".w..oo....w.",
		"..w.......w.", "...w......w.", "....wwwwwww.", "............", "..yyyyyyy...",
		"............", "............"],
	"equipment": [
		"..........w.", ".gggggg..w..", ".gaaaag.w...", ".gaaaagw....", ".gaaaag.....",
		".gaaaag.....", "..gaag.oo...", "...gg.oo....", "............", "............",
		"............", "............"],
	"cast": [
		".....y......", ".....y......", "..y..y..y...", "...y.y.y....", "....yyy.....",
		"yyyyyyyyyyy.", "....yyy.....", "...y.y.y....", "..y..y..y...", ".....y......",
		".....y......", "............"],
	"enhance": [
		".....a......", "....aaa.....", "...aaaaa....", "..aaaaaaa...", ".....a......",
		".....a......", ".....a......", "..........y.", "...y.....y..", "..yyy...yyy.",
		"...y......y.", "............"],
	"turn": [
		"....wwww....", "...w....w...", "...w....w...", "....w..w....", ".wwwwwwwwww.",
		".....ww.....", ".....ww.....", ".....ww.....", ".....ww.....", ".....ww.....",
		".....ww.....", "............"],
	"ability": [
		"............", ".r...r...r..", ".r...r...r..", "..r...r...r.", "..r...r...r.",
		"...r...r...r", "...r...r...r", "..r...r...r.", ".r...r...r..", "............",
		"............", "............"],
	"look": [
		"............", "............", "...wwwwww...", ".ww......ww.", "w....aa....w",
		"w...akka...w", ".ww..aa..ww.", "...wwwwww...", "............", ".....y......",
		"....yyy.....", ".....y......"],
	"glance": [
		"............", "...wwwwww...", ".ww......ww.", "w....aa....w", "w...akka...w",
		".ww..aa..ww.", "...wwwwww...", ".......y....", "......yyy...", ".....y.y.y..",
		"......yyy...", ".......y...."],
	"whatis": [
		"...wwwwww...", "..w......w..", "..........w.", "..........w.", ".........w..",
		"......ww....", ".....w......", ".....w......", "............", ".....w......",
		".....w......", "............"],
	"lookaround": [
		"............", "..wwwwwwww..", ".w........w.", "w..aa..aa..w", "w.akk..akk.w",
		"w..aa..aa..w", ".w........w.", "..wwwwwwww..", "............", "g..........g",
		".g........g.", "..gggggggg.."],
	"terrain": [
		"............", "............", "......g.....", ".....ggg....", "....ggggg...",
		"...ggg.ggg..", "..ggg...ggg.", ".ggg.....gg.", "bbbbbbbbbbbb", ".bbbbbbbbbb.",
		"............", "............"],
	"map": [
		"............", "oyyyoyyyoyyy", "oy.yoy..oy.y", "oy..o.y.o..y", "oy.yoy..o.yy",
		"oyy.o..yoy.y", "oy..oy.yo..y", "oyyyoyyyoyyy", "............", "............",
		"............", "............"],
	"attributes": [
		".....ww.....", "....wwww....", "....wwww....", ".....ww.....", "...wwwwww...",
		"..w.wwww.w..", "..w.wwww.w..", "....wwww....", "....w..w....", "....w..w....",
		"...ww..ww...", "............"],
	"known": [
		"............", ".oooooooooo.", ".o........o.", ".o..wwww..o.", ".o.....w..o.",
		".o....w...o.", ".o...w....o.", ".o........o.", ".o...w....o.", ".oooooooooo.",
		"............", "............"],
	"conduct": [
		"............", ".....w......", ".....w......", ".wwwwwwwwww.", ".w...w....w.",
		".w...w....w.", "yyy..w...yyy", "yyy..w...yyy", ".....w......", "...wwwww....",
		"............", "............"],
	"skull": [
		"............", "...wwwwww...", "..wwwwwwww..", ".wwwwwwwwww.", ".ww..ww..ww.",
		".ww..ww..ww.", ".wwwwwwwwww.", "..wwww.www..", "...w.w.w....", "...wwwww....",
		"............", "............"],
	"chronicle": [
		"............", "..wwwwwwww..", ".w........w.", "..w.gggg..w.", "..w.......w.",
		"..w.ggggg.w.", "..w.......w.", "..w.ggg...w.", ".w........w.", "..wwwwwwww..",
		"............", "............"],
	"log": [
		"............", ".wwwwwwwwww.", "............", ".gggggggg...", "............",
		".wwwwwwwwww.", "............", ".gggggg.....", "............", ".wwwwwwww...",
		"............", "............"],
	"help": [
		"...aaaaaa...", "..a......a..", ".a..wwww..a.", "a..w....w..a", "a.......w..a",
		"a......w...a", "a.....w....a", "a..........a", ".a....w...a.", "..a......a..",
		"...aaaaaa...", "............"],
	"hash": [
		"............", "...w...w....", "...w...w....", ".wwwwwwwww..", "...w...w....",
		"...w...w....", "...w...w....", ".wwwwwwwww..", "...w...w....", "...w...w....",
		"............", "............"],
	"list": [
		"............", ".a..wwwwwww.", "............", ".a..wwwww...", "............",
		".a..wwwwwww.", "............", ".a..wwww....", "............", ".a..wwwwww..",
		"............", "............"],
	"options": [
		"............", ".....ww.....", "..w..ww..w..", "...wwwwww...", "...ww..ww...",
		".wwww..wwww.", ".wwww..wwww.", "...ww..ww...", "...wwwwww...", "..w..ww..w..",
		".....ww.....", "............"],
	"autopickup": [
		"............", "...wwwwww...", "..w......w..", ".w..wwww..w.", ".w.w...w..w.",
		".w.w...w..w.", ".w..wwwww.w.", ".w..........", "..w.......w.", "...wwwwww...",
		"............", "............"],
	"redraw": [
		"............", "...aaaaa.a..", "..a.....aa..", ".a.....aaa..", ".a..........",
		".a.........a", ".a.........a", "..........a.", "..aaa.....a.", "..aa.....a..",
		"..a.aaaaa...", "............"],
	"save": [
		"............", ".bbbbbbbbb..", ".bwwwwwwbbb.", ".bwwwwwwb.b.", ".bbbbbbbbbb.",
		".bbbbbbbbbb.", ".bb......bb.", ".bb.gggg.bb.", ".bb......bb.", ".bbbbbbbbbb.",
		"............", "............"],
	"quit": [
		"............", ".oooooo.....", ".o....o.....", ".o....o..r..", ".o....o...r.",
		".o..o.orrrrr", ".o....o...r.", ".o....o..r..", ".o....o.....", ".oooooo.....",
		"............", "............"],
	"explore": [
		"............", "....wwww....", "..ww....ww..", ".w....r...w.", ".w...rr...w.",
		"w....rg....w", "w....gg....w", ".w...g....w.", ".w..g.....w.", "..ww....ww..",
		"....wwww....", "............"],
	"info": [
		"............", "...aaaaaa...", "..a..ww...a.", ".a........a.", ".a..www...a.",
		".a...ww...a.", ".a...ww...a.", ".a...ww...a.", ".a..wwww..a.", "..a.......a.",
		"...aaaaaa...", "............"],
	"history": [
		"............", ".oooo..oooo.", "o....oo....o", "o.ww.oo.ww.o", "o....oo....o",
		"o.ww.oo.ww.o", "o....oo....o", "o.ww.oo.ww.o", "o....oo....o", ".oooo..oooo.",
		"............", "............"],
	"more": [
		"............", "............", "............", "............", "............",
		".ww..ww..ww.", ".ww..ww..ww.", "............", "............", "............",
		"............", "............"],
	# Not a command: the hunger indicator's drumstick, one colour so it tints cleanly.
	"food": [
		"............", ".....wwww...", "....wwwwww..", "...wwwwwwww.", "...wwwwwwww.",
		"...wwwwwwww.", "....wwwwww..", "...wwwwww...", "..ww.www....", ".ww.........",
		"www.........", ".w.........."],
}

const BADGES := {
	"off": [".rrrrr.", "rrrrrrr", "rrrrrrr", "rwwwwwr", "rrrrrrr", "rrrrrrr", ".rrrrr."],
	"eye": [".......", "..www..", ".w.a.w.", "w.aka.w", ".w.a.w.", "..www..", "......."],
	"swap": ["..a....", ".aaaaaa", "..a....", ".......", "....y..", "yyyyyy.", "....y.."],
	"two": [".aaaaa.", "a.....a", "......a", "....aa.", "..aa...", ".a.....", "aaaaaaa"],
	"all": ["aaaaa..", "a...a..", "a.aaaaa", "aaa...a", "..a.aaa", "..aaa.a", "....aaa"],
	"in": ["...a...", "...a...", "...a...", "a..a..a", ".a.a.a.", "..aaa..", "...a..."],
	"out": ["...a...", "..aaa..", ".a.a.a.", "a..a..a", "...a...", "...a...", "...a..."],
	"again": ["..aaa..", ".a...a.", "a.....a", "a...aaa", "a....a.", ".a.....", "..aaa.."],
	"class": ["aa.aa.a", "aa.aa.a", ".......", "aa.aa.a", "aa.aa.a", ".......", "aa.aa.a"],
	"pen": [".....yy", "....yyy", "...yyy.", "..yyy..", ".yyy...", "oyy....", "oo....."],
}

static var _drawn := {}
static var _tile_numbers := {}


## The texture for an icon name from the catalogue, or null.
static func texture(icon: String) -> Texture2D:
	if icon.begins_with("tile:"):
		return Tilesets.current().tile_texture(tile_number(icon.substr(5)))
	return _draw("i:" + icon, ICONS.get(icon, []), SIZE)


static func badge(name: String) -> Texture2D:
	if name == "":
		return null
	return _draw("b:" + name, BADGES.get(name, []), BADGE_SIZE)


## NetHack's tile number for a tile name in tiles.json (the first tile of
## that name), or -1.
static func tile_number(tile_name: String) -> int:
	if _tile_numbers.is_empty():
		var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(TILES_JSON))
		var names: Array = meta.get("names", []) if meta is Dictionary else []
		for i in names.size():
			if not _tile_numbers.has(names[i]):
				_tile_numbers[names[i]] = i
	return int(_tile_numbers.get(tile_name, -1))


static func _draw(key: String, rows: Array, size: int) -> Texture2D:
	if rows.is_empty():
		return null
	if _drawn.has(key):
		return _drawn[key]
	var image := Image.create(size, size, false, Image.FORMAT_RGBA8)
	for y in mini(rows.size(), size):
		var row: String = rows[y]
		for x in mini(row.length(), size):
			if PALETTE.has(row[x]):
				image.set_pixel(x, y, PALETTE[row[x]])
	var t := ImageTexture.create_from_image(image)
	_drawn[key] = t
	return t
