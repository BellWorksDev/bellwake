class_name Cob
extends Actor
## Cob, steered by the player while Nell waits. B sets him down and calls him back, A works a lever or pinches.
## He fetches what lies free, fits through crab holes, and hides in his bell when something hits him: he cannot be hurt.

const WALK := 1.5
const OUT_T := 14                     # the hop out of her hand
const HIDE_T := 50

var st := "out"                       # out walk pinch hide hole
var sn := 0
var face := Vector2.DOWN
var from := Vector2.ZERO              # hop and hole: where it starts and ends
var goal := Vector2.ZERO
var way_t := 1                        # ticks the way through the hole takes
var last: Actor                       # the hole he came out of: works again once he has stepped off it
var kv := Vector2.ZERO
var inv := 0
var foot := 0

static func fits(w: World, q: Vector2, who: Actor = null) -> bool:
	## may he stand there? Water, holes and lava are walls for him, and so is the edge of the room
	var b := Rect2(q.x - 4, q.y - 5, 8, 5)
	if not w.room or not Rect2(w.room.px()).encloses(b) or w.blocked(b, who): return false
	for x: float in [b.position.x + 1, b.end.x - 1]:
		for y: float in [b.position.y + 1, b.end.y - 1]:
			if w.over(Vector2(x, y)) != 0: return false
	return true

static func start(w: World, at := Vector2.INF) -> bool:
	## out of Nell's hand, to the ground before her or to `at` (a crab hole)
	if w.cob or w.pl.st != "walk": return false
	var pl := w.pl
	if at == Vector2.INF:
		for k: float in [14.0, 10.0, 6.0, 0.0]:
			if fits(w, pl.p + pl.face * k): at = pl.p + pl.face * k; break
		if at == Vector2.INF:
			Snd.sfx("menu_no")
			return false
	var c := Cob.new()
	c.from = pl.p
	c.goal = at
	c.face = pl.face
	pl.to("cob")
	pl.pose("idle")
	w.add(c, pl.p)
	w.cob = c
	w.glide()
	Snd.sfx("cob_out")
	return true

func coloured() -> bool: return true
func weight() -> int: return 1 if z <= 0 else 0

func setup() -> void:
	team = 1
	hw = 4; bh = 5; wide = 6; tall = 12
	shade = 12
	skin("cob", "hide")

func to(s: String) -> void: st = s; sn = 0
func free_at(q: Vector2) -> bool: return fits(w, q, self)

func home() -> void:
	## back to Nell, from wherever he is
	if gone: return
	w.puff("fx", "puff", p - Vector2(0, 4))
	Snd.sfx("cob_back")
	remove()
	visible = false
	w.cob = null
	if w.pl.st == "cob": w.pl.to("walk")
	w.glide()

func tick() -> void:
	sn += 1
	if inv > 0: inv -= 1
	if w.pl.st != "cob": home(); return             # she was hit, or a story scene took over
	if Ctl.just.b:
		Ctl.eat("b")
		home()
		return
	match st:
		"out":
			var k := minf(float(sn) / OUT_T, 1.0)
			p = from.lerp(goal, k)
			z = sin(k * PI) * 14.0 + (1.0 - k) * 8.0
			play("hide")
			if sn >= OUT_T:
				p = goal
				z = 0
				Snd.vary("step_boards", -4.0)
				to("walk")
		"walk": _walk()
		"pinch":
			play("pinch")
			if sn == 4: _bite()
			if sn >= 14: to("walk")
		"hide":
			play("hide")
			if kv.length() > 0.2:
				move(kv)
				kv *= 0.85
			pic.x = [0, 1, 0, -1][(sn / 2) % 4] if sn < 12 else 0
			if sn >= HIDE_T:
				inv = 40
				to("walk")
		"hole":
			var k := minf(float(sn) / way_t, 1.0)
			p = from.lerp(goal, k * k * (3.0 - 2.0 * k))
			if sn % 14 == 4: Snd.vary("step_boards", -12.0)
			if sn >= way_t:
				p = goal
				visible = true
				w.puff("fx", "puff", p)
				Snd.vary("cob_out", -6.0)
				to("walk")
				return
	if st == "walk" and w.over(p - Vector2(0, 2)) != 0: home()          # the tide came in under him
	elif st != "hole": visible = inv == 0 or (inv / 3) % 2 == 0

func _walk() -> void:
	var d := Ctl.dir()
	if d != Vector2.ZERO:
		if not ((d.x != 0 and d.x == face.x) or (d.y != 0 and d.y == face.y)): face = Vector2(d.x, 0) if d.x != 0 else Vector2(0, d.y)
		play("walk")
		var hit := move(d.normalized() * WALK)
		if hit != Vector2.ZERO and (d.x == 0 or d.y == 0): _slip(d)
		var i := int(at * float(Art.S.cob.a.walk.fps) / 60.0) % 4
		if i != foot and i % 2 == 1: Snd.vary(w.step_sound(p), -14.0)
		foot = i
	else: play("idle")
	if Ctl.just.a:
		Ctl.eat("a")
		var o := _lever()
		play("pinch")
		to("pinch")
		if o:
			sn = 5                            # the claw is used up on the lever
			o.use()
		else: Snd.sfx("cob_pinch")
		return
	var on: Actor
	for a in w.acts:
		if a is Props.Crabhole and a.mouth().has_point(p - Vector2(0, 2)): on = a
	if on != last:
		last = null
		if on: _enter(on)

func _slip(d: Vector2) -> void:                  # round a corner
	var side := Vector2(d.y, d.x).abs()
	for k in range(1, 6):
		for s: float in [-1.0, 1.0]:
			if free_at(p + d + side * s * k) and free_at(p + side * s):
				p += side * s
				return

func _enter(a: Actor) -> void:
	var en := w.find(a.e.get("to", ""))
	if en.is_empty() or not en.has("x"): return
	from = p
	goal = Props.Crabhole.spot(en)
	for b in w.acts:
		if b is Props.Crabhole and b.e.get("id", "") == a.e.to: last = b
	way_t = clampi(int(from.distance_to(goal) / 2.5), 20, 70)
	w.puff("fx", "puff", p)
	Snd.vary("cob_back", -6.0)
	visible = false
	to("hole")

func _lever() -> Actor:
	var q := p + face * 8 - Vector2(0, 2)
	var best: Actor
	var bd := 9.0
	for a in w.acts:
		if a.gone or not a.for_cob() or not a.can_use(): continue
		var b := a.box().grow(2)
		var n := q.distance_to(q.clamp(b.position, b.end))
		if n < bd: bd = n; best = a
	return best

func _bite() -> void:
	var h := Hit.new("item", 0, face, 1.5, self)     # trips, does not wound: he is no safe weapon
	var c := p + face * 9 - Vector2(0, 5)
	var seen := {}
	if w.strike(Rect2(c - Vector2(7, 7), Vector2(14, 14)), h, seen) > 0: w.stop = 2
	for a: Actor in seen:                         # and whoever is pinched trips
		if a is Foes.Foe and a.st == "hurt": a.numb = 45

func on_hit(h: Hit) -> bool:
	if inv > 0 or st in ["hide", "hole", "out"]: return false
	Snd.vary("clang")
	w.puff("fx", "clang", mid())
	kv = h.dir.normalized() * 2.0
	to("hide")
	play("hide")
	return true
