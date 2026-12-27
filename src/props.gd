class_name Props
## Things standing in the world. make() turns the kind from a map file into an actor.

static func make(k: String, en := {}) -> Actor:
	match k:
		"foe":
			var f := Foes.make(Maps.look(en, Art.S)[0])
			if f: return f
		"tidebell": return Bell.new()
		"drawer": return Drawer.new()
		"npc": return Person.new()
		"sign": return Sign.new()
		"dead_lamp": return DeadLamp.new()
		"murk": return Murk.new()
		"door": return Door.new()
		"fall": return Fall.new()
		"lever": return Lever.new()
		"vane": return Vane.new()
		"brazier": return Brazier.new()
		"wind": return Wind.new()
		"switch": return Switch.new()
		"plate": return Plate.new()
		"crate": return Crate.new()
		"swap": return Swap.new()
		"waterwheel": return Wheel.new()
		"scarecrow": return Scarecrow.new()
		"burrsheep": return BurrSheep.new()
		"chest": return Chest.new()
		"take": return Take.new()
		"gate": return Gate.new()
		"lock": return Lock.new()
		"hollow": return Hollow.new()
		"crackwall": return Crackwall.new()
		"crabhole": return Crabhole.new()
		"pot", "bush": return Pot.new()
		"post": return Post.new()
		"sounding": return Sounding.new()
		"tune": return Tune.new()
		"tidestone": return Tidestone.new()
		"prop":
			if str(en.get("a", "")).begins_with("singcap"): return Singcap.new()
	return Thing.new() if Maps.kind(k) else null

static func find(en: Dictionary) -> Array:
	## what a chest or a free thing holds, as Game.gain wants it: [kind, id]. `brass:20`; `shard` (which one says id=shard_N);
	## `kind:id`; a bare name from items.json, whose kind is told by its picture (k_ keepsake, r_ ribbon) or by the lists here
	var a: String = en.a
	if a == "shard": return ["shard", str(en.get("id", "")).trim_prefix("shard_")]
	if ":" in a: return Array(a.split(":"))
	if a == "key": return ["key", a]
	if a in HERE: return ["here", a]
	if Art.has_anim("icon", "k_" + a): return ["keep", a]
	if Art.has_anim("icon", "r_" + a): return ["ribbon", a]
	if a in GEAR: return ["gear", a]
	return ["item" if a in TOOLS else "thing", a]

const HERE := ["bosskey", "founders_plan", "bell_needle"]      # good only in the place they were found in
const GEAR := ["clapper", "tidefork", "eelskin", "songsteel", "boots", "lantern", "iron_moorline", "storm_bellows", "twin_burstfish", "tongue", "coat"]
const TOOLS := ["cob", "moorline", "bellows", "burstfish", "brinesalt", "remembrancer"]

static func has(f: Array) -> bool:
	## has she got it already?
	match f[0]:
		"brass", "key": return false
		"here": return Game.here(f[1])
		"shard": return Game.flag("shard_" + f[1])
		"thing": return Game.flag(f[1])
	return f[1] in Game.s[Cond.LISTS[f[0]]] or f[1] in Game.s.given

class Thing extends Actor:
	## what kinds.json says and no behaviour: stands there with its picture
	func setup() -> void:
		var d := Maps.kind(e.k)
		var b := Maps.box(e)
		if b:
			solid = true
			hw = b[0]; bh = b[1]
		if d.has("flat") or e.get("flat", "0") == "1": z_index = -1
		if e.get("over", "0") == "1":        # on the table of the same cell: drawn after it, on its top
			p.y += 0.5
			z = 11
		if e.has("off"):                     # only the picture moves; the order stays that of its cell, just after what stands there
			var o: PackedStringArray = e.off.split(",")
			p.y += 1
			pic = Vector2(int(o[0]), int(o[1]) - 1)
		if e.get("high", "0") == "1": z_index = 9          # hangs above every figure
		if e.k in ["foe", "boss"]: team = 2          # counts for `clear` until foes are built
		var sh := Maps.look(e, Art.S)
		if sh[0]: skin(sh[0], sh[1])

class Door extends Actor:
	## a way to another map: she walks into it in the direction `dir`. `shut=TALK`: solid, and says why, until `open=` is true
	var d := Vector2.UP
	var area := Rect2()
	func setup() -> void:
		var s: PackedStringArray = e.get("size", "1x1").split("x")
		var n := Vector2(int(s[0]), int(s[1])) * World.T
		area = Rect2(Vector2(e.x, e.y) * World.T, n)
		d = Vector2(World.DIRS[e.get("dir", "u")])
		p = Vector2(area.get_center().x, area.end.y)
		hw = n.x / 2; bh = n.y
		if not e.has("open"): opened = not e.has("shut")
		solid = not opened
	func on_open(v: bool, quiet: bool) -> void:
		opened = v
		solid = not v
		w.file(self)
		if v and not quiet: Snd.sfx("unlock")
	func can_use() -> bool: return not opened and e.has("shut")
	func use() -> void: Main.me.talk.with(e.shut)
	func on_push(_d: Vector2) -> void:
		if can_use(): use()
	func tick() -> void:
		var pl := w.pl
		if not opened or Main.me.changing or not area.has_point(pl.p - Vector2(0, 1)): return
		var v := Ctl.dir() if pl.st == "walk" else (pl.kv if pl.st == "hop" else Vector2.ZERO)
		if v.dot(d) <= 0: return
		var to: PackedStringArray = e.a.split("/")
		Main.me.go(to[0], to[1] if to.size() > 1 else "", e.get("how", "walk"), d)

class Fall extends Thing:
	## she drops through to another map; stands on a hole of the ground or on a floor that gives way. look= draws an opening there
	func tick() -> void:
		var pl := w.pl
		if Main.me.changing or not pl.st in ["walk", "fall"]: return
		var s: PackedStringArray = e.get("size", "1x1").split("x")
		if not Rect2(Vector2(e.x, e.y) * World.T, Vector2(int(s[0]), int(s[1])) * World.T).has_point(pl.p - Vector2(0, 3)): return
		var to: PackedStringArray = e.a.split("/")
		Main.me.go(to[0], to[1] if to.size() > 1 else "", "hole")

class Sign extends Thing:
	## something to read
	func can_use() -> bool: return true
	func use() -> void: Main.me.talk.with(e.a)

class Murk extends Actor:
	## a bank of the Murk over whole cells: holds her and every foe back; with the Vigil Lantern she walks through. World.fog draws it
	func setup() -> void:
		var s: PackedStringArray = e.get("size", "1x1").split("x")
		var n := Vector2(int(s[0]), int(s[1])) * World.T
		var r := Rect2(Vector2(e.x, e.y) * World.T, n)
		p = Vector2(r.get_center().x, r.end.y)
		hw = n.x / 2; bh = n.y
		solid = true
		w.fog.put(self, r, Rect2(Vector2.ZERO, Vector2(w.grid.w, w.grid.h) * World.T) if w.scroll else Rect2(room.px()), w.waking)
	func lets(who: Actor) -> bool:
		if who is Player or who is Cob: return Game.gear("lantern")
		return not who.foe_walk                  # what is thrown or shot flies on into it
	func on_push(_d: Vector2) -> void:
		w.fog.surge = 1.0                        # it leans toward her
		if e.has("shut") and not Main.me.talk.busy: Main.me.talk.with(e.shut)

