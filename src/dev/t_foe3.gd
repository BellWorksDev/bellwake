extends "res://src/dev/t_foe2.gd"
## The later foes: Thimble, Burrback, Clatterbat. A second argument saves pictures there (folder), a third picks one foe.

func play() -> void:
	m.start_map("dev_map")
	await wait(3)
	await clean()
	pl.p = Vector2(170, 135)
	await wait(2)
	if want("thimble"): await thimble()
	if want("burrback"): await burrback()
	if want("clatterbat"): await clatterbat()
	if want("snarefern"): await snarefern()
	if want("draftmoth"): await draftmoth()
	if want("hushling"): await hushling()
	if want("gust"): await gust()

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

func clatterbat() -> void:
	var f: Foes.Foe = await fresh_foe("clatterbat", Vector2(50, 0))
	f.rest = 9999
	ok(not await blow(f) and f.hp == 2, "clatterbat: slips away from a blow")
	ok(f.p.distance_to(pl.p) > 24, "and is %d px off" % f.p.distance_to(pl.p))
	await still()
	var got := 0
	for i in 5:
		if await blow(f): got += 1
		await wait(12)
	ok(got == 0, "five more blows in a row: none lands")

	f = await fresh_foe("clatterbat", Vector2(60, 0))
	ok(await state(f, "clatter"), "it stops and clatters")
	ok(Game.s.hp == 16, "nothing hurt her until now")
	var t0 := m.t
	await wait(12)
	await pic("bat_clatter")
	ok(await state(f, "swoop", 60) and m.t - t0 >= 18, "announced for %d ticks" % (m.t - t0))
	await wait(14)
	await pic("bat_swoop")
	ok(await until(func() -> bool: return Game.s.hp == 14, 50), "standing still, she is hurt: half a chime")
	ok(await state(f, "low", 60), "then it is out of breath")
	await wait(4)
	await pic("bat_low")
	ok(await blow(f) and f.hp == 1, "a blow lands")
	ok(await state(f, "roam", 90), "and it rises again")
	ok(await until(func() -> bool: return f.z > 13, 60), "to its height")

	# struck in the swoop, with the real button
	f = await fresh_foe("clatterbat", Vector2(60, 0))
	await state(f, "clatter")
	f.p = pl.p + Vector2(50, 0)
	pl.face = Vector2.RIGHT
	await state(f, "swoop", 60)
	await until(func() -> bool: return f.p.x - pl.p.x < 27, 40)
	await press("a")
	ok(await until(func() -> bool: return f.hp == 1, 14), "struck as it swoops, it is hurt")
	ok(Game.s.hp == 16, "and she is not")

	# a step to the side
	f = await fresh_foe("clatterbat", Vector2(60, 0))
	await state(f, "clatter")
	await until(func() -> bool: return f.sn == 22, 40)
	var side := (f.p - pl.p).orthogonal().normalized()
	for i in 14:
		pl.move(side * 1.7)
		await wait(1)
	await state(f, "low", 90)
	ok(Game.s.hp == 16, "a step to the side is enough")

	f = await fresh_foe("clatterbat", Vector2(40, 0))
	f.rest = 9999
	w.toll(pl.p, 90)
	ok(await state(f, "low", 40), "a Toll brings it down")
	f.hp = 1
	ok(await blow(f) and f.st == "die", "there a blow beats it")
	await wait(12)
	await pic("bat_die")
	ok(await until(func() -> bool: return f.gone, 60), "and it is gone")

