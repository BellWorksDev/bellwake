extends "res://src/dev/t_road.gd"
## The Murk on the Old Road, act by act: pictures at the stones, its text, and the road free at act 16. Run like t_road with a folder.

func look(act: int, c: Vector2i, n: String) -> void:
	begin("old_road", ["road_pass"], act)
	await wait(20)
	at(c)
	pl.inv = 0
	await wait(100)
	await pic(n)

func play() -> void:
	await look(7, Vector2i(20, 7), "a07_stone5")
	await look(9, Vector2i(21, 13), "a09_stone4")
	await look(10, Vector2i(23, 18), "a10_stone3")
	await look(16, Vector2i(20, 24), "a16_mid")
	await look(16, Vector2i(22, 28), "a16_south")
	await look(16, Vector2i(22, 10), "a16_north")
	# closed where it should be, open where it should be: ways from the south end
	for s: Array in [[5, 17, 1, true], [7, 17, 1, false], [7, 20, 7, true], [9, 17, 1, false], [9, 23, 12, true], [10, 23, 12, false],
			[10, 24, 18, true], [5, 37, 30, false], [14, 17, 1, true], [14, 37, 30, false], [16, 17, 1, true], [19, 17, 1, true], [16, 37, 30, true, "blast"], [10, 37, 30, true, "blast"]]:
		begin("old_road", ["road_pass", "lit_5"], s[0])
		await wait(20)
		if s.size() > 4:                                         # the rockfall is blown away first
			w.strike(Rect2(Vector2(35 * 16, 30 * 16) - Vector2(8, 8), Vector2(32, 32)), Actor.Hit.new("burst", 6, Vector2.RIGHT))
			await wait(90)
		at(Vector2i(22, 33))
		await wait(5)
		ok((way(Vector2i(s[1], s[2])).size() > 0) == s[3], "act %d: way to %d,%d %s" % [s[0], s[1], s[2], "open" if s[3] else "closed"])
	# the text, without the lantern; with it she walks in
	for s: Array in [[7, 17, 7, "one step into the grey"], [10, 24, 18, "one step into the grey"], [16, 15, 26, "only grey"]]:
		await look(s[0], Vector2i(s[1], s[2]), "text_%d_a" % s[0])
		m.talk.last.clear()
		await press("left" if s[0] == 16 else "up", 60)
		await wait(60)
		ok(" ".join(m.talk.last).contains(s[3]), "act %d: %s" % [s[0], m.talk.last])
		await pic("text_%d" % s[0])
		await answer(0)
	await look(16, Vector2i(15, 26), "in_a")
	Game.s.gear.append("lantern")
	await press("left", 60)
	ok(pl.p.x < 13 * 16, "with the lantern she walks in")
	await pic("in")
