extends Bot
## Plays a scene at normal speed for a video: python tools/g.py --time 200 --movie OUT.avi -- test t_clip SCENE

func play() -> void:
	var a := OS.get_cmdline_user_args()
	m.speed = 1
	fresh()
	m.start_map("test")
	await call(a[2] if a.size() > 2 else "dash")

func dash() -> void:
	await wait(40)
	for d: String in ["right", "left", "down", "up"]:
		await press(d, 24)
		await one(d)
		await wait(16)
	for d: String in ["right", "down", "left", "up"]:
		Ctl.scr[d] = true
		await wait(14)
		await one(d)
	await wait(40)

func one(d: String) -> void:
	Ctl.scr[d] = true
	await press("r", 2)
	await wait(26)
	Ctl.scr[d] = false

func walking() -> void:
	await wait(30)
	for c: Vector2i in [Vector2i(16, 8), Vector2i(18, 9), Vector2i(16, 8)]:
		await goto(c)
		await wait(20)
	for d: String in ["right", "down", "left", "up"]: await press(d, 50)
	for i in 3: await press("b", 2); await wait(14)
	await wait(50)

func boss() -> void:
	## t_clip boss SHEET: every animation of a big sheet at its own speed, standing in the world, one after the other
	var sh: String = OS.get_cmdline_user_args()[3]
	var b := Actor.new()
	w.add(b, pl.p + Vector2(0, 40))
	b.fly = true
	b.skin(sh, Art.S[sh].a.keys()[0])
	pl.p += Vector2(-60, 40)
	await wait(30)
	for n: String in Art.S[sh].a:
		var d: Dictionary = Art.S[sh].a[n]
		if float(d.fps) == 0:
			for i in d.f.size():
				b.play(n, false, i)
				await wait(40)
			continue
		b.play(n)
		await wait(ceili(d.f.size() * 60.0 / float(d.fps)) + 24)
