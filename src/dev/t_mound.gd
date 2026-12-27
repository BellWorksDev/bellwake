extends Bot
## A cracked wall with another picture (look=mound): whole, broken by a blast, its pieces lie flat and stay, also after saving and loading.
## Run: python tools/g.py [--headless] --size 480x320 --time 40 -- test t_mound [FOLDER for pictures]

const C := Vector2i(70, 8)

func pic(n: String) -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 2: await shot(a[2] + "/" + n + ".png")

func mound() -> Actor:
	for a in w.acts:
		if a is Props.Crackwall and not a.gone and a.e.x == C.x: return a
	return null

func shut() -> bool: return w.blocked(Rect2(C * 16 + Vector2i(3, 6), Vector2(10, 7)), pl)

func into() -> void:
	## into its room; the map itself may not say look= yet
	for x: Maps.Room in w.map.rooms:
		for en in x.ents:
			if en.k == "crackwall" and en.x == C.x:
				en.look = "mound"
				var old := mound()
				if old: old.remove()
				pl.p = Vector2(C * 16) + Vector2(8, 29)
				if w.room != x: w.enter(x, false)
				if mound() == null: w.spawn(en, x, 9000)
	await wait(20)

func play() -> void:
	fresh()
	m.start_map("bellfield")
	await wait(5)
	await into()
	var h := mound()
	ok(h != null and h.sheet == "mound" and h.an in ["idle", "top"] and shut(), "whole and shut")
	if h == null: return
	await pic("mound_whole")
	w.strike(Rect2(Vector2(C * 16) - Vector2(8, 8), Vector2(32, 32)), Actor.Hit.new("burst", 6, Vector2.UP))
	await wait(70)
	ok(not h.gone and h.an == "open" and h.z_index < 0 and not shut(), "a blast opens it, the pieces lie there")
	ok(not h.on_hit(Actor.Hit.new("burst", 6, Vector2.UP)), "a second blast finds nothing to break")
	w.toll(pl.p, 76.0)
	await wait(20)
	var y := pl.p.y
	await walk("up", 16)
	ok(pl.p.y < y - 12, "she walks over it")
	await pic("mound_open")
	Game.save()
	var n: int = Game.slot
	fresh()
	ok(not "bellfield_mound" in str(Game.s), "a new game knows nothing of it")
	ok(m.go_on(n), "loaded")
	await wait(40)
	await into()
	h = mound()
	ok(h != null and h.an == "open" and not shut(), "still open after saving and loading")
	await pic("mound_loaded")