class DeadLamp extends Thing:
	## one of Gaffer Wick's twelve: a Toll close by wakes its flame for good. `dead_lamp 5` reads the text lamp_5, sets lit_5, counts in `lamps`
	var lit := false
	var wake := 0                            # ticks since the Toll came, while the flame takes hold
	var light: Light
	func setup() -> void:
		super()
		lit = Game.flag("lit_" + e.a)
		light = Light.new()
		light.position = Vector2(7, -1)
		add_child(light)
		if lit:
			light.k = 1.0
			play("lit")
	func can_use() -> bool: return wake == 0
	func use() -> void: Main.me.talk.with("lamp_" + e.a)
	func on_toll(_from: Vector2) -> void:
		if lit or Main.me.talk.busy: return
		lit = true
		wake = 1
		Game.s.bag.lamps = int(Game.s.bag.get("lamps", 0)) + 1      # at once: leaving the room now loses nothing
		Game.put("lit_" + e.a)
	func tick() -> void:
		if wake == 0: return
		wake += 1
		pic.x = [0, 1, 0, -1][wake / 2 % 4] if wake < 14 else 0     # the iron hums first
		if wake == 14:
			play("catch")
			Snd.sfx("fire_lit")
		if wake >= 14: light.k = minf(1.0, (wake - 14) / 30.0)
		if wake == 32:
			play("lit")
			Snd.sfx("bell_small", -3.0, 2.0 ** ([0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19][mini(int(Game.s.bag.lamps), 12) - 1] / 12.0) * 0.7)     # one step up a scale with each lamp
		if wake >= 44: wake = 0


class Light extends Node2D:
	## the ring of light a flame throws on the ground: three flat steps of colour, no smooth fading
	var k := 0.0
	var old := -1
	func _ready() -> void:
		z_index = -1
		material = Art.add_mat
	func _process(_d: float) -> void:
		var q := 0 if k <= 0.0 else int(30 * k) + (Main.me.world.t / 16 % 2 if Main.me.world else 0)
		if q == old: return
		old = q
		queue_redraw()
	func _draw() -> void:
		for i in 3:
			var r := old - i * 9
			if r < 3: return
			var h := int(r * 0.55)
			for y in range(-h, h + 1):
				var x := roundi(r * sqrt(1.0 - float(y * y) / ((h + 0.5) * (h + 0.5))))
				draw_rect(Rect2(-x, y, x * 2, 1), Color(0.085, 0.055, 0.015))


class Person extends Thing:
	## somebody from talk.json: `here` = is on the map at all, `hushed` = stands grey and still
	var d := {}
	var dir := "d"
	var away := false
	var grey := false
	func setup() -> void:
		super()
		d = Talk.data("talk").get(e.a, {})
		dir = e.get("dir", "d")
		shade = 12
		Game.changed.connect(fresh)
		Main.me.talk.ended.connect(fresh)
		_now()          # also on a map that opens in the middle of a scene
	func fresh() -> void:
		## the story moved on; never in the middle of a conversation
		if not Main.me.talk.busy: _now()
	func _now() -> void:
		away = not Game.when(d.get("here", ""))
		grey = d.get("hushed", "") != "" and Game.when(d.hushed)
		visible = not away
		if solid == away:
			solid = not away
			if w: w.file(self)
		if spr: spr.material = Art.grey_mat if grey else null
		look()
	func look() -> void:
		if not spr: return
		var a := "idle_" + ("r" if dir == "l" else dir)
		if e.has("anim") and Art.has_anim(sheet, e.anim): a = e.anim
		if not Art.has_anim(sheet, a): a = "idle" if Art.has_anim(sheet, "idle") else an
		play(a, (e.get("dir", "d") if a == e.get("anim", "") else dir) == "l", 0 if grey and not a.begins_with("sleep") else -1)      # whoever sleeps goes on breathing
	func coloured() -> bool: return not grey
	func can_use() -> bool: return not away
	func use() -> void:
		var o := dir
		if not grey:
			var v := w.pl.p - p
			dir = ("r" if v.x > 0 else "l") if absf(v.x) > absf(v.y) else ("d" if v.y > 0 else "u")
			look(); show_now()
		await Main.me.talk.with(e.a)
		if is_instance_valid(self): dir = o; look()

class Drawer extends Sign:
	## Osk's drawer; its scene plays opening, spoon, coat, fork, empty
	func setup() -> void:
		super()
		if Game.flag("tidefork_found"): play("empty")

class Bell extends Actor:
	var rung := 0
	var sw := 0
	func setup() -> void:
		solid = true
		hw = 22; bh = 12; wide = 20; tall = 40
		skin("tidebell")
	func ring() -> void:
		if sw > 0: return
		rung += 1
		sw = 80
		play("swing")
		Snd.sfx("toll_big")
		w.shake(12)
		w.toll(p - Vector2(0, 6), 120)
		w.rang.emit(self)
	func on_hit(h: Hit) -> bool:
		if h.kind == "clapper": ring()
		return h.kind == "clapper"
	func on_toll(_f: Vector2) -> void: ring()
	func tick() -> void:
		if sw > 0:
			sw -= 1
			if sw == 0: play("idle")

class Lever extends Thing:
	## pulled with the use button, and back again. With set=NAME (no @) it stands as she left it when she comes back
	func setup() -> void:
		super()
		var k: String = e.get("set", "@")
		on = not k.begins_with("@") and Game.flag(k)
		play("on" if on else "off")
	func can_use() -> bool: return true
	func for_cob() -> bool: return true
	func use() -> void: send(not on)
	func on_send(v: bool) -> void:
		play("on" if v else "off")
		Snd.sfx("lever", 0.0, 1.0 if v else 0.9)

class Brazier extends Thing:
	## a fire in an iron basket: it sends while it burns. A gust blows it out, flying fire (a hit of kind "fire") lights it.
	## lit=1: burns from the start. time=: that long after it was changed it is again as it was at the start.
	## With set=NAME (no @) it stands as she left it when she comes back
	const SMOKE := 78
	var light: Light
	var smoke := 0                            # ticks it still smokes after it went out
	var back := 0                             # ticks until time= is over
	var blown := Vector2.ZERO
	func setup() -> void:
		super()
		light = Light.new()
		light.position = Vector2(0, -2)
		add_child(light)
		on = e.get("lit", "0") == "1"
		if not e.get("set", "@").begins_with("@") and recall(): on = recall() == 1
		if on and e.has("set"): w.signal_to(self, e.set, true)
		light.k = 1.0 if on else 0.0
		play("lit" if on else "out")
	func on_gust(d: Vector2) -> bool:
		if not on: return false
		blown = d
		burn(false)
		return true
	func on_hit(h: Hit) -> bool:
		if h.kind != "fire" or on: return false
		burn(true)
		return true
	func burn(v: bool) -> void:
		if v == on: return
		send(v)
		left = 0                              # time= is counted here, both ways
		back = int(e.get("time", 0)) if v != (e.get("lit", "0") == "1") else 0
	func on_send(v: bool) -> void:
		if not e.get("set", "@").begins_with("@"): remember(1 if v else 2)
		Snd.sfx("fire_lit" if v else "fire_out")
		play("lit" if v else "out")
		smoke = 0 if v else SMOKE
	func tick() -> void:
		light.k = move_toward(light.k, 1.0 if on else 0.0, 0.1)
		if smoke > 0:
			if (SMOKE - smoke) % 7 == 0:
				var f := Fx.Smoke.new()
				f.drift = blown * float(smoke) / SMOKE
				f.side = 1.0 if (SMOKE - smoke) % 2 == 0 else -1.0
				w.add(f, p + Vector2(0, -15))
			smoke -= 1
			if smoke == 0: blown = Vector2.ZERO
		if back > 0:
			back -= 1
			if back == 0: burn(not on)

