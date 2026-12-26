extends Bot
## Pots and bushes: a blow breaks them and frees the way, a filled one pays once in a game, all stand whole again when she comes back.
## Run: python tools/g.py [--headless] --time 60 -- test t_pot [FOLDER for pictures]

const PLACES := [["millbrook", 23, 30], ["millbrook", 23, 4], ["thornwick", 24, 7], ["sea_cave", 12, 39]]      # each holds brass:5
const LOOKS := [["pot", "idle"], ["pot", "blue"], ["bush", "green"], ["bush", "berry"], ["bush", "marsh"], ["bush", "moor"], ["bush", "ash"], ["bush", "snow"], ["bush", "rock"]]

func pic(n: String) -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 2: await shot(a[2] + "/" + n + ".png")

func at_cell(c: Vector2i) -> Actor:
	for a in w.acts:
		if a is Props.Pot and not a.gone and a.e.x == c.x and a.e.y == c.y and a.room == w.room: return a
	return null

func shut(c: Vector2i) -> bool: return w.blocked(Rect2(c * 16 + Vector2i(4, 6), Vector2(8, 6)), pl)

func hush() -> void:
	## click a line of text away
	for i in 30:
		if not m.talk.busy: return
		await press("a")
		await wait(12)

func worth() -> int:
	## the brass lying about; takes it away
	var s := 0
	for a in w.acts:
		if a is Foes.Drop and not a.gone:
			s += Foes.Drop.WORTH.get(a.kind, 0)
			a.gone = true
	return s

func stand(c: Vector2i) -> bool:
	## beside the cell, looking at it
	for d: Vector2i in [Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP]:
		var q := Vector2((c + d) * 16) + Vector2(8, 13)
		if w.blocked(pl.box(q), pl) or not w.grid.inside(c.x + d.x, c.y + d.y): continue
		pl.p = q
		pl.face = -Vector2(d)
		return true
	return false

func enter(r: String) -> void:
	for x: Maps.Room in w.map.rooms:
		if x.name == r: w.enter(x, false)