func snarefern() -> void:
	var f: Foes.Foe = await fresh_foe("snarefern", Vector2(60, 0))
	var at := f.p
	f.rest = 9999
	var got := 0
	for i in 4:
		if await blow(f): got += 1
		await wait(12)
	await press("a")
	await until(func() -> bool: return f.duck > 8, 20)
	await pic("fern_duck")
	ok(got == 0 and f.hp == 3, "snarefern: ducks from every blow")

	f = await fresh_foe("snarefern", Vector2(30, 0))
	at = f.p
	ok(await state(f, "tremble"), "she comes close: it trembles")
	var t0 := m.t
	await wait(10)
	ok(f.pic.x != 0 and f.spr.position.x != 0, "and that can be seen")
	await pic("fern_tremble")
	pl.p = f.p + Vector2(-24, 0)
	ok(await until(func() -> bool: return Game.s.hp == 13, 60) and m.t - t0 >= 24, "it bites her after %d ticks" % (m.t - t0))
	ok(f.st == "chew", "and is not stuck then")

	f = await fresh_foe("snarefern", Vector2(30, 0))
	at = f.p
	await state(f, "tremble")
	await until(func() -> bool: return f.sn == 22, 40)
	for i in 8:
		pl.move(Vector2(-2, 0))
		await wait(1)
	await until(func() -> bool: return f.st == "snap" and f.sn >= 5, 40)
	await pic("fern_snap")
	ok(await state(f, "stuck", 40) and Game.s.hp == 16, "a step back: it bites the air")
	await wait(3)
	await pic("fern_stuck")
	ok(await blow(f) and f.hp == 2, "stuck, it can be struck")
	ok(f.p == at, "it stays where its roots are")
	ok(await state(f, "roam", 90) and not await blow(f), "then it ducks again")

	f = await fresh_foe("snarefern", Vector2(4, -30))
	await state(f, "tremble")
	await until(func() -> bool: return f.sn == 22, 40)
	pl.p += Vector2(0, 16)
	ok(await state(f, "stuck", 40) and Game.s.hp == 16, "it bites downwards too")
	await wait(3)
	await pic("fern_down")

	f = await fresh_foe("snarefern", Vector2(26, 0))
	w.toll(pl.p, 90)
	ok(await state(f, "stuck", 40) and Game.s.hp == 16, "a Toll makes it snap past her")
	f.hp = 1
	ok(await blow(f) and f.st == "die", "there a blow beats it")
	await wait(14)
	await pic("fern_die")
	ok(await until(func() -> bool: return f.gone, 60), "and it is gone")

func draftmoth() -> void:
	var f: Foes.Foe = await fresh_foe("draftmoth", Vector2(60, 0))
	f.rest = 9999
	ok(not await blow(f) and f.hp == 2, "draftmoth: a blow only wafts it away")
	await wait(90)
	ok(f.far() > 40, "it keeps its distance: %d px" % f.far())

	f = await fresh_foe("draftmoth", Vector2(60, 0))
	ok(await state(f, "fan"), "it stands in the air and fans")
	var t0 := m.t
	await wait(14)
	await pic("moth_fan")
	ok(await state(f, "gust", 60) and m.t - t0 >= 24, "announced for %d ticks" % (m.t - t0))
	var from := pl.p
	await wait(18)
	await pic("moth_gust")
	ok(await state(f, "tired", 60), "then it sinks, tired")
	ok(pl.p.distance_to(from) > 30, "the gust pushed her %d px" % pl.p.distance_to(from))
	ok(Game.s.hp == 16, "that alone does not hurt")
	await until(func() -> bool: return f.z < 4, 30)
	await pic("moth_tired")
	ok(await blow(f) and f.hp == 1, "on the ground a blow lands")
	ok(await state(f, "roam", 90) and await until(func() -> bool: return f.z > 12, 60), "and it rises again")

	f = await fresh_foe("draftmoth", Vector2(60, 0))
	await state(f, "fan")
	await until(func() -> bool: return f.sn == 22, 40)
	pl.p += (f.p - pl.p).orthogonal().normalized() * 36
	from = pl.p
	await state(f, "tired", 90)
	ok(pl.p.distance_to(from) < 1, "beside the gust she stands firm")

	f = await fresh_foe("draftmoth", Vector2(50, 0))
	f.rest = 9999
	w.toll(pl.p, 90)
	ok(await state(f, "tired", 40), "a Toll brings it down")
	await wait(16)
	f.hp = 1
	ok(await blow(f) and f.st == "die", "there a blow beats it")
	await wait(12)
	await pic("moth_die")
	ok(await until(func() -> bool: return f.gone, 60), "and it is gone")