class Vane extends Thing:
	## a weathervane: a gust turns it to the way it blows, and it stays so. It sends while it points at `to=`. It starts the
	## opposite way, or as dir= says; with set=NAME (no @) it stands as she left it. The clapper only makes it shiver.
	const ROUND := ["u", "r", "d", "l"]
	const STEP := 5                           # ticks from one quarter to the next
	var way := 0                              # where it points, index into ROUND
	var goal := 0
	var from := 0
	var turn := 0                             # ticks left of the turning
	var shiver := 0
	var px := 0.0
	func setup() -> void:
		super()
		px = pic.x
		goal = ROUND.find(e.get("to", "u"))
		from = ROUND.find(e.dir) if e.has("dir") else (goal + 2) % 4
		var k: String = e.get("set", "@")
		on = not k.begins_with("@") and Game.flag(k)
		way = goal if on else from
		play(ROUND[way])
	func on_gust(d: Vector2) -> bool:
		var n := ROUND.find("r" if d.x > 0 else "l") if absf(d.x) > absf(d.y) else ROUND.find("d" if d.y > 0 else "u")
		if n == way:
			if turn == 0: shake()
			return true
		aim(n)
		return true
	func aim(n: int) -> void:
		var q := posmod(n - way, 4)
		way = n
		turn = STEP * (2 if q == 2 else 1)
		if q == 2: play(ROUND[posmod(way - 1, 4)])          # half round goes by way of the quarter between
		Snd.sfx("vane_turn")
	func on_hit(h: Hit) -> bool:
		if h.kind != "clapper": return false
		if turn == 0: shake()
		return true
	func shake() -> void:
		shiver = 16
		Snd.sfx("vane_spin", -6.0)
	func tick() -> void:
		if turn > 0:
			turn -= 1
			if turn == 0:
				play(ROUND[way])
				if (way == goal) != on: send(way == goal)
				elif on and e.has("time"): left = int(e.time)
		if shiver > 0:
			shiver -= 1
			pic.x = px + [0, 1, 0, -1][shiver / 2 % 4]
	func on_send(v: bool) -> void:
		if v or way != goal: return           # its time= is over: back it swings
		aim(from)

class Wind extends Actor:
	## a draught over size= cells that blows the way dir= while open= is true (always, without open=). force=1 slows her against
	## it and carries her aside; force=2 lets nobody through against it, not even in a dash. It moves foes and Cob as well.
	const WALK := [0.7, 2.3]                  # pixels a tick, by force
	const DASH := [0.7, 3.6]                  # while she dashes against it
	const FOE := [0.4, 1.4]
	const RISE := 16                          # ticks until it is there, or gone
	const FREE := ["cob", "line", "held", "zip"]      # she stands fast, or something else moves her
	var d := Vector2.DOWN
	var area := Rect2()
	var f := 0
	var gale := 0                             # 0..RISE
	var blows := true
	func setup() -> void:
		var s: PackedStringArray = e.get("size", "1x1").split("x")
		area = Rect2(Vector2(e.x, e.y) * World.T, Vector2(int(s[0]), int(s[1])) * World.T)
		d = Vector2(World.DIRS[e.get("dir", "d")])
		f = clampi(int(e.get("force", 1)), 1, 2) - 1
		blows = not e.has("open")
		gale = RISE if blows else 0
		p = area.position
		z_index = 8
	func on_open(v: bool, quiet: bool) -> void:
		blows = v
		if quiet: gale = RISE if v else 0
		else: Snd.sfx("wind_gust", 0.0 if v else -6.0, 1.0 if v else 0.8)
	func deep(a: Actor) -> float:
		## how far it can carry this one before the draught ends; 0 = not in it
		var q := a.p - Vector2(0, 3)
		if not area.has_point(q): return 0.0
		return absf(((area.end if d.x + d.y > 0 else area.position) - q).dot(d))
	func tick() -> void:
		gale = clampi(gale + (1 if blows else -1), 0, RISE)
		if gale > 0 or at % 8 == 0: queue_redraw()
		if gale < RISE / 2: return
		var o := w.pl
		var n := deep(o)
		if n > 0 and not o.busy() and not o.st in FREE and not (f == 0 and o.st == "kick"):
			var k: float = DASH[f] if o.st in ["hop", "kick"] and o.kv.dot(d) < 0 else WALK[f]
			o.blown = w.t
			o.move(d * minf(k, n))
			if at % 80 == 1: Snd.sfx("wind_gust", -10.0 if f == 0 else -5.0)
		for a in w.acts:
			if a.gone or a.solid or a == o: continue
			if a.team != 2 and not a is Cob or a.e.get("k", "") == "boss": continue
			n = deep(a)
			if n > 0: a.move(d * minf(FOE[f] if a.team == 2 else WALK[f], n))
	func _draw() -> void:
		if gale == 0: return
		var along := absf(area.size.dot(d))
		var side := d.orthogonal().abs()
		var broad := int(area.size.dot(side))
		var base := Vector2.ZERO if d.x + d.y > 0 else -d * (along - 1)
		var sp := 2.5 + f * 2.0
		for i in int(area.size.x * area.size.y / 256.0) + 2:
			var way := at * sp + i * 53.0
			var lap := int(way / (along + 24.0))
			var s := fmod(way, along + 24.0) - 12.0
			var o := side * ((i * 23 + lap * 37) % broad)
			var c := Color(0.95, 0.97, 1.0, (0.75 if i % 3 else 0.45) * gale / RISE)
			for k in 7 + f * 3:
				var l := roundf(s) - k
				if l >= 0 and l < along: draw_rect(Rect2(base + d * l + o, Vector2.ONE), c)