func play() -> void:
	for q: Array in PLACES:
		var c := Vector2i(q[1], q[2])
		var n := "%s %d,%d" % q
		await fresh()
		m.start_map(q[0])
		await wait(5)
		if m.talk.busy: await until(func() -> bool: return not m.talk.busy, 5)
		var r: Maps.Room = null
		for x: Maps.Room in w.map.rooms:
			for en in x.ents:
				if en.k in ["pot", "bush"] and en.x == c.x and en.y == c.y and en.get("drop") == "brass:5": r = x
		ok(r != null, n + ": found")
		if r == null: continue
		pl.p = Vector2(c * 16) + Vector2(8, 28)
		enter(r.name)
		await wait(40)
		await hush()
		var a := at_cell(c)
		ok(a != null and shut(c), n + ": stands there and blocks")
		if a == null: continue
		ok(stand(c), n + ": she can stand beside it")
		await wait(2)
		await pic(q[0] + str(c.y) + "_whole")
		w.toll(pl.p, 76.0)
		await wait(60)
		ok(shut(c), n + ": a Toll does nothing")
		ok(not a.on_hit(Actor.Hit.new("spit", 2, Vector2.UP)) and shut(c), n + ": nor does a foe's shot")
		stand(c)
		await press("a")
		await wait(4)
		await pic(q[0] + str(c.y) + "_break")
		ok(not shut(c), n + ": one blow, and the way is free")
		var paid := worth()                    # her blow is wide: a plain neighbour may break with it and add a brass
		ok(paid >= 5 and paid <= 7, n + ": five brass, lying there %d" % paid)
		await wait(60)
		await pic(q[0] + str(c.y) + "_rest")
		pl.p = Vector2(c * 16) + Vector2(8, 13)
		await wait(3)
		await pic(q[0] + str(c.y) + "_on")
		for i in 6:                            # away and back, six times: never the five again
			m.start_map(q[0])
			await wait(3)
			pl.p = Vector2(c * 16) + Vector2(8, 28)
			enter(r.name)
			await wait(12)
			var b := at_cell(c)
			if b == null or not shut(c):
				ok(false, n + ": whole again after coming back")
				break
			b.on_hit(Actor.Hit.new("clapper", 2, Vector2.UP))
			var got := worth()
			if got > 1: ok(false, n + ": paid again, %d" % got)
		ok(w.room.name == r.name, n + ": six times back, whole each time and never paid again")
	# leaving through another room of the same map
	await fresh()
	m.start_map("sea_cave")
	await wait(5)
	var here := ""
	var there := ""
	for x: Maps.Room in w.map.rooms:
		for en in x.ents:
			if en.k == "pot" and en.x == 12 and en.y == 39: here = x.name
	for x: Maps.Room in w.map.rooms:
		if x.name != here: there = x.name
	enter(here)
	await wait(10)
	var old := at_cell(Vector2i(12, 39))
	old.on_hit(Actor.Hit.new("clapper", 2, Vector2.UP))
	await wait(3)
	ok(at_cell(Vector2i(12, 39)) == old and old.an == "pot" and not old.solid, "what is left of it lies there")
	enter(there)
	await wait(90)
	enter(here)
	await wait(90)
	ok(at_cell(Vector2i(12, 39)) != null and at_cell(Vector2i(12, 39)).an == "idle", "whole again after the next room")
	# how often the plain ones give something
	var c1 := 0
	var c2 := 0
	for h in 2:
		if h: Game.s.hp = 2
		for i in 400:
			var o := Props.make("pot", {"k": "pot", "x": 0, "y": 0})
			o.e = {"k": "pot", "x": 0, "y": 0}
			o.room = w.room
			w.add(o, Vector2(-200, -200))
			o.on_hit(Actor.Hit.new("clapper", 2, Vector2.UP))
			o.gone = true
			for a in w.acts:
				if a is Foes.Drop and not a.gone:
					if a.kind == "chime":
						if h: c2 += 1
						else: c1 += 1
					a.gone = true
			if i % 20 == 0: await wait(1)
	ok(c1 > 40 and c1 < 90 and c2 > 110 and c2 < 170, "chimes from 400 plain pots: %d, when she is hurt %d" % [c1, c2])
	# a bush without a look of its own takes that of its place
	await fresh()
	m.start_map("millbrook")
	await wait(5)
	var th0: String = w.room.o.get("theme", "town")
	for q: Array in [["town", "green"], ["wood", "green"], ["marsh", "marsh"], ["moor", "moor"], ["ash", "ash"], ["snow", "snow"]]:
		w.room.o["theme"] = q[0]
		var o := Props.make("bush", {"k": "bush", "x": 0, "y": 0})
		o.e = {"k": "bush", "x": 0, "y": 0}
		o.room = w.room
		w.add(o, pl.p + Vector2(30, 0))
		ok(o.an == q[1], "bush in %s: %s" % [q[0], o.an])
		o.gone = true
	w.room.o["theme"] = th0
	# every look side by side
	await fresh()
	m.start_map("millbrook")
	await wait(5)
	await hush()
	for k in 2:
		var i := 0
		for l: Array in LOOKS:
			var en := {"k": l[0], "x": 0, "y": 0, "anim": l[1]}
			var o := Props.make(l[0], en)
			o.e = en
			o.room = w.room
			w.add(o, pl.p + Vector2(i * 20 - 80, -26 + k * 48))
			ok(o.sheet == l[0] and o.an == l[1], "look " + l[1])
			if k: o.on_hit(Actor.Hit.new("clapper", 2, Vector2.UP))
			if k: ok(o.gone if l[1] == "rock" else o.sheet == "broken", "broken " + l[1])
			i += 1
	await wait(30)
	await pic("looks")
