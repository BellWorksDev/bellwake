extends Bot
## Every animation of some sheets, in motion in the real world. Args after the name: FOLDER MAP@X,Y SHEET ...
## Each frame is put on the screen, checked to be there and pasted into one picture per sheet (a row for each animation).
## Sheets whose name ends in _hand stand on both sides, the left one flipped. In a window only

func play() -> void:
	var a := OS.get_cmdline_user_args()
	fresh()
	m.start_map(a[3].get_slice("@", 0))
	var c := a[3].get_slice("@", 1).split(",")
	pl.p = Vector2(int(c[0]) * 16 + 8, int(c[1]) * 16 + 8)
	await wait(60)
	for n in a.slice(4): await sheet(a[2], n)

func sheet(dir: String, n: String) -> void:
	ok(Art.S.has(n), n + " is there")
	var s: Dictionary = Art.S[n]
	var hands := n.ends_with("_hand")
	var b: Array[Actor] = []
	for k in 2 if hands else 1:
		var x := Actor.new()
		w.add(x, pl.p + Vector2((60 if k == 0 else -60) if hands else 0, 30))
		x.fly = true
		x.skin(n, s.a.keys()[0])
		b.append(x)
	var rows: Array[Image] = []
	for an: String in s.a:
		var list: Array = s.a[an].f
		var row: Image = null
		var seen := {}
		for i in list.size():
			for k in b.size(): b[k].play(an, k == 1, i)
			await wait(6)
			for x in b: x.spr.visible = false
			await wait(1)
			await RenderingServer.frame_post_draw
			var bare := get_viewport().get_texture().get_image()
			for x in b: x.spr.visible = true
			await wait(1)
			await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image()
			var z := im.get_width() / float(w.vs.x)
			var r := Rect2i(Vector2i(im.get_size() / 2) - Vector2i(110 * z, 80 * z), Vector2i(220 * z, 140 * z))
			seen[hash(im.get_region(r).get_data())] = 1
			ok(im.get_data() != bare.get_data(), "%s %s %d shows" % [n, an, i])
			im = im.get_region(r)
			im.resize(220, 140, Image.INTERPOLATE_NEAREST)
			if row == null: row = Image.create(220 * 8, 140, false, im.get_format())
			row.blit_rect(im, Rect2i(0, 0, 220, 140), Vector2i(220 * (i % 8), 0))
		rows.append(row)
	var all := Image.create(220 * 8, 140 * rows.size(), false, rows[0].get_format())
	for i in rows.size(): all.blit_rect(rows[i], Rect2i(0, 0, 220 * 8, 140), Vector2i(0, 140 * i))
	all.save_png(dir + "/anim_" + n + ".png")
	for x in b: x.gone = true
	await wait(3)
