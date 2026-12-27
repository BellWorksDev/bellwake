class_name Player
extends Actor
## Nell.

const WALK := 1.4
const HOP_T := 12                      # the dash: ticks, first and last speed (together 29.7 px, just under two tiles: a hole of two cells stops it)
const HOP_V := 3.7
const HOP_END := 1.25
const SWING_T := 13
const CHARGE_T := 40
const MOSS_T := 180             # with the Moss ribbon: standing still this long gives a quarter of a chime

var st := "walk"                      # walk swing charge hop fall sink hurt swim dead held ring door land blow kick cob (waits for Cob)
var sn := 0                           # ticks in this state
var blown := -9                       # the last tick a Wind moved her
var face := Vector2.DOWN
var inv := 0                          # ticks nothing can hurt her
var safe := Vector2.ZERO              # where a fall puts her back
var combo := 0
var link := 0                         # ticks left to go on with the combo
var pushing := 0
var shove := 0                        # ticks a crate still slides before her hands
var cool := 0
var rest := 0                         # ticks stood still, for the Moss ribbon
var kv := Vector2.ZERO
var air := 0                      # ticks a kick of the Bellows lasts
var goal := Vector2.INF               # where she stops after coming out of a door
var seen := {}
var moved := false
var foot := 0                         # the walking frame that was heard last
var arm := Node2D.new()

func coloured() -> bool: return true

func setup() -> void:
	team = 1
	hw = 5; bh = 7; wide = 5; tall = 15
	shade = 14
	skin("nell", "idle_d")
	arm.draw.connect(_arm)
	add_child(arm)

func suf() -> String: return "d" if face == Vector2.DOWN else ("u" if face == Vector2.UP else "r")
func pose(a: String, i := -1) -> void: play(a + "_" + suf(), face == Vector2.LEFT, i)
func to(s: String) -> void: st = s; sn = 0
func busy() -> bool: return st in ["fall", "sink", "dead", "door", "land", "zip"]

func hold(on := true) -> void:        # story scenes take her over
	if on:
		visible = true                 # she may be blinking from a blow, and in a scene she does not tick
		spr.visible = true
		if w.cob and w.cob.st != "hole": w.cob.visible = true
		to("held"); pose("idle")
	elif st == "held": to("walk")

func tick() -> void:
	sn += 1
	if inv > 0: inv -= 1
	if cool > 0: cool -= 1
	if link > 0:
		link -= 1
		if link == 0: combo = 0
	match st:
		"walk", "swim": _walk()
		"swing": _swing()
		"charge": _charge()
		"hop": _hop()
		"blow": _blow()
		"kick": _kick()
		"ring":
			pose("ring")
			if sn >= 20: to("walk")
		"hurt":
			move(kv)
			kv *= 0.86
			if sn > 12: to("walk")
		"fall", "sink":
			if sn > 32 and not Main.me.changing: _back()
		"cob": pose("idle")
		"door": _door()
		"land": _landing()
	if st in ["walk", "swing", "charge", "ring", "hurt", "swim", "cob", "line", "blow"]: _floor()
	visible = inv == 0 or st in ["hop", "held", "zip", "kick"] or (inv / 3) % 2 == 0      # held: this very tick may have begun a talk
	arm.z_index = 0 if face == Vector2.UP else 1
	var under := st == "blow" and face == Vector2.UP          # the Bellows are in front of her, so behind the picture
	if (arm.get_index() == 0) != under: move_child(arm, 0 if under else -1)
	arm.material = spr.material if st == "blow" else null           # keeps its colours in a grey place, as she does
	arm.queue_redraw()

func turn(d: Vector2) -> void:
	# keep looking the same way on a diagonal, as long as that key is still down
	if d == Vector2.ZERO or (d.x != 0 and d.x == face.x) or (d.y != 0 and d.y == face.y): return
	face = Vector2(d.x, 0) if d.x != 0 else Vector2(0, d.y)

func weight() -> int: return 1 if z <= 0 and st not in ["hop", "fall", "sink", "zip", "kick"] else 0

