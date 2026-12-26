extends "res://src/dev/t_ring.gd"
## Vanes, wind, braziers and the Bellows, on main's own ground (dev_wind).
## Run: python tools/g.py [--headless] --size 480x320 --time 120 -- test t_wind [FOLDER for pictures, only in a window]

func by(n: String) -> Actor: return thing("id", n)
func sig(n: String) -> bool: return len(w.sigs.get(w.room.name, {}).get(n, {})) > 0

func gust(a: Actor, d: Vector2) -> int:
	return w.blow(a.body(), d, pl)

func begin() -> void:
	await fresh()
	Game.s.flags["started"] = 1
	Game.s.act = 7
	m.start_map("dev_wind")
	await wait(10)
	pl.inv = 1 << 30

func vanes() -> void:
	var a := by("v_right")
	ok(a is Props.Vane and a.an == "l" and not a.on, "to=r starts the opposite way, %s" % a.an)
	ok(gust(a, Vector2.DOWN) == 1, "a gust reaches it")
	await wait(12)
	ok(a.an == "d" and not a.on and not sig("@v_right"), "blown down: points down, sends nothing")
	gust(a, Vector2.RIGHT)
	await wait(12)
	ok(a.an == "r" and a.on and sig("@v_right"), "blown right: points right and sends")
	await pic("vane_on")
	gust(a, Vector2.RIGHT)
	await wait(20)
	ok(a.on and a.an == "r" and a.pic.x == a.px, "the same gust again changes nothing")
	pl.p = a.p + Vector2(0, 14)
	pl.face = Vector2.UP
	await press("a")
	await wait(40)
	ok(a.on and a.an == "r", "the clapper does not turn it")
	gust(a, Vector2.LEFT)
	await wait(3)
	ok(a.an == "d" or a.an == "u", "half round goes over a quarter, %s" % a.an)
	await wait(12)
	ok(a.an == "l" and not a.on and not sig("@v_right"), "blown away: it stops")
	gust(a, Vector2.RIGHT)
	var f := by("v_flag")
	gust(f, Vector2.DOWN)
	var t := by("v_time")
	ok(t.an == "u", "dir= says how it starts")
	gust(t, Vector2.LEFT)
	await wait(14)
	ok(f.on and Game.flag("wind_done"), "a flag without @ is set")
	ok(t.on and sig("@v_time"), "time=: on")
	await wait(80)
	ok(not t.on and t.an == "u" and not sig("@v_time"), "time= over: swings back, %s" % t.an)
	await at("calm", 9, 5)
	await wait(60)
	await at("vanes", 9, 8)
	a = by("v_right"); f = by("v_flag")
	ok(a.an == "l" and not a.on and not sig("@v_right"), "with @ it is back at its start after leaving")
	ok(f.an == "d" and f.on, "with a flag it stands as she left it")

func top() -> float: return pl.p.y - w.room.rect.position.y * 16
func lft() -> float: return pl.p.x - w.room.rect.position.x * 16

