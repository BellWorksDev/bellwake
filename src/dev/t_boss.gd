extends Bot
## Plays the animations of a big sheet in the real world. Args after the name: SHEET, a file name for the picture (or ""), then animations.
## Writes one row of pictures per animation (every frame, in the order shown) and reports sudden jumps between frames.

const SIZE := Vector2i(144, 128)

func play() -> void:
	var a := OS.get_cmdline_user_args()
	var sh: String = a[2]
	var out: String = a[3] if a.size() > 3 else ""
	var names: Array = Array(a.slice(4)) if a.size() > 4 else Art.S[sh].a.keys()
	fresh()
	m.start_map("test")
	await wait(30)
	var b := Actor.new()
	w.add(b, pl.p + Vector2(0, 40))
	b.fly = true
	b.skin(sh, names[0])
	pl.p += Vector2(-70, 40)
	await wait(30)
	var low := maxi(14, int(Art.S[sh].h) - int(Art.S[sh].oy) + 2)  # room under the feet, for blows that reach down
	var im := Image.create(SIZE.x * 8, SIZE.y * names.size(), false, Image.FORMAT_RGBA8)
	for r in names.size():
		var d: Dictionary = Art.S[sh].a[names[r]]
		var seen: Array[int] = []
		for i in d.f.size():
			b.play(names[r], false, i if float(d.fps) == 0 else -1)
			if float(d.fps) > 0: b.at = ceili(i * 60.0 / float(d.fps))
			b.show_now()
			seen.append(int(b.spr.region_rect.position.x + b.spr.region_rect.position.y * 10000))
			if out:
				var s := m.speed
				m.speed = 0
				for q in 3: await RenderingServer.frame_post_draw
				var g := m.sv.get_texture().get_image()
				g.convert(Image.FORMAT_RGBA8)
				var c := Vector2i(b.p.round()) - Vector2i(SIZE.x / 2, SIZE.y - low) - Vector2i(w.cam.floor())
				im.blit_rect(g, Rect2i(c, SIZE), Vector2i(i, r) * SIZE)
				m.speed = s
			await wait(1)
		ok(seen.size() == d.f.size(), "%s %s: %d frames" % [sh, names[r], seen.size()])
	if out: im.save_png(out)
