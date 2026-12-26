extends Bot
## goes through one real door and takes four pictures. Args: MAP DOOR-ID FOLDER

func play() -> void:
	var a := OS.get_cmdline_user_args()
	fresh()
	for f in ["started", "osk_awake", "osk_taken"]: Game.put(f)
	Game.s.act = 1
	m.start_map(a[2], a[3])
	await wait(20)
	var from := w.map.id
	var d := w.way(a[3])
	Ctl.scr[{Vector2.UP: "up", Vector2.DOWN: "down", Vector2.LEFT: "left", Vector2.RIGHT: "right"}[-d]] = true
	ok(await until(func(): return m.changing, 120), "goes")
	Ctl.scr.clear()
	await wait(3)
	await shot(a[4] + "/1.png")
	await wait(5)
	await shot(a[4] + "/2.png")
	ok(await until(func(): return w.map.id != from, 60), "is in " + w.map.id)
	await wait(6)
	await shot(a[4] + "/3.png")
	ok(await until(func(): return not m.changing, 120), "arrived at %s in %s" % [pl.p, w.map.id])
	await shot(a[4] + "/4.png")
