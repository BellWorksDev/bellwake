extends "res://src/dev/t_foe.gd"
## The foes of acts 0 and 1: Murmur, Barnaclod, Gloomgull. A second argument saves pictures there (folder).

func play() -> void:
	m.start_map("dev_map")
	await wait(3)
	await clean()
	pl.p = Vector2(170, 135)      # open ground on all sides (the room is 320x192)
	await wait(2)
	if want("murmur"): await murmur()
	if want("barnaclod"): await barnaclod()
	if want("gloomgull"): await gloomgull()

func want(n: String) -> bool:     # a third argument picks one foe
	var a := OS.get_cmdline_user_args()
	return a.size() < 4 or a[3] == n

func shots() -> Array:
	return w.acts.filter(func(a: Actor) -> bool: return a is Foes.Shot and not a.gone)

func still() -> void:         # until she can act again
	await until(func() -> bool: return pl.st in ["walk", "idle", "stand"], 90)

func blow(f: Foes.Foe) -> bool:
	## one blow with the clapper from the left; true = it lost health
	await still()
	pl.p = f.p + Vector2(-15, 2)
	pl.face = Vector2.RIGHT
	var n := f.hp
	await press("a")
	return await until(func() -> bool: return f.hp < n, 20)

func murmur() -> void:
	var at0 := pl.p
	var f := put("murmur", at0 + Vector2(70, 0))
	ok(await until(func() -> bool: return f.st == "drift", 60), "murmur: notices her")
	ok(await until(func() -> bool: return f.st == "swell", 400), "comes up and swells")
	ok(Game.s.hp == 16, "nothing hurt her until now")
	var t0 := m.t
	await wait(22)
	await pic("murmur_swell")
	ok(await until(func() -> bool: return f.st == "lunge", 60) and m.t - t0 >= 18, "announced for %d ticks" % (m.t - t0))
	ok(await until(func() -> bool: return Game.s.hp < 16, 40), "standing still, she is hurt")
	ok(Game.s.hp == 14, "half a chime")
	await pic("murmur_lunge")
	ok(await until(func() -> bool: return f.st == "spent", 60), "then it hangs there")
	ok(await blow(f), "a blow lands")
	ok(f.st == "hurt", "it is hurt")
	ok(await until(func() -> bool: return f.st == "drift", 30), "and comes on again")

	# a step to the side is enough
	await clean()
	await still()
	pl.p = at0
	f = put("murmur", at0 + Vector2(48, 0))
	await until(func() -> bool: return f.st == "swell", 400)
	await until(func() -> bool: return f.sn == 20, 40)
	var side := Vector2(-f._away().y, f._away().x)
	for i in 14:
		pl.move(side * 1.5)
		await wait(1)
	await until(func() -> bool: return f.st == "spent", 60)
	ok(Game.s.hp == 16, "a step to the side avoids it")

	# a Toll silences it, also while it swells
	await clean()
	pl.p = at0
	f = put("murmur", at0 + Vector2(48, 0))
	await until(func() -> bool: return f.st == "swell", 400)
	w.toll(pl.p, 90)
	ok(await until(func() -> bool: return f.numb > 0, 40), "a Toll stuns it")
	t0 = m.t
	await until(func() -> bool: return f.numb == 0, 140)
	ok(m.t - t0 >= 80 and Game.s.hp == 16, "for %d ticks, harmless" % (m.t - t0))
	f.numb = 90
	ok(await blow(f), "stunned, it can be hit")
	await until(func() -> bool: return f.st != "hurt", 30)
	f.numb = 90
	await blow(f)
	ok(f.st == "die", "two blows beat it")
	ok(await until(func() -> bool: return not is_instance_valid(f) or f.gone, 90), "and it is gone")

	# how it goes for someone who only stands there
	var hurt := 0
	var n := 0
	for i in 8:
		await clean()
		await still()
		pl.p = at0
		f = put("murmur", at0 + Vector2.from_angle(i * PI / 4) * 50)
		if w.blocked(f.box(), f): continue
		n += 1
		if not await until(func() -> bool: return f.st == "spent", 600): ok(false, "fight %d stuck in %s" % [i, f.st])
		hurt += 16 - int(Game.s.hp)
	print("murmur: standing still costs ", hurt, " quarters in ", n, " fights")
	await clean()
	pl.p = at0