class Swap extends Actor:
	## the cells of size= are the tile CHAR while open= is true. Water runs out from the banks inward and comes back from the middle;
	## what the cells were before is kept in the grid, for a room that falls asleep in between
	const STEP := 14                          # ticks from one ring of cells to the next
	const LOW := 36                           # ticks a cell stands ankle-deep before it is dry (or full)
	var cells: Array[Vector2i] = []
	var far := {}                             # cell -> cells from the bank
	var most := 0.0
	var run := -1                             # ticks since it began to change, -1: at rest
	var into: Array = []
	func setup() -> void:
		visible = false
		var s: PackedStringArray = e.get("size", "1x1").split("x")
		for y in int(s[1]):
			for x in int(s[0]):
				if w.grid.inside(e.x + x, e.y + y): cells.append(Vector2i(e.x + x, e.y + y))
		into = Maps.look_up(e.a, Maps.TH[room.o.get("theme", "town")], {})
		for c in cells:
			if not w.grid.was.has(c): w.grid.was[c] = _now(c)
		if not opened: _all()
	func _now(c: Vector2i) -> Array:
		var g := w.grid
		var i := c.y * g.w + c.x
		return [g.g[i], g.wl[i], g.d[i], g.f[i]]
	func _want(c: Vector2i) -> Array: return into if opened else w.grid.was[c]
	func _put(c: Vector2i, v: Array) -> void:
		if _now(c) == v: return
		var g := w.grid
		var i := c.y * g.w + c.x
		g.g[i] = v[0]; g.wl[i] = v[1]; g.d[i] = v[2]; g.f[i] = v[3]
		g.redo(c.x, c.y)
	func _all() -> void:
		for c in cells: _put(c, _want(c))
	func _wet(c: Vector2i) -> bool: return Grid.GN[w.grid.was[c][0]] == "deep" and Grid.GN[into[0]] != "planks"
	func on_open(_v: bool, quiet: bool) -> void:
		if quiet:
			_all()
			return
		if far.is_empty():
			for c in cells:
				var b := 7.0
				for y in range(-6, 7):
					for x in range(-6, 7):
						if w.grid.inside(c.x + x, c.y + y) and w.grid.ground(c.x + x, c.y + y) != "deep": b = minf(b, Vector2(x, y).length())
				far[c] = b
				most = maxf(most, b)
		run = 0
		if _wet(cells[0]): Snd.sfx("tide_low" if opened else "tide_high")
		else: Snd.sfx("chain")
	func tick() -> void:
		if run < 0: return
		run += 1
		var busy := false
		for c in cells:
			var s: float = run - (far[c] - 1.0 if opened else most - far[c]) * STEP
			if s < 0: busy = true
			elif _wet(c) and s < LOW:
				busy = true
				_put(c, [Grid.GI["shallow"], 0, 0, 0])
			else: _put(c, _want(c))
		if not busy: run = -1

class Singcap extends Thing:
	## a mushroom that sings: a note every two rounds of its picture, from where it stands. The high ones lead on, the low ones astray
	func tick() -> void:
		if an == "sing" and visible: Snd.place(e.a, p - w.ear(), 112.0, int(at) % 69 == 1)

class Wheel extends Thing:
	## the mill wheel. It turns until the flag stop= is set; a shard sits on its pale board and goes round with it
	const N := 48                             # pictures in one turn; `dry` has every sixth of them
	const FPS := 6
	var n := 0                                # the picture of the turn it shows
	func setup() -> void:
		super()
		play("turn")
		if _stop():
			n = 12                            # long at rest: the heavy new board has swung to the bottom, in the open
			play("dry", false, n / 6)
		if e.has("shard") and not Game.flag("shard_" + e.shard):
			var s := WheelShard.new()
			s.of = self
			s.room = room
			s.e = {"k": "shard", "x": e.x, "y": e.y}
			w.add(s, p)
	func _stop() -> bool: return e.has("stop") and Game.flag(e.stop)
	func dry() -> bool: return an == "dry"
	func tick() -> void:
		if dry():
			if not _stop():
				play("turn")
				at = n * 60 / FPS
			return
		n = int(at * FPS / 60.0) % N
		if _stop() and n % 6 == 0:
			play("dry", false, n / 6)
			return
		# splash and heavy board agree with the picture: started at its second, and again if the two drift apart
		var sec := fmod(at / 60.0, float(N) / FPS)
		var far := absf(Snd.second("mill_wheel") - sec)
		Snd.place("mill_wheel", p - Vector2(0, 19) - w.ear(), 176.0, not Snd.placed("mill_wheel") or minf(far, 8.0 - far) > 0.4, sec)
	func board() -> Vector2:
		## the middle of the pale board from the wheel's feet (`wheel_shard` in tools/art/props_more.py)
		return (Vector2(0, -19) + Vector2.from_angle(deg_to_rad(195.0 - n * 360.0 / N)) * 19.0).round()
	func under() -> bool: return not dry() and n >= 7 and n <= 21

class WheelShard extends Actor:
	## only the tip of the Moorline takes it (hit kind "line"); then it flies to her
	var of: Wheel
	var go := -1
	var from := Vector2.ZERO
	func setup() -> void:
		wide = 8; tall = 16
		skin("icon", "shard")
		_ride()
	func _ride() -> void:
		var b := of.board()
		p = of.p + Vector2(b.x, 1)
		z = -b.y + 1 - tall / 2
		pic = Vector2(-8, -16)
		visible = not of.under()
	func on_hit(h: Hit) -> bool:
		if h.kind != "line" or go >= 0 or not visible: return false
		go = 0
		from = Vector2(p.x, p.y - z)
		z_index = 9
		return true
	func tick() -> void:
		if not is_instance_valid(of) or of.gone:
			remove()
			return
		if go < 0:
			_ride()
			return
		go += 1
		var k := minf(go / 18.0, 1.0)
		p = from.lerp(w.pl.p, k)
		z = sin(k * PI) * 10.0 + k * 8.0
		if k < 1.0 or Main.me.talk.busy or w.pl.st != "walk": return
		remove()
		Main.me.talk.steps([["give", "shard", of.e.shard]])

class Scarecrow extends Sign:
	## a ring or a blow beside him turns him a quarter clockwise. When all with the same set= look the way of their to=, the flag
	## is set for good, the crow flies up, and none turns any more. How each one stands is remembered.
	const WAY := ["u", "r", "d", "l"]
	var way := 0
	var turn := 0
	func setup() -> void:
		super()
		way = recall() - 1 if recall() else WAY.find(e.get("dir", "d"))
		if Game.flag(e.set): way = WAY.find(e.to)
		play(WAY[way])
	func right() -> bool: return WAY[way] == e.to
	func on_toll(_f: Vector2) -> void: quarter()
	func on_hit(h: Hit) -> bool:
		if h.by != w.pl: return false
		quarter()
		return true
	func quarter() -> void:
		if turn or Game.flag(e.set): return      # a blow and the ring that follows it count once
		turn = 24
		way = (way + 1) % 4
		remember(way + 1)
		play(WAY[way])
		Snd.sfx("vane_turn", 0.0, 0.8)
		Snd.vary("straw")
	func tick() -> void:
		if turn == 0: return
		turn -= 1
		z = [0, 1, 2, 3, 3, 2, 1, 0][maxi(turn - 16, 0)]        # a hop on his pole, then a wobble
		pic.x = [0, 1, 0, -1][turn / 3 % 4] if turn < 15 else 0
		if turn: return
		var c := crow()
		var all := true
		for a in w.acts:
			if a is Scarecrow and not a.gone and a.e.set == e.set and not a.right(): all = false
		if not all:
			if right() and c:                     # it has noticed: this one looks at it
				c.play("caw")
				Snd.sfx("crow")
			return
		w.signal_to(self, e.set, true)
		Snd.jingle("j_secret")
		if c:
			var f := Flight.new()
			f.of = c
			w.add(f, c.p)
			Snd.sfx("crow")
			c.visible = false
			w.puff("fx", "puff", c.p + Vector2(0, 2))
	func crow() -> Actor:
		for a in w.acts:
			if a.sheet == "crow" and not a.gone and not a is Flight: return a
		return null

