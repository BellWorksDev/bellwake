extends "res://src/dev/t_cob.gd"
## Cob where it gets tight: walls, water, the tide, foes, things he brings, the room's edge. Then his ways in the Sea Cave
## and in Thornwick. Run: python tools/g.py [--headless] --time 200 -- test t_cob2 [FOLDER]

func out() -> Cob:
	await press("b")
	await until(func() -> bool: return w.cob != null and w.cob.st == "walk", 40)
	return w.cob

func back() -> void:
	if w.cob: await press("b")
	await wait(4)

func foe(k: String, c: Vector2) -> Foes.Foe:
	var f: Foes.Foe = Foes.make(k)
	f.room = w.room
	f.e = {}
	w.add(f, c)
	f.calm = 0
	return f

func play() -> void:
	await fresh()
	Game.gain("item", "cob")
	m.start_map("test")
	await wait(5)
	w.tide(false)
	var flat := Vector2(33 * 16 + 8, 12 * 16 + 8)
	pl.face = Vector2.RIGHT
	var c: Cob = await out()
	ok(c != null, "he is out")
	if not c: return
	c.p = flat
	await wait(2)
	await press("right", 60)
	ok(w.cob == c and w.over(c.p) == 0 and c.p.x < 35 * 16, "deep water stops him at %s" % c.p)
	c.p = flat
	w.tide(true)
	await wait(5)
	ok(w.cob == null and pl.st == "walk", "the tide comes in under him: he is back")
	await wait(80)

	m.start_map("dev_map")
	await wait(5)
	for a in w.acts.duplicate():
		if a is Foes.Foe: a.remove()
	await wait(2)
	# a wall before her: he comes out nearer to her, or not at all, but never inside it
	var walls := 0
	var good := 0
	var r: Rect2i = Rect2i(w.room.px())
	for y in range(r.position.y / 16 + 1, r.end.y / 16 - 1):
		for x in range(r.position.x / 16 + 1, r.end.x / 16 - 1):
			if walls >= 6 or not open(Vector2i(x, y)) or open(Vector2i(x + 1, y)): continue
			pl.p = Vector2(x * 16 + 8, y * 16 + 12)
			pl.face = Vector2.RIGHT
			if pl.st != "walk": continue
			walls += 1
			await press("b")
			await wait(20)
			if w.cob == null or w.cob.free_at(w.cob.p): good += 1
			await back()
	ok(walls >= 3 and good == walls, "set down before a wall %d times, never inside it (%d)" % [walls, good])
	# a wide free place
	var at := Vector2i(-1, -1)
	for y in range(r.position.y / 16 + 2, r.end.y / 16 - 2):
		for x in range(r.position.x / 16 + 2, r.end.x / 16 - 7):
			var free := at.x < 0
			for i in 6:
				for j in [-1, 0, 1]: free = free and open(Vector2i(x + i, y + j))
			if free: at = Vector2i(x, y)
	ok(at.x > 0, "a free place at %s" % at)
	var o := Vector2(at * 16) + Vector2(8, 12)
	pl.p = o; pl.face = Vector2.RIGHT
	c = await out()
	var f := foe("brinelurk", o + Vector2(44, 0))
	f.numb = 0
	var hp: int = f.hp
	c.p = f.p - Vector2(13, 0); c.face = Vector2.RIGHT
	await press("a")
	await wait(8)
	ok(f.hp == hp and f.numb > 0, "his pinch trips a foe and does not wound it (numb %d, health %d of %d)" % [f.numb, f.hp, hp])
	f.numb = 0
	c.p = f.p + Vector2(2, 1)
	c.inv = 0
	var hidden: bool = await until(func() -> bool: return c.st == "hide", 200)
	ok(hidden and Game.s.hp == 16, "a foe that touches him makes him hide")
	f.remove()
	await until(func() -> bool: return c.st == "walk", 100)
	# he brings what is not brass
	var e := {"k": "take", "a": "k_doll".trim_prefix("k_"), "x": at.x + 5, "y": at.y}
	var t := Props.make("take", e)
	t.room = w.room
	t.e = e
	w.add(t, o + Vector2(80, 0))
	await wait(2)
	c.p = t.p
	await wait(8)
	ok(w.cob == null and m.talk.busy, "something precious: he is back and she holds it up")
	await read()
	await wait(20)
	ok("doll" in Game.s[Cond.LISTS.keep] and pl.st == "walk", "and has it")
	# the edge of the room
	c = await out()
	for d: Array in [["left", Vector2(r.position.x + 5, 0)], ["right", Vector2(r.end.x - 5, 0)]]:
		await press(d[0], 400)
	ok(w.cob == c and Rect2(r).has_point(c.p), "he does not leave the room (%s in %s)" % [c.p, r])
	# a map change while he is out
	m.start_map("dev_town")
	await wait(20)
	ok(w.cob == null and pl.st == "walk", "a new map: he is with her")
	await caves()

