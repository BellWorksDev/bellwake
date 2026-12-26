extends "res://src/dev/t_lock.gd"
## The Moorline: the hook goes out and comes back; it hauls her to a post, and loose things to her; the second hook; foes; the iron line.
## Run: python tools/g.py [--headless] --size 480x320 --time 200 -- test t_line [FOLDER for pictures, only in a window]

const DIRS := {"right": Vector2.RIGHT, "left": Vector2.LEFT, "up": Vector2.UP, "down": Vector2.DOWN}

func ground() -> void:
	await fresh()
	Game.s.flags["started"] = 1
	Game.s.items = ["cob", "moorline"]
	Game.s.item = "moorline"
	m.start_map("dev_line")
	await wait(20)
	pl.inv = 1 << 30

func stand(r: String, x: int, y: int, d: String) -> void:
	if w.line: w.line.let_go()
	await at(r, x, y)
	pl.face = DIRS[d]
	await wait(2)

func off(least := 0) -> int:
	## ticks until the line is gone; -1 = it never went
	for i in 200:
		if w.line == null and i >= least: return i
		await wait(1)
	return -1

func play() -> void:
	await ground()
	await out()
	await zips()
	await things()
	await pairs()
	await foes()
	await irons()
	await tangle()

func out() -> void:
	## (a) out and back with nothing in the way, each way
	for d: String in DIRS:
		await stand("bare", 9, 5, d)
		var from := pl.p
		await press("b", 1)
		ok(w.line != null and pl.st == "line", "%s: the hook is out at once" % d)
		if w.line == null: return
		var l := w.line
		var most := 0.0
		var on_line := true
		for i in 200:
			if l.gone: break
			most = maxf(most, l.a.far)
			if absf((l.a.q - l.root()).dot(Vector2(l.a.d.y, l.a.d.x))) > 1: on_line = false
			if i == 8: await pic("out_" + d)
			await wait(1)
		var want := 96.0 if d in ["right", "left"] else 60.0
		ok(l.gone and w.line == null and pl.st == "walk", "%s: it comes back and she walks again" % d)
		ok(most >= want and most <= 96, "%s: it went %d pixels" % [d, most])
		ok(on_line, "%s: straight" % d)
		ok(pl.p == from, "%s: she stood still" % d)
	# a wall three cells away
	await stand("bare", 15, 5, "right")
	await press("b", 1)
	var l := w.line
	var t := await off()
	ok(t > 0 and t < 30 and l.a.far < 60, "a wall turns it back: %d pixels, %d ticks" % [l.a.far, t])
	# not while one is out
	await stand("bare", 5, 5, "right")
	await press("b", 1)
	l = w.line
	await wait(3)
	await press("b", 1)
	ok(w.line == l and l.b == null, "one line at a time")
	await off()
	# a blow takes it out of her hands
	await press("b", 1)
	await wait(4)
	pl.to("hurt")
	await wait(2)
	ok(w.line == null, "a blow drops the line")
	await wait(30)
	ok(pl.st == "walk", "and she is up again")
	# leaving the map with the line out
	await press("b", 1)
	m.start_map("dev_line")
	await wait(20)
	pl.inv = 1 << 30
	ok(w.line == null, "a new map begins without it")
	await stand("bare", 9, 5, "right")
	await press("b", 1)
	ok(w.line != null, "and it can be fired there")
	await off()

func cell() -> Vector2i: return Vector2i((pl.p / 16).floor()) - w.room.rect.position

