extends Bot
## The mill of Millbrook: lever, pond that runs dry and comes back, wheel, the shard on its board.
## Run: python tools/g.py [--headless] -- test t_wheel [FOLDER for pictures]

func who(k: String) -> Actor:
	for a in w.acts:
		if a.e.get("k") == k and not a.gone: return a
	return null

func pic(n: String) -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 2: await shot(a[2] + "/" + n + ".png")

func at(x: int, y: int) -> void:
	pl.p = Vector2(x * 16 + 8, y * 16 + 13)
	await wait(12)

func play() -> void:
	Game.s.act = 1
	m.start_map("millbrook")
	await wait(3)
	await at(31, 22)
	await wait(60)
	var g := w.grid
	var wh := who("waterwheel")
	if not wh:                    # as long as its line in the map is still a comment
		wh = Props.make("waterwheel")
		wh.e = {"k": "waterwheel", "x": 32, "y": 20, "shard": "5", "stop": "mill_pond"}
		wh.room = who("lever").room
		w.add(wh, Vector2(32 * 16 + 8, 20 * 16 + 13))
	var sh := who("shard")
	ok(sh != null, "the shard is on the wheel")
	var seen := 0
	var hid := 0
	var last := sh.p
	var sp := m.speed
	m.speed = 1                      # as in the game: the sound must keep up with the picture by itself
	await wait(30)
	Snd.last.clear()
	var far := 0.0
	for i in 480:
		await wait()
		if sh.visible: seen += 1
		else: hid += 1
		far = maxf(far, (sh.p - Vector2(0, sh.z)).distance_to(last))
		last = sh.p - Vector2(0, sh.z) if i > 0 else last
	ok(seen > 300 and hid > 120, "one turn: in the open %d ticks, under water %d" % [seen, hid])
	ok(Snd.last.count("mill_wheel") <= 2, "it is begun once a turn: %d" % Snd.last.count("mill_wheel"))
	var off := absf(Snd.second("mill_wheel") - wh.n / 6.0)
	ok(Snd.placed("mill_wheel") and minf(off, 8.0 - off) < 0.6, "the wheel is heard, in step with its picture (%.2f s apart)" % off)
	m.speed = sp
	await until(func(): return sh.visible)
	await pic("turning")
	w.strike(Rect2(sh.p - Vector2(20, 40), Vector2(40, 50)), Actor.Hit.new("clapper", 1, Vector2.UP, 0, pl))
	await wait(3)
	ok(not Game.flag("shard_5") and is_instance_valid(sh) and sh.go < 0, "the clapper does not take it")
	ok(g.ground(26, 9) == "deep", "the pond is full: %s" % g.ground(26, 9))
	await at(24, 15)
	pl.face = Vector2.UP
	await wait(3)
	await press("a")
	ok(Game.flag("mill_pond") and who("lever").an == "on", "the lever sets mill_pond")
	await wait(40)
	await pic("draining")
	await wait(300)
	ok(g.ground(26, 9) == "dirt" and g.ground(22, 6) == "dirt", "the pond is dry: %s %s" % [g.ground(26, 9), g.ground(22, 6)])
	ok(wh.an == "dry", "the wheel stands still")
	ok(not Snd.placed("mill_wheel"), "and is silent")
	await pic("dry")
	await press("a")
	await wait(400)
	ok(not Game.flag("mill_pond") and g.ground(26, 9) == "deep", "pulled again: the water is back")
	ok(wh.an == "turn", "and the wheel turns")
	ok(Snd.placed("mill_wheel"), "and is heard again")
	await press("a")
	await wait(400)
	m.start_map("millbrook")
	await wait(5)
	await at(24, 15)
	ok(g != w.grid and w.grid.ground(26, 9) == "dirt" and who("lever").an == "on", "on coming back the pond is dry at once and the lever down")
	pl.face = Vector2.UP
	await wait(3)
	await press("a")
	await wait(400)
	ok(w.grid.ground(26, 9) == "deep", "from there the water comes back too")
	await at(31, 22)
	wh = who("waterwheel")
	if not wh:
		wh = Props.make("waterwheel")
		wh.e = {"k": "waterwheel", "x": 32, "y": 20, "shard": "5", "stop": "mill_pond"}
		wh.room = who("lever").room
		w.add(wh, Vector2(32 * 16 + 8, 20 * 16 + 13))
	sh = who("shard")
	await until(func(): return sh.visible and not wh.under())
	w.strike(Rect2(sh.p - Vector2(8, sh.z + 12), Vector2(16, 12)), Actor.Hit.new("line", 0, Vector2.UP, 0, pl))
	ok(await until(func(): return Game.flag("shard_5"), 200), "the Moorline takes it")
	await pic("got")
	for i in 60:
		if not m.talk.busy: break
		await press("a"); await wait(6)
	ok(not m.talk.busy and m.hold == 0 and who("shard") == null, "she can walk on, the shard is gone from the wheel")
