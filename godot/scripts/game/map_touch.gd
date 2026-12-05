## A full-screen control under the HUD that turns pointer input on the map
## into gestures: tap, long press, drag to pan, pinch or wheel to zoom.
## HUD controls sit above it, so a press on a button never reaches the map.
## Single-finger input arrives as emulated mouse events; a second finger is
## tracked from raw touch events and turns the gesture into a pinch.
class_name MapTouch
extends Control

signal tapped(screen_pos: Vector2)
signal long_pressed(screen_pos: Vector2)
signal dragged(screen_delta: Vector2)
signal zoomed(factor: float)

const LONG_PRESS_SEC := 0.5
const DRAG_THRESHOLD := 12.0
const WHEEL_STEP := 1.15

var _pressed := false
var _press_pos := Vector2.ZERO
var _press_time := 0.0
var _dragging := false
var _long_fired := false
var _touches := {}
var _pinch_distance := 0.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _process(delta: float) -> void:
	if not _pressed or _dragging or _long_fired or _touches.size() > 1:
		return
	_press_time += delta
	if _press_time >= LONG_PRESS_SEC:
		_long_fired = true
		long_pressed.emit(_press_pos)


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		var mb := event as InputEventMouseButton
		if mb.button_index == MOUSE_BUTTON_LEFT:
			if mb.pressed:
				_pressed = true
				_press_pos = mb.global_position
				_press_time = 0.0
				_dragging = false
				_long_fired = false
			elif _pressed:
				_pressed = false
				if not _dragging and not _long_fired and _touches.size() <= 1:
					tapped.emit(mb.global_position)
			accept_event()
		elif mb.button_index == MOUSE_BUTTON_RIGHT and mb.pressed:
			long_pressed.emit(mb.global_position)
			accept_event()
		elif mb.pressed and mb.button_index == MOUSE_BUTTON_WHEEL_UP:
			zoomed.emit(WHEEL_STEP)
			accept_event()
		elif mb.pressed and mb.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			zoomed.emit(1.0 / WHEEL_STEP)
			accept_event()
	elif event is InputEventMouseMotion and _pressed and _touches.size() <= 1:
		var mm := event as InputEventMouseMotion
		if not _dragging and mm.global_position.distance_to(_press_pos) > DRAG_THRESHOLD:
			_dragging = true
		if _dragging:
			dragged.emit(mm.relative)
		accept_event()
	elif event is InputEventMagnifyGesture:
		zoomed.emit((event as InputEventMagnifyGesture).factor)
		accept_event()


func _input(event: InputEvent) -> void:
	# Raw touches only count fingers and measure the pinch; taps and drags
	# come through _gui_input so the HUD can claim them first.
	if event is InputEventScreenTouch:
		var st := event as InputEventScreenTouch
		if st.pressed:
			if _over_hud_control(st.position):
				return
			_touches[st.index] = st.position
		else:
			_touches.erase(st.index)
		if _touches.size() == 2:
			_pressed = false
			_pinch_distance = _touch_distance()
		elif _touches.size() < 2:
			_pinch_distance = 0.0
	elif event is InputEventScreenDrag:
		var sd := event as InputEventScreenDrag
		if not _touches.has(sd.index):
			return
		_touches[sd.index] = sd.position
		if _touches.size() == 2 and _pinch_distance > 0.0:
			var d := _touch_distance()
			if d > 0.0:
				zoomed.emit(d / _pinch_distance)
				_pinch_distance = d


func _touch_distance() -> float:
	var points: Array = _touches.values()
	return (points[0] as Vector2).distance_to(points[1] as Vector2)


## A touch that starts on a HUD control belongs to that control, so it never
## counts toward a pinch or cancels a map tap.
func _over_hud_control(pos: Vector2) -> bool:
	var parent := get_parent()
	return parent != null and _hit(parent, pos)


func _hit(node: Node, pos: Vector2) -> bool:
	for child in node.get_children():
		var c := child as Control
		if c == null or c == self or not c.is_visible_in_tree():
			continue
		if c.mouse_filter == Control.MOUSE_FILTER_STOP and c.get_global_rect().has_point(pos):
			return true
		if _hit(c, pos):
			return true
	return false