func zips() -> void:
	## (b) a tap: a post hauls her to the cell before it, over pit and water
	var hp: int = Game.s.hp
	await stand("yard", 4, 3, "right")
	pl.p.y += 3                             # not quite level with it
	await press("b", 1)
	var low := 99.0
	var seen := false
	var over_pit := false
	var l := w.line
	for i in 120:
		if l.gone: break
		if pl.st == "zip":
			if not over_pit and w.over(pl.p) == 2:
				over_pit = true
				await pic("zip_pit")
			if pl.visible: seen = true
			if pl.weight() != 0 or not pl.busy(): low = 0
		await wait(1)
	ok(l.gone and cell() == Vector2i(9, 3) and pl.st == "walk", "the post hauls her over the pit to the cell before it: %s %s" % [cell(), pl.st])
	ok(over_pit and seen and low > 0, "she was over the pit, seen, and weighed nothing")
	await wait(40)
	ok(pl.st == "walk" and pl.z == 0 and Game.s.hp == hp, "she stands there unhurt")
	await stand("yard", 5, 4, "down")
	await press("b", 1)
	await wait(14)
	await pic("zip_water")
	await off()
	await wait(20)
	ok(cell() == Vector2i(5, 8) and pl.st == "walk", "and over the water downwards: %s %s" % [cell(), pl.st])
	await press("up", 3)
	await stand("yard", 9, 3, "right")
	var from := pl.p
	await press("b", 1)
	await off()
	ok(pl.p.distance_to(from) < 4 and pl.st == "walk", "right before the post nothing happens: %s" % (pl.p - from))
	await stand("yard", 17, 3, "left")
	from = pl.p
	await press("b", 1)
	await off()
	ok(pl.p == from, "seven cells are too far")
	# a crate stands before the post: the hook takes the crate, and that cannot come over the pit
	var c := by("box")
	var home := c.p
	put(c, 9, 3)
	await stand("yard", 4, 3, "right")
	from = pl.p
	await press("b", 1)
	ok(await off() >= 0 and pl.p == from and pl.st == "walk" and c.p == spot(9, 3), "a crate before the post: she and it stay: %s %s" % [pl.p - from, c.p - spot(9, 3)])
	# one that gets there while she is on her way
	c.p = home
	w.file(c)
	await stand("yard", 4, 3, "right")
	await press("b", 1)
	for i in 60:
		if pl.st == "zip": break
		await wait(1)
	ok(pl.st == "zip", "on her way")
	put(c, 9, 3)
	await off()
	await wait(90)
	ok(pl.st == "walk" and pl.z == 0 and w.over(pl.p) == 0 and w.line == null, "a crate in her way: she ends on firm ground: %s %s" % [cell(), pl.st])
	from = pl.p
	await press("left", 6)
	ok(pl.p != from, "and can walk")
	Game.s.hp = hp
	c.p = home
	w.file(c)

func things() -> void:
	## (c) loose things come to her
	var c := by("box")
	await stand("yard", 9, 6, "right")
	var home := c.p
	var from := pl.p
	await press("b", 1)
	await wait(24)
	await pic("crate")
	await off()
	await wait(20)
	ok(c.p == spot(10, 6) and pl.p == from, "the crate comes to the cell before her, to the pixel: %s" % (c.p - spot(10, 6)))
	await stand("yard", 9, 6, "right")
	await press("b", 1)
	ok(await off() < 60 and c.p == spot(10, 6), "and no further")
	c.p = home
	w.file(c)
	# over the pit it does not go
	put(c, 9, 3)
	await stand("yard", 4, 3, "right")
	await press("b", 1)
	await off()
	ok(c.p == spot(9, 3), "a crate does not come over a pit")
	c.p = home
	w.file(c)
	# the iron one
	var iron := by("iron")
	put(c, 13, 8)
	var at_first := iron.p
	await stand("yard", 12, 6, "right")
	await press("b", 1)
	await off()
	ok(iron.p == at_first and pl.st == "walk", "the iron crate stays")
	c.p = home
	w.file(c)
	# brass on the ground
	var had: int = Game.s.brass
	await stand("yard", 13, 2, "right")
	await press("b", 1)
	await wait(9)
	await pic("coin")
	await off()
	await wait(3)
	ok(Game.s.brass == had + 5 and by("coin") == null, "the brass comes and counts: %d" % (Game.s.brass - had))
	# what a foe left
	await stand("yard", 12, 9, "right")
	var o := Foes.Drop.give(w, "silver", spot(16, 9))
	o.vel = Vector2.ZERO
	await wait(50)
	ok(not o.gone, "it lies there")
	had = Game.s.brass
	await press("b", 1)
	await off()
	await wait(3)
	ok((not is_instance_valid(o) or o.gone) and Game.s.brass == had + 5, "a drop comes too: %d" % (Game.s.brass - had))
	# the lever
	var l := by("lever")
	await stand("yard", 13, 9, "left")
	await press("b", 1)
	await off()
	ok(l.on and l.an == "on", "the lever is pulled from afar")
	await press("b", 1)
	await off()
	ok(not l.on, "and back again")

