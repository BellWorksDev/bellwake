extends Bot
## The six foes where they really stand. Goes to every one of them on a map, stays near it for 15 seconds and watches it: never in
## a wall, never out of its room, it attacks and comes to its weak moment. Saves a picture of the warning and of the weak moment.
## Run: python tools/g.py [--headless] --time 170 -- test t_wild FOLDER|- MAP [act=N] [story flags]

const WARN := ["rattle", "curl", "tremble", "clatter", "fan", "breath"]
const WEAK := ["over", "dizzy", "stuck", "low", "tired", "after"]
const SIX := ["thimble", "burrback", "snarefern", "clatterbat", "draftmoth", "hushling"]

func spot(f: Actor) -> Vector2:
	## a free cell a few steps from the foe, on its level: as far to the side as she may stand and still be seen by it
	var c := Vector2i((f.p - Vector2(0, 4)) / 16)
	var tries: Array[Vector2i] = []
	for r: int in ([2] if f.e.a == "snarefern" else [3, 4, 2, 5]):
		for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.DOWN, Vector2i.UP]: tries.append(d * r)
	for d in tries:
		var s := d.sign()
		var free := true
		for i in range(1, maxi(absi(d.x), absi(d.y)) + 1): free = free and open(c + s * i)
		if free: return Vector2((c + d) * 16) + Vector2(8, 13)
	return Vector2.INF

func inwall(f: Actor) -> bool:
	var b := f.box()
	for q: Vector2 in [b.position, b.position + Vector2(b.size.x - 0.1, 0), b.end - Vector2(0.1, 0.1), Vector2(b.position.x, b.end.y - 0.1)]:
		if w.grid.wall(floori(q.x / 16), floori(q.y / 16)): return true
	return false

func play() -> void:
	var a := OS.get_cmdline_user_args().slice(2)
	var flags := a.slice(2)
	var act := 1
	for x in flags:
		if x.begins_with("act="): act = int(x.substr(4))
	fresh()
	Game.s.act = act
	m.start_map(a[1], "")
	await wait(5)
	var list: Array = []
	for r in w.map.rooms:
		for en in r.ents:
			if en.k == "foe" and en.a in SIX: list.append([r, en])
	for i in list.size():
		var en: Dictionary = list[i][1]
		fresh()
		Game.s.act = act
		Game.s.tide = act < 7
		for x in flags:
			if not x.begins_with("act="): Game.put(x)
		m.start_map(a[1], "")
		pl.p = Vector2(en.x * 16 + 8, en.y * 16 + 13)
		w.enter(w.map.room_at(pl.p), false)       # the room of this very map: the one in `list` is an older copy
		w.cam = w.aim()
		await wait(20)
		var f: Foes.Foe = null
		for o in w.acts:
			if o is Foes.Foe and o.e == en: f = o
		var nm := "%s %d,%d" % [en.a, en.x, en.y]
		if f == null:
			print("     ", nm, " is not there in act ", act)
			continue
		var q := spot(f)
		if q == Vector2.INF:
			ok(false, nm + ": no free place near it")
			continue
		pl.p = q
		var st := {}
		var walls := 0
		var out := 0
		var most := 0.0
		var pics := {}
		for t in 900:
			Game.s.hp = Game.s.max
			if not is_instance_valid(f) or f.gone: break
			st[f.st] = int(st.get(f.st, 0)) + 1
			if inwall(f): walls += 1
			if not Rect2(f.room.px()).has_point(f.p): out += 1
			most = maxf(most, f.p.distance_to(f.home))
			if f.st in ["roam"] and f.sn == 30: pl.p = q if f.p.distance_to(q) < 110 and f.p.distance_to(q) > 20 else pl.p
			var kind := "warn" if f.st in WARN else ("weak" if f.st in WEAK else "")
			if kind and f.sn > 12 and not pics.has(kind):
				pics[kind] = 1
				if a[0] != "-": await shot("%s/%s_%s_%d_%d_%s.png" % [a[0], a[1], en.a, en.x, en.y, kind])
			await wait()
		ok(walls == 0 and out == 0, "%s: in a wall %d ticks, out of its room %d, went %d px" % [nm, walls, out, int(most)])
		# with no wall in its way a thimble is toppled only by her (third blow, Toll)
		ok(pics.has("warn") and (pics.has("weak") or (en.a == "thimble" and st.has("run"))), "%s: %s" % [nm, st])