class Flight extends Actor:
	## the crow, up and away to the right
	var of: Actor
	func setup() -> void:
		skin("crow", "fly")
		pic = of.pic
		z_index = 9
	func tick() -> void:
		var k := maxf(at - 6, 0.0)
		p.x += minf(k * 0.05, 2.0)
		z = minf(k * 0.6, 20.0) + maxf(k - 20.0, 0.0) * 1.3
		if at % 27 == 1 and at < 136: Snd.vary("crow_wing")
		if at > 220: remove()

class BurrSheep extends Thing:
	## a sheep full of burrs. A ring near it shakes them off: add= counts one more, once and for good. While need= does not hold it
	## only shakes its head.
	var free := false
	var busy := 0
	var calm := 0
	func setup() -> void:
		super()
		free = recall() > 0
		calm = Game.ri(60, 240)
		play("graze_d" if free else "burr_d")
	func on_toll(_f: Vector2) -> void:
		if busy or free: return
		Snd.sfx("sheep", 0.0, Game.r(0.95, 1.05))
		if not Game.when(e.get("need", "")):
			busy = 28
			return
		free = true
		busy = 70
		remember()
		var n := int(Game.s.bag.get(e.add, 0)) + 1
		Game.s.bag[e.add] = n
		Game.changed.emit()
		Snd.sfx("bell_small", 0.0, 0.9 + 0.1 * n)     # one step higher with each sheep
		play("shake_d")
	func tick() -> void:
		if busy:
			busy -= 1
			if not free:
				pic.x = [0, 1, 0, -1][busy / 3 % 4] if busy else 0
				return
			if busy > 44: pic.x = [0, 1, 0, -1][busy / 2 % 4]
			else: pic.x = 0
			if busy in [66, 60, 54]:
				for i in 2:
					var b := Burr.new()
					var g := (66 - busy) / 6 * 2 + i
					b.dir = Vector2.RIGHT.rotated(g * TAU / 6.0 + 0.4)
					w.add(b, p + Vector2(b.dir.x * 8, b.dir.y * 4))
				w.puff("fx", "puff", p + Vector2(Game.r(-10, 10), -8))
			if busy == 42: play("bleat_d")
			if busy == 0: play("idle_d")
			return
		if not free: return
		calm -= 1
		if calm <= 0:
			calm = Game.ri(120, 300)
			play("idle_d" if an != "idle_d" else "graze_d")

class Burr extends Actor:
	## one burr off a sheep: flies, bounces once, rolls out and is gone
	var dir := Vector2.RIGHT
	func setup() -> void:
		skin("burr", "roll")
		z = 14
	func tick() -> void:
		if at < 40: p += dir * Vector2(1.5, 1.0) * (1.0 if at < 24 else 0.5)
		if at <= 24: z = 14.0 + at * 1.1 - at * at * 0.07
		elif at <= 36: z = (at - 24) * (36 - at) * 0.14
		else: z = 0
		z = maxf(z, 0)
		if at == 40: play("idle")
		if at > 70: visible = at / 3 % 2 == 0
		if at > 92: remove()

class Chest extends Thing:
	## opened from below with the use button; stays open for good. scene=ID plays after the find
	var got := []
	func setup() -> void:
		super()
		got = Props.find(e)
		if e.has("big"): hw = 13; bh = 13
		opened = recall() > 0 or Props.has(got)
		play("open" if opened else "shut")
	func can_use() -> bool: return not opened and w.pl.p.y > p.y and w.pl.face.y < 0
	func use() -> void:
		opened = true
		remember()
		play("open")
		Snd.sfx("chest")
		var st := [["wait", 26], ["give", got[0], got[1]]]
		if e.has("scene"): st.append(["call", e.scene])
		Main.me.talk.steps(st)

class Take extends Thing:
	## lies free: brass is taken like a drop, by touch or with the clapper; everything else is held up. The hook of the Moorline fetches both
	var got := []
	var n := 0
	func setup() -> void:
		super()
		got = Props.find(e)
		if recall() or Props.has(got):
			remove()
			return
		wide = 7; tall = 12
		if not e.has("look"):
			if got[0] == "brass": skin("drop", "gold" if int(got[1]) >= 20 else ("silver" if int(got[1]) >= 5 else "brass"))
			else: skin("icon", Stage.icon(got[0], got[1])); shade = 8
	func on_hit(h: Hit) -> bool:
		if h.kind == "line" or (h.kind == "clapper" and got[0] == "brass"):
			take()
			return true
		return false
	func take() -> void:
		if gone or Main.me.talk.busy: return
		remember()
		remove()
		visible = false
		if got[0] == "brass" and not e.has("scene"):
			Game.brass(int(got[1]))
			Snd.vary("brass")
			return
		var st := [["give", got[0], got[1]]]
		if e.has("scene"): st.append(["call", e.scene])
		Main.me.talk.steps(st)
	func tick() -> void:
		n += 1
		if sheet == "icon": z = 2 + roundf(sin(n * 0.07) * 1.5)
		if Main.me.talk.busy: return
		if w.pl.st == "walk" and box().grow(2).intersects(w.pl.box()): take()
		elif w.cob and w.cob.st == "walk" and box().grow(2).intersects(w.cob.box()):
			if got[0] != "brass" or e.has("scene"): w.cob.home()          # he brings it to her, and she holds it up
			take()

class Switch extends Thing:
	## a glass bell on a stone foot: any blow and any Toll turns it on, the next one off. With time= every stroke starts the time anew.
	## With set=NAME (no @) it stands as she left it when she comes back
	const REST := 10                          # one stroke counts once
	const RUN := 34                           # so long a Toll needs to run its whole way
	var rest := 0
	var mute := 0                             # deaf to the Toll that ends the very swing which struck it
	var sw := 0
	func setup() -> void:
		super()
		var k: String = e.get("set", "@")
		on = not k.begins_with("@") and Game.flag(k)
		play("on" if on else "off")
	func on_hit(h: Hit) -> bool:
		if h.kind in ["body", "hazard"]: return false
		if rest: return true
		if h.by == w.pl and h.kind == "clapper": mute = RUN
		ring()
		return true
	func on_toll(_from: Vector2) -> void:
		if not rest and not mute: ring()
	func ring() -> void:
		rest = REST
		sw = 24
		var v: bool = not on or int(e.get("time", 0)) > 0
		if v == on: say()
		send(v)
		play("swing" if v else "off")
		w.add(Fx.Wave.new(), p + Vector2(0, 1))
	func say() -> void: Snd.sfx("bell_mid", -4.0, 1.5 if on else 1.0)        # a fifth lower when it falls silent
	func on_send(v: bool) -> void:
		say()
		play("on" if v else "off")
	func tick() -> void:
		if rest: rest -= 1
		if w.pl.st in ["swing", "charge"] and mute: mute = RUN
		elif mute: mute -= 1
		if sw == 0: return
		sw -= 1
		pic.x = 0 if on or sw == 0 else [0, 1, 0, -1][sw / 2 % 4]
		if sw == 0: play("on" if on else "off")

