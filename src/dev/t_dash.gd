extends Bot
## The dash in all four directions. Args after the name: a file name start; writes START-side.png ... (every 2nd tick, one below the other for side).

const EVERY := 2
const N := 10

func play() -> void:
	var a := OS.get_cmdline_user_args()
	var out := a[2] if a.size() > 2 else ""
	fresh()
	m.start_map("test")
	for d: String in ["right", "left", "down", "up"]:
		ok(await goto(Vector2i(16, 8) if d == "right" or d == "down" else Vector2i(18, 9)), "goes to its place")
		await press(d, 2)
		await wait(60)
		await one(d, out)

func one(d: String, out: String) -> void:
	var v: Vector2 = {"right": Vector2.RIGHT, "left": Vector2.LEFT, "down": Vector2.DOWN, "up": Vector2.UP}[d]
	var side := v.x != 0
	var size := Vector2i(96, 48) if side else Vector2i(48, 88)
	var p0 := pl.p
	var c := Vector2i((p0 + v * 20 - Vector2(0, 11)).round()) - size / 2
	var im := Image.create(size.x * 2 if side else size.x * 5, size.y * (N / 2 if side else 2), false, Image.FORMAT_RGBA8)
	var way: Array[float] = []
	var high := 0.0
	Ctl.scr[d] = true
	Ctl.scr.r = true
	var ticks := 0
	for i in N:
		for k in EVERY:
			await wait(1)
			high = maxf(high, pl.z)
			if pl.st == "hop": ticks += 1
			if i + k == 0: Ctl.scr[d] = false; Ctl.scr.r = false
		way.append(snappedf((pl.p - p0).dot(v), 0.1))
		if out:
			var s := m.speed
			m.speed = 0
			for q in 3: await RenderingServer.frame_post_draw
			var g := m.sv.get_texture().get_image()
			g.convert(Image.FORMAT_RGBA8)
			var cell := Vector2i(i / 5, i % 5) if side else Vector2i(i % 5, i / 5)
			im.blit_rect(g, Rect2i(c - Vector2i(w.cam.floor()), size), cell * size)
			m.speed = s
	print(d, " way ", way, " dash ticks ", ticks, " highest ", high)
	ok(way[-1] > 26 and way[-1] < 32, "dashes %s over one cell, not two: %s px" % [d, way[-1]])
	ok(high <= 1.0, "stays on the ground")
	if out: im.save_png(out + "-" + d + ".png")
