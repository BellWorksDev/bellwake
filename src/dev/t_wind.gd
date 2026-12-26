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

func play() -> void:
	await begin()
	await vanes()
	await draught()
