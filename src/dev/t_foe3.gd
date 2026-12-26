extends "res://src/dev/t_foe2.gd"
## The later foes: Thimble, Burrback. A second argument saves pictures there (folder), a third picks one foe.

func play() -> void:
	m.start_map("dev_map")
	await wait(3)
	await clean()
	pl.p = Vector2(170, 135)
	await wait(2)
	if want("thimble"): await thimble()
	if want("burrback"): await burrback()

func state(f: Foes.Foe, s: String, most := 400) -> bool:
	return await until(func() -> bool: return f.st == s, most)

func fresh_foe(k: String, off: Vector2) -> Foes.Foe:
	## an empty room, her with full health in the open, one foe beside her
	await clean()
	await still()
	Game.s.hp = 16
	pl.p = Vector2(170, 135)
	return put(k, pl.p + off)

func thimble() -> void:
	var f: Foes.Foe = await fresh_foe("thimble", Vector2(60, 0))
	ok(await state(f, "rattle"), "thimble: notices her and rattles")
	var t0 := m.t
	await wait(12)
	await pic("thimble_rattle")
	ok(await state(f, "run", 60) and m.t - t0 >= 18, "announced for %d ticks" % (m.t - t0))
	ok(await until(func() -> bool: return Game.s.hp == 14, 50), "standing still, she is hurt: half a chime")

	f = await fresh_foe("thimble", Vector2(30, 0))
	f.rest = 9999
	ok(not await blow(f) and f.hp == 2, "a blow glances off its cap")
	await wait(4)
	f.p = pl.p + Vector2(18, -2)
	var h := Actor.Hit.new("clapper", 2, Vector2.RIGHT, 5.0, pl)
	h.big = true
	f.on_hit(h)
	ok(f.st == "over" and f.hp == 2, "the third blow of a combo throws it over")
	await wait(30)
	await pic("thimble_over")
	ok(await blow(f) and f.hp == 1, "now a blow lands")
	await state(f, "over", 30)
	ok(f.over > 60, "it stays on its back (%d ticks more)" % f.over)
	ok(await blow(f) and f.st == "die", "the second one beats it")
	await wait(14)
	await pic("thimble_die")
	ok(await until(func() -> bool: return f.gone, 60), "and it is gone")

	f = await fresh_foe("thimble", Vector2(40, 0))
	f.rest = 9999
	w.toll(pl.p, 90)
	ok(await state(f, "over", 40), "a Toll throws it over")
	ok(await state(f, "roam", 160) and f.touch, "after a while it is on its feet again")

	# the real combo, three presses
	f = await fresh_foe("thimble", Vector2(16, -2))
	f.rest = 9999
	f.v = 0.0
	pl.face = Vector2.RIGHT
	for i in 3:
		f.p = pl.p + Vector2(18, -2)
		await press("a")
		await wait(10)
	ok(f.st == "over", "three presses in a row do it in play")

	# a step to the side, and the wall behind her does the rest
	f = await fresh_foe("thimble", Vector2(60, 0))
	pl.p.x = 40
	f.p = Vector2(90, pl.p.y)
	await state(f, "rattle")
	await until(func() -> bool: return f.sn == 22, 40)
	for i in 14:
		pl.move(Vector2(0, -1.7))
		await wait(1)
	ok(await state(f, "over", 60), "it runs into the wall and falls over")
	ok(Game.s.hp == 16, "and she who stepped aside is unhurt")
	await wait(16)
	await pic("thimble_wall")

func burrback() -> void:
	var f: Foes.Foe = await fresh_foe("burrback", Vector2(60, 0))
	ok(await state(f, "curl"), "burrback: notices her and curls up")
	var t0 := m.t
	await wait(12)
	await pic("burrback_curl")
	ok(await state(f, "roll", 60) and m.t - t0 >= 18, "announced for %d ticks" % (m.t - t0))
	ok(await until(func() -> bool: return Game.s.hp == 14, 60), "standing still, she is hurt: half a chime")
	ok(await state(f, "dizzy", 400), "after its last bounce it is dizzy")
	await wait(4)
	await pic("burrback_dizzy")
	pl.inv = 0
	var hp: int = Game.s.hp
	pl.p = f.p + Vector2(-6, 0)
	await wait(6)
	ok(Game.s.hp == hp, "and harmless")
	ok(await blow(f) and f.hp == 2, "a blow lands")

	# the ball comes at her, she strikes it back, another foe stands in its way
	f = await fresh_foe("burrback", Vector2(60, 0))
	var o := put("murmur", pl.p + Vector2(75, 0))
	o.calm = 9999
	o.v = 0.0
	pl.face = Vector2.RIGHT
	await state(f, "roll")
	await until(func() -> bool: return f.p.x - pl.p.x < 34, 60)
	o.p = pl.p + Vector2(75, 0)
	await press("a")
	ok(await until(func() -> bool: return f.hers, 12), "a blow sends the ball back")
	ok(f.hp == 3 and Game.s.hp == 16, "without hurting it or her")
	await wait(3)
	await pic("burrback_back")
	ok(await until(func() -> bool: return o.st == "die", 60), "it strikes down the foe behind it")
	ok(await state(f, "dizzy", 90), "and is dizzy itself")

	# a Toll uncurls it
	f = await fresh_foe("burrback", Vector2(60, 0))
	await state(f, "curl")
	w.toll(pl.p, 90)
	ok(await state(f, "dizzy", 40), "a Toll uncurls it")
	ok(await state(f, "roam", 100) and f.touch, "then it goes on")

	f = await fresh_foe("burrback", Vector2(60, 0))
	f.rest = 9999
	f.hp = 1
	ok(await blow(f) and f.st == "die", "walking about, it can be hurt and beaten")
	await wait(12)
	await pic("burrback_die")
	ok(await until(func() -> bool: return f.gone, 60), "and it is gone")