func hole(map: String, from: String, to: String, n: String) -> Cob:
	## Nell before the hole, sends him through
	if map == "thornwick": Game.put("wren_path")
	m.start_map(map, from)
	await wait(20)
	var a := one("crabhole", from)
	var b := one("crabhole", to)
	ok(a != null and b != null, "%s: both holes" % map)
	if not a or not b: return null
	for x in w.acts.duplicate():                      # a foe that hits her calls him back: not what is tested here
		if x is Foes.Foe: x.remove()
	for d: Vector2 in [Vector2(0, 14), Vector2(0, -10), Vector2(14, 0), Vector2(-14, 0)]:
		pl.p = a.p + d; pl.face = -d.normalized()
		if not w.blocked(pl.box(), pl): break
	ok(not w.blocked(pl.box(), pl), "%s: she can stand before it" % from)
	await press("a")
	await wait(100)
	ok(w.cob != null and w.cob.p.distance_to(b.p) < 16, "he comes out at %s" % to)
	await pic(n)
	return w.cob

func caves() -> void:
	var c: Cob = await hole("sea_cave", "fog_a", "fog_b", "fog")
	if c:
		var t := one("take", "fog_brass")
		var had: int = Game.s.brass
		if t: c.p = t.p
		await wait(20)
		ok(Game.s.brass == had + 20, "he fetches the brass in the fog room")
		# and the room's edge: the way out on the right is open for her, not for him
		var r := w.room.px()
		for y in range(int(r.position.y) + 8, int(r.end.y), 4):
			if not w.over(Vector2(r.end.x - 12, y)) and c.free_at(Vector2(r.end.x - 12, y)): c.p = Vector2(r.end.x - 12, y); break
		await press("right", 60)
		ok(w.cob == c and c.p.x < r.end.x - 3 and c.p.x > r.end.x - 13, "the room's edge stops him (%s, edge %d)" % [c.p, r.end.x])
		await back()
	for v: Array in [["root", "root_latch", "root_gate"], ["lodge", "lodge_latch", "lodge_gate"]]:
		c = await hole("thornwick", v[0] + "_a", v[0] + "_b", v[0])
		if not c: continue
		var l: Actor
		for a in w.acts: if a.e.get("k") == "lever" and v[1] in str(a.e): l = a
		ok(l != null, "the lever %s" % v[1])
		if not l: continue
		var way := await reach(c, l)
		ok(way, "he walks to it")
		await press("a")
		await wait(40)
		var g := one("gate", v[2])
		if v[0] == "root":
			await back()
			await wait(5)
			ok(m.talk.busy, "back with her, the place she stands in plays its scene")
			await until(func() -> bool: return not m.talk.busy, 900)
			for i in 12: if m.talk.busy: await read()
			await wait(30)
		ok(l.on and g != null and not g.solid, "%s is open" % v[2])
		await pic(v[0] + "2")
		await back()
		await wait(5)
		ok(pl.st == "walk" or m.talk.busy, "she goes on")
		if v[0] == "lodge":
			# from the lane through the gate, over the hole, to the chest
			var ch := one("chest")
			pl.p = Vector2(14 * 16 + 8, 15 * 16 + 4)
			await press("up", 40)
			ok(pl.p.y < 13 * 16, "she walks through the gate over the hole (%s)" % pl.p)
			await press("right", 14)
			await press("up", 12)
			await pic("lodge3")
			ok(w.near(pl.p + pl.face * 8 - Vector2(0, 3), pl) == ch, "she stands at the chest (%s)" % pl.p)

func reach(c: Cob, l: Actor) -> bool:
	## a way for him over free places, 4 px apart, walked with the pad
	var from := {Vector2i.ZERO: Vector2i.ZERO}
	var q: Array[Vector2i] = [Vector2i.ZERO]
	var o := c.p
	var end := Vector2i(999, 0)
	var i := 0
	while i < q.size() and i < 9000:
		var x := q[i]
		i += 1
		for d: Vector2i in [Vector2i.UP, Vector2i.LEFT, Vector2i.RIGHT, Vector2i.DOWN]:
			c.p = o + Vector2(x * 4); c.face = d
			if c._lever() == l: end = x; break
			var y := x + d
			if not from.has(y) and c.free_at(o + Vector2(y * 4)) and c.free_at(o + Vector2(y * 4 - d * 2)): from[y] = x; q.append(y)
		if end.x != 999: break
	var f := c.face
	c.p = o
	if end.x == 999: return false
	var way: Array[Vector2i] = []
	while end != from[end]: way.push_front(end); end = from[end]
	for x in way:
		var to := o + Vector2(x * 4)
		for k in 30:
			var d := to - c.p
			if d.length() < 1.6: break
			Ctl.scr.left = d.x < -1; Ctl.scr.right = d.x > 1; Ctl.scr.up = d.y < -1; Ctl.scr.down = d.y > 1
			await m.ticked
	_stop()
	await m.ticked
	c.face = f
	return c._lever() == l