func draught() -> void:
	# ---- force=2: against it nobody comes through
	await at("gale", 3, 8)
	var s := by("strong")
	ok(s is Props.Wind and s.gale > 0, "it blows from the start")
	await press("up", 90)
	ok(top() > 128 and top() < 140, "walking against the strong one: held at its edge, y %.1f" % top())
	var y := top()
	await press("up", 20)
	ok(absf(top() - y) < 1.5, "and without shaking, %.1f" % (top() - y))
	await pic("wind_strong")
	var best := 999.0
	for i in 5:
		Ctl.scr.up = true
		await press("r")
		for k in 24:
			await wait()
			best = minf(best, top())
	Ctl.scr.up = false
	ok(best > 100, "five dashes against it: no further than y %.1f" % best)
	await at("gale", 3, 3)
	await wait(50)
	ok(top() > 126, "with it: carried down and out, y %.1f" % top())
	# ---- its lever
	await at("gale", 3, 8)
	by("lull").send(true)
	await wait(30)
	ok(s.gale == 0, "the lever: it dies down")
	await press("up", 60)
	ok(top() < 60, "and she walks through, y %.1f" % top())
	by("lull").send(false)
	await wait(30)
	ok(s.gale > 0 and top() > 70, "blows again and carries her off, y %.1f" % top())
	# ---- force=1
	await at("gale", 13, 3)
	await press("left", 40)
	var slow := 13 * 16 + 8 - lft()
	ok(slow > 20 and slow < 36, "against the weak one half as fast: %.1f in 40" % slow)
	await at("gale", 8, 3)
	await wait(30)
	ok(lft() > 8 * 16 + 24, "standing in it: carried aside, %.1f" % (lft() - 8 * 16 - 8))
	await pic("wind_weak")
	# ---- into the pit, and back where it does not blow
	await at("gale", 7, 8)
	await wait(24)
	var dry := pl.p
	pl.p = Vector2(w.room.rect.position * 16) + Vector2(11 * 16 + 8, 8 * 16 + 12)
	var fell := await until(func() -> bool: return pl.st == "fall", 120)
	ok(fell, "carried into the pit")
	await until(func() -> bool: return pl.st == "walk", 200)
	await wait(20)
	ok(pl.p.distance_to(dry) < 3, "she comes back where no wind blows, %s off" % pl.p.distance_to(dry))

func put(k: String, x: int, y: int) -> Foes.Foe:
	var f: Foes.Foe = Foes.make(k)
	f.e = {"_i": 9100 + x, "k": "foe", "kind": k}
	f.room = w.room
	w.add(f, Vector2((w.room.rect.position + Vector2i(x, y)) * 16) + Vector2(8, 12))
	return f

func others() -> void:
	## the strong wind and what else stands in it: a foe, Cob
	await at("gale", 12, 3)
	var top0 := float(w.room.rect.position.y * 16)
	var f := put("thimble", 4, 3)
	await wait(50)
	ok(f.p.y - top0 > 120, "a foe is carried out too, y %.1f" % (f.p.y - top0))
	f.gone = true
	await wait(3)
	await at("gale", 3, 9)
	ok(Cob.start(w, pl.p + Vector2(0, -14)), "Cob goes out below it")
	await until(func() -> bool: return w.cob and w.cob.st == "walk", 60)
	await press("up", 90)
	ok(w.cob.p.y - top0 > 126, "he does not get through either, y %.1f" % (w.cob.p.y - top0))
	await pic("wind_cob")
	w.cob.p = Vector2(pl.p.x, top0 + 60)
	await wait(50)
	ok(w.cob.p.y - top0 > 120, "standing in it he is carried out, y %.1f" % (w.cob.p.y - top0))
	by("lull").send(true)
	await wait(30)
	await press("up", 70)
	ok(w.cob.p.y - top0 < 70, "without wind he walks through, y %.1f" % (w.cob.p.y - top0))
	by("lull").send(false)
	w.cob.home()
	await wait(20)
	ok(pl.st == "walk", "and he is home again")

