extends Bot
## The Murk: holds her back from every side without the Vigil Lantern, lets her through with it, goes when its if= ends.
## Run: python tools/g.py [--headless] --time 60 -- test t_murk [FOLDER for pictures]

func pic(n: String) -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 2:
		pl.inv = 0
		await shot(a[2] + "/" + n + ".png")

func put(c: Vector2) -> void:
	## cell of the room `lane`
	pl.p = Vector2((20 + c.x) * 16 + 8, c.y * 16 + 13)
	await wait(2)

func play() -> void:
	await fresh()
	Game.s.act = 6
	m.start_map("dev_lamp")
	await wait(30)
	await put(Vector2(-1.5, 6))
	await walk("right", 60)
	await until(func() -> bool: return w.sl == 0 and w.room.name == "lane", 200)
	ok(w.room.name == "lane", "in the lane")
	ok(w.fog.banks.size() == 2, "two banks (%d)" % w.fog.banks.size())
	ok(w.fog.banks.all(func(b: Fog.Bank) -> bool: return b.k == 1.0), "there from the start, not growing")
	var r := Rect2(28 * 16, 3 * 16, 64, 96)
	for q: Array in [["right", Vector2(6, 5)], ["left", Vector2(13, 5)], ["down", Vector2(9, 1)], ["up", Vector2(9, 10)]]:
		await put(q[1])
		await walk(q[0], 90)
		ok(not r.intersects(pl.box()), "held back going " + q[0])
		ok(w.fog.surge > 0, "it leans toward her")
		if q[0] in ["right", "up"]: await pic("held_" + q[0])
	await put(Vector2(6, 5))
	Game.s.gear.append("lantern")
	await walk("right", 40)
	ok(r.intersects(pl.box()), "in it with the lantern")
	await wait(40)
	await pic("inside")
	await walk("right", 75)
	ok(pl.p.x > r.end.x, "through it (%d)" % int(pl.p.x))
	await put(Vector2(16, 9))
	await wait(40)
	await pic("edge")
	Game.s.gear.erase("lantern")
	await wait(30)
	await walk("up", 60)
	ok(pl.p.y < 7 * 16 + 1, "without it she can still get out")
	await put(Vector2(5, 6))
	Game.s.act = 8
	w.stale = true
	await wait(45)
	await pic("going")
	await wait(80)
	ok(w.fog.banks.size() == 1, "the first bank is gone")
	await walk("right", 80)
	ok(pl.p.x > r.position.x + 20, "the way is free")
	await wait(20)
	await pic("gone")
