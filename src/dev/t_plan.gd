extends "res://src/dev/t_lock.gd"
## The map screen on select, in Rootbell: visited rooms, then the plan, then the needle; only where they were found; when it must not open;
## and the words for the two kinds of key.
## Run: python tools/g.py [--headless] --size 480x320 --time 200 -- test t_plan [FOLDER for pictures, only in a window]

func look() -> void:
	await press("select")
	await wait(8)

func away(a: String) -> void:
	await press(a)
	await wait(8)

func rooms(least: int) -> int:
	var c := 0
	for r in w.map.rooms: if m.plan.shown(r) >= least: c += 1
	return c

func count(a: String) -> int:
	return m.plan.marks.filter(func(q: Array) -> bool: return q[0] == a).size()

func said() -> String:
	## the letters now in the box, without the spaces
	return "".join(m.talk.box.g.map(func(q: Dictionary) -> String: return q.c)).replace(" ", "")

func words(want: String) -> void:
	## read on until the words are there
	want = want.replace(" ", "")
	for i in 6:
		if want in said(): break
		await press("a")
		await wait(60)
	ok(want in said(), "the box says: %s" % want)

func play() -> void:
	await begin()
	var h := m.hold
	await look()
	ok(m.plan.on and m.plan.visible and m.hold == h + 1, "select opens it and the world stands still")
	ok(rooms(1) == Game.s.seen.size() and rooms(1) < 14, "without the plan only visited rooms: %d" % rooms(1))
	ok(count("mark_chest") + count("mark_boss") == 0, "no chests, no boss")
	await pic("map_1")
	var p := pl.p
	await press("right", 20)
	ok(pl.p == p, "she does not walk meanwhile")
	for a: String in ["b", "a", "start", "select"]:
		if not m.plan.on: await look()
		await away(a)
		ok(not m.plan.on and not m.plan.visible and m.hold == h, "%s closes it" % a)
	await at("fern", 5, 3)
	pl.face = Vector2.UP
	await wait(2)
	await press("a")
	await wait(40)
	await press("select")
	ok(m.talk.busy and not m.plan.on, "not while something is said")
	await hush()
	ok(Game.here("founders_plan"), "the plan is hers")
	await look()
	ok(rooms(1) == 14 and rooms(2) < 14, "with the plan all 14 rooms, %d visited" % rooms(2))
	ok(count("mark_chest") + count("mark_boss") == 0, "the plan alone shows no chests")
	await pic("map_2")
	await away("b")
	await at("fern", 8, 3)
	pl.face = Vector2.UP
	await wait(2)
	await press("a")
	await wait(40)
	await words("small key")
	await pic("words_key")
	await hush()
	await chest("levers", "needle_chest", 17, 2)
	await look()
	var c := count("mark_chest")
	ok(c == 6, "the needle shows the 6 chests still shut: %d" % c)
	ok(count("mark_boss") > 0, "and the boss: %d" % count("mark_boss"))
	await pic("map_3")
	await away("select")
	await at("great", 9, 10)
	pl.p.x += 8
	pl.face = Vector2.UP
	await wait(2)
	await press("a")
	await wait(40)
	await words("great key")
	await pic("words_bosskey")
	await hush()
	await look()
	ok(count("mark_chest") == c - 1, "an opened chest is no longer marked")
	await pic("map_4")
	await away("b")
	Game.den = "elsewhere"
	await look()
	ok(rooms(1) < 14 and count("mark_chest") + count("mark_boss") == 0, "elsewhere neither plan nor needle counts")
	await away("b")
	Game.den = "rootbell"
	m.changing = true
	await press("select")
	ok(not m.plan.on, "not while the room changes")
	m.changing = false
	m.start_map("thornwick")
	await wait(30)
	await look()
	ok(m.plan.on, "it opens outdoors too")
	await pic("map_out")
	await away("b")
	ok(not m.plan.on and m.hold == 0, "and closes")