func fires() -> void:
	await at("fires", 9, 8)
	var a := by("fire_a")
	var draw := by("draw")
	ok(a is Props.Brazier and a.on and a.an == "lit" and sig("@fire_a"), "lit=1 burns and sends from the start")
	ok(a.solid and draw.gale > 0, "it is solid, and it makes its wind")
	await pic("fire_lit")
	pl.p = a.p + Vector2(0, 14)
	pl.face = Vector2.UP
	await press("a")
	await wait(40)
	ok(a.on, "the clapper does not put it out")
	await at("fires", 9, 8)
	ok(gust(a, Vector2.LEFT) == 1, "a gust reaches it")
	await wait(8)
	await pic("fire_out")
	await wait(30)
	ok(not a.on and a.an == "out" and not sig("@fire_a") and draw.gale == 0, "blown out: sends nothing, the wind dies down")
	ok(gust(a, Vector2.LEFT) == 0, "a cold one does not answer")
	a.on_hit(Actor.Hit.new("fire", 1, Vector2.UP, 0.0, null))
	await wait(30)
	ok(a.on and sig("@fire_a") and draw.gale > 0, "flying fire lights it again")
	gust(a, Vector2.UP)
	# ---- time=
	var t := by("fire_t")
	gust(t, Vector2.UP)
	await wait(50)
	ok(not t.on, "time=60: still out after 50")
	await wait(20)
	ok(t.on and sig("@fire_t"), "and burns again after 70")
	var o := by("fire_o")
	ok(not o.on and not sig("@fire_o"), "without lit=1 it is cold")
	o.on_hit(Actor.Hit.new("fire", 1, Vector2.UP, 0.0, null))
	await wait(50)
	ok(o.on, "lit with time=60: burns after 50")
	await wait(20)
	ok(not o.on and not sig("@fire_o"), "and is out after 70")
	# ---- leaving the room
	var f := by("fire_f")
	ok(f.on and Game.flag("wind_fire"), "with a flag it burns and the flag is set")
	gust(f, Vector2.UP)
	await wait(3)
	ok(not Game.flag("wind_fire"), "blown out: the flag is gone")
	await at("vanes", 9, 8)
	await wait(5)
	await at("fires", 9, 8)
	ok(not by("fire_f").on and not Game.flag("wind_fire"), "she comes back: that one is still out")
	ok(by("fire_a").on and by("draw").gale > 0, "the one with a signal burns again")

func breath() -> void:
	## the Bellows themselves, pressed with B
	Game.s.items = ["bellows"]
	Game.s.item = "bellows"
	await at("puff", 5, 2)
	pl.face = Vector2.RIGHT
	var a := by("p_near")
	await press("b")
	ok(pl.st == "blow", "B blows, %s" % pl.st)
	await wait(4)
	await pic("gust")
	await wait(26)
	ok(pl.st == "walk" and a.on, "the gust turned the vane three cells off, she can walk again")
	await at("puff", 5, 5)
	pl.face = Vector2.RIGHT
	pl.p.x -= 12
	await press("b")
	await wait(30)
	ok(by("p_far").on, "a gust flies over a pit")
	await at("puff", 15, 5)
	pl.face = Vector2.UP
	await press("b")
	await wait(14)
	await pic("gust_fire")
	await wait(24)
	ok(not by("p_fire").on, "and puts out a fire")

func gaps() -> void:
	## the dash clears a hole of one cell and never one of two, not even from its very edge
	for d: Vector2 in [Vector2.RIGHT, Vector2.LEFT]:
		await at("puff", 5, 5)
		var edge := Vector2(w.room.rect.position * 16) + Vector2(95.5 if d.x > 0 else 128.0, 88)
		pl.p = edge
		await wait(2)
		pl.hop(d)
		await wait(14)
		print("dash from the edge: %.1f px, %s" % [absf(pl.p.x - edge.x), pl.st])
		ok(pl.st == "fall", "a dash falls into a hole of two cells, %s" % pl.st)
		await wait(80)
		await at("leap", 3, 3)
		var one := Vector2(w.room.rect.position * 16) + Vector2(79.5 if d.x > 0 else 96.0, 72)
		pl.p = one
		await wait(2)
		pl.hop(d)
		await wait(40)
		ok(pl.st == "walk" and absf(pl.p.x - one.x) > 20, "a dash crosses a hole of one cell, %s, %.1f px" % [pl.st, absf(pl.p.x - one.x)])

func kick_at(what: String, cell: Vector2, off: Vector2, d: Vector2, crosses: bool, shot := "") -> void:
	## stands at `cell` moved by `off`, faces d, presses B
	await at("leap", 3, 5)
	var from := Vector2(w.room.rect.position * 16) + cell * 16 + off
	pl.p = from
	pl.face = d
	await wait(2)
	await press("b")
	var first := pl.st
	var top := 0.0
	for i in 40:
		await wait(1)
		top = maxf(top, pl.z)
		if shot != "" and i in [1, 8, 15, 20]: await pic("%s_%d" % [shot, i])
	var far := (pl.p - from).dot(d)
	print("%s: %s, %.1f px, %.1f high, then %s" % [what, first, far, top, pl.st])
	if crosses: ok(first == "kick" and pl.st == "walk" and far > 16 and pl.z == 0 and pl.lands(pl.p), what)
	else: ok(first == "blow" and pl.st == "walk" and absf(far) < 1, what + ": only a gust")