func hushling() -> void:
	var f: Foes.Foe = await fresh_foe("hushling", Vector2(50, 0))
	f.rest = 9999
	ok(not await blow(f) and f.hp == 3, "hushling: a blow goes through it")
	pl.p = f.p
	await wait(60)
	ok(Game.s.hp == 16, "thin as it is, it does no harm")
	await pic("hush_thin")

	f = await fresh_foe("hushling", Vector2(50, 0))
	ok(await state(f, "breath"), "it draws breath")
	var t0 := m.t
	await wait(16)
	await pic("hush_breath")
	ok(f.spr.modulate.a > 0.9, "and gets solid")
	ok(await state(f, "reach", 60) and m.t - t0 >= 24, "announced for %d ticks" % (m.t - t0))
	ok(await until(func() -> bool: return Game.s.hp == 13, 60), "it reaches her")
	ok(await state(f, "after", 60), "and stands solid for a moment")
	await wait(3)
	await pic("hush_after")
	ok(await blow(f) and f.hp == 2, "there a blow lands")
	ok(await state(f, "roam", 90), "then it goes thin")
	await wait(30)
	ok(not await blow(f) and f.hp == 2, "and blows go through again")

	f = await fresh_foe("hushling", Vector2(50, 0))
	await state(f, "breath")
	await until(func() -> bool: return f.sn == 22, 40)
	var side := (f.p - pl.p).orthogonal().normalized()
	for i in 14:
		pl.move(side * 1.7)
		await wait(1)
	await state(f, "after", 90)
	ok(Game.s.hp == 16, "a step to the side is enough")

	f = await fresh_foe("hushling", Vector2(40, 0))
	f.rest = 9999
	w.toll(pl.p, 90)
	ok(await state(f, "after", 40), "a Toll makes it solid")
	f.hp = 1
	ok(await blow(f) and f.st == "die", "there a blow beats it")
	await wait(12)
	await pic("hush_die")
	ok(await until(func() -> bool: return f.gone, 60), "and it is gone")

func gust() -> void:
	## the Bellows on every foe: shoved the way it blows, no health lost
	var n := {}
	for k in ["brinelurk", "murmur", "gloomgull", "thimble", "burrback", "clatterbat", "draftmoth", "hushling", "barnaclod", "snarefern"]:
		var f: Foes.Foe = await fresh_foe(k, Vector2(40, 0))
		await wait(3)
		var x := f.p.x
		var hp := f.hp
		var was := f.st
		n[k] = w.blow(Rect2(f.p - Vector2(30, 60), Vector2(60, 80)), Vector2.RIGHT, pl)
		await wait(12)
		var still_there: bool = k in ["barnaclod", "snarefern"] or (k == "brinelurk" and n[k] == 0)
		ok(f.hp == hp and not f.gone and (absf(f.p.x - x) < 2 if still_there else f.p.x - x > 6), "gust: %s from %s went %d px, now %s" % [k, was, f.p.x - x, f.st])
		if k in ["clatterbat", "gloomgull"]: await pic("gust_" + k)
	var b: Foes.Foe = await fresh_foe("burrback", Vector2(40, 0))
	b.to("curl")
	w.blow(Rect2(b.p - Vector2(20, 30), Vector2(40, 40)), Vector2.RIGHT, pl)
	ok(b.st == "roll" and b.hers and b.dir == Vector2.RIGHT, "gust: a curled Burrback rolls off")
	b = await fresh_foe("murmur", Vector2(90, 0))
	var o := Foes.Shot.fire(b, "spit", Vector2.LEFT, 1.5)
	await wait(2)
	w.blow(Rect2(o.p - Vector2(20, 30), Vector2(40, 40)), Vector2.RIGHT, pl)
	ok(o.team == 1 and o.vel.x > 1.9, "gust: a shot turns round, speed %.2f" % o.vel.x)
	ok(not o.on_gust(Vector2.LEFT) and o.vel.x > 1.9, "and not a second time")