func step(d: Vector2, v: float) -> void:
	moved = d != Vector2.ZERO
	if shove:
		shove -= 1
		v = minf(v, 1.0)                  # no faster than the crate
	if not moved: pushing = 0; return
	var hit := move(d.normalized() * v)
	if hit == Vector2.ZERO or (d.x != 0 and d.y != 0): pushing = 0; return
	# running into a corner: slip round it
	var side := Vector2(d.y, d.x).abs()
	for k in range(1, 8):
		for s: float in [-1.0, 1.0]:
			if free_at(p + d + side * s * k) and free_at(p + side * s):
				p += side * s
				pushing = 0
				return
	pushing += 1
	if pushing == 8: Snd.vary("bump")
	if pushing % 18 == 0:
		var b := box(p + d * 3)
		for a in w.acts:
			if a != self and a.solid and a.box().intersects(b): a.on_push(d)

func _moss(d: Vector2) -> void:
	## the Moss ribbon: she heals slowly while she stands and does nothing
	if st != "walk" or d != Vector2.ZERO or not Game.worn("moss") or Game.s.hp <= 0 or Game.s.hp >= Game.s.max: rest = 0; return
	rest = 0 if sn <= 1 else rest + 1
	if rest < MOSS_T: return
	rest = 0
	Game.heal(1)

func _walk() -> void:
	var d := Ctl.dir()
	_moss(d)
	turn(d)
	step(d, WALK * (0.75 if st == "swim" else 1.0))
	if st == "swim":
		pose("swim")
		if moved and sn % 30 == 1: Snd.vary("swim", -4.0)
		return
	if Ctl.just.r and cool == 0: hop(d if d != Vector2.ZERO else face); return
	if Ctl.just.a:
		var o := w.near(p + face * 8 - Vector2(0, 3), self)
		Ctl.eat("a")
		if o: pose("idle"); o.use()
		elif Game.gear("clapper"): swing()
		else: pose("idle")
		return
	if Ctl.just.b:
		Ctl.eat("b")
		pose("idle")
		if _item(): return
	if Ctl.just.l and Game.hand(1) != Game.hand():
		Game.s.item = Game.hand(1)
		Snd.sfx("menu_move")
		Game.changed.emit()
	if pushing > 8 or (shove and moved): pose("push")
	elif moved:
		pose("walk")
		_feet()
	else: pose("idle")

func _item() -> bool:
	## B: the chosen item. True when it takes her out of walking
	match Game.hand():
		"cob": return Cob.start(w)
		"moorline": return Moorline.start(w)
		"bellows": return Bellows.start(w)
	return false

func leave(how: String, d: Vector2) -> void:
	## out through a door: she goes on by herself while the picture turns black
	if how == "hole":
		if st != "fall":
			to("fall")
			play("fall")
			Snd.sfx("fall")
		return
	if how == "walk": Snd.sfx("door_open")
	face = d
	kv = d * (0.8 if how == "stairs" else 1.2)
	goal = Vector2.INF
	inv = 0
	to("door")

func arrive(how: String, d: Vector2) -> void:
	## in at the other side: out of the door in direction d to where she already stands, or down from above
	safe = p
	if how == "hole":
		z = 120.0
		kv = Vector2(0, 1)
		to("land")
	elif d != Vector2.ZERO:
		goal = p
		face = d
		kv = d * (0.8 if how == "stairs" else 1.2)
		p -= d * 16
		if how == "walk": Snd.sfx("door_shut")
		to("door")

func _door() -> void:
	pose("walk")
	_feet()
	p += kv
	if goal != Vector2.INF and (goal - p).dot(kv) <= 0:
		p = goal
		goal = Vector2.INF
		to("walk")
		pose("idle")

func _landing() -> void:
	pose("hop", 1)
	kv.y += 0.35
	z = maxf(z - kv.y, 0.0)
	if z > 0: return
	kv = Vector2.ZERO
	Snd.sfx("land")
	w.shake(6)
	w.puff("fx", "puff", p)
	to("walk")
	pose("idle")

func _feet() -> void:
	## a step is heard when a foot comes down: every second frame of the walk
	var i := int(at * float(Art.S[sheet].a[an].fps) / 60.0) % 4
	if i != foot and i % 2 == 1: Snd.vary(w.step_sound(p), -8.0)
	foot = i

func hop(d: Vector2) -> void:
	## the dash: low along the ground, fast at once and easing out into her walk
	to("hop")
	turn(d)
	kv = d.normalized()
	inv = maxi(inv, HOP_T - 2)
	Snd.sfx("hop")
	if w.over(p - Vector2(0, 3)) == 0:
		var f := Fx.Dust.new()
		f.dir = -kv
		w.add(f, p)

