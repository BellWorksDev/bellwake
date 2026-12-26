extends Bot
## The tide flip, tiles in motion, and the clapper's three swings in the open. Args after the name: a folder for pictures.

func play() -> void:
	var a := OS.get_cmdline_user_args()
	var dir := a[2] if a.size() > 2 else ""
	fresh()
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

	# the tide stone on the pier of Saltry
	fresh()
	ok(Game.s.tide, "a new game begins with the sea at the high mark")
	m.start_map("saltry")
	pl.p = Vector2(17 * 16 + 8, 20 * 16 + 10)
	await wait(60)
	var st: Props.Tidestone
	for x in w.acts:
		if x is Props.Tidestone: st = x
	ok(st != null and st.an == "high" and st.solid, "the tide stone stands there and shows high water")
	if not st: return
	st.on_toll(pl.p)
	await wait(70)
	ok(Game.s.tide and st.an == "high", "without the fork the sea does not move")
	Game.put("tidefork_found")
	Game.s.act = 7
	if dir: await shot(dir + "/stone_high.png")
	await walk("left", 4)
	await press("a", 2)
	ok(pl.st == "ring" and not m.talk.busy, "A at the stone strikes the fork and does not read (%s)" % pl.st)
	await wait(60)
	ok(not Game.s.tide and st.an == "low", "that turns it: low water, stone %s" % st.an)
	if dir: await shot(dir + "/stone_low.png")
	st.on_toll(pl.p)
	ok(st.busy < Props.Tidestone.REST - 2, "it does not hear a second one at once (%d)" % st.busy)
	await wait(Props.Tidestone.REST)
	ok(st.busy == 0 and not Game.s.tide, "it has turned once only")
	pl.p = st.p + Vector2(44, 0)
	await walk("right", 3)
	await wait(10)
	await press("a", 70)
	await wait(70)
	ok(Game.s.tide and st.an == "high", "a Toll of hers from two steps away turns it back (%s, busy %d)" % [pl.st, st.busy])
	w.tide(false)
	await wait(2)
	ok(st.an == "low", "it follows when something else turns the tide")
	# the A that ends the scene must not strike the stone she stands at
	w.tide(true)
	await wait(4)
	m.talk.play_scene("tide_first")
	var k := 0
	while m.talk.busy and k < 600:
		await press("a", 2)
		await wait(6)
		k += 1
	ok(not m.talk.busy and not Game.s.tide, "tide_first ends with low water")
	ok(w.near(pl.p + pl.face * 8 - Vector2(0, 3), pl) == st, "and she stands before the stone")
	await press("a", 2)
	await wait(70)
	ok(not Game.s.tide and st.an == "low", "one A too many does not turn the sea back (%s)" % st.an)