func barnaclod() -> void:
	var at0 := pl.p
	await clean()
	await still()
	var f := put("barnaclod", at0 + Vector2(60, 0))
	var home := f.p
	ok(not await blow(f) and f.hp == 3, "barnaclod: shut, a blow glances off")
	pl.p = at0
	Game.s.hp = 16
	pl.inv = 0
	ok(await until(func() -> bool: return f.st == "open", 200), "it opens")
	var t0 := m.t
	await wait(12)
	await pic("barna_open")
	ok(await until(func() -> bool: return shots().size() == 1, 60) and m.t - t0 >= 18, "and spits, announced for %d ticks" % (m.t - t0))
	await wait(12)
	await pic("barna_shot")
	ok(await until(func() -> bool: return Game.s.hp < 16, 60) and Game.s.hp == 14, "standing still costs half a chime")
	ok(await until(func() -> bool: return shots().is_empty(), 10), "the stone is gone")
	await until(func() -> bool: return f.st == "roam", 90)

	# the stone knocked back
	await still()
	pl.p = at0
	pl.face = Vector2.RIGHT
	pl.inv = 0
	Game.s.hp = 16
	await until(func() -> bool: return shots().size() == 1, 300)
	if not shots().is_empty():
		var s: Foes.Shot = shots()[0]
		await until(func() -> bool: return s.p.x - pl.p.x < 26, 60)
		await press("a")
		ok(await until(func() -> bool: return s.team == 1, 20), "the clapper knocks the stone back")
		ok(await until(func() -> bool: return f.hp == 2, 60), "and it hurts the open shell")
		ok(Game.s.hp == 16, "she is unhurt")
	await until(func() -> bool: return f.st == "roam", 120)

	# a Toll
	w.toll(f.p + Vector2(-30, 0), 90)
	ok(await until(func() -> bool: return f.st == "agape" and f.numb > 0, 60), "a Toll makes it gape")
	ok(await blow(f), "open, a blow lands")
	ok(f.p == home, "nothing moves it")
	f.hp = 1
	await until(func() -> bool: return f.st != "hurt", 30)
	f.to("agape")
	await blow(f)
	ok(f.st == "die", "the last blow beats it")
	ok(await until(func() -> bool: return not is_instance_valid(f) or f.gone, 90), "and it is gone")

	# stones end at a wall and break in a Toll
	await clean()
	await still()
	pl.p = at0
	f = put("barnaclod", at0 + Vector2(60, 0))
	Foes.Shot.fire(f, "spit", Vector2.DOWN, 1.5)
	ok(await until(func() -> bool: return shots().is_empty(), 120), "a stone ends at the edge")
	Foes.Shot.fire(f, "spit", Vector2.LEFT, 0.4)
	w.toll(at0, 90)
	ok(await until(func() -> bool: return shots().is_empty(), 40), "a Toll breaks it up")
	await clean()
	pl.p = at0

func gloomgull() -> void:
	var at0 := pl.p
	await clean()
	await still()
	var f := put("gloomgull", at0 + Vector2(60, 10))
	ok(f.z > 14 and not await blow(f), "gloomgull: up there no blow reaches it")
	pl.p = at0
	ok(await until(func() -> bool: return f.st == "hover", 300), "it stops in the air and screams")
	ok(Game.s.hp == 16, "nothing hurt her until now")
	var t0 := m.t
	await wait(12)
	await pic("gull_hover")
	ok(await until(func() -> bool: return f.st == "dive", 40) and m.t - t0 >= 18, "announced for %d ticks" % (m.t - t0))
	await wait(16)
	await pic("gull_dive")
	ok(await until(func() -> bool: return Game.s.hp < 16, 40) and Game.s.hp == 14, "standing still costs half a chime")
	ok(await until(func() -> bool: return f.st == "low", 40) and f.z == 0, "then it sits on the ground")
	ok(await blow(f), "a blow lands")
	ok(await until(func() -> bool: return f.st == "roam" and f.z >= 28, 90), "and it rises again")

	# walking on is enough
	await clean()
	await still()
	pl.p = at0
	f = put("gloomgull", at0 + Vector2(60, 10))
	await until(func() -> bool: return f.st == "dive", 400)
	for i in 14:
		pl.move(Vector2(0, 1.5))
		await wait(1)
	await until(func() -> bool: return f.st == "low", 60)
	ok(Game.s.hp == 16, "walking on avoids it")

	# a Toll
	await clean()
	await still()
	pl.p = at0
	f = put("gloomgull", at0 + Vector2(50, 10))
	w.toll(at0, 90)
	ok(await until(func() -> bool: return f.numb > 0 and f.z == 0, 60), "a Toll brings it down")
	ok(await blow(f), "there it can be hit")
	await until(func() -> bool: return f.st != "hurt", 30)
	f.numb = 60
	f.z = 0
	await blow(f)
	ok(f.st == "die", "two blows beat it")
	ok(await until(func() -> bool: return not is_instance_valid(f) or f.gone, 90), "and it is gone")

	var hurt := 0
	var n := 0
	for i in 8:
		await clean()
		await still()
		pl.p = at0
		f = put("gloomgull", at0 + Vector2.from_angle(i * PI / 4) * 50)
		if w.blocked(f.box(), f): continue
		n += 1
		if not await until(func() -> bool: return f.st == "low", 700): ok(false, "fight %d stuck in %s" % [i, f.st])
		hurt += 16 - int(Game.s.hp)
	print("gloomgull: standing still costs ", hurt, " quarters in ", n, " fights")
	await clean()
	pl.p = at0
