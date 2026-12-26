extends "res://src/dev/t_road.gd"
## Moorfoot: the way in and out, the posts (measured), the gorge in every act, three scenes, the gale pass, the rain on the Old Road.
## Run: python tools/g.py [--headless] --time 200 -- test t_moor [FOLDER]      (a folder only in a window)

const REACH := 6                      # cells the plain Moorline reaches

func cell() -> Vector2i: return Vector2i((pl.p - Vector2(0, 4)) / 16)

func talk_out() -> void:
	## presses through a scene until she is free again
	for i in 200:
		if not m.talk.busy: return
		await press("a")
		await wait(12)

func look(n: String, act: int, c: Vector2i, flags := []) -> void:
	await begin("moorfoot", ["ravine_seen", "bridge_creaked"] + flags, act)
	at(c)
	await wait(40)
	await pic(n)

func edge(from: String, c: Vector2i, key: String, to: String, act: int) -> void:
	await begin(from, ["ravine_seen"], act)
	at(c)
	await wait(5)
	Ctl.scr[key] = true
	var got := await until(func() -> bool: return w.map.id == to, 400)
	_stop()
	ok(got, "%s leads to %s" % [from, to])
	await wait(60)
	ok(open(cell()), "and she stands free there, at %s" % cell())

func play() -> void:
	await edge("thornwick", Vector2i(28, 2), "up", "moorfoot", 4)
	await edge("moorfoot", Vector2i(28, 33), "down", "thornwick", 4)
	# ---- the posts: from where can she be pulled to each, and is there floor to land on?
	await begin("moorfoot", ["ravine_seen"], 5)
	for en in w.map.rooms[0].ents:
		if en.k != "post": continue
		var c := Vector2i(en.x, en.y)
		var from := []
		for d: Vector2i in [Vector2i.DOWN, Vector2i.UP, Vector2i.LEFT, Vector2i.RIGHT]:
			if not open(c + d): continue
			var gap := false
			for k in range(2, REACH + 1):
				var q := c + d * k
				if not w.grid.inside(q.x, q.y) or w.grid.wall(q.x, q.y): break
				if w.over(Vector2(q * 16) + Vector2(8, 9)) != 0: gap = true
				elif gap and open(q):
					from.append("%s in %d" % [q, k])
					break
		ok(from.size() > 0, "post %s over a gap from %s" % [c, from])
	# ---- the scene at the gorge
	await begin("moorfoot", [], 4)
	at(Vector2i(28, 28))
	await wait(5)
	Ctl.scr.up = true
	var got := await until(func() -> bool: return m.talk.busy, 300)
	_stop()
	ok(got, "moor_ravine starts on the way north")
	await wait(90)
	await pic("a04_ravine")
	await talk_out()
	ok(Game.flag("ravine_seen") and not m.talk.busy, "and ends")
	await wait(60)
	ok(not m.talk.busy, "and does not start again")
	# ---- the states
	await look("a04_arrow", 4, Vector2i(21, 13))
	await look("a07_mill", 7, Vector2i(5, 11), ["galeworks_done"])
	await look("a10_span", 10, Vector2i(30, 25), ["galewick_grey"])
	await look("a10_mill", 10, Vector2i(5, 11), ["galewick_grey"])
	await look("a14_span", 14, Vector2i(31, 25))
	await look("a16_span", 16, Vector2i(31, 25))
	await look("a20_span", 20, Vector2i(31, 25))
	# ---- the new bridge
	ok(await goto(Vector2i(31, 17)), "act 20: she walks over the new bridge")
	await begin("moorfoot", ["ravine_seen"], 14)
	at(Vector2i(31, 25))
	await wait(5)
	Ctl.scr.up = true
	got = await until(func() -> bool: return m.talk.busy, 300)
	_stop()
	ok(got, "bridge_creak starts at %s" % cell())
	await wait(60)
	await pic("a14_creak")
	await talk_out()
	ok(Game.flag("bridge_creaked"), "and ends")
	ok(await goto(Vector2i(31, 17)), "act 14: she walks on to the north side")
	await begin("moorfoot", ["ravine_seen"], 13)
	at(Vector2i(31, 25))
	await wait(5)
	ok(not way(Vector2i(31, 17)), "act 13: no way over on foot")
	# ---- the gale pass
	await begin("moorfoot", ["ravine_seen"], 9)
	pl.inv = 9999                     # the foes of the moor would knock her aside
	at(Vector2i(17, 6))
	await wait(5)
	for i in 3:
		Ctl.scr.up = true
		got = await until(func() -> bool: return m.talk.busy, 300)
		_stop()
		var seen := cell()
		await wait(30)
		if i == 0: await pic("a09_gale")
		await talk_out()
		await wait(60)
		ok(got and not m.talk.busy and cell() == Vector2i(17, 5), "gale %d: blown back from %s to %s, then quiet" % [i + 1, seen, cell()])
	await begin("moorfoot", ["ravine_seen"], 9)
	Game.s.gear.append("boots")
	at(Vector2i(17, 6))
	await wait(5)
	Ctl.scr.up = true
	await wait(200)
	_stop()
	ok(not m.talk.busy and cell().y < 2, "with the boots she walks in, to %s" % cell())
	# ---- the rain on the Old Road
	for act: int in [13, 14, 15]:
		await begin("old_road", ["road_pass"], act)
		await wait(20)
		ok(w.rain.on == (act == 14), "old_road act %d: rain %s" % [act, w.rain.on])
