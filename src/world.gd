class_name World
extends Node2D
## One loaded map with everything alive in it. tick() is the only thing that moves the game on, so a script can play it.

var tune := ""                 # a track the story asks for here; "" = the place's own
signal room_changed(r: Maps.Room)
signal rang(bell: Actor)
signal died

const T := 16
const EDGE := 48.0                    # rooms this close to the view are awake (open maps)
const SLIDE := 32
const DIRS := {"u": Vector2i.UP, "d": Vector2i.DOWN, "l": Vector2i.LEFT, "r": Vector2i.RIGHT}

var map: Maps.Map
var grid: Grid
var pl: Player
var cob: Cob                            # while he is out the camera follows him
var line: Moorline                      # while it is in her hands or hauls something
var drift := Vector2.ZERO              # how far the camera still is from where it belongs: it glides there
var scroll := false                   # open map: the camera runs over all rooms
var acts: Array[Actor] = []
var ys := Node2D.new()                # the actors, sorted by their feet
var fx := Node2D.new()                # above them
var fog := Fog.new()                  # the banks of the Murk
var rain := Rain.new()                # rain= on the map or room
var waking := false                   # a room is being filled: what stands in it was there before
var mask := Node2D.new()              # black around the room
var veil := Node2D.new()              # dark over everything but her, when she has fallen
var dark := 0.0
var came := Vector2.ZERO              # where she came into this room
var came_face := Vector2.DOWN
var files := {}                       # bucket -> solid actors
var room: Maps.Room
var awake := {}                       # room name -> {number of the entity: its actor}
var sigs := {}                        # room name -> {"@name": {actor id: true}}, forgotten when the room goes to sleep
var greyed := false                   # the hush lies on this place (grey= on the map or room)
var stale := false                    # a flag or signal changed: check if= and open= again
var vs := Vector2(320, 180)
var cam := Vector2.ZERO
var bounds := Rect2()
var t := 0
var stop := 0                         # ticks of hit-stop left
var quake_k := 2
var inside := {}               # zones she stands in
var quake := 0
var sl := 0                           # ticks of room slide left
var sl_from := Rect2()
var sl_cam := Vector2.ZERO
var sl_dir := Vector2.ZERO

func open(id: String, view: Vector2, mark := "start", spot := Vector2.INF) -> void:
	## she arrives at the place `mark`, or exactly at `spot` (coming back after a defeat)
	vs = view
	Game.changed.connect(_stale)
	map = Maps.load_map(id)
	Game.den = map.id
	grid = map.grid
	scroll = map.o.has("scroll")
	grid.z_index = -10
	add_child(grid)
	grid.build()
	if Game.s.tide: grid.set_tide(true)
	ys.y_sort_enabled = true
	add_child(ys)
	fog.setup(self)
	add_child(fog)
	rain.setup(self)
	add_child(rain)
	fx.z_index = 10
	add_child(fx)
	mask.z_index = 20
	mask.draw.connect(_mask)
	add_child(mask)
	veil.z_index = 22
	veil.draw.connect(func() -> void: if dark > 0: veil.draw_rect(Rect2(cam.floor(), vs).grow(8), Color(0.03, 0.03, 0.09, dark)))
	add_child(veil)
	var at := place(mark) if spot == Vector2.INF else spot
	pl = Player.new()
	add(pl, at)
	pl.safe = at
	enter(map.room_at(at), false)
	if spot != Vector2.INF:                 # the tide or a gate may have taken the spot meanwhile
		pl.p = pl.dry(at)
		pl.safe = pl.p
		cam = aim()
	note()
	show_now()

func note() -> void:
	## she has just come into this room: from here she goes on after a defeat (and when a saved game is loaded)
	came = pl.p
	came_face = pl.face
	Game.s.map = map.id
	Game.s.place = str(room.o.get("title", map.o.get("title", map.id)))
	Game.s.at = [int(pl.p.x), int(pl.p.y)]
	Game.s.face = [int(signf(pl.face.x)), int(signf(pl.face.y))]

func living(k: String) -> Actor:
	## the first living thing of this kind in the room she is in
	for a in acts:
		if a.e.get("k", "") == k and not a.gone and a.room == room: return a
	return null

func back() -> Vector2:
	## where she goes on after a defeat: where she came into this room; if it was the boss, at the map's `retry`
	if living("boss"):
		for r in map.rooms:
			for en in r.ents:
				if en.k == "retry": return Vector2(en.x * T + 8, en.y * T + 13)
	return came

