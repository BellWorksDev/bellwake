extends Bot
## Sounding stones, their tunes and the posts.
## Run: python tools/g.py [--headless] --time 120 -- test t_stones [FOLDER for pictures]

func pic(n: String) -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 2: await shot(a[2] + "/" + n + ".png")

func hush() -> void:
	for i in 200:
		if not m.talk.busy: return
		await press("a")
		await wait(12)

func room(map: String, r: String, at: Vector2i, flags := []) -> void:
	await fresh()
	for f: String in flags: Game.s.flags[f] = 1
	m.start_map(map)
	await wait(5)
	for x: Maps.Room in w.map.rooms:
		if x.name == r or r == "": 
			pl.p = Vector2((x.rect.position + at) * 16) + Vector2(8, 13)
			w.enter(x, false)
			break
	await wait(30)
	await hush()

func stones() -> Array[Actor]:
	var o: Array[Actor] = []
	for a in w.acts:
		if a is Props.Sounding and not a.gone and a.room == w.room: o.append(a)
	return o

func tune() -> Props.Tune:
	for a in w.acts:
		if a is Props.Tune and not a.gone and a.room == w.room: return a
	return null

func blow(s: Actor) -> void: s.on_hit(Actor.Hit.new("clapper", 1, pl.p))

func play() -> void:
	# the cave of songsteel: two at the same time open the gate for good
	await room("songsteel_cave", "cave", Vector2i(10, 6))
	var s := stones()
	ok(s.size() == 2, "songsteel: two stones")
	if s.size() == 2:
		blow(s[0])
		await wait(5)
		ok(s[0].on and s[0].an == "lit", "songsteel: one is lit")
		await pic("cave_lit")
		await wait(215)
		ok(not s[0].on and s[0].an == "off", "songsteel: goes out by itself")
		w.toll(s[0].p + Vector2(0, 20), 76.0)
		await wait(40)
		ok(s[0].on, "songsteel: a Toll lights it")
		if not s[1].on: blow(s[1])
		await wait(30)
		ok(gate_open(), "songsteel: the gate opens")
		await wait(260)
		ok(gate_open(), "songsteel: the gate stays open")
		await pic("cave_open")
	# three stones in the second cave of the hill
	await room("bellfield_caves", "c2", Vector2i(10, 9))
	s = stones()
	ok(s.size() == 3, "c2: three stones")
	for i in s.size():
		ok(not gate_open(), "c2: shut with %d" % i)
		blow(s[i])
		await wait(40)
	ok(gate_open(), "c2: three open the gate")
	# five notes in the last cave
	await room("bellfield_caves", "c4", Vector2i(10, 10))
	s = stones()
	ok(s.size() == 5 and tune() != null, "c4: five stones and their tune")
	await ring(["1", "2", "3", "4", "5"], s, "c4")
	ok(gate_open(), "c4: the gate opens")
	# the hill: four tunes, one after the other
	await room("bellfield", "", Vector2i(20, 11), ["started", "bellfield_seen", "stones_heard"])
	for k: String in ["1 2 3", "4 1 2 3", "3 2 1 2 4", "3 4 1 2 3 4"]:
		var q := tune()
		ok(q != null and q.e.notes == k, "hill: the tune is " + k)
		if q == null or q.e.notes != k:
			print("     bag ", Game.s.bag, " flags ", Game.s.flags.keys(), " talk ", m.talk.busy, " tune ", q.e if q else {}, " nell ", pl.p, " ", pl.st)
			return
		pl.p = Vector2(20 * 16 + 8, 11 * 16 + 13)
		ok(await until(func() -> bool: return q.hum > 0, 300), "hill: they hum it to her")
		await wait(6)
		if k == "1 2 3": await pic("hill_hum")
		ok(await until(func() -> bool: return q.hum < 0, 400) and not q.low, "hill: then they listen")
		if k == "1 2 3":
			for x in stones():
				if x.n == 3: blow(x)
			await wait(5)
			ok(q.want == 0, "hill: a wrong stone does not count")
			ok(await until(func() -> bool: return q.hum > 0, 300), "hill: and they hum it again")
		await ring(Array(k.split(" ")), stones(), "hill " + k)
		await wait(30)
		await hush()
		await wait(60)
		await hush()
		ok(int(Game.s.bag.get("tunes", Game.s.flags.get("tunes", 0))) > 0, "hill: the hill counts it")
		if m.talk.busy: print("BAD   still talking")
	await pic("hill_done")

func gate_open() -> bool:
	for a in w.acts:
		if a.room == w.room and not a.gone and a.e.get("k", "") == "gate": return a.opened
	return false

func ring(notes: Array, s: Array[Actor], what: String) -> void:
	var q := tune()
	for x: String in notes:
		for a in s:
			if is_instance_valid(a) and str(a.n) == x: blow(a)
		await wait(24)
	await wait(50)
	ok(q == null or not is_instance_valid(q) or q.gone or q.on, what + ": rung back right")
