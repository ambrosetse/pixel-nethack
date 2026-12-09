## Follows the hero smoothly. Zoom is clamped; a drag pans away from the hero
## until the hero next moves. The zoom limits are on-screen sizes of one
## tile, so they hold for any tileset's tile size.
##
## A CRISP_TILE px tileset (pixel art) is drawn crisp: every zoom shows a
## tile at a whole multiple of its own pixels on screen, counting the
## window's stretch, so no source pixel is drawn wider than its neighbour.
## A zoom asked for between two steps is kept, and the nearest step shown,
## so a slow pinch still moves from one step to the next.
class_name FollowCamera
extends Camera2D

## Smallest and largest a tile is drawn on screen, in screen pixels.
const MIN_TILE_PIXELS := 12.0
const MAX_TILE_PIXELS := 128.0
## Tiles visible across the screen's short side when the game starts.
const START_TILES_ACROSS := 12.0
## Tilesets of this size zoom in whole steps (see above).
const CRISP_TILE := 32

## Size of one map tile in world units (the tileset's tile size).
var tile_size := 1
var _target := Vector2.ZERO
var _pan := Vector2.ZERO
## Where the hero is kept, in screen pixels from the screen's centre.
var _view_shift := Vector2.ZERO
## The zoom last asked for, before any whole step.
var _wanted := 1.0


func _ready() -> void:
	position_smoothing_enabled = true
	position_smoothing_speed = 8.0
	get_viewport().size_changed.connect(func(): set_zoom_level(_wanted))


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
	set_zoom_level(_wanted * old / tile_size)


func min_zoom() -> float:
	if crisp():
		return _crisp_steps().x / _stretch()
	return MIN_TILE_PIXELS / tile_size


func max_zoom() -> float:
	if crisp():
		return _crisp_steps().y / _stretch()
	return MAX_TILE_PIXELS / tile_size


## Whether this tile size zooms in whole steps.
func crisp() -> bool:
	return tile_size == CRISP_TILE


## A tile's size on screen now, in screen pixels.
func tile_screen_pixels() -> float:
	return tile_size * zoom.x * _stretch()


## The smallest and largest whole step: how many screen pixels each of the
## tile's own pixels takes, keeping a tile within MIN_TILE_PIXELS..
## MAX_TILE_PIXELS canvas units (as every other tile size is) where it can
## be, and never under 1.
func _crisp_steps() -> Vector2i:
	var s := _stretch()
	var low := maxi(1, ceili(MIN_TILE_PIXELS * s / tile_size))
	return Vector2i(low, maxi(low, floori(MAX_TILE_PIXELS * s / tile_size)))


## The window's stretch of the canvas: screen pixels per canvas unit.
func _stretch() -> float:
	if not is_inside_tree():
		return 1.0
	var s := get_viewport().get_final_transform().get_scale().x
	return s if s > 0.0 else 1.0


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
	_wanted = z
	if crisp():
		var steps := _crisp_steps()
		z = clampi(roundi(z * _stretch()), steps.x, steps.y) / _stretch()
	zoom = Vector2(z, z)
	offset = -_view_shift / zoom.x


func zoom_by(factor: float) -> void:
	set_zoom_level(_wanted * factor)
