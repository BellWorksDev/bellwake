extends Bot
## Fighting: what every foe shares, shown on the Brinelurk. A second argument saves pictures there (folder).

func put(k: String, c: Vector2, e := {}) -> Foes.Foe:
	var f: Foes.Foe = Foes.make(k)
	f.room = w.room
	f.e = e
	w.add(f, c)
	f.calm = 0
	return f

func pic(n: String) -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 2: await shot(a[2] + "/" + n + ".png")

func clean() -> void:
	for a in w.acts.duplicate():
		if a is Foes.Foe or a is Foes.Drop: a.remove()
	Game.s.hp = 16
	pl.inv = 0
	await wait(2)

func play() -> void:
	m.start_map("dev_map")
	await wait(3)
	var crab: Foes.Foe
	for a in w.acts: if a is Foes.Foe: crab = a
	ok(crab != null and crab.kind == "brinelurk", "the map's foe is a real one")
	ok(crab.calm > 0, "it holds back after the room woke")
	await clean()

	# the attack: announced, then dodged or not
	var at0 := pl.p
	var f := put("brinelurk", at0 + Vector2(60, 40))
	ok(await until(func() -> bool: return f.st == "glide", 200), "it notices her and sinks")
	var hp := f.hp
	ok(f.on_hit(Actor.Hit.new("clapper", 1, Vector2.RIGHT, 3, pl)) and f.hp == hp, "under the ground a blow glances off")
	ok(await until(func() -> bool: return f.st == "aim", 300), "it comes up to her")
	await pic("aim")
	ok(Game.s.hp == 16, "nothing hurt her until now")
	var t0 := m.t
	ok(await until(func() -> bool: return f.st == "spring", 60), "it springs")
	ok(m.t - t0 >= 18, "announced for %d ticks" % (m.t - t0))
	ok(await until(func() -> bool: return Game.s.hp < 16, 20), "standing still, she is hurt")
	ok(Game.s.hp == 14 and pl.inv > 50, "half a chime, then safe")
	await pic("spring")
	ok(await until(func() -> bool: return f.st == "tired", 40), "then it lies there")
	await until(func() -> bool: return pl.st == "walk" or pl.st == "idle" or pl.st == "stand", 60)

	# three blows
	pl.p = f.p + Vector2(-16, 0)
	pl.face = Vector2.RIGHT
	var n0 := f.hp
	await press("a")
	ok(await until(func() -> bool: return f.hp < n0, 20), "a blow lands")
	ok(f.st == "hurt" and f.white > 0 and w.stop > 0 and f.kv.x > 0, "flash, freeze, push")
	await pic("hit")
	f.hp = 1
	await wait(20)
	f.to("tired"); f.kv = Vector2.ZERO
	pl.p = f.p + Vector2(-16, 0)
	pl.face = Vector2.RIGHT
	await wait(25)
	await press("a")
	ok(await until(func() -> bool: return f.st == "die", 30), "the last blow beats it")
	await wait(6)
	await pic("die")
	ok(await until(func() -> bool: return not is_instance_valid(f) or f.gone, 90), "and it is gone")

	# a Toll drives it up
	await clean()
	f = put("brinelurk", pl.p + Vector2(50, 0))
	await until(func() -> bool: return f.st == "glide", 200)
	w.toll(pl.p, 90)
	ok(await until(func() -> bool: return f.st == "tired" and f.numb > 0, 60), "a Toll drives it up")

	# drops
	await clean()
	var b := Game.s.brass as int
	Foes.Drop.give(w, "silver", pl.p + Vector2(4, 0))
	ok(await until(func() -> bool: return Game.s.brass == b + 5, 60), "silver is worth five")
	Game.s.hp = 6
	Foes.Drop.give(w, "chime", pl.p)
	ok(await until(func() -> bool: return Game.s.hp == 10, 60), "a chime heals one")

	# no harm from off the screen
	await clean()
	f = put("brinelurk", pl.p)
	w.cam += Vector2(4000, 0)
	ok(not f.seen(), "off the screen it does nothing")
	await clean()

	# twenty fights by someone who only stands and hits when it lies there
	var hurt := 0
	for i in 8:
		await clean()
		pl.p = at0
		f = put("brinelurk", at0 + Vector2.from_angle(i * PI / 4) * 40)
		if w.blocked(f.box(), f): continue
		await until(func() -> bool: return f.st == "tired" or f.gone, 500)
		hurt += 16 - int(Game.s.hp)
		if f.st != "tired": ok(false, "fight %d stuck in %s" % [i, f.st])
	print("standing still costs ", hurt, " quarters in 8 fights")