func find(k: String) -> Dictionary:
	## the entity with this name: `start`, `start NAME`, `mark NAME`, or anything with id=NAME
	for r in map.rooms:
		for en in r.ents:
			if en.get("id", "") == k or (en.k == "start" and k == "start") or (en.k in ["start", "mark"] and en.a == k): return en
	return {}

func place(k: String) -> Vector2:
	## where she stands on arriving there: the middle of the cell; at a door one cell in front of it
	var en := find(k)
	if en.is_empty():
		push_error("no place %s in %s" % [k, map.id])
		return Vector2(24, 24)
	var c := Vector2(en.x, en.y)
	if en.k == "door": c -= Vector2(DIRS[en.get("dir", "u")])
	return Vector2(c.x * T + 8, c.y * T + 13)

func way(k: String) -> Vector2:
	## the step out of the door of this name; zero = no door
	var en := find(k)
	return -Vector2(DIRS[en.get("dir", "u")]) if en.get("k", "") == "door" else Vector2.ZERO

func place_dir(k: String) -> String:
	## which way she looks there: "" = as she came; out of a door: away from it
	var en := find(k)
	var d: String = en.get("dir", "u" if en.get("k", "") == "door" else "")
	return {"u": "d", "d": "u", "l": "r", "r": "l"}[d] if d and en.k == "door" else d

# --- actors

func add(a: Actor, at: Vector2) -> Actor:
	a.w = self
	a.p = at
	acts.append(a)
	ys.add_child(a)
	a.setup()
	if a.solid: file(a)
	a.show_now()
	return a

func file(a: Actor) -> void:
	for k in a.keys: files[k].erase(a)
	a.keys.clear()
	if a.gone or not a.solid: return
	var b := a.box()
	for y in range(int(b.position.y) >> 5, (int(b.end.y) >> 5) + 1):
		for x in range(int(b.position.x) >> 5, (int(b.end.x) >> 5) + 1):
			var k := y * 4096 + x
			if not files.has(k): files[k] = []
			files[k].append(a)
			a.keys.append(k)

func key(en: Dictionary) -> String:
	# zones may lie on one another, each with its own scene
	if en.k == "zone" and not en.has("id"): return "%s/zone@%d,%d/%s" % [map.id, en.x, en.y, en.a]
	return "%s/%s" % [map.id, en.id] if en.has("id") else "%s/%s@%d,%d" % [map.id, en.k, en.x, en.y]

func spawn(en: Dictionary, r: Maps.Room, n: int) -> void:
	if Maps.point(en.k): return
	var a := Props.make(en.k, en)
	if not a:
		push_error("unknown thing '%s' in %s/%s" % [en.k, map.id, r.name])
		return
	a.e = en
	a.room = r
	a.id = key(en)
	awake[r.name][n] = a
	var o: Array = Maps.kind(en.k).get("off", [8, 13])
	if en.has("open"): a.opened = is_open(a)
	add(a, Vector2(en.x * T + o[0], en.y * T + o[1]))
	if a.opened: a.on_open(true, true)

func wake(r: Maps.Room) -> void:
	if awake.has(r.name): return
	awake[r.name] = {}
	waking = true
	for n in r.ents.size():
		if not r.ents[n].has("if"): spawn(r.ents[n], r, n)
	check(r)                              # those with if= come second: `clear` needs the foes to be there
	waking = false

func sleep(n: String) -> void:
	for a: Variant in awake[n].values():
		if is_instance_valid(a): a.gone = true
	awake.erase(n)
	sigs.erase(n)

# --- conditions and signals

func _stale() -> void: stale = true

func signal_to(a: Actor, k: String, v: bool) -> void:
	stale = true
	if not k.begins_with("@"):
		if v: Game.put(k)
		else: Game.drop(k)
		return
	var rn := a.room.name if a.room else room.name
	if not sigs.has(rn): sigs[rn] = {}
	if not sigs[rn].has(k): sigs[rn][k] = {}
	if v: sigs[rn][k][a.id] = true
	else: sigs[rn][k].erase(a.id)

func signals(r: Maps.Room) -> Dictionary:
	## what Cond wants: how many senders are on, and whether the foes of the room are beaten
	var out := {"clear": 1}
	for k: String in sigs.get(r.name, {}): out[k] = sigs[r.name][k].size()
	for a in acts:
		if a.team == 2 and a.room == r and not a.gone: out.clear = 0
	return out

