extends "res://src/dev/t_ring.gd"
## Floor plates and crates: on main's own ground (dev_push), then Rootbell's room tangle.
## Run: python tools/g.py [--headless] --size 480x320 --time 120 -- test t_push [FOLDER for pictures, only in a window]

func by(n: String) -> Actor: return thing("id", n)

func put(c: Actor, x: int, y: int) -> void:
	c.p = Vector2((w.room.rect.position + Vector2i(x, y)) * 16) + Vector2(8, 14)
	w.file(c)

func cell(c: Actor) -> Vector2i: return Vector2i((c.p - Vector2(0, 7)) / 16) - w.room.rect.position

func sig(n: String) -> int: return len(w.sigs.get(w.room.name, {}).get(n, {}))

func plates() -> void:
	var l := by("light")
	ok(l is Props.Plate and l.an == "off" and not l.on, "the plate is up")
	await at("yard", 4, 4)
	ok(not l.on, "beside it: still up")
	await press("right", 11)
	await wait(3)
	ok(l.on and l.an == "on" and sig("@light") > 0, "she walks on it: down, %s" % l.an)
	await pic("plate_on")
	await press("right", 20)
	await wait(3)
	ok(not l.on and l.an == "off" and sig("@light") == 0, "she walks off: up again")
	# ---- hop over it
	await at("yard", 3, 4)
	pl.p.x += 4
	var down := false
	Ctl.scr.right = true
	await press("r", 1)
	var x0 := pl.p.x
	while pl.st == "hop":
		down = down or l.on
		await wait(1)
	Ctl.scr.right = false
	ok(pl.p.x - x0 > 20 and not down, "a hop over it does not touch it (%.0f pixels)" % (pl.p.x - x0))
	# ---- time
	var t := by("late")
	await at("yard", 5, 8)
	await wait(100)
	ok(t.on, "time=60: down as long as she stands on it")
	await at("yard", 3, 9)
	await wait(40)
	ok(t.on, "and still down 46 ticks later")
	await wait(30)
	ok(not t.on and t.an == "off", "then up")
	# ---- for good
	var g := by("lasting")
	await at("yard", 9, 8)
	await at("yard", 11, 9)
	await wait(20)
	ok(g.on and Game.flag("push_done"), "with a lasting flag it stays down")
	await at("next", 9, 5)
	await wait(60)
	await at("yard", 11, 9)
	g = by("lasting")
	ok(g != null and g.on and g.an == "on", "also when she comes back")
	# ---- heavy
	var h := by("heavy")
	await at("yard", 9, 4)
	await wait(20)
	ok(not h.on and h.an == "heavy" and h.under == 1, "the heavy one does not go down under her")
	await pic("plate_heavy")
	await at("yard", 11, 9)

func play() -> void:
	await begin()
	m.start_map("dev_push")
	await wait(20)
	pl.inv = 1 << 30
	await plates()
	await crates()
	await tangle()

func shove(d: String, k := 40) -> void:
	await press(d, k)
	await wait(6)

func crates() -> void:
	var c := by("box")
	ok(c is Props.Crate and cell(c) == Vector2i(7, 4), "the crate stands at %s" % cell(c))
	await at("yard", 5, 4)
	c.w.file(c)
	pl.p.x += 6
	Ctl.scr.right = true
	await wait(12)
	ok(c.togo == 0 and cell(c) == Vector2i(7, 4), "a short touch does not move it")
	await until(func(): return c.togo == 8, 60)
	ok(c.togo == 8 and pl.an.begins_with("push"), "leaning on it does, and she looks like it: %s" % pl.an)
	await pic("crate_push")
	await until(func(): return c.togo == 0, 30)
	Ctl.scr.right = false
	await wait(3)
	ok(cell(c) == Vector2i(8, 4) and c.p == Vector2(8 * 16 + 8, 4 * 16 + 14), "one whole cell, %s" % c.p)
	var h := by("heavy")
	var g := by("heavy_gate")
	ok(not h.on and g.solid, "the heavy plate still waits")
	await shove("right", 36)
	await wait(6)
	ok(cell(c) == Vector2i(9, 4) and h.on and h.an == "heavyon" and not g.solid, "the crate on it: down, the gate opens")
	await pic("crate_on")
	# ---- the gate waits for a crate and for Cob
	var o := by("low")
	put(o, 12, 2)
	await shove("right", 30)
	ok(cell(c) == Vector2i(10, 4) and not h.on, "pushed on: the plate comes up")
	await wait(20)
	ok(not g.solid, "but the gate does not shut on a crate")
	put(o, 8, 9)
	await wait(4)
	ok(g.solid, "it does when that is gone")
	# ---- water, wall, the edge, somebody, iron
	var u := by("wet")
	await at("yard", 11, 6)
	await shove("right", 80)
	ok(cell(u) == Vector2i(13, 6), "it stops before the water, %s" % cell(u))
	put(o, 8, 9)
	await at("yard", 8, 8)
	await shove("down", 80)
	ok(cell(o) == Vector2i(8, 10), "it goes to the last row but not into the way out, %s" % cell(o))
	var i := by("iron")
	await at("yard", 15, 3)
	await shove("right", 80)
	ok(i.an == "iron" and cell(i) == Vector2i(16, 3), "iron does not move")
	put(c, 8, 6)
	put(o, 9, 6)
	await at("yard", 7, 6)
	await shove("right", 80)
	ok(cell(c) == Vector2i(8, 6) and cell(o) == Vector2i(9, 6), "two in a row do not move")
	ok(not c.slide(Vector2.LEFT), "and it never slides into her")
	# ---- back in their places
	await at("next", 9, 5)
	await wait(60)
	await at("yard", 3, 9)
	c = by("box")
	ok(cell(c) == Vector2i(7, 4) and not by("heavy").on, "back in its place when she comes again")

func tangle() -> void:
	## Rootbell: the line hauls the crate out of its niche on to the plate; then the bell opens the way on
	m.start_map("rootbell")
	await wait(20)
	pl.inv = 1 << 30
	await at("tangle", 12, 8)
	var c := thing("k", "crate")
	var h := thing("k", "plate")
	var n := by("niche_gate")
	var x := by("tangle_gate")
	ok(c != null and h != null and not n.solid and x.solid, "the niche is open, the way on is shut")
	await at("tangle", 14, 2)
	await shove("left", 60)
	ok(cell(c) == Vector2i(13, 2), "from beside it her hands do not get it out")
	await at("tangle", 13, 8)
	await wait(4)
	await pic("tangle_1")
	var k := 0
	while k < 9 and c.slide(Vector2.DOWN):
		await wait(17)
		k += 1
	await wait(12)
	ok(k == 5 and cell(c) == Vector2i(13, 7) and h.on, "hauled from below it comes to lie on the plate, %d steps" % k)
	ok(x.solid, "the way on wants the bell too")
	await at("tangle", 5, 6)
	pl.face = Vector2.UP
	await press("a")
	await wait(40)
	ok(n.solid and not x.solid and x.opened, "bell and crate: the way on is open, the niche shut")
	pl.inv = 0
	await at("tangle", 10, 8)
	await pic("tangle_2")
	pl.inv = 1 << 30
	await at("next" if room("next") else "ring", 9, 6)
	await wait(60)
	await at("tangle", 12, 8)
	ok(cell(thing("k", "crate")) == Vector2i(13, 2) and not by("tangle_gate").solid, "come back: the crate is in the niche, the way on stays open")