class Plate extends Thing:
	## down while somebody stands on it; heavy=1: only a crate is enough, under feet it gives a dull knock. With time= it stays down so long
	## after the weight is gone. With set=NAME (no @) it stays down for good
	var under := 0                            # the greatest weight on it now
	var heavy := false
	func setup() -> void:
		super()
		heavy = e.get("heavy", "0") == "1"
		on = lasting() and Game.flag(e.set)
		face()
	func lasting() -> bool: return e.has("set") and not str(e.set).begins_with("@")
	func face() -> void: play(("heavyon" if on else "heavy") if heavy else ("on" if on else "off"))
	func burden() -> int:
		var r := Rect2(p.x - 3, p.y - 3, 6, 6)
		var k := 0
		for a in w.acts:
			if a.gone or a.weight() <= k: continue
			if a.box().intersects(r): k = a.weight()
		return k
	func tick() -> void:
		var k := burden()
		var need := 2 if heavy else 1
		if k >= need:
			if not on: send(true)
			left = int(e.get("time", 0)) + 1 if e.has("time") else 0        # the time runs from when the weight is gone
		elif on and left == 0 and not lasting(): send(false)
		elif k and not under and not on: Snd.sfx("plate", -10.0, 0.7)
		under = k
	func on_send(v: bool) -> void:
		Snd.sfx("plate", 0.0, 1.0 if v else 1.25)
		face()

class Crate extends Thing:
	## slides one whole cell at a time, never into a wall, a hole, water, somebody, a doorway, a cell with f=nofoe or the outermost cells
	## of the room. Her hands push it; `slide(d)` is also for the Moorline. look=crate:iron is too heavy for hands. It is back in its place when
	## the room is entered anew
	const CELL := 16
	var go := Vector2.ZERO
	var togo := 0
	var rest := 99                            # ticks since it came to a stand
	func weight() -> int: return 2 if togo == 0 and rest > 3 else 0
	func reach() -> Rect2: return box().merge(box(p + go * togo)) if togo else box()
	func room_for(d: Vector2) -> bool:
		var b := box(p + d * CELL)
		var c := b.get_center()
		var g := Vector2i(floori(c.x / World.T), floori(c.y / World.T))
		if not Rect2(room.px()).grow(-World.T).encloses(b) or w.over(c) != 0: return false
		if w.grid.flag(g.x, g.y, Grid.F_NOFOE) or w.blocked(b, self): return false
		for a in w.acts:
			if a == self or a.gone: continue
			if (a is Door or a == w.pl or a.weight()) and a.box().intersects(b): return false
		return true
	func slide(d: Vector2) -> bool:
		if togo or not room_for(d): return false
		go = d
		togo = CELL
		Snd.sfx("crate")
		for q: int in ([-1, 1] if d.y else [0]):   # at its trailing edge, never over the crate
			var f := Fx.Dust.new()
			f.dir = Vector2(q, 0) if q else -d
			w.add(f, p + (Vector2(q * 7, -1) if q else -d * 7))
		return true
	func on_push(d: Vector2) -> void:
		if an == "iron" or togo: return
		var side := Vector2(d.y, d.x).abs()
		if absf((w.pl.box().get_center() - box().get_center()).dot(side)) < 8 and slide(d): w.pl.shove = CELL
	func tick() -> void:
		if togo == 0:
			if rest < 99: rest += 1
			return
		var b := box(p + go)
		for a in w.acts:                      # who has stepped in its way holds it up
			if a != self and not a.gone and (a == w.pl or a.weight()) and a.box().intersects(b) and not a.box().intersects(box()): return
		p += go
		togo -= 1
		if togo == 0: rest = 0
		w.file(self)

class Gate extends Thing:
	## two cells wide, solid until open= is true. A sheet with the pose `opening` plays it once on the way
	var turn := false                         # `opening` runs
	func setup() -> void:
		super()
		if not opened: play("shut")
	func on_open(v: bool, quiet: bool) -> void:
		if quiet:
			put(v)
			return
		if v:
			Snd.sfx("door_open")
			Snd.sfx("secret")
			for i in 4: w.puff("fx", "puff", p + Vector2(i * 8 - 12, -2))
			put(true)
			if Art.has_anim(sheet, "opening"):
				turn = true
				play("opening")
	func put(v: bool) -> void:
		opened = v
		turn = false
		solid = not v
		w.file(self)
		play("shut" if not v else "way" if Art.has_anim(sheet, "way") else "open")      # `way`: one can see through
	func tick() -> void:
		if turn and done(): put(true)
		if solid or w.is_open(self): return
		var b := box().grow(1)
		for a in w.acts:                      # shut again only when nobody and no crate is in it
			if a.gone or not (a == w.pl or a is Crate or a.weight()): continue
			if b.intersects(a.reach() if a is Crate else a.box()): return
		Snd.sfx("door_shut")
		put(false)

class Lock extends Thing:
	## two cells wide, shut for good until a small key of this place breaks off in it; boss=1: the great key, which she keeps.
	## She only has to walk against it. Without the key it rattles, and the use button says what is missing
	const TURN := 26                          # ticks the key is seen turning
	var big := false
	var turn := 0
	var rattle := 0
	var key: Sprite2D
	func setup() -> void:
		super()
		big = e.has("boss")
		if recall(): put()
		else: play("boss" if big else "lock")
	func put() -> void:
		opened = true
		solid = false
		w.file(self)
		play("bossway" if big else "way")
	func can_use() -> bool: return not opened and turn == 0
	func fits() -> bool: return Game.here("bosskey") if big else Game.keys() > 0
	func use() -> void:
		if fits(): start()
		else:
			shake()
			Main.me.talk.steps([["tell", "It's locked. The hole is as big as her fist." if big else "It's locked. A small key would fit."]])
	func on_push(_d: Vector2) -> void:
		if opened or turn or Main.me.talk.busy: return      # comes once for every 18 ticks she pushes
		if fits(): start()
		else: shake()
	func shake() -> void:
		rattle = 10
		Snd.sfx("bump")
	func start() -> void:
		if not big: Game.use_key()
		remember()                               # paid is paid, even if she leaves while it still turns
		turn = TURN
		rattle = 0
		pic = Vector2.ZERO
		Snd.sfx("unlock")
		key = Sprite2D.new()
		key.texture = Art.tex("icon")
		key.region_enabled = true
		key.region_rect = Art.frame("icon", "bosskey" if big else "key")
		key.position = Vector2(0, -25)          # above her head, or she would hide it
		add_child(key)
	func tick() -> void:
		if rattle > 0:
			rattle -= 1
			pic.x = [0, 1, 0, -1][rattle % 4]
		if turn == 0: return
		turn -= 1
		if turn == TURN - 10: key.rotation = PI / 4
		if turn == TURN - 16: key.rotation = PI / 2
		if turn > 0: return
		key.queue_free()
		for i in 4: w.puff("fx", "puff", p + Vector2(i * 8 - 12, -2))
		Snd.sfx("door_open")
		Snd.sfx("secret")
		put()