func kicks() -> void:
	## the kick of the Bellows over a gap
	Game.s.items = ["bellows"]
	Game.s.item = "bellows"
	await kick_at("two cells to the right", Vector2(10, 4), Vector2(-0.5, 8), Vector2.RIGHT, true, "kick_r")
	await kick_at("two cells, 9 px from the edge", Vector2(10, 4), Vector2(-9, 8), Vector2.RIGHT, true)
	await kick_at("two cells to the left", Vector2(12, 4), Vector2(0, 8), Vector2.LEFT, true)
	await kick_at("two cells down", Vector2(11, 3), Vector2(0, 2), Vector2.DOWN, true, "kick_d")
	await kick_at("two cells up", Vector2(11, 5), Vector2(0, 3), Vector2.UP, true, "kick_u")
	await kick_at("one cell", Vector2(5, 4), Vector2(-0.5, 8), Vector2.RIGHT, true)
	await kick_at("too far from the edge", Vector2(9, 4), Vector2(2, 8), Vector2.RIGHT, false)
	await kick_at("a wall behind the gap", Vector2(5, 8), Vector2(-0.5, 8), Vector2.RIGHT, false)
	await kick_at("three cells", Vector2(11, 8), Vector2(-0.5, 8), Vector2.RIGHT, false)
	Game.s.gear.append("storm_bellows")
	await kick_at("three cells with the Storm Bellows", Vector2(11, 8), Vector2(-0.5, 8), Vector2.RIGHT, true)
	Game.s.gear.erase("storm_bellows")
	for f in ["weak", "strong"]:
		Game.put("leap_" + f)
		await at("leap", 3, 5)
		await wait(80)                        # the wind has to rise
		var from := Vector2(w.room.rect.position * 16) + Vector2(159.5, 72)
		pl.p = from
		pl.face = Vector2.RIGHT
		await press("b")
		var first := pl.st
		await walk("right", 30)      # she walks on, as a player would
		print("kick against the %s wind: %s, %.1f px, then %s" % [f, first, pl.p.x - from.x, pl.st])
		ok(first == "kick" and (pl.st == "walk" and pl.p.x - from.x > 32) == (f == "weak"), "a kick against the %s wind" % f)
		await wait(80)
		Game.drop("leap_" + f)

func hands() -> void:
	## the Bellows in her hands, all four ways, tick by tick
	Game.s.items = ["bellows"]
	Game.s.item = "bellows"
	for d: Vector2 in [Vector2.DOWN, Vector2.RIGHT, Vector2.UP, Vector2.LEFT]:
		await at("puff", 5, 3)
		await wait(65)                    # she blinks for 60 ticks after arriving
		pl.face = d
		await press("b")
		for i in [1, 3, 8, 16, 20]:
			while pl.st == "blow" and pl.sn < i: await wait(1)
			print("AT hands_%d%d_%02d " % [d.x, d.y, i], pl.get_global_transform_with_canvas().origin, " sn ", pl.sn, " ", pl.st)
			await pic("hands_%d%d_%02d" % [d.x, d.y, i])
		await wait(10)
		ok(pl.st == "walk", "blown towards %s, she can walk again" % d)

