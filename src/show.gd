class_name Show
extends RefCounted
## The effects that belong to one single scene (["fx", NAME, WHO]); Stage starts and ticks them.
## Every effect is a function of its own tick i = 1..n, and what it does at n is how things stay. So a skipped scene, which goes
## straight to n, ends exactly like one that was watched.

class Bit extends Actor:              # a thing out of the bag lying, rolling or flying; quarter turns, as the pixels allow
	var of := "clapper1"
	func setup() -> void:
		skin("icon", of)
		spr.offset = Vector2(-8, -8)
		pic = Vector2(0, -4)
	func quarter(n: int) -> void: spr.rotation = (n % 4) * PI / 2

class Voice extends Actor:            # a voice as a thread of light, from a mouth to a hand; p is the mouth
	var to := Vector2.ZERO            # the hand, seen from the mouth
	var head := 0.0                   # how far it has come, 0 to 1
	var tail := 0.0                   # how much of it has left the mouth
	func setup() -> void: z_index = 6
	func _draw() -> void:
		var side := to.normalized().orthogonal()
		for i in range(int(tail * 40), int(head * 40) + 1):
			var k := i / 40.0
			var q := (to * k + side * sin(k * 9.0 - at * 0.16) * 5.0 * sin(k * PI)).round()
			var lit := (i - at / 3) % 7 == 0
			draw_rect(Rect2(q - Vector2.ONE, Vector2(3, 3)), Color(1.0, 0.82, 0.42, 0.45))
			draw_rect(Rect2(q, Vector2(2, 2) if lit else Vector2.ONE), Color("fffbe0") if lit else Color("ffe898"))
		if head > 0.95 and tail < 1.0:
			var r := 3 + (at / 8) % 2
			draw_rect(Rect2(to.round() - Vector2(r, r - 1), Vector2(r * 2, r * 2 - 2)), Color(1.0, 0.86, 0.5, 0.6))
			draw_rect(Rect2(to.round() - Vector2(r - 1, r), Vector2(r * 2 - 2, r * 2)), Color(1.0, 0.86, 0.5, 0.6))
			draw_rect(Rect2(to.round() - Vector2(1, 1), Vector2(2, 2)), Color("fffbe0"))

class Shore extends Actor:            # the sea drawn back a little from every bank in sight: wet ground, then the foam at its edge
	var back := 0.0                   # how far, in pixels
	var banks: Array = []             # [rectangle of the water cell, which way the bank lies, wet colour]
	func setup() -> void: z_index = -9
	func _draw() -> void:
		var n := roundi(back)
		if n < 1: return
		for pass_ in 2:
			for b in banks:
				var r: Rect2 = b[0]
				var v: Vector2i = b[1]
				var x := r.position.x + (16 - n if v.x > 0 else 0)
				var y := r.position.y + (16 - n if v.y > 0 else 0)
				var q := Rect2(x, y, n if v.x else 16, n if v.y else 16)
				if pass_ == 1: draw_rect(q, b[2])          # the wet ground covers the foam where two banks meet
				else: draw_rect(q.grow_individual(1 if v.x > 0 else 0, 1 if v.y > 0 else 0, 1 if v.x < 0 else 0, 1 if v.y < 0 else 0), Color("d8f0f8"))

class Charm extends Node2D:           # the little glass bell on a coat
	func _draw() -> void:
		draw_rect(Rect2(-1, -4, 2, 1), Color("f0c860"))
		draw_rect(Rect2(-2, -3, 4, 3), Color("b8e8f8"))
		draw_rect(Rect2(-3, 0, 6, 1), Color("78b8d8"))
		draw_rect(Rect2(-1, -2, 2, 2), Color("fff6c0"))

var s: Stage
var runs: Array = []                  # what goes on beside the scene: [function, tick, last tick]
var clap: Bit                         # Osk's clapper on the ground
var keep := false                     # it lies there on the next map too
var voice: Voice
var glass: Actor
var charm: Charm
var last := ""                      # the effect started last (for tests)

func _init(stage: Stage) -> void: s = stage

func over(f: Callable, n: int) -> void:
	## runs it and waits for the end
	for i in range(1, n):
		if s.t.skip: break
		f.call(i)
		await s.m.ticked
	f.call(n)

func beside(f: Callable, n: int) -> void:
	if s.t.skip: f.call(n)
	else: runs.append([f, 0, n])

func tick() -> void:
	for r in runs.duplicate():
		r[1] = r[2] if s.t.skip else r[1] + 1
		r[0].call(r[1])
		if r[1] >= r[2]: runs.erase(r)
	if is_instance_valid(voice): voice.queue_redraw()
	if is_instance_valid(glass) and not glass.gone: _wear()

