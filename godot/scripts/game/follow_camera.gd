## Follows the hero smoothly. Zoom is clamped; a drag pans away from the hero
## until the hero next moves. The zoom limits are on-screen sizes of one
## tile, so they hold for any tileset's tile size.
class_name FollowCamera
extends Camera2D

## Smallest and largest a tile is drawn on screen, in screen pixels.
const MIN_TILE_PIXELS := 12.0
const MAX_TILE_PIXELS := 128.0
## Tiles visible across the screen's short side when the game starts.
const START_TILES_ACROSS := 12.0

## Size of one map tile in world units (the tileset's tile size).
var tile_size := 1
var _target := Vector2.ZERO
var _pan := Vector2.ZERO
## Where the hero is kept, in screen pixels from the screen's centre.
var _view_shift := Vector2.ZERO


func _ready() -> void:
	position_smoothing_enabled = true
	position_smoothing_speed = 8.0


## Sets the starting zoom for this screen and the given tile size.
func fit_to_screen(size: int) -> void:
	tile_size = maxi(1, size)
	var view := get_viewport_rect().size
	var short_side := minf(view.x, view.y)
	set_zoom_level(short_side / (START_TILES_ACROSS * tile_size))


## The map's tiles are now `size` world units: keep them the same size on
## screen. The caller moves the camera, since every world position moved.
func set_tile_size(size: int) -> void:
	var old := tile_size
	tile_size = maxi(1, size)
	set_zoom_level(zoom.x * old / tile_size)


func min_zoom() -> float:
	return MIN_TILE_PIXELS / tile_size


func max_zoom() -> float:
	return MAX_TILE_PIXELS / tile_size


func follow(world_pos: Vector2, snap := false) -> void:
	_target = world_pos
	_pan = Vector2.ZERO
	position = _target
	if snap:
		reset_smoothing()


func pan_by(screen_delta: Vector2) -> void:
	_pan -= screen_delta / zoom.x
	position = _target + _pan


## Keep the followed point `shift` screen pixels from the screen's centre,
## e.g. in the middle of the part of the screen the HUD leaves open.
func set_view_shift(shift: Vector2) -> void:
	_view_shift = shift
	offset = -_view_shift / zoom.x


func zoom_level() -> float:
	return zoom.x


func set_zoom_level(level: float) -> void:
	var z := clampf(level, min_zoom(), max_zoom())
	zoom = Vector2(z, z)
	offset = -_view_shift / z


func zoom_by(factor: float) -> void:
	set_zoom_level(zoom.x * factor)
