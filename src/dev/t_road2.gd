extends "res://src/dev/t_road.gd"
## The Old Road's own pictures: the barrier that opens, the sleepers in their chairs, the cart track she walks over, the tea stall.
## Run: python tools/g.py [--headless] --size 480x320 --time 90 -- test t_road2 [FOLDER for pictures (window only)] [MAP]

var map := "old_road"

func seen(sheet: String) -> Array:
	var r := []
	for a in w.acts:
		if not a.gone and a.visible and a.sheet == sheet: r.append(a)
	return r

func stand(act: int, flags: Array, c: Vector2i) -> void:
	await begin(map, ["started"] + flags, act)
	pl.inv = 1 << 30
	at(c)
	await wait(30)

func play() -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 3: map = a[3]
	# ---- the barrier
	await stand(3, [], Vector2i(23, 17))
	var b := seen("barrier")
	ok(b.size() == 1 and b[0].an == "shut" and not way(Vector2i(23, 13)), "the barrier is shut and bars the road")
	await pic("shut")
	Game.put("road_pass")
	var ran := await until(func() -> bool: return b[0].an == "opening", 60)
	await wait(12)
	await pic("opening")
	var still := await until(func() -> bool: return b[0].an == "open", 90)
	ok(ran and still, "it swings open once and stays open")
	ok(await goto(Vector2i(24, 13)) and await goto(Vector2i(23, 17)), "she walks through and back, by both cells")
	await pic("open")
	await stand(14, [], Vector2i(23, 17))
	b = seen("barrier")
	ok(b.size() == 1 and b[0].an == "open" and way(Vector2i(23, 13)), "act 14 without a pass: it stands open at once")
	# ---- the cart track
	await stand(11, [], Vector2i(17, 22))
	var t := seen("cart_track")
	ok(t.size() == 1 and t[0].an == "glass" and t[0].z_index < 0, "act 11: the splinter glints in the rut, flat")
	await pic("glass")
	await walk("left", 30)
	await press("a")
	await until(func() -> bool: return m.talk.busy, 30)
	ok(m.talk.busy, "she can take it up")
	await answer(0)
	await wait(30)
	t = seen("cart_track")
	ok(Game.flag("road_shard") and t.size() == 1 and t[0].an == "idle", "then only the ruts are left: %s" % [t.map(func(x): return x.an)])
	ok(await goto(Vector2i(14, 22)) and await goto(Vector2i(15, 22)), "and she walks over them")
	await pic("ruts")
	# ---- the sleepers
	await stand(15, [], Vector2i(8, 5))
	var s := seen("deck_chair")
	var poses := s.map(func(x): return x.an)
	poses.sort()
	ok(poses == ["sleep_1", "sleep_2", "sleep_3", "sleep_4", "sleep_5", "sleep_6"], "six sleepers, one picture each: %s" % [poses])
	ok(seen("chair").is_empty() and seen("blanket").is_empty() and seen("granny").is_empty(), "no second chair, blanket or figure under them")
	var fr := {}
	for i in 130:
		if s.size(): fr[s[0].spr.region_rect.position] = 1
		await wait(1)
	ok(fr.size() == 2, "they breathe: %d pictures" % fr.size())
	await pic("sleep")
	for r in [[Vector2i(3, 5), "up", "rest_1"], [Vector2i(13, 7), "up", "rest_6"]]:
		ok(await goto(r[0]), "she walks up to " + r[2])
		await press(r[1], 3)
		await press("a")
		await wait(12)
		ok(m.talk.busy, r[2] + " can be read")
		await answer(0)
		await wait(20)
	# ---- after the end
	await stand(20, [], Vector2i(23, 18))
	ok(seen("deck_chair").size() == 1 and seen("tea_stall").size() == 1 and seen("tea_table").size() == 1 and seen("brush_bucket").size() == 1, "act 20: the stall, the table, the bucket and one stack of chairs")
	ok(way(Vector2i(23, 13)) and way(Vector2i(21, 18)) and way(Vector2i(17, 19)) and way(Vector2i(27, 18)), "nothing stands in the way")
	await pic("tea")
	at(Vector2i(12, 6))
	await wait(40)
	await pic("stack")
	# ---- the culvert
	await stand(9, [], Vector2i(31, 26))
	ok(seen("culvert").size() == 1, "the culvert is there")
	await pic("culvert")
	# ---- the Quiet House in its three states, and the Verger's mother
	for st in [[14, "idle"], [16, "ajar"], [20, "open"]]:
		await stand(st[0], ["road_pass"], Vector2i(8, 9))
		var h := seen("quiet_house")
		ok(h.size() == 1 and h[0].an == st[1] and seen("h_gale2").is_empty(), "act %d: the Quiet House stands there, %s" % st)
		await pic("house_" + st[1])
	await stand(20, ["road_pass"], Vector2i(29, 19))
	pl.inv = 0
	var mum := seen("verger_mum")
	ok(mum.size() == 1, "act 20: the Verger's mother has her own figure")
	await walk("up", 40)
	await press("a")
	ok(await until(func() -> bool: return m.talk.busy, 40), "she can be spoken to")
	await wait(60)
	await pic("mum_talk")