func new_map() -> void:
	runs.clear()
	clap = null; voice = null; glass = null; charm = null

func on_map() -> void:
	## the next map stands: what lay there still lies there
	if not keep: return
	var pl := s.m.world.pl
	_lay(pl.p + pl.face * 13 + Vector2(0, 2))

func finish() -> void:
	for r in runs: r[0].call(r[2])
	new_map()
	keep = false

func bring(a: Actor, at: Vector2) -> Actor:
	a.room = s.m.world.room
	s.m.world.add(a, at)
	s.extra.append(a)
	return a

func _off(a: Actor) -> void:
	## the world clears away what is gone only when it moves again, so it is hidden at once
	a.gone = true
	a.visible = false

func _lay(at: Vector2) -> void:
	if not is_instance_valid(clap) or clap.gone: clap = bring(Bit.new(), at)
	clap.p = at
	clap.z = 0
	clap.quarter(0)

func _hop(i: int, hops: Array) -> float:
	## height at tick i of one bounce after another: [ticks, height]
	for h in hops:
		if i < h[0]:
			var k: float = float(i) / h[0]
			return 4.0 * k * (1.0 - k) * h[1]
		i -= h[0]
	return 0.0

func play(n: String, who := "") -> void:
	last = n
	s.t.box.close()
	match n:
		"clapper_rolls": _rolls()
		"tide_breath": _breath()
		"harbour_bell_splits": await _splits()
		"clapper_falls": await _falls()
		"nell_swings_at_vane": await _swings()
		"voice_out": _voice_out(who)
		"voice_in_glass": await _voice_in()
		_:
			Talk.unbuilt.append("fx " + n)
			push_error("scene effect not built yet: %s" % n)

# --- Saltry: the clapper goes into the sea

func _rolls() -> void:
	## it jumps out of his hand, bounces along the slip (touching it at 1 and 30, where the scene has its clangs) and over the edge at 52, into the water at 70
	var from := s.where("osk") + Vector2(6, 2)
	var hit := from + Vector2(20, 1)
	var edge := from + Vector2(30, 6)
	var sea := from + Vector2(33, 28)
	_lay(from)
	var wet: Actor = null
	beside(func(i: int) -> void:
		clap.p = from.lerp(hit, i / 30.0) if i < 30 else hit.lerp(edge, (i - 30) / 22.0) if i < 52 else edge.lerp(sea, minf(1.0, (i - 52) / 18.0))
		clap.z = _hop(i, [[30, 20.0], [22, 9.0], [18, 7.0]])
		clap.quarter(i / 5)
		if i == 70:
			_off(clap)
			wet = bring(Actor.new(), sea)
			wet.skin("splash", "idle")
		if i >= 70 and is_instance_valid(wet): wet.play("idle", false, mini((i - 70) / 5, 3))
		if i == 90:
			_off(clap)
			if is_instance_valid(wet): _off(wet), 90)

func _breath() -> void:
	## the bell swings, the sea draws back from quay and beach by a hand's width and comes in again
	var bell := _bell()
	if bell: bell.play("swing")
	var sh: Shore = bring(Shore.new(), Vector2.ZERO)
	var g: Grid = s.m.world.grid
	var v := g.view.grow(16)
	for y in range(int(v.position.y / 16), int(v.end.y / 16) + 1):
		for x in range(int(v.position.x / 16), int(v.end.x / 16) + 1):
			if not _sea(g, x, y): continue
			for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN, Vector2i(-1, -1), Vector2i(1, -1), Vector2i(-1, 1), Vector2i(1, 1)]:
				if not g.inside(x + d.x, y + d.y) or _sea(g, x + d.x, y + d.y): continue
				if d.x and d.y and not (_sea(g, x + d.x, y) and _sea(g, x, y + d.y)): continue      # only the corner itself
				sh.banks.append([Rect2(x * 16, y * 16, 16, 16), d, Color("4a3a48") if g.ground(x + d.x, y + d.y).begins_with("planks") else Color("a88860")])
	beside(func(i: int) -> void:
		sh.back = 5.0 * sin(PI * clampf((i - 15) / 95.0, 0.0, 1.0))
		sh.queue_redraw()
		if i == 120:
			_off(sh)
			if bell: bell.play("idle"), 120)

func _sea(g: Grid, x: int, y: int) -> bool:
	return g.ground(x, y) in ["deep", "shallow"] and not g.wall(x, y)

# --- Saltry: Vane and the harbour bell

func _bell() -> Actor:
	for a in s.m.world.acts:
		if a.e.get("k", "") == "prop" and a.e.get("a", "") == "harbour_bell": return a
	return null

