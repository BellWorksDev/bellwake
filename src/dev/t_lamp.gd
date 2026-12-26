extends Bot
## The dead lamps: only a Toll close by wakes one, once and for good; what is read on it before and after.
## Run: python tools/g.py [--headless] --time 60 -- test t_lamp [FOLDER for pictures]

func pic(n: String) -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 2:
		pl.inv = 0
		await shot(a[2] + "/" + n + ".png")

func lamp(n: String) -> Actor:
	for a in w.acts:
		if a is Props.DeadLamp and a.e.a == n and not a.gone: return a
	return null

func read() -> String:
	m.talk.last.clear()
	await press("a")
	await until(func() -> bool: return m.talk.last.size() > 0, 60)
	var s := " ".join(m.talk.last)
	for i in 30:
		if not m.talk.busy: break
		await press("a")
		await wait(12)
	return s

func toll() -> void:
	## held for real
	await press("a", 70)
	await wait(50)

func play() -> void:
	await fresh()
	Game.s.gear.append("clapper")
	m.start_map("dev_lamp")
	await wait(5)
	ok(lamp("5") != null and lamp("9") != null, "both lamps stand there")
	ok(lamp("5").an == "dead" and not Game.flag("lit_5"), "dead at first")
	ok(w.blocked(Rect2(lamp("5").p + Vector2(-3, -4), Vector2(6, 4)), pl), "solid")
	await goto(Vector2i(5, 6))
	await walk("up", 6)
	await pic("dead")
	ok("dead iron lamp" in await read(), "reads as dead")
	w.toll(lamp("5").p + Vector2(0, 90), 76.0)
	await wait(60)
	ok(not lamp("5").lit, "a Toll too far away leaves it dead")
	await goto(Vector2i(7, 6))
	var said := m.talk.last.size()
	await toll()
	var a := lamp("5")
	ok(a.lit and Game.flag("lit_5") and Game.s.bag.get("lamps", 0) == 1, "Nell's own Toll close by wakes it")
	ok(not lamp("9").lit, "the far one stays dead")
	ok(m.talk.last.size() == said, "nobody talks meanwhile")
	await wait(40)
	ok(a.an == "lit" and a.light.k == 1.0, "burns, with its light on the ground")
	await pic("lit")
	await toll()
	ok(Game.s.bag.lamps == 1 and a.an == "lit", "a second Toll adds nothing")
	await goto(Vector2i(5, 6))
	await walk("up", 6)
	ok("sensible flame" in await read(), "reads as lit")
	ok(m.talk.act("lamp_5") == a, "the talk finds it by its name")
	m.start_map("dev_lamp")
	await wait(5)
	ok(lamp("5").lit and lamp("5").an == "lit" and lamp("5").light.k == 1.0, "still lit on coming back")
	w.toll(lamp("5").p + Vector2(10, 0), 76.0)
	await wait(5)
	w.toll(lamp("9").p + Vector2(10, 0), 76.0)
	await wait(20)
	await pic("catch")
	ok(lamp("9").an == "catch" and Game.s.bag.lamps == 2, "the second one counts too")
	await wait(60)
	ok(lamp("9").an == "lit", "and burns")
	# read in the midst of catching: the words wait until it burns
	await fresh()
	m.start_map("dev_lamp")
	await wait(5)
	w.toll(lamp("5").p, 76.0)
	await wait(4)
	ok(not lamp("5").can_use(), "not to be read while the flame takes hold")
	m.start_map("dev_lamp")
	await wait(5)
	ok(lamp("5").an == "lit" and Game.s.bag.lamps == 1, "leaving at once loses nothing")
