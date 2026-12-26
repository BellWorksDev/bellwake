class_name Actor
extends Node2D
## Anything that lives in the world. `p` is the feet, `z` the height above the ground. Override setup, tick, on_hit, on_toll, use.

class Hit:
	var kind := ""            # clapper toll item body shot hazard fire line (the tip of the Moorline)
	var dmg := 0
	var dir := Vector2.ZERO
	var push := 0.0
	var by: Actor
	var big := false          # the third blow of the clapper, which breaks hollow walls
	func _init(k: String, d: int, v: Vector2, pw := 3.0, who: Actor = null) -> void:
		kind = k; dmg = d; dir = v; push = pw; by = who

var w: World
var e := {}                   # its line in the map file
var id := ""                  # map/kind@x,y or map/id: the name under which it is remembered
var room: Maps.Room
var p := Vector2.ZERO
var z := 0.0
var pic := Vector2.ZERO       # the picture alone stands this far from the feet (off=)
var hw := 5.0                 # collision box: 2*hw wide, bh high, bottom at the feet
var bh := 7.0
var tall := 16.0              # what weapons can hit: this high above the feet
var wide := 7.0
var team := 0                 # 0 thing, 1 Nell's side, 2 foe
var solid := false            # others cannot walk through it
var fly := false              # ignores holes and water
var foe_walk := false         # keeps out of holes, water and no-foe cells
var gone := false
var still := false            # never ticks
var shade := 0                # shadow width in pixels
var sheet := ""
var an := ""
var at := 0                   # ticks into the animation
var fi := -1                  # >= 0: this frame, whatever the time
var spr: Sprite2D
var keys: Array[int] = []     # buckets it is filed under (World)
var on := false               # a sender (set=NAME): is it sending?
var left := 0                 # ticks until it stops by itself (time=)
var opened := false           # a receiver (open="cond")

func setup() -> void: pass
func tick() -> void: pass
func on_hit(_h: Hit) -> bool: return false
func on_toll(_from: Vector2) -> void: pass
func on_gust(_d: Vector2) -> bool: return false          # a gust of the Bellows reaches it, blowing the way d (one of four)
func on_push(_d: Vector2) -> void: pass
func weight() -> int: return 0                         # on a floor plate: 0 nothing, 1 a body, 2 a crate
func can_use() -> bool: return false
func lets(_who: Actor) -> bool: return false          # a solid thing that this one may walk through all the same
func use() -> void: pass
func for_cob() -> bool: return false                     # small enough for Cob to work it
func on_send(_v: bool) -> void: pass                    # its own switch went over: change the picture
func on_open(_v: bool, _quiet: bool) -> void: pass      # its condition changed; quiet = it was so when the room woke

func send(v: bool) -> void:
	## switches the signal or flag of set=; time= makes it fall back by itself
	left = int(e.get("time", 0)) if v else 0
	if v == on: return
	on = v
	if e.has("set"): w.signal_to(self, e.set, v)
	on_send(v)

func recall() -> int: return int(Game.s.mem.get(id, 0)) if id else 0
func remember(v := 1) -> void: if id: Game.s.mem[id] = v

func skin(sh: String, a := "idle") -> void:
	sheet = sh
	if not spr:
		spr = Sprite2D.new()
		spr.centered = false
		spr.region_enabled = true
		add_child(spr)
	spr.texture = Art.tex(sh)
	an = ""
	play(a)

func play(a: String, flip := false, i := -1) -> void:
	fi = i
	if a != an: an = a; at = 0
	if spr.flip_h != flip or spr.offset == Vector2.ZERO:
		spr.flip_h = flip
		var s: Dictionary = Art.S[sheet]
		spr.offset = -Vector2(s.w - s.ox if flip else s.ox, s.oy)

func done() -> bool:          # has a one-shot animation run to its end? True on the last tick of the last picture: one more would show the first again
	var a: Dictionary = Art.S[sheet].a[an]
	return (at + 1) * float(a.fps) / 60.0 >= a.f.size()

func coloured() -> bool: return e.get("colour", "0") == "1"      # keeps its colour where the place is grey

func show_now() -> void:
	position = p.round()
	if spr:
		var c := w != null and w.greyed and coloured()
		if c and spr.material == null: spr.material = Art.keep_mat
		elif not c and spr.material == Art.keep_mat: spr.material = null
		spr.region_rect = Art.frame(sheet, an, fi) if fi >= 0 else Art.frame_t(sheet, an, at / 60.0)
		spr.position = pic - Vector2(0, roundf(z))

func _draw() -> void:
	if shade > 0:
		var c := Color(0.05, 0.05, 0.15, 0.35)
		var h := shade / 2
		draw_rect(Rect2(-h + 1, -3, shade - 2, 4), c)
		draw_rect(Rect2(-h, -2, 1, 2), c)
		draw_rect(Rect2(h - 1, -2, 1, 2), c)

func box(q := p) -> Rect2: return Rect2(q.x - hw, q.y - bh, hw * 2, bh)
func body() -> Rect2: return Rect2(p.x - wide, p.y - z - tall, wide * 2, tall)
func mid() -> Vector2: return Vector2(p.x, p.y - tall * 0.5)

func free_at(q: Vector2) -> bool: return not w.blocked(box(q), self)

func move(v: Vector2) -> Vector2:
	## walks by v, sliding along what is in the way; returns the direction that was blocked, per axis
	var hit := Vector2.ZERO
	for ax in 2:
		var left: float = v[ax]
		while left != 0.0:
			var st := clampf(left, -1.0, 1.0)
			var q := p
			q[ax] += st
			if free_at(q):
				p = q
				left -= st
			else:
				q[ax] = ceilf(p[ax]) if st > 0 else floorf(p[ax])
				if q[ax] != p[ax] and free_at(q): p = q
				hit[ax] = signf(st)
				break
	if solid and v != Vector2.ZERO: w.file(self)
	return hit

func remove() -> void: gone = true
