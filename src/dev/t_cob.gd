extends Bot
## Cob: out and back on B, crab holes, levers, fetching, the camera. Run: python tools/g.py [--headless] --time 120 -- test t_cob [FOLDER]

func pic(n: String) -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 2: await shot(a[2] + "/" + n + ".png")

func one(k: String, i := "") -> Actor:
	for a in w.acts:
		if a.e.get("k") == k and not a.gone and (i == "" or a.e.get("id") == i): return a
	return null

func read() -> void:
	await wait(10)
	for i in 60:
		if not m.talk.busy: return
		await press("a")
		await wait(12)

func put(c: Cob, a: Actor, d: Vector2) -> void:         # Cob beside a thing, looking at it
	c.p = a.p + d
	c.face = -d.normalized()
	await wait(2)

func play() -> void:
	await fresh()
	m.start_map("bellfield_caves", "c3_a")
	await wait(20)
	var a := one("crabhole", "c3_a")
	ok(a != null, "the hole is there")
	if not a: return
	pl.p = a.p + Vector2(0, 14); pl.face = Vector2.UP
	await wait(3)
	await press("b")
	await wait(3)
	ok(w.cob == null and pl.st == "walk", "without him B does nothing")
	await press("a")
	await wait(10)
	ok(m.talk.busy, "without him the hole has its line")
	await read()
	await wait(20)
	Game.gain("item", "cob")
	await wait(5)
	pl.face = Vector2.DOWN
	await press("b")
	await wait(25)
	ok(w.cob != null and pl.st == "cob", "B sets him down, she waits")
	if not w.cob: return
	var c := w.cob
	ok(c.st == "walk", "he stands")
	await pic("out")
	await press("b")
	await wait(5)
	ok(w.cob == null and pl.st == "walk", "B calls him back")
	pl.p = a.p + Vector2(0, 14); pl.face = Vector2.UP
	await wait(3)
	await press("a")
	await wait(100)
	c = w.cob
	var b := one("crabhole", "c3_b")
	ok(c != null and b and c.p.distance_to(b.p) < 14 and c.visible, "A at the hole sends him through")
	if not c: return
	await pic("through")
	ok(w.cam.distance_to(w.aim()) < 2, "the camera has followed him")
	var l := one("lever")
	ok(l != null, "the lever is there")
	if l:
		for d: Vector2 in [Vector2(0, 12), Vector2(12, 0), Vector2(-12, 0)]:
			if c.free_at(l.p + d):
				await put(c, l, d)
				break
		await press("a")
		await wait(20)
		ok(l.on, "he works the lever")
		var g := one("gate", "c3_gate")
		ok(g and not g.solid, "the gate is open")
		await pic("lever")
	var t := one("take")
	ok(t != null, "the brass is there")
	if t:
		var had: int = Game.s.brass
		c.p = t.p
		await wait(20)
		ok(Game.s.brass == had + 5, "he fetches the brass")
	ok(w.cob == c, "and stays out")
	c.on_hit(Actor.Hit.new("foe", 2, Vector2.RIGHT, 1.0, null))
	ok(c.st == "hide", "a hit: he hides")
	await wait(70)
	ok(c.st == "walk", "and comes out again")
	c.visible = false
	pl.hold(true)
	ok(c.visible, "a scene catches him in a blink: he is seen")
	var was := c.st
	c.st = "hole"; c.visible = false
	pl.hold(true)
	ok(not c.visible, "inside a hole he stays hidden")
	c.st = was; c.visible = true
	pl.hold(false); pl.to("cob")
	pl.on_hit(Actor.Hit.new("foe", 2, Vector2.RIGHT, 1.0, null))
	await wait(30)
	ok(w.cob == null and pl.st == "walk", "she is hit: he is back")
