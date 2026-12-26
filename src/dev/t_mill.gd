extends Bot
## Millbrook walked through with the pad: the lever, the drained pond, the dinner bell, the orchard and its chest, the doors.
## Run: python tools/g.py [--headless] -- test t_mill [FOLDER for pictures]

func pic(n: String) -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 2: await shot(a[2] + "/" + n + ".png")

func use(c: Vector2i, f: Vector2, what: String) -> void:      # walks to a cell, looks that way, presses A
	ok(await goto(c), "%s: way to %s" % [what, c])
	pl.face = f
	await press("a")
	await wait(20)

func talk() -> void:
	for i in 60:
		if not m.talk.busy: return
		await press("a")
		await wait(14)

func play() -> void:
	Game.s.act = 3
	m.start_map("millbrook")
	await wait(5)
	pl.p = Vector2(37 * 16 + 8, 23 * 16 + 12)
	for a in w.acts:
		if a.e.get("k") == "foe": a.remove()
	await wait(3)
	ok(not way(Vector2i(35, 11)), "the orchard has no dry way as long as the pond is full")
	await use(Vector2i(20, 10), Vector2.UP, "Corin")
	ok(m.talk.busy, "Corin talks")
	await talk()
	await use(Vector2i(24, 15), Vector2.UP, "lever")
	await until(func(): return Game.flag("mill_pond"), 60)
	ok(Game.flag("mill_pond"), "the lever is down")
	await wait(200)
	await use(Vector2i(26, 10), Vector2.UP, "bell")
	ok(m.talk.busy, "the bell lies in the mud")
	await pic("mill_bell")
	await talk()
	ok(Game.flag("mill_bell"), "she has the bell")
	var b := int(Game.s.brass)
	await use(Vector2i(35, 11), Vector2.UP, "orchard chest")
	await wait(120)
	await talk()
	ok(int(Game.s.brass) == b + 50, "50 brass from the orchard: %d" % (int(Game.s.brass) - b))
	await use(Vector2i(20, 10), Vector2.UP, "Corin again")
	await talk()
	ok(Game.flag("mill_bell_back"), "the bell is back at the mill")
	await use(Vector2i(28, 18), Vector2.RIGHT, "dinner bell")
	ok(m.talk.busy, "the dinner bell can be read")
	await talk()
	await use(Vector2i(26, 19), Vector2.UP, "Berta")
	ok(m.talk.busy, "Berta talks")
	await talk()
	await use(Vector2i(24, 15), Vector2.UP, "lever again")
	await wait(260)
	ok(not Game.flag("mill_pond"), "the pond is full again")
	for c in [Vector2i(31, 30), Vector2i(4, 29)]:
		ok(open(c) and not way(c), "not reachable yet: %s" % c)
	ok(await goto(Vector2i(14, 1)), "way to the north door")
	await press("up", 30)
	ok(await until(func(): return w.map.id == "bellfield", 200), "the north door leads to Bellfield")
	await wait(60)
	await pic("mill_north")