func spot(x: int, y: int) -> Vector2: return Vector2((w.room.rect.position + Vector2i(x, y)) * 16) + Vector2(8, 14)

func put(c: Actor, x: int, y: int) -> void:
	c.p = spot(x, y)
	if c is Props.Crate: c.togo = 0
	w.file(c)

func two(first: String, then: String) -> bool:
	## fire one way and hold B, turn, let go of B for the second hook; true when both hooks hold
	pl.face = DIRS[first]
	Ctl.scr.b = true
	await wait(2)
	for i in 40:
		if w.line == null or w.line.st == "taut": break
		await wait(1)
	if w.line == null or w.line.st != "taut":
		Ctl.scr.b = false
		return false
	await press(then, 4)
	await pic("taut_" + then)
	Ctl.scr.b = false
	for i in 40:
		if w.line == null or w.line.st == "both": break
		await wait(1)
	return w.line != null and w.line.st == "both"

func pairs() -> void:
	## (d) two hooks: the two things come together
	var c := by("box")
	var home := c.p
	var iron := by("iron")
	# a crate and a post
	await stand("yard", 10, 6, "right")
	ok(await two("right", "up"), "crate and post are on one line")
	await wait(10)
	await pic("both")
	var from := pl.p
	await press("left", 8)
	ok(pl.p != from, "she walks while they are pulled")
	await off()
	await wait(20)
	ok(c.p in [spot(10, 4), spot(11, 3), spot(9, 3)], "the crate stands beside the post: %s" % ((c.p - spot(10, 3)) / 16))
	# two crates, one to the right and one below
	put(c, 16, 3)
	var o := Props.Crate.new()
	o.e = c.e.duplicate()
	o.e.id = "second"
	o.room = w.room
	w.add(o, spot(12, 8))
	await stand("yard", 12, 3, "right")
	ok(await two("right", "down"), "two crates are on one line")
	await off()
	await wait(20)
	var v := ((c.p - o.p) / 16).abs()
	ok(v.x + v.y == 1, "two crates end side by side: %s" % v)
	# she stands between them
	put(c, 15, 8)
	put(o, 9, 8)
	await stand("yard", 12, 8, "right")
	ok(await two("right", "left"), "one on each side")
	ok(await off() > 0, "it ends")
	ok(absf(c.p.x - o.p.x) == 32, "they stop at her: %s" % (absf(c.p.x - o.p.x) / 16))
	# B drops it, and does not throw anew
	put(c, 16, 8)
	put(o, 8, 8)
	await stand("yard", 12, 8, "right")
	await two("right", "left")
	await press("b", 1)
	await wait(3)
	ok(w.line == null, "B drops the line")
	await wait(20)
	# two posts do not move, and the second hook into nothing leaves the first
	put(c, 15, 8)
	await stand("yard", 12, 8, "right")
	put(o, 2, 2)
	ok(not await two("right", "down"), "the second hook finds nothing")
	await off()
	await wait(20)
	ok(c.p == spot(13, 8), "then the first comes as with one hook: %s" % ((c.p - spot(12, 8)) / 16))
	o.remove()
	c.p = home
	w.file(c)
	ok(iron.p == spot(16, 6), "the iron one never moved")

func foe(k: String, x: int, y: int) -> Foes.Foe:
	## alone in the bare room, awake, and not about to die of one knock
	for o in w.acts:
		if o is Foes.Foe: o.remove()
	return more(k, x, y)

