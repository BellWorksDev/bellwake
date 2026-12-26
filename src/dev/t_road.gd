extends Bot
## The Old Road played: in from Bellfield and back, the Verger's question, the rockfall; and Rootbell's gates and its first ringing.
## Run: python tools/g.py [--headless] --size 480x320 --time 120 -- test t_road [FOLDER for pictures]

func pic(n: String) -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 2: await shot(a[2] + "/" + n + ".png")

func thing(id: String) -> Actor:
	for a in w.acts:
		if not a.gone and a.e.get("id", "") == id: return a
	return null

func at(c: Vector2i) -> void: pl.p = Vector2(c * 16) + Vector2(8, 12)

func begin(map: String, flags := [], act := 3) -> void:
	await fresh()
	for f: String in flags: Game.s.flags[f] = 1
	Game.s.act = act
	Game.s.tide = act < 7
	m.start_map(map)
	await wait(10)

func answer(k: int) -> void:
	## talks on; at the question takes answer k
	for i in 200:
		if not m.talk.busy: return
		if m.talk.box.opts.size() and m.talk.box.open_t > 0:
			for j in k: await press("down"); await wait(4)
			await wait(12)
		await press("a")
		await wait(12)

func play() -> void:
	# ---- the edge between Bellfield and the road, both ways
	await begin("bellfield", ["started"])
	at(Vector2i(62, 2))
	await wait(5)
	Ctl.scr.up = true
	var got := await until(func() -> bool: return w.map.id == "old_road", 400)
	Ctl.scr.up = false
	ok(got, "Bellfield's north edge leads to the Old Road")
	await wait(60)
	ok(not m.talk.busy and pl.p.y > 32 * 16 and absf(pl.p.x - 23 * 16) < 24, "she stands at its south end: %s" % (pl.p / 16))
	await pic("in")
	Ctl.scr.down = true
	got = await until(func() -> bool: return w.map.id == "bellfield", 400)
	Ctl.scr.down = false
	await wait(60)
	ok(got and pl.p.y < 5 * 16, "and back: %s" % (pl.p / 16))
	await pic("back")
	# ---- the checkpoint
	for act: int in [3, 7, 11]:
		await begin("old_road", ["started"], act)
		pl.inv = 1 << 30
		ok(await goto(Vector2i(23, 18)), "act %d: she walks up to the checkpoint" % act)
		ok(not way(Vector2i(23, 13)), "the barrier shuts the road, and there is no way round")
		var v := thing("verger_road") if thing("verger_road") else null
		if not v:
			for a in w.acts:
				if a.e.get("k", "") == "npc" and a.e.get("a", "") == "verger_road": v = a
		ok(v != null, "the Verger is there")
		for k in [0, 1, 2]:
			await goto(Vector2i(25, 18))
			await press("up", 3)
			await press("a")
			await wait(12)
			ok(m.talk.busy, "he speaks")
			await answer(k)
			ok((Game.s.flags.get("road_pass", 0) != 0) == (k == 2), "answer %d: pass %s" % [k + 1, Game.s.flags.get("road_pass", 0)])
			await wait(20)
		if act >= 10 and act < 14:       # the Murk stands in the gap: he lets her pass, the grey does not
			ok(not way(Vector2i(23, 12)), "he lets her pass, the Murk does not")
			continue
		ok(await goto(Vector2i(23, 12)), "saying nothing opens it: she walks through")
		if act == 3: await pic("open")
	# ---- the rockfall
	await begin("old_road", ["started"])
	pl.inv = 1 << 30
	at(Vector2i(33, 30))
	ok(not way(Vector2i(37, 30)), "the rocks shut the way to the quarry")
	w.strike(Rect2(Vector2(35 * 16, 30 * 16) - Vector2(8, 8), Vector2(32, 32)), Actor.Hit.new("burst", 6, Vector2.RIGHT))
	await wait(90)
	ok(Game.s.flags.get("quarry_open", 0) != 0, "a burst sets quarry_open")
	at(Vector2i(33, 30))
	ok(await goto(Vector2i(37, 30)), "and she walks through")
	await pic("rocks")
	# ---- Rootbell: its gates and the first ringing
	await begin("rootbell", ["started", "burdock_rest"], 2)
	pl.inv = 1 << 30
	for x: Maps.Room in w.map.rooms:
		var g := 0
		var c := Vector2i.ZERO
		for e in x.ents:
			if String(e.get("look", "")) == "root_gate:shut" or String(e.get("look", "")) == "hollow_root": g += 1; c = Vector2i(int(e.x), int(e.y))
		if not g: continue
		at(c + (Vector2i(0, 2) if c.y - x.rect.position.y < 8 else Vector2i(0, -2)))
		w.enter(x, false)
		await wait(6)
		var n := 0
		for a in w.acts:
			if not a.gone and a.e in x.ents and String(a.e.get("look", "")) in ["root_gate:shut", "hollow_root"]: n += 1
		ok(n == g, "room %s: %d of its %d gates and roots stand" % [x.name, n, g])
		await pic("room_" + x.name)
	await begin("rootbell", ["started", "burdock_rest"], 2)
	for x: Maps.Room in w.map.rooms:
		if x.name != "heart": continue
		at(x.rect.position + Vector2i(10, 17))
		w.enter(x, false)
	await wait(10)
	var b := thing("burdock_calm")
	ok(b != null and b.an == "rest", "Burdock rests")
	if not b: return
	await pic("heart")
	await wait(20)
	Ctl.scr.up = true
	await until(func() -> bool: return m.talk.busy, 300)
	Ctl.scr.up = false
	ok(m.talk.busy, "the ringing starts")
	var seen := {}
	var shots := 0
	for i in 4000:
		if not m.talk.busy: break
		if is_instance_valid(b): seen[b.an] = true
		if is_instance_valid(b) and b.an == "ring" and i % 6 == 0 and shots < 3: await pic("ring%d" % shots); shots += 1
		if i % 14 == 0: await press("a")
		else: await m.ticked
	ok(seen.has("ring") and seen.has("rest"), "he swings, then rests: %s" % [seen.keys()])
	ok(not m.talk.busy and Game.s.flags.get("rootbell_done", 0) != 0 and Game.s.act == 3, "it ends: act %d" % Game.s.act)
	await wait(30)
	await pic("after")
