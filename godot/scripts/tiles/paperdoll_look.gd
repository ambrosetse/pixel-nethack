## One composed hero: every frame of a body and its gear, in one strip
## texture, a tile_size cell each, the actions in MapTileset.PAPERDOLL_ACTIONS
## order. Made by Paperdoll, which keeps one per outfit.
class_name PaperdollLook
extends RefCounted

var texture: ImageTexture
var image: Image
var tile_size := 0
## The outfit this is, as Paperdoll keys its cache.
var key := ""
## Idle frame times in seconds, from the body's "frame_ms"; empty where the
## body gives none and the hero tile's own timing applies.
var frame_ms := PackedFloat32Array()

## {action: [first cell in the strip, count]}.
var _spans := {}
var _icons := {}


func _init(strip: Image, spans: Dictionary, size: int, outfit_key: String,
		times: PackedFloat32Array) -> void:
	image = strip
	texture = ImageTexture.create_from_image(strip)
	_spans = spans
	tile_size = size
	key = outfit_key
	frame_ms = times


## How many frames `action` has: 0 for one the body has none of.
func count(action: String) -> int:
	return int(_spans.get(action, [0, 0])[1])


## Region in `texture` of frame `i` of `action`; `i` wraps around.
func region(action: String, i: int) -> Rect2i:
	var span: Array = _spans.get(action, [0, 0])
	if int(span[1]) == 0:
		return Rect2i()
	var cell := int(span[0]) + posmod(i, int(span[1]))
	return Rect2i(Vector2i(cell * tile_size, 0), Vector2i(tile_size, tile_size))


## The idle frame showing `seconds` into its loop by frame_ms; -1 without it.
func timed_idle(seconds: float) -> int:
	var n := count("idle")
	if n < 2 or frame_ms.size() < n:
		return -1
	var total := 0.0
	for k in n:
		total += frame_ms[k]
	if total <= 0.0:
		return -1
	var u := fposmod(seconds, total)
	for k in n:
		u -= frame_ms[k]
		if u < 0.0:
			return k
	return n - 1


## A texture of frame `i` of `action`, for icons: the portrait is idle 0.
func icon(action := "idle", i := 0) -> Texture2D:
	var r := region(action, i)
	if r.size == Vector2i.ZERO:
		return null
	var k := "%s/%d" % [action, r.position.x]
	if not _icons.has(k):
		var t := AtlasTexture.new()
		t.atlas = texture
		t.region = Rect2(r)
		_icons[k] = t
	return _icons[k]