func blows() -> void:
	## blown by the key: at a foe, out of the blow into a dash, at a wall, in the wind
	Game.s.items = ["bellows"]
	Game.s.item = "bellows"
	await at("calm", 5, 5)
	await wait(65)
	var f := put("murmur", 9, 5)
	await wait(2)
	var x := f.p.x
	var hp := f.hp
	pl.face = Vector2.RIGHT
	await press("b")
	await wait(8)
	await pic("blow_foe")
	await wait(16)
	ok(f.hp == hp and f.p.x - x > 6, "key: the Murmur goes %d px, health %d" % [f.p.x - x, f.hp])
	f.gone = true
	await at("calm", 5, 5)
	await wait(65)
	pl.face = Vector2.RIGHT
	x = pl.p.x
	await press("b")
	await press("r")
	await wait(2)
	ok(pl.st == "blow", "R right away does not break the blow (%s)" % pl.st)
	while pl.st == "blow" and pl.sn < 10: await wait(1)
	await press("r")
	await wait(2)
	ok(pl.st == "hop", "R after tick 8 dashes out of it (%s)" % pl.st)
	await wait(4)
	await pic("blow_dash")
	await wait(30)
	ok(pl.st == "walk" and absf(pl.p.x - x) > 16, "dash out of the blow: %d px, then %s" % [pl.p.x - x, pl.st])
	await at("calm", 2, 5)
	await wait(65)
	pl.face = Vector2.LEFT
	await press("b")
	await wait(3)
	await pic("blow_wall")
	await wait(30)
	ok(w.room.rect.has_point(Vector2i(pl.p / 16)) and pl.st == "walk", "at a wall: over, she walks (%s)" % pl.st)
	var left := 0
	for a in w.acts: if a is Bellows.Gust and not a.gone: left += 1
	ok(left == 0, "no gust is left at the wall")
	await at("gale", 8, 3)
	pl.face = Vector2.LEFT
	await wait(65)
	await at("gale", 8, 3)
	x = pl.p.x
	await press("b")
	await wait(12)
	await pic("blow_wind")
	var mid := pl.p.x - x
	await wait(16)
	ok(pl.st == "walk", "in the wind: moved %d px while blowing, %d px after, %s" % [mid, pl.p.x - x, pl.st])

func flue() -> void:
	## the real room: the headwind in the way up, shut by the lever
	Game.s.flags["met_tamsin"] = 1
	Game.s.flags["tamsin_joined"] = 1
	m.start_map("galeworks")
	await wait(10)
	pl.inv = 1 << 30
	for turn in 2:
		var t := "" if turn == 0 else "after leaving: "
		await at("flue", 9, 7)
		var s := thing("k", "wind")
		ok(s != null and s.gale > 0, t + "it blows")
		if s == null: return
		await press("up", 120)
		ok(w.room.name == "flue" and top() > 72, t + "walking up: held at y %.1f in %s" % [top(), w.room.name])
		var best := 999.0
		for i in 5:
			Ctl.scr.up = true
			await press("r")
			for k in 24:
				await wait()
				best = minf(best, top())
		Ctl.scr.up = false
		ok(w.room.name == "flue" and best > 40, t + "five dashes: no further than y %.1f" % best)
		await pic("flue_%d" % turn)
		await at("flue", 5, 5)
		await press("up", 6)
		await press("a")
		await wait(40)
		ok(s.gale == 0, t + "the lever shuts it")
		await at("flue", 9, 7)
		await press("up", 130)
		ok(w.room.name == "ledge", t + "she walks up into %s" % w.room.name)
		await wait(40)

