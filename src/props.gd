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
		"door": return Door.new()
		"fall": return Fall.new()
	return Thing.new() if Maps.kind(k) else null

class Thing extends Actor:
	## what kinds.json says and no behaviour: stands there with its picture
	func setup() -> void:
		var d := Maps.kind(e.k)
		var b := Maps.box(e)
		if b:
			solid = true
			hw = b[0]; bh = b[1]
		if d.has("flat"): z_index = -1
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

class Fall extends Actor:
	## she drops through to another map; stands on a hole of the ground or on a floor that gives way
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
		play(a, dir == "l", 0 if grey else -1)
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
