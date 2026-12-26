class_name Moorline
extends Actor
## The Moorline: a line with a hook at each end. B fires the first hook the way she looks. If B is let go before it catches, she is the
## second thing: a post hauls her to it, anything loose is hauled to her. While B is held the line stays taut and the direction keys only
## turn her; letting go fires the second hook that way, and what the two hold is hauled together. With no second thing it is her again.
## Her states: `line` (she stands and holds it) and `zip` (she flies). Once two things are hooked she lets go and may walk.

const REACH := 96.0                       # 6 cells; the iron line 9
const IRON := 144.0
const OUT := 6                            # pixels per tick, in steps of 2 so that nothing thin is missed
const BACK := 9.0
const ZIP := 5.5
const PULL := 3.0
const HAND := Vector2(0, -8)
const PATIENCE := 40                      # ticks two things may stand still (somebody in the way) before the line drops
const NEAR := 20.0               # a foe on one hook is brought this close
const DAZED := 45                # and is dazed this long
const BANG := 2                  # what two foes do to each other on one line

class Hook:
	var d := Vector2.RIGHT
	var far := 0.0                        # how far it is out
	var q := Vector2.ZERO                 # where it is on the ground
	var got: Actor                        # what it holds
	var haul: Actor                       # what it brings back
	var wild := true                      # flies free: the way back is straight to her hand

var pl: Player
var st := "out"                           # out taut out2 zip pull both back
var sn := 0
var a: Hook
var b: Hook
var iron := false
var stuck := 0
var goal := Vector2.ZERO

static func start(to_w: World) -> bool:
	if to_w.line:
		if to_w.line.st == "both": to_w.line.let_go()          # she walks about meanwhile, and B lets go of it
		return false
	if to_w.pl.st != "walk": return false
	var l := Moorline.new()
	l.pl = to_w.pl
	l.room = to_w.room
	l.iron = Game.gear("iron_moorline")
	to_w.line = l
	to_w.add(l, to_w.pl.p)
	l.pl.to("line")
	l.a = l.fire()
	return true

func setup() -> void:
	hw = 0; bh = 0; wide = 0; tall = 0
	team = 1

func root() -> Vector2: return pl.box().get_center()

func fire() -> Hook:
	var h := Hook.new()
	h.d = pl.face
	h.q = root()
	Snd.sfx("line_fire")
	return h

func to(s: String) -> void: st = s; sn = 0; stuck = 0

func let_go() -> void:
	## the line is gone at once; whoever held it stands again
	if gone: return
	if pl.st in ["line", "zip"]:
		pl.z = 0
		pl.to("walk")
		pl.pose("idle")
	w.line = null
	remove()

func remove() -> void:
	if w.line == self: w.line = null
	gone = true
	visible = false

func tick() -> void:
	if gone: return
	sn += 1
	# a blow, a fall or a door took it out of her hands
	if st != "both" and pl.st != ("zip" if st == "zip" else "line") or w.room != room:
		let_go()
		return
	match st:
		"out":
			if _fly(a): _caught()
			elif a.wild == false: _home()
		"taut":
			if not _holds(a): _home()
			else:
				pl.turn(Ctl.dir())
				if not Ctl.held.b:
					if pl.face == a.d: _single()
					else:
						b = fire()
						to("out2")
		"out2":
			if not _holds(a): _home()
			elif _fly(b): _pair()
			elif b.wild == false:
				if _wind(b): b = null; pl.turn(a.d); _single()
		"zip": _zip()
		"pull": _pull()
		"both": _both()
		"back":
			var h := _wind(a)
			if b and not _wind(b): h = false
			if h: let_go()
	if gone: return
	if pl.st == "line": pl.pose("use")
	p = pl.p + Vector2(0, -1 if a.d == Vector2.UP and st != "both" else 1)
	z_index = 0 if a.d == Vector2.UP and st != "both" else 1
	queue_redraw()

func _holds(h: Hook) -> bool:
	if not is_instance_valid(h.got) or h.got.gone: return false
	if h.got is Foes.Foe and not _stun(h.got, 20): return false
	h.q = h.got.box().get_center()
	return true

