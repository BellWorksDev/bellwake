extends "res://src/dev/t_cob.gd"
## Thornwick Deep: the ground that gives way, the way home, the cracked and the hollow wall, Cob's holes with lever and gate,
## the mushrooms at every stage of the story. Run: python tools/g.py [--headless] --time 200 -- test t_deep [FOLDER]

const STAGES := [["evening", 0, false], ["act 3", 3, true], ["act 10", 10, true], ["act 14", 14, true], ["act 16", 16, true]]
const SPOTS := [Vector2i(37, 18), Vector2i(28, 9), Vector2i(16, 14), Vector2i(9, 25), Vector2i(31, 32), Vector2i(9, 9)]

func begin(at := "start", act := 3, green := true, clapper := true) -> void:
	await fresh()
	if not clapper: Game.s.gear.erase("clapper")
	Game.s.act = act
	Game.put("deep_seen")
	if green: Game.put("rootbell_done")
	m.start_map("thornwick_deep", at)
	await wait(5)
	for a in w.acts.duplicate():
		if a is Foes.Foe: a.remove()
	await hush()

func hush() -> void:
	for i in 40:
		if not m.talk.busy: return
		await press("a")
		await wait(12)

func to(c: Vector2i) -> void:
	pl.p = Vector2(c * 16) + Vector2(8, 12)
	await wait(3)
	await hush()

func cell() -> Vector2i: return Vector2i((pl.p - Vector2(0, 4)) / 16)

func shut(c: Vector2i) -> bool: return w.blocked(Rect2(c * 16 + Vector2i(3, 6), Vector2(10, 7)), pl)

func drop(from: Vector2i, zone: Rect2i, mark: Vector2i, n: String) -> void:
	await begin()
	await to(from)
	ok(await goto(from), n + ": she stands before the grass at %s" % cell())
	var hp: int = Game.s.hp
	var c := Vector2i(-1, -1)
	for y in range(zone.position.y, zone.end.y):
		for x in range(zone.position.x, zone.end.x):
			if c.x < 0 and open(Vector2i(x, y)) and way(Vector2i(x, y)): c = Vector2i(x, y)
	ok(c.x > 0, n + ": the grass can be walked on at %s" % c)
	if c.x < 0: return
	await goto(c - Vector2i(0, 1), 300)
	for i in 40:
		if pl.st == "fall": break
		await press("down", 1)
	ok(pl.st == "fall", n + ": the ground gives way")
	await pic(n + "_falls")
	await until(func() -> bool: return cell() == mark and pl.st == "walk", 400)
	await wait(20)
	await hush()
	ok(cell() == mark and pl.st == "walk", n + ": she lands at %s" % cell())
	ok(Game.s.hp == hp, n + ": it does not hurt")
	ok(w.room != null and w.room.px().has_point(pl.p), n + ": the room is the right one")
	await pic(n + "_lands")
	for a in w.acts.duplicate():
		if a is Foes.Foe: a.remove()
	var home := await goto(Vector2i(56, 19), 6000)
	await hush()
	ok(home and cell() == Vector2i(56, 19), n + ": she walks home, now at %s" % cell())