func holds(c: String, a_key: String, en: Dictionary, r: Maps.Room) -> bool:
	## is the condition true? With keep=1 it stays true for good once it was
	if en.has("keep") and Game.s.mem.has(a_key): return true
	var v := Game.when(c, signals(r))
	if v and en.has("keep"): Game.s.mem[a_key] = 1
	return v

func is_open(a: Actor) -> bool: return holds(a.e.open, a.id + "/open", a.e, a.room)

func check(r: Maps.Room) -> void:
	var here: Dictionary = awake[r.name]
	for n in r.ents.size():
		var en := r.ents[n]
		if en.has("if") and not Maps.point(en.k):
			var v := holds(en["if"], key(en) + "/if", en, r)
			if v and not here.has(n): spawn(en, r, n)
			elif not v and here.has(n):
				if is_instance_valid(here[n]): here[n].gone = true
				here.erase(n)
		var a: Variant = here.get(n)
		if en.has("open") and is_instance_valid(a) and not a.gone:
			var o := is_open(a)
			if o != a.opened:
				a.opened = o
				a.on_open(o, false)

func enter(r: Maps.Room, slide: bool) -> void:
	if not r or r == room: return
	if not scroll:
		wake(r)
		if slide:
			sl = SLIDE
			sl_from = bounds
			sl_cam = cam
		elif room: sleep(room.name)
	bounds = Rect2(Vector2.ZERO, Vector2(grid.w, grid.h) * T) if scroll else Rect2(r.px())
	room = r
	drift = Vector2.ZERO
	cam = aim()
	if scroll: _near()
	Game.s.seen[map.id + "/" + r.name] = 1
	song()
	mood(true)
	room_changed.emit(r)

func _near() -> void:
	var v := Rect2(cam, vs).grow(EDGE)
	for r in map.rooms:
		if v.intersects(Rect2(r.px())): wake(r)
		elif awake.has(r.name) and not v.grow(EDGE).intersects(Rect2(r.px())): sleep(r.name)

func sweep() -> void:
	for i in range(acts.size() - 1, -1, -1):
		var a := acts[i]
		if a.gone:
			if a.team == 2: stale = true
			if a.solid: file(a)
			acts.remove_at(i)
			a.queue_free()

# --- space

func blocked(b: Rect2, who: Actor = null) -> bool:
	for y in range(floori(b.position.y / T), floori((b.end.y - 0.01) / T) + 1):
		for x in range(floori(b.position.x / T), floori((b.end.x - 0.01) / T) + 1):
			if grid.wall(x, y) or grid.flag(x, y, Grid.F_SOLID): return true
			if who and who.foe_walk and (grid.flag(x, y, Grid.F_NOFOE) or (not who.fly and Grid.over_kind[grid.g[y * grid.w + x]] != 0)): return true
	if who and who.foe_walk and room and not scroll and not bounds.encloses(b): return true
	for y in range(int(b.position.y) >> 5, (int(b.end.y) >> 5) + 1):
		for x in range(int(b.position.x) >> 5, (int(b.end.x) >> 5) + 1):
			for a: Actor in files.get(y * 4096 + x, []):
				# something it is already inside of does not hold it, so nobody can be trapped
				if a != who and not a.gone and a.box().intersects(b) and not (who and (a.box().intersects(who.box()) or a.lets(who))): return true
	return false

func over(q: Vector2) -> int:                # 0 land 1 deep water 2 hole 3 lava
	var x := floori(q.x / T)
	var y := floori(q.y / T)
	return Grid.over_kind[grid.g[y * grid.w + x]] if grid.inside(x, y) and grid.ground(x, y) != "shallow" else 0

func ground(q: Vector2) -> String: return grid.ground(floori(q.x / T), floori(q.y / T))
func deco(q: Vector2) -> String: return grid.deco(floori(q.x / T), floori(q.y / T))

func near(q: Vector2, who: Actor) -> Actor:       # the usable thing in front of her
	var best: Actor
	var bd := 20.0
	for a in acts:
		if a != who and not a.gone and a.can_use():
			var b := a.box().grow(2)
			var d := q.distance_to(q.clamp(b.position, b.end))
			if d < bd: bd = d; best = a
	return best if bd < 9.0 else null