# ---- the way out

func _fly(h: Hook) -> bool:
	## true on the tick it catches something that can be hauled; h.wild is false once it turns back
	if not h.wild: return false
	for i in OUT / 2:
		h.far += 2
		h.q += h.d * 2
		if h.far >= (IRON if iron else REACH) or not w.bounds.grow(-2).has_point(h.q):
			h.wild = false
			return false
		var c := _touch(h)
		if c:
			var k := _kind(c, h)
			if k == "hold":
				h.got = c
				h.wild = false
				_holds(h)
				return true
			if k == "stop":
				h.wild = false
				return false
		if w.blocked(Rect2(h.q - Vector2(2, 2), Vector2(4, 4)), pl):
			_clink(h)
			h.wild = false
			return false
	return false

func _touch(h: Hook) -> Actor:
	## the thing at the tip: what stands on the ground by its box, what flies or lies loose by its body
	var low := Rect2(h.q - Vector2(5, 5), Vector2(10, 10))
	var high := Rect2(h.q - Vector2(5, 10), Vector2(10, 10))
	var best: Actor
	var bd := 1e9
	for x in w.acts:
		if x.gone or x == pl or x.team == 1 or not x.visible: continue
		var hit := low.intersects(x.box()) if x.solid else high.intersects(x.body())
		if hit and _answers(x):
			var k := x.box().get_center().distance_squared_to(h.q)
			if k < bd: bd = k; best = x
	return best

func _answers(x: Actor) -> bool:
	if x is Foes.Foe: return x.st != "die"
	return x is Props.Post or x is Props.Crate or x is Props.Take or x is Foes.Drop or x is Props.Lever or x is Props.Switch \
		or x is Props.Sounding or x is Props.WheelShard

func _kind(x: Actor, h: Hook) -> String:
	## hold: it hangs on; stop: something happened and the hook comes back; "" = it flies on
	if x is Props.Take or x is Foes.Drop:
		h.haul = x
		Snd.sfx("line_hit", -4.0)
		return "stop"
	if x is Props.Lever:
		x.use()
		return "stop"
	if x is Props.Crate:
		if x.an == "iron" and not iron:
			_clink(h)
			return "stop"
		Snd.sfx("line_hit")
		return "hold"
	if x is Foes.Foe: return _foe(x, h)
	var ok := x.on_hit(Hit.new("line", 0, h.d, 0.0, pl))
	if x is Props.Post: return "hold"
	return "stop" if ok or x.solid else ""

func _foe(x: Foes.Foe, h: Hook) -> String:
	## light ones hang on it, a shield is torn over, what has roots only feels a tug, what is thin lets it through
	if x is Foes.Hushling and not x.solid_now(): return ""
	if x is Foes.Snarefern and x.st in ["roam", "tremble", "snap", "chew"]:
		if x.duck == 0: x.on_hit(Hit.new("line", 0, h.d, 0.0, pl))
		return ""
	if x is Foes.Snarefern or (x is Foes.Barnaclod and not x.guard(null)):
		Snd.sfx("line_hit", 0.0, 0.7)
		return "stop"
	if x is Foes.Thimble and x.over == 0: x.topple(-h.d)
	elif x.guard(null):
		_clink(h)
		return "stop"
	Snd.sfx("line_hit")
	return "hold"

func _stun(x: Foes.Foe, t: int) -> bool:
	## it hangs there and can do nothing; false once it is loose (beaten, or back on its feet)
	if x.st == "die": return false
	if x is Foes.Thimble: return x.over > 0        # helpless on its back, and that runs on
	x.numb = maxi(x.numb, t)
	return true

func _clink(h: Hook) -> void:
	Snd.vary("clang", -6.0)
	w.puff("fx", "clang", h.q + HAND * 0.5)

# ---- the way back

func _home() -> void:
	to("back")
	a.got = null
	a.wild = false
	if b: b.got = null; b.wild = false
	Snd.sfx("line_reel", -4.0)

