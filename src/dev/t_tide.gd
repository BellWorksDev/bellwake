extends Bot
## The tide flip, tiles in motion, and the clapper's three swings in the open. Args after the name: a folder for pictures.

func play() -> void:
	var a := OS.get_cmdline_user_args()
	var dir := a[2] if a.size() > 2 else ""
	Game.fresh(9)
	m.start_map("test")
	var flat := Vector2(33 * 16 + 8, 12 * 16 + 8)
	var raft := Vector2(35 * 16 + 8, 12 * 16 + 8)
	w.tide(false)
	ok(w.over(flat) == 0 and w.over(raft) != 0, "low tide: flat walkable, raft cell a hole (%d %d)" % [w.over(flat), w.over(raft)])
	ok(await goto(Vector2i(33, 12)), "walks onto the flat")
	if dir: await shot(dir + "/low.png")
	var hp: int = Game.s.hp
	w.tide(true)
	ok(w.over(flat) != 0 and w.over(raft) == 0, "high tide: flat under water, raft a bridge (%d %d)" % [w.over(flat), w.over(raft)])
	await wait(80)
	ok(pl.st == "walk" and w.over(pl.p) == 0 and Game.s.hp >= hp - 2, "the tide takes her and she comes back at %s, health %d" % [pl.p, Game.s.hp])
	if dir: await shot(dir + "/high.png")
	ok(await goto(Vector2i(35, 12)), "walks out on the raft")
	for i in 4:
		if dir: await shot(dir + "/anim%d.png" % i)
		await wait(10)
	ok(await goto(Vector2i(16, 8)), "goes into the open")
	for d: String in ["right", "up", "left", "down"]:
		await walk(d, 3)
		await wait(30)
		for k in 3:
			Ctl.scr.a = true
			await wait(2)
			Ctl.scr.a = false
			await wait(4)
			ok(pl.st == "swing" and pl.combo == k + 1, "swing %d %s: %s %d" % [k + 1, d, pl.st, pl.combo])
			if dir: await shot(dir + "/sw_%s%d.png" % [d, k + 1])
			await wait(8)
		await wait(40)