func play() -> void:
	await drop(Vector2i(28, 13), Rect2i(26, 15, 4, 1), Vector2i(28, 22), "bog_a")
	await drop(Vector2i(17, 18), Rect2i(17, 20, 4, 1), Vector2i(21, 27), "bog_b")
	# the cracked hill, with the cave behind it
	await begin()
	await to(Vector2i(9, 25))
	var wall := one("crackwall")
	ok(wall != null and shut(Vector2i(9, 24)), "the cracked hill is shut")
	ok(way(Vector2i(9, 23)).is_empty(), "no way past it into the cave")
	await pic("hill_shut")
	w.strike(Rect2(9 * 16, 24 * 16, 16, 16), Actor.Hit.new("clapper", 1, Vector2.UP))
	await wait(30)
	ok(shut(Vector2i(9, 24)), "the clapper does not open it")
	w.strike(Rect2(9 * 16, 24 * 16, 16, 16), Actor.Hit.new("burst", 2, Vector2.UP))
	await wait(60)
	await hush()
	ok(not shut(Vector2i(9, 24)), "a blast opens it")
	await pic("hill_open")
	await press("up", 60)
	await until(func() -> bool: return w.map.id == "songsteel_cave" and pl.st == "walk" and not m.changing, 300)
	ok(w.map.id == "songsteel_cave", "she walks into the cave")
	await hush()
	await press("down", 60)
	await until(func() -> bool: return w.map.id == "thornwick_deep" and pl.st == "walk" and not m.changing, 300)
	ok(w.map.id == "thornwick_deep" and not shut(Vector2i(9, 24)), "and out again, the hill is still open")
	# the split trunk
	await begin()
	var h := Vector2i(18, 27)
	var side := Vector2i.ZERO
	for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
		if side == Vector2i.ZERO and open(h + d): side = d
	ok(shut(h) and side != Vector2i.ZERO, "the split trunk is shut, a free place beside it %s" % side)
	await to(h + side)
	await pic("trunk_shut")
	var hit := Actor.Hit.new("clapper", 1, Vector2(-side))
	hit.big = true
	w.strike(Rect2(h * 16, Vector2(16, 16)), hit)
	await wait(60)
	await hush()
	ok(not shut(h), "the third blow opens it")
	ok(open(h - side) and await goto(h - side), "she walks through to %s" % cell())
	await pic("trunk_open")
	# Cob, the lever and the gate
	await begin()
	Game.gain("item", "cob")
	var g := Vector2i(46, 4)
	ok(shut(g), "the gate at the ribbon is shut")
	var round_it := way(Vector2i(47, 3))
	var line := []
	var x := cell()
	while round_it and x != Vector2i(47, 3) and line.size() < 200:
		line.append(x)
		x = round_it[x]
	ok(line.is_empty(), "no other way to the ribbon, but: %s" % [line.slice(-24)])
	await to(Vector2i(53, 5))
	pl.face = Vector2.UP
	await pic("logs")
	var stood := pl.p
	await press("b")
	await until(func() -> bool: return w.cob != null and w.cob.st == "walk", 60)
	var c: Cob = w.cob
	ok(c != null, "Cob is out")
	if c:
		var other := one("crabhole", "deep_b")
		for i in 90:
			if c.p.distance_to(other.p) < 24 or w.cob == null: break
			await press("up", 4)
		await until(func() -> bool: return w.cob and w.cob.st == "walk", 120)
		ok(w.cob != null and c.p.distance_to(other.p) < 28, "he comes out by the lever, %s from %s" % [c.p, other.p])
		var l := one("lever")
		for i in 60:
			if w.cob == null or c.p.distance_to(l.p) < 15: break
			var v := l.p - c.p
			await press(("right" if v.x > 0 else "left") if absf(v.x) > absf(v.y) else ("down" if v.y > 0 else "up"), 3)
		await pic("lever")
		await press("a")
		await wait(40)
		ok(Game.flag("deep_latch"), "he pulls the lever")
		ok(not shut(g), "the gate opens")
		if w.cob: await press("b")
		await wait(60)
		ok(w.cob == null and pl.p.distance_to(stood) < 2, "he is back with her")
		await hush()
		ok(await goto(Vector2i(47, 3), 3000), "Nell walks to the ribbon, %s" % cell())
	# the mushrooms: which stand there, do they move, is every way still free
	for s in STAGES:
		await begin("start", s[1], s[2])
		var caps: Array[Actor] = []
		for a in w.acts:
			if str(a.e.get("a", "")).begins_with("singcap") and a.e.get("k") == "prop" and not a.gone and a.visible: caps.append(a)
		var want := "still" if s[1] >= 10 and s[1] < 14 or s[1] >= 16 else "sing"
		var right := 0
		for a in caps: right += int(a.e.get("anim") == want)
		ok(caps.size() == 22 and right == 22, "%s: %d mushrooms, %d of them %s" % [s[0], caps.size(), right, want])
		var lost := []
		for q: Vector2i in SPOTS: if way(q).is_empty(): lost.append(q)
		ok(lost.is_empty(), "%s: every fork can be reached, not: %s" % [s[0], lost])
		await to(Vector2i(37, 18))
		await wait(40)
		await pic("caps_" + str(s[1]))
		var near: Array = w.acts.filter(func(a): return a is Props.Singcap and a.visible and a.an == "sing" and a.p.distance_to(w.ear()) < 100)
		for n: String in ["singcap_high", "singcap_low"]:
			if not near.any(func(a): return a.e.a == n): continue
			Snd.last.clear()
			ok(await until(func(): return Snd.last.has(n), 160), "%s: %s sings" % [s[0], n])
	# the hollow logs: too small for her, not for Cob
	await begin("start", 3)
	Game.gain("item", "cob")
	pl.p = Vector2(53 * 16 + 8, 5 * 16 + 15)
	pl.face = Vector2.UP
	Ctl.scr["up"] = true
	await wait(40)
	Ctl.scr.erase("up")
	ok(pl.p.y >= 5 * 16 and pl.p.y < 5 * 16 + 8, "she stops before the log (%s)" % pl.p)
	await press("a")
	await wait(110)
	ok(w.cob != null and Vector2i(w.cob.p / 16) == Vector2i(56, 3) and w.cob.visible, "Cob goes in and comes out of the other")
	if not w.cob: return
	await pic("logs")
	Ctl.scr["down"] = true
	await wait(20)
	Ctl.scr.erase("down")
	ok(w.cob and w.cob.p.y > 4 * 16 or not w.cob, "and he can walk away from it (%s)" % (w.cob.p if w.cob else Vector2.ZERO))
	Ctl.scr["up"] = true
	await until(func(): return not w.cob or w.cob.st == "hole", 60)
	Ctl.scr.erase("up")
	await wait(80)
	ok(w.cob and Vector2i(w.cob.p / 16) == Vector2i(53, 4), "up again takes him back through (%s)" % (w.cob.p if w.cob else Vector2.ZERO))