class Hollow extends Actor:
	## closed, its cell is a wall of the place itself (taken from beside it) with fine cracks on it. It answers a Toll with a hollow knock,
	## only the big third blow breaks it. `Grid.was` is not used: the open cell is what the map has there
	var wreck := false           # broken open, and its pieces are still lying there
	func face() -> String: return "hollow"
	func opens(h: Hit) -> bool: return h.kind == "clapper" and h.big
	func setup() -> void:
		var g := w.grid
		var i: int = e.y * g.w + e.x
		wide = 8; tall = 16
		p = Vector2(e.x * World.T + 8, e.y * World.T + 16)
		if recall():
			if g.wl[i]: g.wl[i] = 0; g.redo(e.x, e.y)
			send(true)
			rest()
			return
		var k := 0
		for c: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var x: int = e.x + c.x
			var y: int = e.y + c.y
			if k == 0 and g.inside(x, y): k = g._wall(x, y)
		if k == 0: k = Maps.look_up("#", Maps.TH[room.o.get("theme", "town")], {})[1]
		if g.wl[i] == 0: g.wl[i] = k; g.redo(e.x, e.y)
		if face() == "hollow" and Grid.wtree[g.wl[i]]:                  # in a row of trees: a dead, split trunk
			skin("hollow_tree")
			return
		pic = Vector2(0, -8)                     # the picture has its middle in the middle of the cell
		skin(face(), "top" if g._mode(e.x, e.y) == 2 else "idle")
	func rest() -> void:
		## open: a sheet with the picture `open` stays, flat under everybody; any other is gone
		if not Art.S[face()].a.has("open"):
			remove()
			return
		wreck = true
		z_index = -1
		pic = Vector2(0, -8)
		skin(face(), "open")
	func on_toll(_from: Vector2) -> void:
		if wreck: return
		Snd.sfx("bump", 0.0, 0.6)
		w.shake(3)
		_chips(2)
	func on_hit(h: Hit) -> bool:
		if wreck: return false
		if not opens(h):
			if h.kind != "clapper": return false
			Snd.sfx("bump", -2.0, 0.8)
			_chips(1)
			return true
		Snd.sfx("crack")
		Snd.sfx("secret", -4.0)
		w.shake(8)
		_chips(7)
		for q in 3: w.puff("fx", "puff", p + Vector2(q * 6 - 6, -4 - q % 2 * 5))
		w.grid.wl[e.y * w.grid.w + e.x] = 0
		w.grid.redo(e.x, e.y)
		remember()
		send(true)
		rest()
		return true
	func _chips(n: int) -> void:
		for q in n:
			var b := Fx.Bit.new()
			b.v = Vector2(Game.r(-0.9, 0.9), Game.r(0.1, 0.8))
			b.up = Game.r(1.0, 2.4)
			w.add(b, p + Vector2(Game.r(-6, 6), 1))
			b.z = Game.r(2, 10)

class Crabhole extends Thing:
	## a way for Cob to the hole named to=. He walks in; Nell sends him in with the use button, whatever item is chosen
	static func spot(en: Dictionary) -> Vector2: return Vector2(int(en.x) * 16 + 8, int(en.y) * 16 + 11)
	func mouth() -> Rect2: return Rect2(int(e.x) * 16 + 3, int(e.y) * 16 + 2, 10, 12)
	func setup() -> void:
		super()
		solid = e.has("look")          # a log or the like stands up from the ground: only Cob gets into the cell
	func box(q := p) -> Rect2: return Rect2(int(e.x) * 16 + 1, int(e.y) * 16 + 2, 14, 13) if solid else super(q)
	func lets(who: Actor) -> bool: return who is Cob
	func can_use() -> bool: return w.cob == null
	func use() -> void:
		if Game.item("cob"): Cob.start(w, spot(e))
		else: Main.me.talk.with("crabhole_small")

class Pot extends Thing:
	## a pot or a bush: any blow of the clapper breaks it, and the way is free. The picture of what is left lies there until the room is left,
	## then it stands whole again. `drop=brass:5` is paid out once in a game, afterwards it gives what any other gives, now and then
	const REST := {"idle": "pot", "berry": "green"}
	const BITS := {"idle": "clay", "blue": "glaze", "green": "leaf", "berry": "leaf", "marsh": "moss", "moor": "moss", "ash": "ash", "snow": "snow"}
	var broken := false
	func setup() -> void:
		super()
		wide = 7; tall = 13
		var th: String = room.o.get("theme", "town") if room else "town"
		if e.k == "bush" and not e.has("anim") and th in ["marsh", "moor", "ash", "snow"]: skin("bush", th)      # a bush of the place
	func on_hit(h: Hit) -> bool:
		if broken or h.kind != "clapper": return false
		broken = true
		var a := an
		if e.k == "pot": Snd.vary("pot")
		elif BITS.has(a): Snd.vary("cut_grass")
		else: Snd.vary("crack", -4.0)
		w.puff("fx", "puff", mid())
		for q in 7:
			var b := Fx.Bit.new()
			b.a = BITS.get(a, "stone")
			b.v = Vector2(Game.r(-0.9, 0.9), Game.r(-0.3, 0.6)) + h.dir * 0.4
			b.up = Game.r(1.0, 2.4)
			w.add(b, p + Vector2(Game.r(-5, 5), 1))
			b.z = Game.r(2, 9)
		solid = false
		w.file(self)
		pay()
		if BITS.has(a):
			z_index = -1
			skin("broken", REST.get(a, a))
		else: remove()
		return true
	func pay() -> void:
		if e.has("drop") and not recall():
			remember()
			var s: PackedStringArray = e.drop.split(":")
			if s[0] != "brass":
				Foes.Drop.give(w, s[0], p)
				return
			var n := int(s[1]) if s.size() > 1 else 1
			for c: String in ["gold", "silver", "brass"]:
				while n >= Foes.Drop.WORTH[c]:
					n -= Foes.Drop.WORTH[c]
					Foes.Drop.give(w, c, p)
			return
		var k := Game.r(0, 1)
		var chime := 0.35 if Game.s.hp <= Game.s.max / 2 else 0.16
		if k < chime: Foes.Drop.give(w, "chime", p)
		elif k < chime + 0.25: Foes.Drop.give(w, "brass", p)

class Crackwall extends Hollow:
	## a wall with a gap in it, rubble at its foot: only a blast (a hit of the kind "burst", from the burstfish) opens it, for good. look=SHEET: another picture
	func face() -> String: return e.get("look", "crackwall").get_slice(":", 0)
	func opens(h: Hit) -> bool: return h.kind == "burst"


class Post extends Thing:
	## what the tip of the Moorline catches on. A blow of the clapper only knocks on the wood
	var shiver := 0
	func on_hit(h: Hit) -> bool:
		if h.kind != "line" and h.kind != "clapper": return false
		shiver = 10
		Snd.sfx("line_hit" if h.kind == "line" else "step_boards", 0.0, 1.0 if h.kind == "line" else 0.7)
		return true
	func tick() -> void:
		if shiver == 0: return
		shiver -= 1
		pic.x = [0, 1, 0, -1][shiver / 2 % 4]


