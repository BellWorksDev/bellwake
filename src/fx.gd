class_name Fx
## Short-lived pictures.

class Once extends Actor:             # plays one animation and goes
	var sh := "fx"
	var a := "puff"
	func setup() -> void:
		skin(sh, a)
		z_index = 5
	func tick() -> void:
		if done(): remove()

class Smoke extends Actor:            # one wisp over a fire that went out: rises, sways, thins away
	const LIFE := 44
	var drift := Vector2.ZERO             # the gust that blew the fire out takes the first wisps along
	var side := 1.0
	func setup() -> void: z_index = 5
	func tick() -> void:
		if at >= LIFE: remove()
		queue_redraw()
	func _draw() -> void:
		var k := at / float(LIFE)
		var q := Vector2(sin(k * 5.0) * 2.5 * side, -22.0 * k) + drift * 12.0 * (1.0 - (1.0 - k) * (1.0 - k))
		q = q.round()
		var r: int = [1, 2, 3, 3, 2, 1][mini(int(k * 6), 5)]
		var c: Color = [Color("8c8898"), Color("a4a0ac"), Color("b8b4bc")][mini(int(k * 3), 2)]
		draw_rect(Rect2(q - Vector2(r, r - 1), Vector2(r * 2, maxi(r * 2 - 2, 1))), c)
		if r > 1:
			draw_rect(Rect2(q - Vector2(r - 1, r), Vector2(r * 2 - 2, r * 2)), c)
			draw_rect(Rect2(q + Vector2(1 - r, 1 - r), Vector2(r - 1, 1)), c.lightened(0.3))

class Dust extends Actor:             # kicked up behind her feet as a dash starts
	var dir := Vector2.LEFT
	func tick() -> void:
		if at >= 14: remove()
		queue_redraw()
	func _draw() -> void:
		var k := at / 14.0
		for i in 5:
			var v := dir.rotated((i - 2) * 0.42) * (5.0 + 3.0 * (i % 2))
			var q := (v * (1.0 - (1.0 - k) * (1.0 - k)) * 1.6 + Vector2(0, -2.0 - 3.0 * k)).round()
			var r: int = [2, 3, 3, 2, 1][mini(int(k * 5), 4)] - i % 2
			if r > 0:
				draw_rect(Rect2(q - Vector2(r, r - 1), Vector2(r * 2, r * 2 - 2)), Color("d8c8a0"))
				draw_rect(Rect2(q - Vector2(r - 1, r), Vector2(r * 2 - 2, r * 2 - 1)), Color("f8f0d8"))

class Ghost extends Actor:            # the fading picture a dash leaves behind
	var of: Actor
	func setup() -> void:
		skin(of.sheet, of.an)
		play(of.an, of.spr.flip_h, of.fi)
		z_index = -1
		modulate = Color(0.75, 0.85, 1.0, 0.6)
	func tick() -> void:
		if at >= 9: remove()
		modulate.a = [0.6, 0.4, 0.2][mini(at / 3, 2)]

class Ring extends Actor:             # a Toll: a ring of sound that everything answers as it passes
	var max_r := 72.0
	var r := 6.0
	var seen := {}
	func setup() -> void: z_index = 8
	func tick() -> void:
		r += 2.6
		for a in w.acts.duplicate():
			if not a.gone and not seen.has(a) and a.box().get_center().distance_to(p) <= r:
				seen[a] = true
				a.on_toll(p)
		if r >= max_r: remove()
		queue_redraw()
	func _draw() -> void:
		var k := r / max_r
		var n := 3 if k < 0.6 else (2 if k < 0.85 else 1)
		for i in n:
			var q := r - i * 5
			if q > 3: _oval(q, [Color("fff6c8"), Color("f0c860"), Color("b8803c")][i])
	func _oval(q: float, c: Color) -> void:
		# pixel dots, a little flattened, as a sprite would be
		var m := int(q * 3.2)
		for i in m:
			if i % 8 < 6: draw_rect(Rect2((Vector2.from_angle(TAU * i / m) * Vector2(q, q * 0.8)).round(), Vector2(2, 1)), c)

class Bit extends Actor:              # a piece that flies off, falls, hops once and goes; `a`: leaf gold snow ember dust wood stone ice feather petal
	var a := "stone"
	var v := Vector2.ZERO
	var up := 2.0
	var hops := 0
	func setup() -> void: skin("bit", a)
	func tick() -> void:
		p += v
		z += up
		up -= 0.2
		if z <= 0.0 and up < 0.0:
			z = 0.0
			hops += 1
			up = 1.2 if hops == 1 else 0.0
			v *= 0.5 if hops == 1 else 0.0
		visible = at < 40 or at % 4 < 2
		if at > 56: remove()

class Wave extends Actor:             # the sound of a stone made visible: small rings that widen from it and touch nothing
	var c := Color("fff6c8")
	func tick() -> void:
		at += 1
		if at > 26: remove()
		queue_redraw()
	func _draw() -> void:
		for k in 2:
			var q := (at - k * 8) * 1.1
			if q < 5 or q > 22: continue
			var m := int(q * 2.4)
			for i in m:
				if i % 6 < (4 if q < 15 else 2):
					draw_rect(Rect2((Vector2.from_angle(TAU * i / m) * Vector2(q, q * 0.7)).round(), Vector2(2, 1)), c)