func _wind(h: Hook) -> bool:
	## one tick towards her; true when it is in her hand
	var r := root()
	h.q = h.q.move_toward(r, BACK)
	if h.haul:
		if h.haul.gone: h.haul = null
		else:
			h.haul.p = h.q + Vector2(0, 3)
			if h.haul is Foes.Drop: h.haul.vz = 0.0; h.haul.z = 4.0
	if h.q.distance_to(r) > 6: return false
	if h.haul:
		h.haul.take()
		h.haul = null
	return true

# ---- hauling

func _caught() -> void:
	if Ctl.held.b: to("taut")
	else: _single()

func _single() -> void:
	## she is the second thing
	if a.got is Props.Post:
		var c := Vector2i((a.got.box().get_center() / World.T).floor())
		goal = Vector2(c * World.T) + Vector2(8, 12) - a.d * World.T
		if (goal - pl.p).dot(a.d) < 4:
			_home()
			return
		to("zip")
		pl.to("zip")
		pl.turn(a.d)
	else: to("pull")
	Snd.sfx("line_reel")

func _zip() -> void:
	pl.pose("hop", 1)
	var v := minf(1.5 + sn * 0.7, ZIP)
	var left := (goal - pl.p).dot(a.d)
	var side := Vector2(a.d.y, a.d.x).abs()
	var off := (goal - pl.p).dot(side)
	var q := pl.p
	pl.move(a.d * minf(v, left) + side * clampf(off, -2.0, 2.0))
	pl.z = minf(pl.z + 1.0, 4.0)
	_holds(a)
	if (goal - pl.p).dot(a.d) < 0.5:
		Snd.sfx("land", -6.0)
		w.puff("fx", "puff", pl.p)
		let_go()
	elif q.distance_to(pl.p) < 0.3:
		stuck += 1
		if stuck > 3: let_go()
	else: stuck = 0

func _tow(x: Actor, at: Vector2) -> bool:
	## one tick of hauling x towards the ground point `at`; true while it moves or may still move
	if x is Props.Crate:
		if x.togo: return true
		var v: Vector2 = at - x.box().get_center()
		var h := Vector2(signf(v.x), 0) if absf(v.x) >= World.T * 0.75 else Vector2.ZERO
		var u := Vector2(0, signf(v.y)) if absf(v.y) >= World.T * 0.75 else Vector2.ZERO
		if absf(v.y) > absf(v.x):
			var s := h; h = u; u = s
		for d: Vector2 in [h, u]:
			if d != Vector2.ZERO and x.slide(d):
				Snd.sfx("chain", -6.0)
				return true
	if x is Foes.Foe:
		var q := x.p
		x.kv = Vector2.ZERO
		x.move((at - x.box().get_center()).limit_length(PULL))
		return q.distance_to(x.p) > 0.3
	return false

func _pull() -> void:
	## the thing comes to her; B again lets go of it
	if not _holds(a) or Ctl.just.b:
		Ctl.eat("b")
		_home()
		return
	if a.got is Foes.Foe and (a.q - root()).dot(a.d) < NEAR:
		_stun(a.got, DAZED)                # it lies before her feet for one good combo
		_home()
		return
	if _tow(a.got, a.got.box().get_center() - a.d * World.T): stuck = 0
	else:
		stuck += 1
		if stuck > 4: _home()

func _pair() -> void:
	## both hooks hold: she lets go of the line and may walk
	if a.got == b.got or not (_gives(a.got) or _gives(b.got)):
		Snd.sfx("line_hit", 0.0, 0.7)
		_home()
		return
	to("both")
	pl.to("walk")
	pl.pose("idle")
	Snd.sfx("line_reel")

func _gives(x: Actor) -> bool: return x is Props.Crate or x is Foes.Foe

