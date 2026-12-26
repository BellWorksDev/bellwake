extends "res://src/dev/t_line.gd"
## The Moorline at every post of the real maps: the hook is really fired, from the farthest cell on each side that has a gap before it.
## Run: python tools/g.py [--headless] --size 480x320 --time 250 -- test t_posts [FOLDER for pictures, only in a window]

const MAPS := {"rootbell": 2, "old_road": 3, "moorfoot": 5, "galewick": 7, "highmoor": 5, "saltry_road": 3, "sea_cave": 3}
const CELLS := 6
const FOE := ["rootbell heart"]        # posts for hooking a boss to: no gap needed

func from(c: Vector2i, d: Vector2i) -> Array:
	## [cell, gap?] the farthest cell on that side of the post from which the hook can reach it, over a gap if there is one
	var best := []
	var gap := false
	for k in range(1, CELLS + 1):
		var q := c + d * k
		if not w.grid.inside(q.x, q.y) or w.grid.wall(q.x, q.y): break
		if not w.room.rect.has_point(q): break
		if w.over(Vector2(q * 16) + Vector2(8, 9)) != 0:
			if k == 1: break               # nowhere to land
			gap = true
		elif open(q):
			if k > 1 and (gap or best.is_empty() or not best[1]): best = [q, gap]
		else: break
	return best

func play() -> void:
	for id: String in MAPS:
		await fresh()
		for f: String in ["started", "ravine_seen", "bridge_creaked"]: Game.s.flags[f] = 1
		if id == "sea_cave": Game.s.flags["cave_done"] = 1          # its way back stands there only after the fight
		Game.s.items = ["cob", "moorline"]
		Game.s.item = "moorline"
		Game.s.act = MAPS[id]
		m.start_map(id)
		await wait(10)
		pl.inv = 1 << 30
		for r: Maps.Room in w.map.rooms:
			if not r.ents.any(func(e: Dictionary) -> bool: return e.k == "post"): continue
			if w.room != r:
				var e: Dictionary = r.ents.filter(func(x: Dictionary) -> bool: return x.k == "post")[0]
				var c := Vector2i(e.x, e.y)
				if not r.rect.has_point(c): c += r.rect.position
				pl.p = Vector2(c * 16) + Vector2(8, 12)          # else the world goes back to the room she stands in
				w.enter(r, false)
				await wait(6)
			for a in w.acts: if a is Foes.Foe: a.gone = true
			await hush()
			var posts := w.acts.filter(func(a: Actor) -> bool: return a is Props.Post and a.room == r)
			var want := r.ents.filter(func(e: Dictionary) -> bool: return e.k == "post").size()
			ok(posts.size() == want, "%s %s: all %d posts of the map stand there (%d)" % [id, r.name, want, posts.size()])
			for p: Actor in posts: await one(id, r, p)

func sketch(c: Vector2i) -> void:
	## the cells around a post as the game sees them: . free, o a gap, # wall, x something in the way, P the post
	for y in range(c.y - 7, c.y + 8):
		var t := ""
		for x in range(c.x - 8, c.x + 9):
			var q := Vector2i(x, y)
			if q == c: t += "P"
			elif not w.grid.inside(x, y): t += " "
			elif w.grid.wall(x, y): t += "#"
			elif w.over(Vector2(q * 16) + Vector2(8, 9)) != 0: t += "o"
			else: t += "." if open(q) else "x"
		print("     ", t)

func one(id: String, r: Maps.Room, p: Actor) -> void:
	var c := Vector2i((p.box().get_center() / 16.0).floor())
	var over := 0
	var ways := []
	for d: String in DIRS:
		var s := from(c, -Vector2i(DIRS[d]))
		if s.is_empty(): continue
		if w.line: w.line.let_go()
		pl.p = Vector2(s[0] * 16) + Vector2(8, 12)
		pl.to("walk")
		pl.face = DIRS[d]
		await wait(3)
		var n := absi(s[0].x - c.x) + absi(s[0].y - c.y)
		await press("b", 1)
		var flew := await until(func() -> bool: return pl.st == "zip", 40)
		if flew and s[1] and n >= 5 and id == "rootbell": await wait(5); await pic("%s_%s_%s" % [r.name, c, d])
		await off()
		await wait(3)
		var end := Vector2i(((pl.p - Vector2(0, 4)) / 16.0).floor())
		var good: bool = flew and end == c - Vector2i(DIRS[d]) and pl.st == "walk" and open(end)
		if s[1]: over += 1
		ways.append("%s %d%s%s" % [d, n, " gap" if s[1] else "", "" if good else " BAD at %s %s" % [end, pl.st]])
		if not good: ok(false, "%s %s post %s %s" % [id, r.name, c, d])
	if "%s %s" % [id, r.name] in FOE: over = ways.size()
	ok(over > 0, "%s %s post %s: %s" % [id, r.name, c, ways])
	if not over: sketch(c)
