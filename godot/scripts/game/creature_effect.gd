## One attack effect drawn in code over a map square: a weapon's slash arc,
## a claw's three streaks, a bite's closing teeth, an impact burst of sparks,
## or the grey puff of a miss. Everything is drawn in square "pixels" a
## sixteenth of a tile wide, so it keeps the look of the tiles at any tile
## size. `progress` runs from 0 to 1 over the effect's life.
class_name CreatureEffect
extends Node2D

const SLASH := "slash"
const CLAW := "claw"
const BITE := "bite"
const BURST := "burst"
const PUFF := "puff"

const HIT_COLOR := Color(1.0, 0.97, 0.85)
const EDGE_COLOR := Color(1.0, 0.55, 0.3)
const WHIFF_COLOR := Color(0.8, 0.82, 0.88, 0.75)
const SPARK_COLORS: Array[Color] = [Color(1.0, 0.95, 0.5), Color(1.0, 0.7, 0.25), Color(1.0, 0.45, 0.2)]
const PUFF_COLOR := Color(0.75, 0.75, 0.78)
## Spark directions in turns, spread unevenly so a burst does not look like a star.
const SPARK_TURNS: Array[float] = [0.02, 0.14, 0.27, 0.36, 0.51, 0.63, 0.74, 0.88]

## SLASH, CLAW, BITE, BURST or PUFF.
var kind := SLASH
## Side of a map square, in pixels.
var tile := 16
## The way the blow travels, attacker to target.
var direction := Vector2.RIGHT
## A slash that missed: grey, thin, and it fades as it goes.
var whiff := false
var progress := 0.0:
	set(value):
		progress = clampf(value, 0.0, 1.0)
		queue_redraw()


func _init(effect_kind := SLASH, tile_size := 16, toward := Vector2.RIGHT, missed := false) -> void:
	kind = effect_kind
	tile = tile_size
	direction = toward.normalized() if toward != Vector2.ZERO else Vector2.RIGHT
	whiff = missed
	z_index = 1
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST


func _draw() -> void:
	match kind:
		SLASH:
			_draw_slash()
		CLAW:
			_draw_claw()
		BITE:
			_draw_bite()
		BURST:
			_draw_burst()
		PUFF:
			_draw_puff()


## One effect pixel, snapped to the sixteenth-of-a-tile grid.
func _px(at: Vector2, color: Color, size := 1) -> void:
	var u := maxf(1.0, tile / 16.0)
	var cell := (at / u).floor() * u
	draw_rect(Rect2(cell, Vector2(u, u) * size), color)


func _unit() -> float:
	return maxf(1.0, tile / 16.0)


## An arc swept across the blow's path: the head runs ahead and a trail
## follows it, then the whole arc fades.
func _draw_slash() -> void:
	var u := _unit()
	var radius := 6.0 * u
	var across := direction.angle() + PI * 0.5
	var head := progress * 1.4
	var fade := 1.0 - clampf((progress - 0.6) / 0.4, 0.0, 1.0)
	var steps := 14
	for i in steps:
		var f := i / float(steps - 1)
		if f > head or f < head - 0.7:
			continue
		var a := across - PI * 0.6 + f * PI * 1.2
		var at := Vector2.from_angle(a) * radius - direction * 2.0 * u
		var near_head := 1.0 - (head - f) / 0.7
		var c: Color = WHIFF_COLOR if whiff else HIT_COLOR.lerp(EDGE_COLOR, 1.0 - near_head)
		c.a *= fade * (0.4 + 0.6 * near_head) * (0.6 if whiff else 1.0)
		_px(at, c, 1 if whiff else 2)


## Three parallel streaks raked across the square.
func _draw_claw() -> void:
	var u := _unit()
	var along := direction.rotated(PI * 0.3)
	var side := along.orthogonal()
	var drawn := clampf(progress * 2.0, 0.0, 1.0)
	var fade := 1.0 - clampf((progress - 0.55) / 0.45, 0.0, 1.0)
	for k in 3:
		var start := side * (k - 1) * 3.0 * u - along * 4.0 * u
		for i in 9:
			var f := i / 8.0
			if f > drawn:
				break
			var c := HIT_COLOR.lerp(EDGE_COLOR, f)
			c.a *= fade
			_px(start + along * f * 8.0 * u, c)


## Two rows of teeth closing on the square.
func _draw_bite() -> void:
	var u := _unit()
	var close := clampf(progress * 2.2, 0.0, 1.0)
	var fade := 1.0 - clampf((progress - 0.6) / 0.4, 0.0, 1.0)
	var gap := lerpf(6.0, 1.0, close) * u
	for t in 4:
		var x := (t - 1.5) * 3.0 * u
		var top := HIT_COLOR
		top.a *= fade
		var tip := EDGE_COLOR
		tip.a *= fade
		_px(Vector2(x, -gap - u), top)
		_px(Vector2(x, -gap), tip)
		_px(Vector2(x, gap), top)
		_px(Vector2(x, gap - u), tip)


## Sparks flying out from the point of impact.
func _draw_burst() -> void:
	var u := _unit()
	var fade := 1.0 - progress
	for i in SPARK_TURNS.size():
		var dir := Vector2.from_angle(SPARK_TURNS[i] * TAU)
		var dist := (1.5 + progress * (4.0 + (i % 3))) * u
		var c: Color = SPARK_COLORS[i % SPARK_COLORS.size()]
		c.a *= fade
		_px(dir * dist, c, 1 if progress > 0.5 else 2)


## A small grey ring blowing past the target: the blow found nothing.
func _draw_puff() -> void:
	var u := _unit()
	var fade := 1.0 - progress
	for i in 6:
		var dir := Vector2.from_angle(i * TAU / 6.0 + 0.3)
		var c := PUFF_COLOR
		c.a *= fade * 0.8
		_px(dir * (2.0 + progress * 4.0) * u + direction * 2.0 * u, c)
