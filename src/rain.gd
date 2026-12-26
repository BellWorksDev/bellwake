class_name Rain
extends Node2D
## Rain over a place: rain="COND" on the map or room. World.rain; World.mood() turns it on and off.
## Every drop falls to a point of its own and makes a ring there: on ground a small one, on water a wide one, on walls and roofs only a
## speck. All of it is worked out from the drop's number and the time, so nothing has to be stored, and it stays with the ground
## when the picture scrolls.

const FALL := 15                     # ticks in the air
const LIFE := 34                     # from one drop to the next
const STEP := Vector2(-2, 9)         # px a tick
const ROOM := 300.0                  # one drop for so many px of the picture
const SHADE := Color(0.09, 0.13, 0.27, 0.17)
const NEAR := Color(0.80, 0.88, 0.97, 0.72)
const FAR := Color(0.62, 0.73, 0.88, 0.46)
const RING := Color(0.80, 0.89, 0.97, 0.62)

var w: World
var on := false
var k := 0.0                         # 0 dry, 1 full rain
var floor_ := Node2D.new()           # the rings lie under everybody's feet

func setup(world: World) -> void:
	w = world
	z_index = 9                      # over every figure, under sparks and the dark
	floor_.z_index = -1
	floor_.draw.connect(_rings)
	w.add_child(floor_)

func turn(yes: bool, now: bool) -> void:
	on = yes
	if now: k = 1.0 if on else 0.0

func tick() -> void:
	k = move_toward(k, 1.0 if on else 0.0, 1.0 / 120)
	if k > 0.0 and ResourceLoader.exists("res://audio/sfx/rain.wav"):         # heard everywhere alike, louder as it grows
		Snd.place("rain", Vector2(0, 24 + 76 * (1.0 - k)), 100, not Snd.placed("rain"))

func _process(_d: float) -> void:
	visible = k > 0.0
	floor_.visible = visible
	if visible:
		queue_redraw()
		floor_.queue_redraw()

func field() -> Vector2: return w.vs + Vector2(48, 160)       # also those that land below the picture and to its left
func count() -> int: return mini(int(field().x * field().y / ROOM), 900)

func drops(each: Callable) -> void:
	## each(where it lands, ticks since it began to fall, its number)
	var z := field()
	var o := w.cam.floor() - Vector2(40, 16)
	for i in int(count() * k):
		var a := w.t + i * 13
		var h := hash(Vector2i(i, a / LIFE))
		var q := Vector2(h % 4099, (h >> 12) % 4093)
		each.call((o + Vector2(fposmod(q.x - o.x, z.x), fposmod(q.y - o.y, z.y))).floor(), a % LIFE, i)

func _draw() -> void:
	draw_rect(Rect2(w.cam.floor(), w.vs).grow(8), Color(SHADE, SHADE.a * k))
	drops(func(q: Vector2, a: int, i: int) -> void:
		if a >= FALL: return
		var p := q - STEP * (FALL - a)
		var c := NEAR if i % 3 else FAR
		var l := 4 if i % 3 else 3
		for j in 3 if i % 3 else 2: draw_rect(Rect2(p + Vector2(j, -l * (j + 1)), Vector2(1, l)), c))

func _rings() -> void:
	drops(func(q: Vector2, a: int, _i: int) -> void:
		var s := (a - FALL) / 4
		if a < FALL or s > 3: return
		var g := w.grid
		var x := floori(q.x / World.T)
		var y := floori(q.y / World.T)
		if not g.inside(x, y): return
		var wet := w.ground(q) in ["deep", "wet", "shallow"]
		if s == 0 or g.wl[y * g.w + x]:
			if s < 2: floor_.draw_rect(Rect2(q, Vector2(2, 1)), RING)
			return
		if s == 3 and not wet: return
		var r := Vector2(1 + s * (2 if wet else 1), s if wet else 1)      # flat rings: seen from above at a slant
		var c := Color(RING, RING.a * (1.0 - s * 0.22))
		floor_.draw_rect(Rect2(q + Vector2(1 - r.x, -r.y), Vector2(r.x * 2 - 1, 1)), c)
		floor_.draw_rect(Rect2(q + Vector2(1 - r.x, r.y), Vector2(r.x * 2 - 1, 1)), c)
		floor_.draw_rect(Rect2(q + Vector2(-r.x, 1 - r.y), Vector2(1, r.y * 2 - 1)), c)
		floor_.draw_rect(Rect2(q + Vector2(r.x, 1 - r.y), Vector2(1, r.y * 2 - 1)), c))