func _hop() -> void:
	if sn in [2, 4, 6]:
		var g := Fx.Ghost.new()
		g.of = self
		w.add(g, p)
	move(kv * lerpf(HOP_V, HOP_END, (sn - 1.0) / (HOP_T - 1)))
	pose("hop", 0 if sn <= 2 else (1 if sn <= 9 else 2))
	if sn >= HOP_T:
		cool = 6
		to("walk")

func _blow() -> void:
	## the Bellows: the gust leaves on the first tick, then she draws them open again
	pose("use")
	if sn == 1: Bellows.gust(self)
	if sn > 8 and Ctl.just.r and cool == 0: hop(Ctl.dir() if Ctl.dir() != Vector2.ZERO else face); return
	if sn >= Bellows.BREATH: to("walk")

func kick(q: Vector2) -> void:
	## the Bellows blown at the ground: she is thrown over a gap to q (`Bellows.leap`)
	to("kick")
	air = ceili(p.distance_to(q) / Bellows.FLY)
	kv = (q - p) / air
	inv = maxi(inv, air)
	Snd.sfx("bellows_jump")
	for k in 2:
		var f := Fx.Dust.new()
		f.dir = -kv.normalized()
		w.add(f, p + kv * k)

func _kick() -> void:
	move(kv)
	z = sin(PI * sn / air) * clampf(air * 0.85, 8, 18)
	pose("hop", 0 if sn <= 2 else (1 if sn < air - 2 else 2))
	if sn >= air:
		z = 0
		cool = 6
		to("walk")
		if w.over(p - Vector2(0, 3)) == 0:
			Snd.sfx("land")
			w.puff("fx", "puff", p)

func swing() -> void:
	to("swing")
	combo = combo % 3 + 1
	link = 0
	seen = {}
	Snd.sfx("swing%d" % combo)

func _swing() -> void:
	if sn < 5: move(face * (0.9 if combo < 3 else 1.6))
	pose("swing", clampi(sn * 3 / SWING_T, 0, 2))
	if sn >= 2 and sn <= 9:
		var long := 25.0 if combo < 3 else 30.0
		var c := p + Vector2(0, -8) + face * (long * 0.5 + 2)
		var half := Vector2(long * 0.5, 15) if face.x != 0 else Vector2(15, long * 0.5)
		var h := Hit.new("clapper", int(Game.s.clapper) * (2 if combo == 3 else 1), face, 3.0 if combo < 3 else 5.0, self)
		h.big = combo == 3
		if w.strike(Rect2(c - half, half * 2), h, seen) > 0: w.stop = 3 if combo < 3 else 6
	if sn >= 9 and Ctl.just.a and combo < 3: swing(); return
	if sn >= SWING_T:
		link = 14
		to("charge" if Ctl.held.a else "walk")

func full() -> int: return CHARGE_T / (2 if Game.worn("heron") else 1)      # ticks until the Toll is ready

func _charge() -> void:
	var d := Ctl.dir()
	step(d, WALK * 0.55)
	pose("charge")
	if sn == 6: Snd.sfx("toll_charge", 0.0, float(CHARGE_T) / full())
	if sn == full():
		Snd.sfx("bell_small")
		w.puff("fx", "hit", p + Vector2(0, -20))
	if not Ctl.held.a:
		if sn >= full():
			Snd.sfx("toll")
			w.toll(p - Vector2(0, 4), 76.0)
			w.shake(5)
			combo = 0
			to("ring")
		else: to("walk")
	elif Ctl.just.r and cool == 0: hop(d if d != Vector2.ZERO else face)

func _floor() -> void:
	var k := w.over(p - Vector2(0, 3))
	if st == "swim" and k != 1: to("walk")
	if k == 0:
		if w.t % 10 == 0 and st == "walk" and w.t - blown > 2 and free_at(p): safe = p       # never where a wind would carry her in again
	elif k == 1:
		if Game.gear("eelskin"):
			if st != "swim": to("swim"); w.puff("splash", "idle", p)
		else:
			to("sink")
			Snd.sfx("water_splash")
			w.puff("splash", "idle", p)
			spr.visible = false
	else:
		to("fall")
		play("fall")
		Snd.sfx("fall" if k == 2 else "lava_hiss")