func _splits() -> void:
	## the crack runs down through the bell
	var b := _bell()
	var o := Sprite2D.new()
	o.texture = b.spr.texture
	o.centered = false
	o.offset = b.spr.offset
	o.region_enabled = true
	b.add_child(o)
	var r := Art.frame("harbour_bell", "split")
	await over(func(i: int) -> void:
		o.position = b.spr.position
		o.region_rect = Rect2(r.position, Vector2(r.size.x, 9 + [0, 6, 9, 16, 19, 26, 29][mini(i / 4, 6)])), 28)
	b.play("split")
	o.queue_free()

func _falls() -> void:
	var b := _bell()
	var img := b.spr.texture.get_image()       # the broken bell without what hung in it
	img.fill_rect(Rect2i(Vector2i(Art.frame("harbour_bell", "split").position) + Vector2i(15, 38), Vector2i(20, 5)), Color(0, 0, 0, 0))
	b.spr.texture = ImageTexture.create_from_image(img)
	var from := b.p + Vector2(0, 2)
	var to := s.where("vane") + Vector2(30, 3)
	_lay(from)
	await over(func(i: int) -> void:
		clap.p = from.lerp(to, minf(1.0, i / 44.0))
		clap.z = 12.0 * (1.0 - i * i / 81.0) if i < 9 else _hop(i - 9, [[18, 12.0], [11, 4.0]])
		clap.quarter(i / 5 if i < 44 else 0), 44)

func _swings() -> void:
	## she runs to the clapper, and while the scene goes on she swings it three times, 20 ticks apart, and backs away
	var pl := s.m.world.pl
	var home := pl.p
	var hit := s.where("vane") + Vector2(20, 0)
	var n := maxi(1, int(pl.p.distance_to(hit) / 1.8))
	s._step_pic(pl, "l")
	await over(func(i: int) -> void:
		pl.p = home.lerp(hit, float(i) / n)
		if is_instance_valid(clap) and pl.p.x <= clap.p.x + 4: _off(clap), n)
	beside(func(i: int) -> void:
		var k := (i - 1) / 20
		var j := (i - 1) % 20
		if i == 96:
			pl.hold(true)
			pl.p = home
		elif k < 3 and j < pl.SWING_T:
			pl.st = "swing"
			pl.combo = k + 1
			pl.sn = j
			pl.pose("swing", clampi(j * 3 / pl.SWING_T, 0, 2))
			pl.p.x = hit.x - (minf(j, 5) if j < 9 else 13.0 - j)
		elif k < 3:
			pl.st = "held"
			pl.pose("idle")
			pl.p = hit
		else:
			if pl.an != "walk_r": s._step_pic(pl, "l")
			pl.p = hit.lerp(home, (i - 60) / 36.0)
		pl.arm.z_index = 1
		pl.arm.queue_redraw(), 96)

func _hand() -> Vector2: return s.where("vane") + Vector2(12, 1)      # under the bell he holds out; the bell hangs 5 above it

func _voice_out(who: String) -> void:
	## the voice leaves the mouth and runs, a thread of light, into the glass bell in his hand
	glass = bring(Actor.new(), _hand())
	glass.z = 5
	glass.skin("glassbell", "empty")
	var mouth := s.where(who) + Vector2(-2, -15)
	voice = bring(Voice.new(), mouth)
	voice.to = _hand() + Vector2(0, -13) - mouth
	beside(func(i: int) -> void: voice.head = i / 50.0, 50)

func _voice_in() -> void:
	## the last of it goes in, and the bell is shut. Nell lets the clapper fall
	var v := voice
	await over(func(i: int) -> void:
		v.head = 1.0
		v.tail = i / 40.0
		if i == 40:
			_off(v)
			glass.play("idle"), 40)
	var pl := s.m.world.pl
	var from := pl.p + pl.face * 6
	var to := pl.p + pl.face * 13 + Vector2(0, 2)
	keep = true
	_lay(from)
	beside(func(i: int) -> void:
		clap.p = from.lerp(to, minf(1.0, i / 24.0))
		clap.z = 9.0 * (1.0 - i * i / 64.0) if i < 8 else _hop(i - 8, [[12, 5.0], [7, 2.0]])
		clap.quarter(i / 5 if i < 24 else 0), 27)

func _wear() -> void:
	## when he lowers his hand the bell goes to his coat, and with him wherever he goes
	var v := s.t.act("vane")
	if not v or v.an == "take": return
	_off(glass)
	charm = Charm.new()
	charm.position = Vector2(5, -11)
	v.add_child(charm)