func rare() -> void:
	## a gust on a buried, a springing, a dying foe; the Bellows in a grey place
	Game.s.items = ["bellows"]
	Game.s.item = "bellows"
	for q in ["sink", "glide", "aim", "spring", "tired"]:
		await at("calm", 5, 5)
		var f := put("brinelurk", 8, 5)
		await wait(2)
		f.goal = Vector2.LEFT
		f.to(q)
		await wait(4)
		var x := f.p.x
		var hp := f.hp
		var n := gust(f, Vector2.RIGHT)
		await wait(1)
		var then := f.st
		await wait(15)
		if q in ["sink", "glide", "aim"]:
			ok(n == 0 and f.p.x - x < 3 and f.hp == hp, "Brinelurk, %s: it goes over it (%d px, %s)" % [q, f.p.x - x, f.st])
		else:
			ok(n == 1 and then == "tired" and f.p.x - x > 6 and f.z == 0 and f.hp == hp, "Brinelurk, %s: shoved %d px, lies there %s, z %.1f" % [q, f.p.x - x, then, f.z])
			await wait(70)
			ok(f.st != "tired", "and it gets up again (%s)" % f.st)
		f.gone = true
		await wait(2)
	for k in ["thimble", "murmur", "brinelurk"]:
		await at("calm", 5, 5)
		var f := put(k, 8, 5)
		await wait(2)
		f.die()
		await wait(2)
		var x := f.p.x
		var n := gust(f, Vector2.RIGHT)
		await wait(5)
		ok(n == 0 and f.st == "die" and absf(f.p.x - x) < 1.5, "%s, already down: stays (%d px, %s)" % [k, f.p.x - x, f.st])
		await wait(90)
		ok(not is_instance_valid(f) or f.gone, "and is gone afterwards")
	await at("calm", 5, 5)
	await wait(65)
	pl.inv = 0                         # no blinking in the pictures
	w.room.o["grey"] = "started"
	w.mood()
	await wait(40)
	for d: Vector2 in [Vector2.DOWN, Vector2.RIGHT, Vector2.UP]:
		pl.face = d
		await press("b")
		await wait(8)
		ok(w.greyed and pl.arm.material == pl.spr.material, "grey place: the Bellows keep their colours as she does")
		await pic("grey_%d%d" % [d.x, d.y])
		await wait(40)
	w.room.o.erase("grey")
	w.mood()

func works() -> void:
	Game.s.flags["met_tamsin"] = 1
	Game.s.flags["tamsin_joined"] = 1
	Game.s.items = ["bellows"]
	Game.s.item = "bellows"
	m.start_map("galeworks")
	await wait(10)
	pl.inv = 1 << 30

func hold(keys: Array, cond: Callable, most: int) -> bool:
	## holds the keys until cond is true or `most` ticks are over
	for k in keys: Ctl.scr[k] = true
	var n := 0
	while n < most and not cond.call(): await wait(); n += 1
	for k in keys: Ctl.scr[k] = false
	return cond.call()

func ledge() -> void:
	## the real room: wind from the side along the pit, the key at the far end
	await works()
	var fell := [false]
	await at("ledge", 4, 9)
	await press("up", 26)
	for i in 60:
		await wait()
		if pl.st in ["fall", "sink"]: fell[0] = true
	ok(fell[0], "straight up along the hole and then standing still: blown in")
	await until(func() -> bool: return pl.st == "walk", 120)
	ok(pl.st == "walk" and w.room.name == "ledge", "back on her feet in %s at %.0f,%.0f" % [w.room.name, lft(), top()])
	await at("ledge", 2, 9)
	pl.inv = 1 << 30
	ok(await hold(["up"], func() -> bool: return top() < 112, 90) and pl.st == "walk", "from the wall straight up to the calm step: %.0f,%.0f %s" % [lft(), top(), pl.st])
	await wait(20)
	var x0 := lft()
	await wait(30)
	ok(absf(lft() - x0) < 1.0, "the step is calm (%.1f)" % (lft() - x0))
	await pic("ledge_step")
	await hold(["left"], func() -> bool: return lft() < 42, 40)
	ok(await hold(["up"], func() -> bool: return top() < 54, 90) and pl.st == "walk", "past the second one: %.0f,%.0f %s" % [lft(), top(), pl.st])
	for i in 12:
		await hold(["right"], func() -> bool: return lft() > 128, 20)
		if i % 3 == 0: print("  at %.0f,%.0f %s" % [lft(), top(), pl.st])
	ok(await hold(["right", "up"], func() -> bool: return lft() > 200, 200) and pl.st == "walk", "along the top past the wind from above: %.0f,%.0f %s" % [lft(), top(), pl.st])
	await pic("ledge_top")
	var c := by("ledge_key")
	ok(c != null, "the chest is there")
	ok(await hold(["right"], func() -> bool: return lft() > 236, 60), "to the chest: %.0f,%.0f" % [lft(), top()])

