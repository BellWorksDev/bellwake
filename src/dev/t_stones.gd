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
	await posts()
	await sea()

func knock(c: Vector2i) -> bool:
	## she walks below the cell (in the room) and strikes it with the clapper herself
	var r := w.room.rect.position
	if not await goto(r + c + Vector2i(0, 1)): return false
	await press("up", 3)
	await press("a")
	await wait(12)
	return true

func posts() -> void:
	await room("rootbell", "heart", Vector2i(9, 18), ["burdock_rest", "rootbell_done"])
	Game.s.clapper = maxi(1, int(Game.s.clapper))
	pl.inv = 1 << 30
	var post: Actor = null
	for a in w.acts:
		if a is Props.Post and Vector2i(a.p / 16) == w.room.rect.position + Vector2i(3, 8): post = a
	ok(post != null, "post: it stands in the heart")
	if not post: return
	var moved := [false]
	var see := func() -> void: moved[0] = moved[0] or post.shiver > 0
	m.ticked.connect(see)
	ok(await knock(Vector2i(3, 8)), "post: she gets to it")
	ok(moved[0], "post: her clapper knocks on it")
	await wait(20)
	ok(post.shiver == 0 and post.pic.x == 0 and not post.gone, "post: and it stands still again")
	moved[0] = false
	w.strike(Rect2(post.p - Vector2(8, 12), Vector2(16, 16)), Actor.Hit.new("line", 0, Vector2.UP))
	await wait(2)
	ok(moved[0], "post: the tip of a line makes it shiver")
	await wait(20)
	moved[0] = false
	w.strike(Rect2(post.p - Vector2(8, 12), Vector2(16, 16)), Actor.Hit.new("burst", 6, Vector2.UP))
	await wait(2)
	ok(not moved[0] and not post.gone, "post: a burst does nothing to it")
	m.ticked.disconnect(see)

func sea() -> void:
	# the first room with the clapper: one stone, a gate that stays open
	var first := ""
	await fresh()
	m.start_map("sea_cave")
	for x: Maps.Room in w.map.rooms:
		for e in x.ents:
			if e.get("set", "") == "@first": first = x.name
	await room("sea_cave", first, Vector2i(12, 7))
	Game.s.clapper = maxi(1, int(Game.s.clapper))
	pl.inv = 1 << 30
	ok(not gate_open() and stones().size() == 1, "sea first: one stone, gate shut")
	ok(await knock(Vector2i(12, 6)), "sea first: she gets to the stone")
	ok(await until(gate_open, 60), "sea first: her blow opens the gate")
	# two stones and 180 ticks
	await room("sea_cave", "walls", Vector2i(9, 4))
	Game.s.clapper = maxi(1, int(Game.s.clapper))
	pl.inv = 1 << 30
	ok(stones().size() == 2 and not gate_open(), "sea pair: two stones, gate shut")
	await knock(Vector2i(3, 3))
	ok(stones().any(func(a: Actor) -> bool: return a.on), "sea pair: the first is lit")
	var shut := true
	for i in 240:
		await wait(1)
		shut = shut and not gate_open()
	ok(shut and not stones().any(func(a: Actor) -> bool: return a.on), "sea pair: alone it goes out, the gate stays shut")
	await knock(Vector2i(3, 3))
	var t0: int = w.t
	await knock(Vector2i(16, 3))
	ok(await until(gate_open, 20), "sea pair: walked from one to the other in time")
	print("    the way took ", w.t - t0, " of 180 ticks")
	await wait(260)
	ok(gate_open(), "sea pair: the gate stays open")
	# the stone and the two Murmurs
	await room("sea_cave", "deep", Vector2i(8, 8))
	pl.inv = 1 << 30
	var foes: Array[Actor] = []
	for a in w.acts:
		if a.e.get("k", "") == "foe" and a.room == w.room: foes.append(a)
	ok(foes.size() == 2 and stones().size() == 1, "sea deep: two Murmurs, one stone")
	if stones().size(): blow(stones()[0])
	await wait(40)
	ok(stones()[0].on and not gate_open(), "sea deep: the stone alone does not open it")
	for k in foes.size():
		for i in 40:
			if not is_instance_valid(foes[k]) or foes[k].gone: break
			foes[k].on_hit(Actor.Hit.new("clapper", 99, Vector2.UP))
			await wait(10)
		await wait(60)
		ok(gate_open() == (k == 1), "sea deep: %d beaten, gate %s" % [k + 1, "open" if gate_open() else "shut"])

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
