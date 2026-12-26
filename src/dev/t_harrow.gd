extends Bot
## Harrowdown: the four scarecrows and the crow, the sheep full of burrs.
## Run: python tools/g.py [--headless] -- test t_harrow [FOLDER for pictures]

func pic(n: String) -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 2: await shot(a[2] + "/" + n + ".png")

func at(x: int, y: int) -> void:
	pl.p = Vector2(x * 16 + 8, y * 16 + 13)
	await wait(12)

func all(k: String) -> Array:
	return w.acts.filter(func(a): return a.e.get("k") == k and not a.gone)

func put(k: String, en: Dictionary) -> void:      # as long as its line in the map is still a comment
	en.k = k
	for a in w.acts.duplicate():
		if a.e.get("x") == en.x and a.e.get("y") == en.y and not a.gone: a.remove()
	await wait(2)
	var o := Props.make(k, en)
	o.e = en
	o.room = w.room
	o.id = "harrowdown/%s@%d,%d" % [k, en.x, en.y]
	w.add(o, Vector2(en.x * 16 + 8, en.y * 16 + 13))

func place() -> void:
	if not all("scarecrow"):
		for l in [["scarecrow_north", 25, 8, "l", "d"], ["scarecrow_south", 25, 25, "d", "u"], ["scarecrow", 16, 17, "l", "r"], ["scarecrow_east", 34, 17, "r", "l"]]:
			await put("scarecrow", {"a": l[0], "x": l[1], "y": l[2], "dir": l[3], "to": l[4], "set": "scarecrow_done"})
	if not all("burrsheep"):
		for l in [[5, 30], [15, 26], [17, 29], [24, 30], [30, 32]]:
			await put("burrsheep", {"a": "", "x": l[0], "y": l[1], "add": "burrs", "need": "wool_quest"})

func ring(a: Actor) -> void:
	pl.p = a.p + Vector2(0, 24)
	await wait(12)
	w.toll(pl.p - Vector2(0, 4), 76.0)
	await wait(60)

func ways() -> String:
	return "".join(all("scarecrow").map(func(a): return a.an))

func play() -> void:
	Game.s.act = 2
	m.start_map("harrowdown")
	await wait(3)
	await place()
	var s := all("scarecrow")
	ok(s.size() == 4 and ways() == "ldlr", "four scarecrows as the map says: " + ways())
	await ring(s[0])
	ok(ways() == "udlr", "a ring turns only the one beside her: " + ways())
	await pic("crow1")
	w.strike(s[0].body(), Actor.Hit.new("clapper", 1, Vector2.UP, 0, pl))
	w.toll(s[0].p, 30)
	await wait(60)
	ok(ways() == "rdlr", "blow and ring together count once: " + ways())
	pl.p = s[0].p + Vector2(0, 14)
	await wait(4)
	pl.face = Vector2.UP
	await press("a")
	await wait(20)
	ok(m.talk.busy, "he is read like a sign")
	while m.talk.busy: await press("a")
	m.start_map("saltry_road")
	await wait(3)
	m.start_map("harrowdown")
	await wait(3)
	await place()
	s = all("scarecrow")
	ok(ways() == "rdlr", "they stand as she left them: " + ways())
	await ring(s[0])
	for i in 2: await ring(s[1])
	for i in 2: await ring(s[2])
	ok(not Game.flag("scarecrow_done"), "three of four are not enough: " + ways())
	await ring(s[3])
	pl.p = Vector2(25 * 16 + 8, 20 * 16)
	await wait(12)
	await pic("before")
	s[3].quarter()
	await wait(24 + 30)
	ok(Game.flag("scarecrow_done") and ways() == "durl", "all four look at the crow: " + ways())
	await pic("flies")
	await wait(20)
	ok(["vane_turn", "straw", "crow", "crow_wing"].all(func(n): return Snd.last.has(n)), "post, straw, the crow and its wings are heard: %s" % [Snd.last])
	ok(all("chest").any(func(a): return a.e.get("id") == "shard_3"), "the chest with the shard is there")
	ok(not w.acts.any(func(a): return a.sheet == "crow" and a is not Props.Flight and not a.gone), "the crow has left the post")
	await wait(240)
	ok(not w.acts.any(func(a): return a.sheet == "crow" and not a.gone), "the crow is gone")
	await ring(s[1])
	ok(ways() == "durl", "then none turns any more")
	var b := all("burrsheep")
	await ring(b[0])
	ok(not b[0].free and int(Game.s.bag.get("burrs", 0)) == 0, "without the quest it only shakes its head")
	Game.put("wool_quest")
	pl.p = b[0].p + Vector2(0, 30)
	await wait(12)
	w.toll(pl.p, 76.0)
	await wait(34)
	await pic("burrs")
	await wait(90)
	ok(b[0].free and int(Game.s.bag.get("burrs", 0)) == 1, "the burrs come off, one is counted")
	await ring(b[0])
	ok(int(Game.s.bag.get("burrs", 0)) == 1, "each sheep counts once")
	for i in range(1, 5):
		if not b[i].free: await ring(b[i])
	ok(Game.when("burrs=5"), "five sheep: %d" % Game.s.bag.burrs)
	m.start_map("saltry_road")
	await wait(3)
	m.start_map("harrowdown")
	await wait(3)
	await place()
	ok(all("burrsheep").all(func(a): return a.free) and ways() == "durl", "all as she left it when she comes back")
	await pic("after")
