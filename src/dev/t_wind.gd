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

func play() -> void:
	await begin()
	await vanes()
	await draught()
	await others()
	await fires()
	await breath()
	await gaps()
	await kicks()