func lands(q: Vector2) -> bool: return free_at(q) and w.over(q) == 0 and w.over(q - Vector2(0, 3)) == 0

func dry(q: Vector2) -> Vector2:
	## the safe spot, or if the tide has taken it the nearest free cell; the search never passes a wall
	if lands(q): return q
	var c0 := Vector2i((q - Vector2(0, 4)) / 16)
	var seen := {c0: true}
	var todo: Array[Vector2i] = [c0]
	var i := 0
	while i < todo.size() and i < 1200:
		var c := todo[i]
		i += 1
		var x := Vector2(c * 16) + Vector2(8, 12)
		if lands(x) and w.bounds.has_point(x): return x
		for d: Vector2i in [Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP]:
			var e := c + d
			if not seen.has(e) and w.grid.inside(e.x, e.y) and not w.grid.wall(e.x, e.y):
				seen[e] = true
				todo.append(e)
	return q

func _back() -> void:
	safe = dry(safe)
	p = safe
	spr.visible = true
	to("walk")
	pose("idle")
	inv = 60
	lose(2)

func lose(n: int) -> void:
	Game.s.hp = maxi(Game.s.hp - n, 0)
	Game.changed.emit()
	if Game.s.hp == 0:
		to("dead")
		play("dead", false, 0)
		w.died.emit()

func on_hit(h: Hit) -> bool:
	if inv > 0 or st in ["held", "dead", "fall", "sink", "door", "land"]: return false
	Snd.sfx("hurt")
	w.stop = 4
	w.shake(8)
	kv = h.dir.normalized() * h.push
	z = 0
	inv = 60
	to("hurt")
	pose("hurt")
	lose(maxi(1, h.dmg / 2) if Game.gear("coat") else h.dmg)
	return true

func _arm() -> void:
	## the clapper and its streak; her own frames only move the arm
	if st == "charge":
		var q := Vector2(0, -20) if face != Vector2.UP else Vector2(0, -24)
		var on := sn >= full() and (sn / 4) % 2 == 0
		_clap(q, Vector2(face.x * 0.7, -0.8).normalized(), on)
	if st == "blow":                 # squeezed at once, drawn open again slowly
		if face == Vector2.LEFT: arm.draw_set_transform(Vector2.ZERO, 0, Vector2(-1, 1))
		Art.draw(arm, "nell_bellows", suf(), 0 if sn <= 2 or sn > 18 else (1 if sn <= 4 or sn > 14 else 2), Vector2.ZERO)
	if st != "swing" or combo > 3: return
	var k := clampf(float(sn) / 8.0, 0, 1)
	var a0 := face.angle()
	var s := 1.0 if combo != 2 else -1.0
	var o := Vector2(0, -9)
	var a := a0 + s * lerpf(-1.5, 1.4, k)
	var long := 18.0 if combo < 3 else 22.0
	if sn <= 11:
		for i in 9:
			var b := a - s * i * 0.17
			if (b - a0) * s < -1.6: break
			var c: Color = [Color("ffffff"), Color("fff0b0"), Color("f0b850"), Color("b87840")][mini(i / 2, 3)]
			for r in range(int(long) - 6 + i / 2, int(long) + 3 - i / 3, 2):
				arm.draw_rect(Rect2((o + Vector2.from_angle(b) * r).round() - Vector2.ONE, Vector2(2, 2)), c)
	_clap(o, Vector2.from_angle(a), false, long)

func _clap(o: Vector2, d: Vector2, lit: bool, long := 12.0) -> void:
	for r in range(5, int(long) - 2): arm.draw_rect(Rect2((o + d * r).round() - Vector2.ONE, Vector2(2, 2)), Color("6b4a34"))
	var q := (o + d * long).round()
	arm.draw_rect(Rect2(q - Vector2(3, 2), Vector2(6, 4)), Color("5a3a20"))
	arm.draw_rect(Rect2(q - Vector2(2, 3), Vector2(4, 6)), Color("5a3a20"))
	arm.draw_rect(Rect2(q - Vector2(2, 2), Vector2(4, 4)), Color("fff8d0") if lit else Color("d89c40"))
	arm.draw_rect(Rect2(q - Vector2(1, 2), Vector2(1, 1)), Color("fff0b0"))
