extends Bot
## What happens when her last heart is gone (src/defeat.gd) and where she goes on. With a folder as argument it takes pictures.

var dir := ""

func foes() -> int:
	var k := 0
	for a in w.acts:
		if a is Foes.Foe and not a.gone and a.room == w.room: k += 1
	return k

func fall(how: Callable, name_: String, pic := "") -> void:
	## she loses her last heart by `how`; then the button; ends when she can walk again
	var old := w
	Game.s.hp = 1
	pl.inv = 0
	how.call()
	ok(await until(func() -> bool: return m.defeat.on, 200), name_ + ": her last heart ends it")
	ok(m.hold == 1 and m.changing, name_ + ": everything stands still")
	await wait(30)
	ok(pl.visible and pl.spr.visible and w.dark > 0.0 and not m.hud.visible, name_ + ": dark, she is seen, the hearts are not")
	press("a")
	await wait(20)
	ok(w == old, name_ + ": a blow too many of hers does not skip it")
	await until(func() -> bool: return m.defeat.n > Defeat.EAT + 8, 200)
	if pic and dir: await shot(dir + "/" + pic + ".png")
	var t0 := m.t
	press("a")
	ok(await until(func() -> bool: return not m.defeat.on, 200) and m.t - t0 < 60, name_ + ": one button and she goes on at once")
	ok(w != old and m.hold == 0 and not m.changing, name_ + ": the place is built anew")
	ok(Game.s.hp == Game.s.max and pl.st != "dead" and w.dark == 0.0, name_ + ": all her hearts, no dark")
	ok(not Snd.jingle_on(), name_ + ": the sad tune has stopped")
	var p := pl.p
	await press("down", 12)
	if pl.p == p: await press("up", 12)
	if pl.p == p: await press("left", 12)
	ok(pl.p != p, name_ + ": she walks")
	await wait(20)
	ok(m.hud.visible, name_ + ": the hearts are back")

func calm() -> void:
	## through the scene that plays when she comes in
	for i in 400:
		if m.hold == 0 and pl.st == "walk": break
		await press("a")
		await wait(4)

func blow() -> void: pl.on_hit(Actor.Hit.new("foe", 2, Vector2.LEFT))

func play() -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 2: dir = a[2]
	Game.fresh(9)
	Game.s.gear.append("clapper")
	Game.s.flags.started = true
	# a room she walked into over its edge
	for id: String in ["sea_cave", "songsteel_cave", "thornwick_deep"]:
		m.start_map(id)
		await wait(20)
		var best := {}
		for r in w.map.rooms:
			for en in r.ents:
				if en.k == "retry": best = en
		var came := w.came
		ok(came == pl.p and Game.s.map == id and Game.s.at == [int(pl.p.x), int(pl.p.y)], id + ": the way in is written down")
		var f := foes()
		var c := w.map.id
		Game.s.flags["t_kept"] = true
		var d: int = Game.s.deaths
		await calm()
		await press("up", 30)
		await calm()
		await fall(blow, id, "retry_" + id)
		ok(w.map.id == c and w.came.distance_to(came) < 2.0 and foes() == f, id + ": where she came in, the foes awake again")
		ok(Game.s.deaths == d + 1 and Game.s.flags.has("t_kept"), id + ": counted once, nothing she did is lost")
		if best:
			# a boss in her room: right before it
			var spot := Vector2(best.x * 16 + 8, best.y * 16 + 13)
			m.start_map(id, "", spot)
			await wait(5)
			var b := Actor.new()
			b.e = {"k": "boss"}
			b.room = w.room
			w.acts.append(b)
			ok(w.back() == spot, id + ": with a boss in her room, the point before the fight")
			w.acts.erase(b)
			b.free()
			w.came = Vector2.ZERO
			ok(w.back() == Vector2.ZERO, id + ": without it, the way in")
	# drowning
	m.start_map("saltry")
	await wait(20)
	await fall(func() -> void: pl.lose(2), "saltry", "retry_saltry")
	# the sea has come over the spot
	var wet := Vector2.INF
	for y in w.grid.h:
		for x in w.grid.w:
			var q := Vector2(x * 16 + 8, y * 16 + 12)
			if wet == Vector2.INF and w.over(q - Vector2(0, 3)) != 0: wet = q
	ok(wet != Vector2.INF, "saltry has water")
	m.start_map("saltry", "", wet)
	ok(pl.p != wet and w.over(pl.p - Vector2(0, 3)) == 0, "a spot under water: the nearest dry one")
	# over an edge into the next room, and deep water with the last heart
	m.start_map("test")
	await calm()
	ok(await goto(Vector2i(24, 12)), "test: to the pond")
	var p0 := w.came
	await fall(func() -> void: Ctl.scr.down = true; await wait(40); Ctl.scr.down = false, "the pond")
	ok(w.came.distance_to(p0) < 2.0, "the pond: back where she came in, not in the water")
	ok(await goto(Vector2i(38, 8)), "test: to the right edge")
	Ctl.scr.right = true
	await until(func() -> bool: return w.room.name == "b" and w.sl == 0, 300)
	Ctl.scr.right = false
	await wait(5)
	var p1 := w.came
	ok(w.room.name == "b" and p1.distance_to(p0) > 64 and w.came_face == Vector2.RIGHT, "room b: the way in is written down")
	Ctl.scr.right = true
	await wait(30)
	Ctl.scr.right = false
	await fall(blow, "room b")
	ok(w.room.name == "b" and w.came.distance_to(p1) < 2.0 and w.came_face == Vector2.RIGHT, "room b: back at its edge, not at the start of the map")
