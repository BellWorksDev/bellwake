extends Bot
## Rootbell's glass bells (kind `switch`) on the real map: a blow, a combo, a charged swing with its Toll, a Toll alone, Cob, and leaving the room.
## Run: python tools/g.py [--headless] --size 480x320 --time 120 -- test t_ring [FOLDER for pictures, only in a window]

func pic(n: String) -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 2: await shot(a[2] + "/" + n + ".png")

func room(n: String) -> Maps.Room:
	for x: Maps.Room in w.map.rooms: if x.name == n: return x
	return null

func at(r: String, x: int, y: int) -> void:
	var g := room(r)
	pl.p = Vector2((g.rect.position + Vector2i(x, y)) * 16) + Vector2(8, 12)
	pl.to("walk")
	if w.room != g: w.enter(g, false)
	await wait(6)

func thing(k: String, v: String) -> Actor:
	for a in w.acts:
		if not a.gone and a.room == w.room and a.e.get(k, "") == v: return a
	return null

func begin() -> void:
	await fresh()
	Game.s.flags["started"] = 1
	Game.s.act = 2
	m.start_map("rootbell")
	await wait(10)
	pl.inv = 1 << 30

func play() -> void:
	await begin()
	await at("ring", 9, 6)
	pl.face = Vector2.UP
	var s := thing("set", "@ring")
	var g := thing("id", "ring_gate")
	ok(s != null and s is Props.Switch and s.an == "off" and not s.on, "the bell stands silent")
	ok(g != null and g.solid, "the roots are shut")
	if not s or not g: return
	await pic("ring_off")
	await press("a")
	await wait(6)
	await pic("ring_hit")
	await wait(30)
	ok(s.on and s.an == "on", "one blow: it rings, %s" % s.an)
	ok(not g.solid and g.opened, "and the roots open")
	await pic("ring_on")
	await press("a")
	await wait(40)
	ok(not s.on and s.an == "off", "the next blow silences it")
	await wait(200)
	ok(not g.solid, "but these roots stay open (keep)")
	# ---- one swing held to the full charge, whose Toll passes over the bell
	Ctl.scr.a = true
	await wait(70)
	ok(s.on, "a held swing turns it on by its blow")
	Ctl.scr.a = false
	await wait(70)
	ok(s.on, "its own Toll does not turn it off again")
	w.toll(pl.p, 76.0)
	await wait(50)
	ok(not s.on, "a later Toll does")
	# ---- leaving
	w.toll(pl.p, 76.0)
	await wait(50)
	ok(s.on, "on again")
	await at("porch", 9, 5)
	await wait(60)
	await at("ring", 9, 6)
	s = thing("set", "@ring")
	g = thing("id", "ring_gate")
	ok(s != null and not s.on and s.an == "off", "silent again when she comes back")
	ok(g != null and not g.solid, "the roots still open")
	# ---- one bell, two roots
	await at("twist", 9, 4)
	pl.face = Vector2.UP
	s = thing("set", "@twist")
	var b := thing("id", "twist_b")
	var c := thing("id", "twist_c")
	ok(s != null and b != null and c != null and not b.solid and c.solid, "twist: the right roots are open, the left shut")
	if not s or not b or not c: return
	await pic("twist_off")
	await press("a")
	await wait(60)
	ok(s.on and b.solid and not c.solid, "a blow swaps them")
	await pic("twist_on")
	await press("a")
	await wait(60)
	ok(not s.on and not b.solid and c.solid, "and back")
	# ---- three quick blows are three strokes
	for i in 3:
		await press("a")
		await wait(12)
	await wait(50)
	ok(s.on, "three quick blows count three times")
	# ---- Cob's blow and the Moorline's tip
	s.on_hit(Actor.Hit.new("line", 0, Vector2.UP, 0.0, pl))
	ok(not s.on, "the tip of the line works it")
	await wait(20)
	ok(not s.on_hit(Actor.Hit.new("body", 1, Vector2.UP)) and not s.on, "a foe that bumps into it does not")
	# ---- she stands in the opening while it shuts
	pl.p = c.p
	s.on_hit(Actor.Hit.new("line", 0, Vector2.UP, 0.0, pl))
	await wait(30)
	s.on_hit(Actor.Hit.new("line", 0, Vector2.UP, 0.0, pl))
	await wait(30)
	ok(not c.solid, "roots do not shut on her")
	await at("twist", 9, 4)
	await wait(20)
	ok(c.solid, "they shut when she has left them")
