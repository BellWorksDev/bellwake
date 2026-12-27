extends Bot
## The Strand walked with the pad: from Saltry and back at both tides, the way to the wreck and the reef, Cob's hole with lever and gate, the posts.
## 2026-12-26: the two checks of the ledge fail and are right to: rock (rows 4 to 6) stands between the posts 70,8 and 70,3, and the line
## flies over gaps, never through rock. The map has to change (world knows).
## Run: python tools/g.py [--headless] --size 480x320 --time 150 -- test t_strand [FOLDER for pictures]

func pic(n: String) -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 2: await shot(a[2] + "/" + n + ".png")

func one(k: String, i := "") -> Actor:
	for a in w.acts:
		if a.e.get("k") == k and not a.gone and (i == "" or a.e.get("id") == i): return a
	return null

func read() -> void:
	await wait(20)
	for i in 80:
		if not m.talk.busy and pl.st != "hold": return
		await press("a")
		await wait(12)

func enter(id: String, at: String, act: int, high: bool) -> void:
	fresh()
	for f: String in ["started", "strand_seen", "ravine_seen", "bridge_creaked"]: Game.s.flags[f] = 1
	Game.s.items = ["cob", "moorline"]
	Game.s.item = "cob"
	Game.s.act = act
	Game.s.tide = high
	m.start_map(id, at)
	await wait(10)
	await read()
	pl.inv = 1 << 30
	for a in w.acts: if a is Foes.Foe: a.gone = true

func play() -> void:
	for t: Array in [[3, true], [9, true], [9, false]]:
		var n := "act %d %s" % [t[0], "high" if t[1] else "low"]
		await enter("saltry", "", t[0], t[1])
		pl.p = Vector2(36 * 16 + 8, 21 * 16 + 12)
		await walk("right", 90)
		await until(func() -> bool: return w.map.id == "strand" and m.hold == 0, 120)
		ok(w.map.id == "strand", n + ": from Saltry onto the Strand")
		await read()
		await walk("left", 90)
		await until(func() -> bool: return w.map.id == "saltry" and m.hold == 0, 120)
		ok(w.map.id == "saltry", n + ": and back")
		await enter("strand", "", t[0], t[1])
		for g: Array in [["the wreck", Vector2i(55, 27), not t[1]], ["the skerry", Vector2i(35, 32), not t[1]], ["the reef chest", Vector2i(50, 32), false], ["the crab course", Vector2i(28, 20), not t[1]], ["the beacon", Vector2i(72, 13), true], ["the ledge", Vector2i(73, 3), false], ["behind the gate", Vector2i(37, 5), false]]:
			ok((way(g[1]).size() > 0) == g[2], "%s: %s %s" % [n, g[0], "can be reached on foot" if g[2] else "cannot be reached on foot"])
		if not t[1]:
			ok(await goto(Vector2i(55, 27), 3000), n + ": she walks to the wreck")
			pl.inv = 0
			await wait(20)
			await pic("wreck")
	# out to the skerry, raise the sea, over the planks to the chest
	await enter("strand", "", 9, false)
	ok(await goto(Vector2i(35, 32), 3000), "she walks to the skerry")
	w.tide(true)
	await wait(120)
	ok(way(Vector2i(50, 32)).size() > 0, "at high tide the planks lead to the reef chest")
	ok(await goto(Vector2i(50, 32), 3000), "she walks there")
	await pic("reef")
	ok(way(Vector2i(35, 32)).size() > 0, "and can go back")
	# Cob
	await enter("strand", "", 9, false)
	var a := one("crabhole", "cubby_a")
	pl.p = a.p + Vector2(0, 14)
	pl.face = Vector2.UP
	await wait(3)
	await press("a")
	await wait(110)
	var c: Cob = w.cob
	var b := one("crabhole", "cubby_b")
	ok(c != null and b != null and c.p.distance_to(b.p) < 14, "Cob goes through the hole")
	var l := one("lever")
	if c and l:
		await press("right", 14)
		await press("a")
		await wait(20)
		await pic("cob")
		ok(l.on, "walks to the lever and works it")
		var g := one("gate")
		ok(g != null and not g.solid, "the gate is open")
	await press("b")
	await wait(30)
	ok(await goto(Vector2i(37, 5)), "she walks in to the chest")
	await pic("cubby")
	# the posts
	await enter("strand", "", 9, false)
	Game.s.item = "moorline"
	for s: Array in [[Vector2i(70, 13), "up", 8], [Vector2i(70, 7), "up", 3], [Vector2i(70, 2), "down", 8]]:
		if s[1] == "down": pl.p = Vector2(70 * 16 + 8, 2 * 16 + 12)
		else: pl.p = Vector2(s[0] * 16) + Vector2(8, 12)
		pl.face = Vector2.UP if s[1] == "up" else Vector2.DOWN
		await wait(3)
		await press("b", 1)
		var flew := await until(func() -> bool: return pl.st == "zip", 40)
		await until(func() -> bool: return pl.st == "walk", 90)
		var e := Vector2i(((pl.p - Vector2(0, 4)) / 16.0).floor())
		print("post from %s %s: flew %s, stands at %s" % [s[0], s[1], flew, e])
		if s[0].y == 7: ok(flew and e.y == 4, "the line takes her up onto the ledge"); await pic("ledge")
		if s[0].y == 7: ok(way(Vector2i(73, 3)).size() > 0, "to the chest there")
