extends Bot
## Cracked walls: closed like the wall beside them; neither the clapper nor a Toll opens them, only a blast, and they stay open.
## Run: python tools/g.py [--headless] --time 90 -- test t_crack [FOLDER for pictures]

const PLACES := ["bellfield", "harrowdown", "millbrook", "saltry_road", "thornwick"]

func pic(n: String) -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 2: await shot(a[2] + "/" + n + ".png")

func wall() -> Actor:
	for a in w.acts:
		if a is Props.Crackwall and not a.gone and a.room == w.room: return a
	return null

func broken() -> bool: return wall() == null or wall().an == "open"      # of a mound the pieces stay lying there

func hush() -> void:
	for i in 30:
		if not m.talk.busy: return
		await press("a")
		await wait(12)

func shut(c: Vector2i) -> bool: return w.blocked(Rect2(c * 16 + Vector2i(3, 6), Vector2(10, 7)), pl)

func play() -> void:
	for n: String in PLACES:
		await fresh()
		m.start_map(n)
		await wait(5)
		var r: Maps.Room = null
		var c := Vector2i.ZERO
		for x: Maps.Room in w.map.rooms:
			for en in x.ents:
				if en.k == "crackwall": r = x; c = Vector2i(en.x, en.y)
		ok(r != null, n + ": found")
		if r == null: continue
		var side := Vector2i.ZERO                # the open side she comes from
		for d: Vector2i in [Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP]:
			if side == Vector2i.ZERO and not w.blocked(pl.box(Vector2((c + d) * 16) + Vector2(8, 13)), pl): side = d
		ok(side != Vector2i.ZERO, n + ": can be reached, from %s" % side)
		pl.p = Vector2((c + side) * 16) + Vector2(8, 13)
		pl.face = -Vector2(side)
		w.enter(r, false)
		await wait(30)
		await hush()
		var h := wall()
		ok(h != null and shut(c), n + ": shut like a wall")
		if h == null: continue
		var at := pl.p
		pl.p += Vector2(side) * 24                # out of the way, so that the wall can be seen
		await wait(3)
		await pic(n + "_shut")
		pl.p = at
		await wait(3)
		w.toll(pl.p, 76.0)
		await wait(70)
		ok(not h.gone and shut(c), n + ": a Toll does not open it")
		for i in 4:
			await press("a")
			await wait(10)
		await wait(40)
		await hush()
		ok(not h.gone and shut(c), n + ": nor does the clapper, not even the third blow")
		h.on_hit(Actor.Hit.new("clapper", 3, Vector2.UP))
		var big := Actor.Hit.new("clapper", 3, Vector2.UP)
		big.big = true
		ok(h.on_hit(big) and not h.gone, n + ": the big blow is answered, but it holds")
		w.strike(Rect2(Vector2(c * 16) - Vector2(8, 8), Vector2(32, 32)), Actor.Hit.new("burst", 6, Vector2.UP))
		await wait(3)
		await pic(n + "_break")
		await wait(60)
		ok(broken() and not shut(c), n + ": a blast opens it")
		await pic(n + "_open")
		m.start_map(n)
		await wait(5)
		pl.p = Vector2((c + side) * 16) + Vector2(8, 13)
		for x: Maps.Room in w.map.rooms:
			if x.name == r.name: w.enter(x, false)
		await wait(10)
		ok(broken() and not shut(c), n + ": still open after coming back")