func more(k: String, x: int, y: int) -> Foes.Foe:
	var f: Foes.Foe = Foes.make(k)
	f.room = w.room
	w.add(f, spot(x, y))
	f.calm = 0
	f.hp = 9
	return f

func foes() -> void:
	## (e) one hook brings a light foe to her, dazed; two knock foes together
	for k: String in ["murmur", "gloomgull", "burrback", "clatterbat", "draftmoth"]:
		await stand("bare", 4, 5, "right")
		var f := foe(k, 8, 5)
		f.numb = 6                    # so that it is still there when the hook comes
		if k == "gloomgull":              # circles too high for the hook; a Toll brings it down
			await press("b", 1)
			await off()
			ok(f.numb == 0, "a gull in the air is out of reach")
			f.p = spot(8, 5)
			f.on_toll(pl.p)
			f.kv = Vector2.ZERO
			await wait(25)
		pl.inv = 0
		var hp: int = Game.s.hp
		await press("b", 1)
		await wait(12)
		if k == "murmur": await pic("foe_pull")
		var t := await off()
		ok(t >= 0 and f.p.distance_to(pl.p) < 32, "%s comes to her: %d pixels off" % [k, f.p.distance_to(pl.p)])
		ok(f.numb > 5 and f.hp == 9, "%s is dazed and unhurt" % k)
		ok(Game.s.hp == hp, "%s did not bite" % k)
		pl.inv = 1 << 30
	# what does not come
	for k: String in ["barnaclod", "snarefern"]:
		await stand("bare", 4, 5, "right")
		var f := foe(k, 8, 5)
		var from := f.p
		await press("b", 1)
		await off()
		ok(f.p.distance_to(from) < 14 and f.numb == 0 and f.hp == 9, "%s stays where it is" % k)
	# the shield is torn over
	await stand("bare", 4, 5, "right")
	var f := foe("thimble", 8, 5)
	f.numb = 6
	await press("b", 1)
	await off()
	ok(f.over > 40 and f.p.distance_to(pl.p) < 32, "the thimble lies on its back before her: %d ticks left" % f.over)
	await wait(4)
	f.on_hit(Actor.Hit.new("clapper", 1, Vector2.RIGHT, 3.0, pl))
	ok(f.hp == 8, "and can be hurt")
	# thin
	await stand("bare", 4, 5, "right")
	f = foe("hushling", 8, 5)
	f.numb = 30
	ok(not f.solid_now(), "the hushling is thin")
	await press("b", 1)
	var l := w.line
	await off()
	ok(l.a.far >= 96, "the hook goes through it: %d" % l.a.far)
	# two foes
	await stand("bare", 8, 5, "right")
	f = foe("murmur", 12, 5)
	var g := more("murmur", 4, 5)
	f.numb = 90; g.numb = 90
	ok(await two("right", "left"), "a foe on each hook")
	await wait(3)
	await pic("foes_both")
	await off()
	ok(f.hp == 7 and g.hp == 7, "they knock together: %d and %d left" % [f.hp, g.hp])
	# a beaten one on the line
	await stand("bare", 8, 5, "right")
	f = foe("murmur", 12, 5)
	f.numb = 90
	await press("b", 1)
	await wait(10)
	f.die()
	ok(await off() >= 0 and pl.st == "walk", "a foe that dies lets the line go")
	# a blow
	f = foe("murmur", 13, 5)
	f.numb = 90
	await stand("bare", 8, 5, "right")
	await press("b", 1)
	await wait(12)
	pl.to("hurt")
	await wait(2)
	ok(w.line == null, "a blow ends the pulling")
	await wait(40)
	# a foe and a post, a foe and a crate
	await stand("yard", 10, 6, "up")
	f = foe("murmur", 13, 6)
	put(by("box"), 16, 9)
	f.numb = 90
	ok(await two("right", "up"), "a foe and a post")
	await off()
	ok(f.hp == 7, "it is knocked against the post: %d left, %s" % [f.hp, (f.p - spot(10, 3)) / 16])
	var c := by("box")
	put(c, 14, 6)
	f = foe("murmur", 7, 6)
	f.numb = 90
	await stand("yard", 10, 6, "right")
	ok(await two("right", "left"), "a foe and a crate")
	await off()
	ok(f.hp == 7, "it is knocked against the crate: %d left, crate %s" % [f.hp, (c.p - spot(14, 6)) / 16])
	f.remove()