const STEPS := {"grass": "grass", "forest": "grass", "moor": "grass", "marsh": "grass", "field": "grass", "snow": "snow", "sand": "sand", "ash": "sand",
	"cobble": "stone", "ice": "stone", "planks": "boards", "planksv": "boards", "housea": "boards", "houseb": "boards", "hulla": "boards", "hullb": "boards",
	"wet": "wade", "shallow": "wade"}

func step_sound(q: Vector2) -> String:
	## what a foot sounds like there: a thing under it (`step=` on the map, like a rug), else the ground
	for a in acts:
		if a.e.has("step") and a.box().grow(3).has_point(q): return "step_" + str(a.e.step)
	var g := ground(q)
	if deco(q) == "puddle": return "step_wade"
	if STEPS.has(g): return "step_" + STEPS[g]
	return "step_stone" if g.begins_with("d") and g != "dirt" or g.begins_with("v") or g.begins_with("cave") else "step_soft"

func mood(now := false) -> void:
	## grey="COND" on the map or room: colourless while it is true, except Nell, people who are awake and things with colour=1.
	## rain="COND": it rains while it is true; in a place she has just come to it already does (now)
	greyed = room != null and Game.when(str(room.o.get("grey", map.o.get("grey", "never"))))
	Main.me.post.set_shader_parameter("place", 1.0 if greyed else 0.0)
	rain.turn(room != null and Game.when(str(room.o.get("rain", map.o.get("rain", "never")))), now)

func song() -> void:
	## the track of this place: what the story asks for, else the room's `music`, else the map's; `none` = silence
	if Main.me.talk and Main.me.talk.scene: return              # a scene says itself what is heard
	var n := str(room.o.get("music", map.o.get("music", ""))) if room else ""
	if tune != "": n = tune
	Snd.music("" if n == "none" else n)

func strike(area: Rect2, h: Actor.Hit, seen := {}) -> int:
	## hits everything in the area once (`seen` remembers across the frames of one swing); returns how many answered
	var n := 0
	for a in acts.duplicate():
		if a == h.by or a.gone or seen.has(a) or (h.by and h.by.team and a.team == h.by.team): continue
		if area.intersects(a.body()):
			seen[a] = true
			if a.on_hit(h): n += 1
	return n

func blow(area: Rect2, d: Vector2, by: Actor, seen := {}) -> int:
	## a gust: no blow, nothing breaks from it. Each thing in the area answers once (`seen`); returns how many did
	var n := 0
	for a in acts.duplicate():
		if a == by or a.gone or seen.has(a) or not (area.intersects(a.body()) or area.intersects(a.box())): continue
		seen[a] = true
		if a.on_gust(d): n += 1
	return n

func toll(from: Vector2, radius: float) -> void:
	var r := Fx.Ring.new()
	r.max_r = radius
	add(r, from)

func puff(sh: String, a: String, at: Vector2) -> void:
	var f := Fx.Once.new()
	f.sh = sh
	f.a = a
	add(f, at)

func shake(n: int, k := 2) -> void:
	if Game.opt.shake: quake = maxi(quake, n); quake_k = k

func tide(high: bool) -> void:
	Game.s.tide = high
	grid.set_tide(high)
	stale = true
	for a in acts:
		if a is Props.Tidestone: a.show_tide()
	if not (Main.me.talk and Main.me.talk.scene): Snd.sfx("tide_high" if high else "tide_low")      # a scene has its own sound for it

# --- time

func tick() -> void:
	t += 1
	fog.tick()
	rain.tick()
	if quake > 0: quake -= 1
	if stop > 0:
		stop -= 1
	elif sl > 0:
		_slide()
	else:
		var i := 0
		while i < acts.size():                  # may grow while running
			var a := acts[i]
			if not a.gone and not a.still:
				a.tick()
				a.at += 1
				if a.left > 0:
					a.left -= 1
					if a.left == 0: a.send(false)
			i += 1
		sweep()
		if stale:
			stale = false
			for n: String in awake.keys(): check(map.by[n])
			mood()
		if pl.st != "door": _edge()
		if sl == 0:
			drift = drift * 0.88 if drift.length() > 1.0 else Vector2.ZERO
			cam = (aim() + drift).round()
		_zones()
		if scroll and t % 8 == 0: _near()

