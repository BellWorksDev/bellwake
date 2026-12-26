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
