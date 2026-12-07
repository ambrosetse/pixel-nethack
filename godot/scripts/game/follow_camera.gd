## Follows the hero smoothly. Zoom is clamped; a drag pans away from the hero
## until the hero next moves.
class_name FollowCamera
extends Camera2D

const MIN_ZOOM := 0.75
const MAX_ZOOM := 8.0
## Tiles visible across the screen's short side when the game starts.
const START_TILES_ACROSS := 18.0

var _target := Vector2.ZERO
var _pan := Vector2.ZERO
## Where the hero is kept, in screen pixels from the screen's centre.
var _view_shift := Vector2.ZERO


func _ready() -> void:
	position_smoothing_enabled = true
	position_smoothing_speed = 8.0


## Sets the starting zoom for this screen and the given tile size.
func fit_to_screen(tile_size: int) -> void:
	var view := get_viewport_rect().size
	var short_side := minf(view.x, view.y)
	set_zoom_level(short_side / (START_TILES_ACROSS * tile_size))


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
	var z := clampf(level, MIN_ZOOM, MAX_ZOOM)
	zoom = Vector2(z, z)
	offset = -_view_shift / z


func zoom_by(factor: float) -> void:
	set_zoom_level(zoom.x * factor)