func _zones() -> void:
	## `zone SCENE`: plays it when she steps in; once per save, or each time with every=1
	if pl.st != "walk" or sl > 0 or not room or Main.me.talk.busy or Main.me.changing: return
	for en in room.ents:
		if en.k != "zone": continue
		var s: Array = en.get("size", "1x1").split("x")
		var k := key(en)
		var here := Rect2(en.x * T, en.y * T, int(s[0]) * T, int(s[1]) * T).has_point(pl.p)
		if not here:
			inside.erase(k)
			continue
		if inside.has(k) or (en.get("every", "0") != "1" and Game.s.mem.has(k)) or not Game.when(en.get("if", "")): continue
		inside[k] = true
		Main.me.talk.play_scene(en.a, k)
		return

func _edge() -> void:
	if scroll:
		var r := map.room_at(pl.p)
		if r and r != room:
			enter(r, false)
			note()
		return
	var c := pl.p - Vector2(0, 4)
	if bounds.has_point(c): return
	var d := Vector2(signf(c.x - bounds.position.x) if c.x < bounds.position.x or c.x >= bounds.end.x else 0.0,
		signf(c.y - bounds.position.y) if c.y < bounds.position.y or c.y >= bounds.end.y else 0.0)
	var r := map.room_at(c)
	if r and r != room and not pl.busy():
		sl_dir = d if d.x == 0 or d.y == 0 else Vector2(d.x, 0)
		enter(r, true)
	else:
		pl.p = pl.p.clamp(bounds.position + Vector2(6, 9), bounds.end - Vector2(6, 1))

func _slide() -> void:
	sl -= 1
	pl.p += sl_dir * (14.0 / SLIDE)
	pl.at += 1
	cam = sl_cam.lerp(aim(), 1.0 - float(sl) / SLIDE).round()
	if sl == 0:
		for n: String in awake.keys():
			if n != room.name: sleep(n)
		sweep()
		pl.safe = pl.p
		note()

func ear() -> Vector2: return cob.p if cob else pl.p          # from where sounds with a place are heard

func aim() -> Vector2: return look(cob.p if cob else pl.p)

func glide() -> void: drift = cam - aim()          # the camera has someone else to follow: no jump

func look(q: Vector2) -> Vector2:
	## where the camera stands to show q; a place in another room is shown within that room
	var bounds := bounds
	if not scroll and not bounds.has_point(q) and map.room_at(q):
		bounds = Rect2(map.room_at(q).px())
		wake(map.room_at(q))
	var c := q.round() - Vector2(0, 8) - (vs / 2).floor()
	for ax in 2:
		if bounds.size[ax] <= vs[ax]: c[ax] = floorf(bounds.position[ax] + (bounds.size[ax] - vs[ax]) / 2)
		else: c[ax] = clampf(c[ax], bounds.position[ax], bounds.end[ax] - vs[ax])
	return c

func show_now() -> void:
	## puts the state on the screen; called once per picture, however many ticks ran
	var c := cam.floor()
	if quake > 0: c += Vector2([0, 1, 0, -1][t % 4], [1, -1, -1, 1][(t / 2) % 4]) * (quake_k if quake > 10 else 1)
	position = -c
	for a in acts:
		if not a.still or a.at == 0: a.show_now()
	grid.show_view(Rect2(c, vs))
	grid.mat.set_shader_parameter("anim_f", (t / 10) % 4)
	grid.flush()
	if not scroll: mask.queue_redraw()

func _mask() -> void:
	if scroll: return
	var b := bounds
	if sl > 0:
		var k := 1.0 - float(sl) / SLIDE
		b = Rect2(sl_from.position.lerp(bounds.position, k).round(), sl_from.size.lerp(bounds.size, k).round())
	var v := Rect2(cam.floor(), vs).grow(8)
	var c := Color(0.03, 0.03, 0.06)
	mask.draw_rect(Rect2(v.position, Vector2(maxf(b.position.x - v.position.x, 0), v.size.y)), c)
	mask.draw_rect(Rect2(b.end.x, v.position.y, maxf(v.end.x - b.end.x, 0), v.size.y), c)
	mask.draw_rect(Rect2(v.position, Vector2(v.size.x, maxf(b.position.y - v.position.y, 0))), c)
	mask.draw_rect(Rect2(v.position.x, b.end.y, v.size.x, maxf(v.end.y - b.end.y, 0)), c)