func irons() -> void:
	## (f) the iron line: nine cells instead of six, and it moves iron
	await ground()
	var iron := by("iron")
	var c := by("box")
	put(c, 13, 8)
	var home := iron.p
	await stand("yard", 8, 6, "right")
	await press("b", 1)
	await wait(4)
	ok(w.line != null and not w.line.iron, "without it she throws the plain line")
	await off()
	ok(iron.p == home, "eight cells are too far for the plain line")
	await stand("yard", 2, 3, "right")
	var from := pl.p
	await press("b", 1)
	await off()
	ok(pl.p == from, "and so is the post")
	Game.s.gear.append("iron_moorline")
	ok(Game.gear("iron_moorline"), "now she has the iron line")
	await stand("yard", 8, 6, "right")
	await press("b", 1)
	await wait(26)
	ok(w.line != null and w.line.iron and w.line.a.got == iron, "it reaches the iron crate over eight cells")
	await pic("iron_crate")
	await off()
	await wait(20)
	ok(iron.p == spot(9, 6), "the iron crate comes to the cell before her, to the pixel: %s" % (iron.p - spot(9, 6)))
	var there := iron.p
	Ctl.scr["right"] = true
	await wait(60)
	Ctl.scr["right"] = false
	ok(iron.p == there, "her hands still cannot push it")
	iron.p = home
	w.file(iron)
	await stand("yard", 6, 6, "right")          # not farther left: there is the pond
	await press("b", 1)
	await wait(4)
	ok(pl.st == "line" and w.line != null, "she throws it at the crate from too far")
	await off()
	ok(iron.p == home, "%d cells are too far for the iron line too" % roundi((home.x - pl.p.x) / 16))
	await stand("yard", 2, 3, "right")
	await press("b", 1)
	await wait(22)
	await pic("iron_zip")
	await off()
	ok(pl.p.x > spot(8, 3).x and pl.st == "walk", "it hauls her to the post over eight cells and the pit: %s" % (pl.p - spot(9, 3)))
	c.p = spot(13, 6)
	w.file(c)
	await stand("yard", 9, 6, "right")
	await press("b", 1)
	await off()
	await wait(20)
	ok(c.p == spot(10, 6), "a wooden crate comes as before")

func tangle() -> void:
	## Rootbell: the crate in its niche, hauled on to the plate with the real line
	await fresh()
	for f: String in ["started", "ravine_seen", "bridge_creaked"]: Game.s.flags[f] = 1
	Game.s.items = ["cob", "moorline"]
	Game.s.item = "moorline"
	Game.s.act = 2
	m.start_map("rootbell")
	await wait(20)
	pl.inv = 1 << 30
	await stand("tangle", 13, 8, "up")
	for a in w.acts: if a is Foes.Foe: a.gone = true
	await hush()
	var c := thing("k", "crate")
	var h := thing("k", "plate")
	ok(c.p == spot(13, 2) and not h.on, "the crate stands in its niche")
	await press("b", 1)
	await wait(5)
	await pic("tangle_hook")
	await until(func() -> bool: return c.p.y > spot(13, 3).y, 60)
	await pic("tangle_arch")
	await until(func() -> bool: return c.p.y > spot(13, 5).y, 60)
	await pic("tangle_haul")
	await off()
	await wait(20)
	ok(c.p == spot(13, 7) and h.on, "one throw from below hauls it out and on to the plate: %s" % (c.p - spot(13, 7)))
	await pic("tangle_done")
	await stand("tangle", 13, 6, "up")
	await pic("tangle_gate")