class Sounding extends Thing:
	## a stone that sings when a blow or a Toll reaches it. With set= it stays lit (for time= ticks, if given) and sends; with n= it
	## has a note of its own and belongs to the Tune of its room
	const NOTE := [0, 5, 2, 0, 7, 9]             # n=1..5 are D B A E F#, in half steps above the lowest, A
	const RISE := [0, 2, 5, 7, 9]                # those without n: the more of them are lit, the higher
	var n := 0
	var glow := 0
	var shiver := 0
	var kept := false                            # what it opens is open for good: it stays lit
	func setup() -> void:
		super()
		n = int(e.get("n", 0))
	func tune() -> Tune:
		for a in w.acts:
			if a is Tune and a.room == room and not a.gone: return a
		return null
	func lit() -> bool: return on or glow > 0 or kept
	func on_hit(h: Hit) -> bool:
		if h.kind != "clapper" or Main.me.talk.busy: return false
		ring()
		return true
	func on_toll(from: Vector2) -> void:
		if Main.me.talk.busy: return
		if n and tune():                         # a Toll reaches several of them: only the nearest answers
			for a in w.acts:
				if a is Sounding and a.n and a != self and a.room == room and a.p.distance_squared_to(from) < p.distance_squared_to(from): return
		ring()
	func ring() -> void:
		sing()
		if e.has("set") and not kept: send(true)
		var t := tune() if n else null
		if t: t.heard(n)
	func sing(db := 0.0, light := 40) -> void:
		var k: int = NOTE[clampi(n, 0, 5)]
		if not n:
			var m := 0
			for a in w.acts:
				if a is Sounding and a != self and a.room == room and a.on and a.e.get("set", "") == e.get("set", ""): m += 1
			k = RISE[mini(m, 4)]
		Snd.sfx("stone", db, 2.0 ** (k / 12.0))
		glow = light
		shiver = 8
		var f := Fx.Wave.new()
		w.add(f, p + Vector2(0, 1))
		f.z = 12
		face()
	func face() -> void:
		var a := "lit" if lit() else "off"
		if on and left and left < 60 and left / 6 % 2: a = "off"      # about to go out
		if an != a: play(a)
	func on_send(v: bool) -> void:
		if not v and not kept: Snd.sfx("stone", -8.0, 0.5)
	func tick() -> void:
		if glow: glow -= 1
		if shiver:
			shiver -= 1
			pic.x = [0, 1, 0, -1][shiver / 2 % 4]
		if e.has("set") and not kept and w.t % 10 == 0:
			for a in w.acts:
				if a.room == room and a.opened and a.e.has("keep") and e.set in a.e.get("open", ""): kept = true
		if on and left and not kept and w.t % (15 if left < 60 else 30) == 0: Snd.sfx("tick", -6.0)
		face()


class Tune extends Thing:
	## the stones of the room (n=) hum notes= to her, with light, and she rings it back. A wrong stone, and they hum it again
	const NEAR := 56.0
	const STEP := 34
	const AGAIN := 600
	var notes: Array[int] = []
	var hum := -1                 # the next note they hum; -1: they listen
	var beat := 0
	var pause := 60
	var want := 0                 # how many she has right
	var last := 0
	var since := 999
	var ending := 0
	var low := false              # the music steps back while they hum
	func setup() -> void:
		super()
		for x: String in str(e.notes).split(" ", false): notes.append(int(x))
	func stones() -> Array[Sounding]:
		var o: Array[Sounding] = []
		for a in w.acts:
			if a is Sounding and a.n and a.room == room and not a.gone: o.append(a)
		return o
	func near() -> bool:
		var r := Rect2(p, Vector2.ZERO)
		for s in stones(): r = r.expand(s.p)
		return r.grow(NEAR).has_point(w.pl.p)
	func hush() -> void:
		hum = -1
		if low and not Main.me.talk.busy: Snd.duck(false)       # somebody who speaks lets the music come back himself
		low = false
	func _exit_tree() -> void: hush()
	func tick() -> void:
		since += 1
		if on: return
		if Main.me.talk.busy:
			hush()
			pause = maxi(pause, 60)
			return
		if ending:
			ending -= 1
			if ending == 0: send(true)
			return
		if not near():
			hush()
			want = 0
			pause = 60
		elif hum < 0:
			pause -= 1
			if pause <= 0:
				hum = 0
				beat = 0
				want = 0
				low = true
				Snd.duck(true)
		elif beat > 0: beat -= 1
		elif hum < notes.size():
			for s in stones():
				if s.n == notes[hum]: s.sing(-4.0, 26)
			hum += 1
			beat = STEP
		else:
			hush()
			pause = AGAIN
	func heard(n: int) -> void:
		if on or ending: return
		hush()
		var again := n == last and since < 90
		last = n
		since = 0
		pause = AGAIN
		if n == notes[want]:
			want += 1
			if want == notes.size():
				ending = 40
				Snd.jingle("j_secret")
				for s in stones(): s.glow = 90
		elif not again:                          # the same stone struck twice in a hurry is forgiven
			want = 0
			last = 0
			pause = 70
			Snd.sfx("menu_no")
			for s in stones():
				s.glow = 0
				s.shiver = 16

class Tidestone extends Thing:
	## answers a blow or a Toll; once she has the fork and has used it for the first time (act 7), the sea of the whole island turns.
	## The stone shows how the water stands, whoever turned it
	const WAIT := 40                             # from the stroke until the water moves
	const REST := 150                            # until it hears the next one
	var busy := 0
	func setup() -> void:
		super()
		show_tide()
	func tuned() -> bool: return Game.flag("tidefork_found") and Game.s.act >= 7
	func can_use() -> bool: return tuned()       # then the fork comes before the words of the sign in the same cell
	func use() -> void:
		if busy == 0: w.pl.to("ring")
		ring()
	func show_tide() -> void:                    # World.tide calls it: in a scene nothing here ticks
		if Main.me.talk and Main.me.talk.scene: busy = 60      # one A too many at the end of the scene must not turn the sea back
		var a := "high" if Game.s.tide else "low"
		if an != a: play(a)
	func on_hit(h: Hit) -> bool:
		if h.kind != "clapper" or Main.me.talk.busy: return false
		ring()
		return true
	func on_toll(_from: Vector2) -> void:
		if not Main.me.talk.busy: ring()
	func ring() -> void:
		if busy > 0: return
		w.add(Fx.Wave.new(), p + Vector2(0, 1))
		if tuned():
			busy = REST
			Snd.sfx("bell_mid")
		else:                                    # it hears her, but nothing here is tuned to the sea yet
			busy = 30
			Snd.sfx("bell_mid", -9.0, 0.5)
	func tick() -> void:
		if busy == 0: return
		busy -= 1
		if busy == REST - WAIT:
			w.tide(not Game.s.tide)
			w.shake(30, 1)
			w.add(Fx.Wave.new(), p + Vector2(0, 1))