func _both() -> void:
	if not _holds(a) or not _holds(b) or pl.st in ["door", "dead"]:
		let_go()
		return
	var v: Vector2 = (a.got.box().get_center() - b.got.box().get_center()).abs()
	var m := false
	if a.got is Foes.Foe or b.got is Foes.Foe:
		if a.got.box().grow(3).intersects(b.got.box()):
			_bang()
			return
		for h: Hook in [a, b]:
			var o := b if h == a else a
			if (h.got is Foes.Foe or maxf(v.x, v.y) > World.T * 2.5) and _tow(h.got, o.q): m = true
	elif maxf(v.x, v.y) > World.T * 2.5:
		m = _tow(a.got, b.q)
		if _tow(b.got, a.q): m = true
	elif _slides(b.got): m = true                  # close by they take turns, or they would pass each other for ever
	else: m = _tow(a.got, b.q) or _tow(b.got, a.q)
	stuck = 0 if m else stuck + 1
	if a.got is Foes.Foe or b.got is Foes.Foe:
		if stuck > PATIENCE: let_go()
	elif (minf(v.x, v.y) < 8 and a.got.box().grow(3).intersects(b.got.box())) or stuck > PATIENCE: let_go()       # side by side, not corner to corner

func _bang() -> void:
	## foes knock against each other, or against the crate or the post on the other hook
	var v: Vector2 = a.got.box().get_center() - b.got.box().get_center()
	var d := v.normalized() if v != Vector2.ZERO else a.d
	w.shake(3, 1)
	for h: Hook in [a, b]:
		if h.got is Foes.Foe: h.got.on_hit(Hit.new("line", BANG, d if h == a else -d, 3.0))
	let_go()

func _slides(x: Actor) -> bool: return x is Props.Crate and x.togo > 0

# ---- the picture

const HOOK := ["..dd...", ".dlhd..", "...dhd.", "ddddhhd", "...dhd.", ".dlhd..", "..dd..."]
const ROPE := [Color("5a3a24"), Color("e0b878"), Color("b08048")]
const CHAIN := [Color("30343c"), Color("d0d8e0"), Color("808c98")]
const TIP := {"d": Color("4a3018"), "h": Color("d89c40"), "l": Color("fff0b0")}
const STEEL := {"d": Color("282c34"), "h": Color("98a4b0"), "l": Color("ffffff")}

func show_now() -> void:
	super()
	queue_redraw()                 # the rope hangs on her hand, wherever this picture finds her

func _draw() -> void:
	if not a or gone: return
	var o := -position
	var hand := pl.p + Vector2(0, -8 - pl.z) + pl.face * 5
	if st == "both":
		_rope(o + a.q + HAND * 0.6, o + b.q + HAND * 0.6, 0.0)
		_hook(o + a.q + HAND * 0.6, a.d)
		_hook(o + b.q + HAND * 0.6, b.d)
		return
	for h: Hook in [a, b]:
		if h == null: continue
		var t := h.q + HAND * 0.6
		_rope(o + hand, o + t, 2.0 if h.wild else 0.0)
		_hook(o + t, h.d)

func _rope(from: Vector2, to_q: Vector2, sag: float) -> void:
	var v := to_q - from
	var n := int(maxf(absf(v.x), absf(v.y)))
	if n < 1: return
	var c: Array = CHAIN if iron else ROPE
	var flat := absf(v.x) >= absf(v.y)
	for i in n + 1:
		var q := from + v * i / n
		var s := sin(i * 0.22 - sn * 0.9) * sag * minf(1.0, i / 12.0)
		q += Vector2(0, s) if flat else Vector2(s, 0)
		q = q.round()
		draw_rect(Rect2(q - (Vector2(0, 1) if flat else Vector2(1, 0)), Vector2(1, 3) if flat else Vector2(3, 1)), c[0])
		draw_rect(Rect2(q, Vector2.ONE), c[1] if i % 4 < 2 else c[2])

func _hook(at_q: Vector2, d: Vector2) -> void:
	var k: Dictionary = STEEL if iron else TIP
	at_q = at_q.round()
	for y in 7:
		for x in 7:
			var ch: String = HOOK[y][x]
			if ch == ".": continue
			var u := d * (x - 4) + Vector2(-d.y, d.x) * (y - 3)
			draw_rect(Rect2(at_q + u, Vector2.ONE), k[ch])