func embers() -> void:
	## the real room: two fires hold a wind in the way down; blown out one by one it dies
	await works()
	await at("embers", 9, 5)
	var way: Actor = null
	for a in w.acts:
		if a is Props.Wind and a.room == w.room and a.e.get("dir") == "u": way = a
	ok(way != null and way.gale > 0, "the wind in the way down blows")
	await press("down", 100)
	ok(w.room.name == "embers" and top() < 130, "walking down against it: held at y %.1f" % top())
	for q in [4, 15]:
		await at("embers", q, 6)
		var ok_up := await hold(["up"], func() -> bool: return top() < 66, 120)
		ok(ok_up, "up to the fire at %d through its wind: y %.1f" % [q, top()])
		await pic("embers_%d" % q)
		pl.face = Vector2.UP
		await press("b")
		await wait(40)
		ok(not sig("@fire_" + ("a" if q == 4 else "b")), "blown out")
		ok((way.gale > 0) == (q == 4), "the wind in the way: %.1f" % way.gale)
	await pic("embers_out")
	await at("embers", 9, 6)
	await press("down", 110)
	ok(w.room.name != "embers", "and down she goes into %s" % w.room.name)

func strip(what: String, a: Actor, up: float, size: Vector2i, count: int, step: int) -> void:
	## one picture of `count` cuts around the thing, `step` ticks apart, side by side: to judge a motion
	var all: Image = null
	for i in count:
		if DisplayServer.get_name() != "headless":
			var sp: float = m.speed
			m.speed = 0
			for k in 3: await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image()
			m.speed = sp
			var f := im.get_width() / w.vs.x
			var c := Vector2i(((a.p - w.cam.floor() - Vector2(0, up)) * f).round())
			var sz := size * int(f)
			if all == null: all = Image.create(sz.x * count, sz.y, false, im.get_format())
			all.blit_rect(im, Rect2i(c - sz / 2, sz), Vector2i(sz.x * i, 0))
		await wait(step)
	var a2 := OS.get_cmdline_user_args()
	if all and a2.size() > 2: all.save_png(a2[2] + "/" + what + ".png")

func roots() -> void:
	## the real room: the vane opens the gate of roots, which plays its opening once and lets her through
	await works()
	Game.s.flags["anvilhead_done"] = 1
	await at("vanes", 2, 7)                   # left of the vane: it must point right
	var g := by("vane_gate")
	ok(g != null and g.solid, "the gate of roots is shut")
	await press("right", 4)
	await strip("roots_shut", g, 12, Vector2i(64, 48), 1, 1)
	await press("b")
	ok(await until(func() -> bool: return g.turn, 90), "the vane turned, the gate opens")
	ok(not g.solid, "free at once")
	await strip("roots_open", g, 12, Vector2i(64, 48), 7, 6)
	ok(not g.turn, "open now, the motion ran once")
	await at("vanes", 7, 6)
	ok(await hold(["up"], func() -> bool: return top() < 40, 120), "she walks through: y %.1f" % top())
	await at("embers", 9, 6)
	await at("vanes", 9, 2)
	g = by("vane_gate")
	ok(not g.solid and not g.turn, "open without a motion when she comes back")
	# a brazier blown out smokes with the wind
	await at("embers", 4, 6)
	await hold(["up"], func() -> bool: return top() < 66, 120)
	var b: Actor = null
	for a in w.acts:
		if a is Props.Brazier and a.room == w.room and a.p.x - w.room.rect.position.x * 16 < 100: b = a
	pl.face = Vector2.UP
	await press("b")
	ok(await until(func() -> bool: return b.smoke > 0, 60), "it smokes")
	await strip("smoke", b, 20, Vector2i(48, 64), 8, 14)

func play() -> void:
	await begin()
	if OS.get_cmdline_user_args().has("roots"): await roots(); return
	if OS.get_cmdline_user_args().has("ledge"): await ledge(); return
	if OS.get_cmdline_user_args().has("embers"): await embers(); return
	if OS.get_cmdline_user_args().has("rare"): await rare(); return
	if OS.get_cmdline_user_args().has("flue"): await flue(); return
	if OS.get_cmdline_user_args().has("blows"): await blows(); return
	if OS.get_cmdline_user_args().has("hands"): await hands(); return
	await vanes()
	await draught()
	await others()
	await fires()
	await breath()
	await gaps()
	await kicks()
