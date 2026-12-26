extends Bot
## Chests, things lying free and gates: the test ground, the toy boat of the Sea Cave, shard 3 of Harrowdown.
## Run: python tools/g.py [--headless] --time 100 -- test t_chest [FOLDER for pictures]

func pic(n: String) -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 2: await shot(a[2] + "/" + n + ".png")

func one(k: String, i := "") -> Actor:
	for a in w.acts:
		if a.e.get("k") == k and not a.gone and (i == "" or a.e.get("id") == i): return a
	return null

func below(a: Actor, d := 10) -> void:
	pl.p = a.p + Vector2(0, d)
	pl.face = Vector2.UP
	await wait(3)

func read() -> void:                              # to the end of whatever is being said
	await wait(10)
	for i in 60:
		if not m.talk.busy: return
		await press("a")
		await wait(12)

func play() -> void:
	await fresh()
	m.start_map("dev_map")
	await wait(5)
	ok(one("chest") == null, "the chest waits for the foe")
	var g := one("gate", "lever_gate")
	ok(g and g.solid and g.an == "shut", "gate shut and solid")
	ok(not g.free_at(g.p) or w.blocked(Rect2(g.p.x - 4, g.p.y - 6, 8, 6), pl), "the shut gate stops her")
	var f := one("foe")
	if f: f.gone = true
	await wait(5)
	var c := one("chest")
	ok(c != null, "chest there when the foe is gone")
	if c:
		var b: int = Game.s.brass
		pl.p = c.p + Vector2(-14, 0); pl.face = Vector2.RIGHT
		await wait(2)
		ok(not c.can_use(), "not from the side")
		await below(c)
		await pic("chest_shut")
		await press("a")
		await wait(12)
		await pic("chest_open")
		await read()
		ok(c.an == "open" and Game.s.brass == b + 20, "20 brass out of it (%d)" % (Game.s.brass - b))
		await press("a")
		await wait(12)
		ok(not m.talk.busy and Game.s.brass == b + 20, "only once")
	var l := one("lever")
	l.use()
	await wait(4)
	await pic("gate_open")
	ok(g.opened and not g.solid and g.an == "way", "lever opens the gate")
	ok(not w.blocked(Rect2(g.p.x - 4, g.p.y - 6, 8, 6), pl), "she can walk through")
	l.use()
	await wait(4)
	ok(not g.solid, "keep=1: stays open")
	m.start_map("dev_map")
	await wait(5)
	g = one("gate", "lever_gate")
	ok(g and not g.solid and g.an == "way", "still open after coming back")
	c = one("chest")
	ok(c and c.an == "open", "chest still open after coming back")
	m.start_map("sea_cave")
	await read()                                  # the cave opens with a scene
	for r in w.map.rooms:
		for en in r.ents:
			if en.get("id") == "toy_boat":
				pl.p = Vector2(en.x * 16 + 8, en.y * 16 + 60)
	await wait(5)
	var t := one("take", "toy_boat")
	ok(t != null, "toy boat there")
	if t:
		t.on_hit(Actor.Hit.new("line", 1, Vector2.UP))
		await wait(30)
		await pic("boat")
		await read()
		ok("boat" in Game.s.keeps and one("take", "toy_boat") == null, "the line fetches it, it is a keepsake")
	Game.put("scarecrow_done")
	m.start_map("harrowdown")
	await wait(5)
	c = one("chest", "shard_3")
	ok(c != null, "shard chest of Harrowdown")
	if c:
		await below(c, 12)
		await pic("big_shut")
		await press("a")
		await wait(50)
		await pic("big_open")
		await read()
		ok(Game.flag("shard_3") and c.an == "open", "chime shard 3")
