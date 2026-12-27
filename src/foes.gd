class_name Foes
## The monsters. Each is a class with one trick and one weak moment; numbers in D.
## hp in clapper blows, dmg in quarter chimes, box = [hw, bh, wide, tall, shadow].

const D := {
	"brinelurk": {"hp": 3, "dmg": 2, "v": 0.55, "box": [7, 7, 9, 15, 0]},
	"murmur": {"hp": 2, "dmg": 2, "v": 0.4, "box": [5, 6, 8, 18, 12]},
	"barnaclod": {"hp": 3, "dmg": 2, "v": 0.0, "box": [8, 9, 9, 16, 0]},
	"gloomgull": {"hp": 2, "dmg": 2, "v": 0.7, "box": [6, 6, 10, 15, 12]},
	"thimble": {"hp": 2, "dmg": 2, "v": 0.45, "box": [7, 8, 8, 15, 0]},
	"burrback": {"hp": 3, "dmg": 2, "v": 0.4, "box": [8, 9, 9, 16, 0]},
	"clatterbat": {"hp": 2, "dmg": 2, "v": 0.9, "box": [7, 7, 10, 13, 12]},
	"snarefern": {"hp": 3, "dmg": 3, "v": 0.0, "box": [7, 7, 9, 18, 0]},
	"draftmoth": {"hp": 2, "dmg": 2, "v": 0.5, "box": [7, 7, 11, 14, 12]},
	"hushling": {"hp": 3, "dmg": 3, "v": 0.35, "box": [6, 7, 8, 20, 12]},
}

static func make(k: String) -> Actor:
	var f: Foe
	match k:
		"brinelurk": f = Brinelurk.new()
		"murmur": f = Murmur.new()
		"barnaclod": f = Barnaclod.new()
		"gloomgull": f = Gloomgull.new()
		"thimble": f = Thimble.new()
		"burrback": f = Burrback.new()
		"clatterbat": f = Clatterbat.new()
		"snarefern": f = Snarefern.new()
		"draftmoth": f = Draftmoth.new()
		"hushling": f = Hushling.new()
		_: return null
	f.kind = k
	return f

class Foe extends Actor:
	## Shared by all: getting hurt, dying, dropping things, touching her, waiting while off the screen.
	var kind := ""
	var d := {}
	var hp := 1
	var dmg := 2
	var v := 0.5
	var st := "roam"
	var sn := 0                   # ticks in this state
	var kv := Vector2.ZERO        # push back
	var dir := Vector2.DOWN
	var calm := 45                # does nothing harmful this long after the room woke
	var white := 0
	var numb := 0                 # stunned by a Toll
	var touch := true             # hurts by touching
	var home := Vector2.ZERO

	func weight() -> int: return 1 if z <= 0 and not fly else 0
	func setup() -> void:
		team = 2
		foe_walk = true
		d = D[kind]
		hp = int(d.hp) + int(e.get("lv", 0)) * 2
		dmg = int(d.dmg) + int(e.get("lv", 0))
		v = d.v
		var b: Array = d.box
		hw = b[0]; bh = b[1]; wide = b[2]; tall = b[3]; shade = b[4]
		home = p
		skin(kind)
		at = Game.ri(0, 30)
		sn = Game.ri(0, 20)

	# for the single foes
	func think() -> void: pass
	func guard(_h: Hit) -> bool: return false      # true = the blow glances off
	func hurt_end() -> void: to("roam")

	func to(s: String) -> void: st = s; sn = 0
	func look() -> Vector2: return w.pl.p - p
	func far() -> float: return look().length()
	func seen() -> bool: return Rect2(w.cam, w.vs).grow(-6).has_point(mid())
	func ready() -> bool:         # may it start an attack?
		return calm == 0 and seen() and w.pl.st != "dead" and w.sl == 0

	func roam(k := 1.0) -> void:
		## wanders a few steps, stands a moment, stays near its place
		if sn % 70 == 1:
			var a := (home - p).angle() if p.distance_to(home) > 48 else Game.r(-PI, PI)
			dir = Vector2.from_angle(roundf(a / (PI / 4)) * PI / 4)
		if sn % 70 < 45 and move(dir * v * k) != Vector2.ZERO: dir = -dir

	func tick() -> void:
		sn += 1
		if calm > 0: calm -= 1
		if white > 0:
			white -= 1
			if white == 0: spr.material = null
		if kv.length() > 0.2:
			move(kv)
			kv *= 0.8
		if st == "die":
			if done() and sn > 26: _end()
			return
		if st == "hurt":
			if sn >= 14: hurt_end()
		elif numb > 0:
			numb -= 1
			pic.x = [0, 1, 0, -1][(numb / 3) % 4] if numb < 24 else 0
		else: think()
		if touch and calm == 0 and st != "hurt" and numb == 0 and z < 10: bite()

	func bite(push := 3.0) -> void:
		## touching her hurts
		var o := w.pl
		if seen() and absf(o.z - z) < 10 and box().grow(1).intersects(o.box()):
			o.on_hit(Hit.new("body", dmg, _away(), push, self))
		if w.cob and seen() and box().grow(1).intersects(w.cob.box()): w.cob.on_hit(Hit.new("body", dmg, (w.cob.p - p).normalized(), push, self))

	func _away() -> Vector2: return look().normalized() if look() != Vector2.ZERO else dir

	func on_hit(h: Hit) -> bool:
		if st == "die": return false
		var c := (mid() + h.by.mid()) / 2 if h.by else mid()
		if guard(h):
			Snd.vary("clang")
			w.puff("fx", "clang", c)
			if h.by is Player and h.kind == "clapper": h.by.kv = -h.dir * 1.6
			return true
		hp -= h.dmg
		numb = 0
		pic.x = 0
		kv = h.dir.normalized() * h.push
		Snd.vary("hit_big" if h.push >= 5.0 else "hit")
		w.puff("fx", "hit", mid())
		if Game.opt.flash:
			spr.material = Art.flash_mat
			white = 5
		to("hurt")
		if Art.has_anim(sheet, "hurt"): play("hurt", spr.flip_h)
		if hp <= 0: die()
		return true

	func on_toll(from: Vector2) -> void:
		if st in ["die", "hurt"]: return
		numb = 60
		kv = (p - from).normalized() * 1.5

	func on_gust(way: Vector2) -> bool:
		## the Bellows: shoved off, out of step for a moment, not hurt
		if st in ["die", "hurt"]: return false
		numb = maxi(numb, 20)
		pic.x = 0
		kv = way * 4.0
		return true

	func die() -> void:
		to("die")
		touch = false
		team = 0                  # nothing hits it any more, `clear` counts it as beaten
		w.stale = true
		if Art.has_anim(sheet, "die"): play("die", spr.flip_h)
		Snd.sfx("enemy_die")

	func _end() -> void:
		w.puff("fx", "puff", mid())
		drop()
		remove()

	func drop() -> void:
		if e.has("drop"): Drop.give(w, e.drop, p); return
		var need: bool = Game.s.hp <= Game.s.max / 2
		var k := Game.r(0, 1)
		if k < (0.45 if need else 0.12): Drop.give(w, "chime", p)
		elif k < 0.75: Drop.give(w, "silver" if Game.r(0, 1) < 0.12 else "brass", p)

class Drop extends Actor:
	## lies about for ten seconds; taken by touching it or with the clapper. With the Magpie ribbon it flies to her from nearby
	const NEAR := 80.0
	const WORTH := {"brass": 1, "silver": 5, "gold": 20}
	var kind := "brass"
	var vz := 2.4
	var vel := Vector2.ZERO
	var age := 0
	static func give(to_w: World, k: String, at_p: Vector2) -> Drop:
		var o := Drop.new()
		o.kind = k
		o.room = to_w.room
		o.vel = Vector2.from_angle(Game.r(-PI, PI)) * 0.5
		to_w.add(o, at_p)
		return o
	func setup() -> void:
		hw = 4; bh = 6; wide = 6; tall = 11; shade = 8
		foe_walk = true
		skin("drop", kind)
	func on_hit(h: Hit) -> bool:
		if h.kind == "clapper" and age > 12: take()
		return false
	func take() -> void:
		if gone: return
		if kind == "chime": Game.heal(4); Snd.sfx("pickup")
		else: Game.found(WORTH[kind]); Snd.vary("brass")
		remove()
	func tick() -> void:
		age += 1
		if z > 0 or vz > 0:
			z = maxf(z + vz, 0)
			vz -= 0.18
			move(vel)
			if z == 0 and vz < -1.2: vz = -vz * 0.4
			elif z == 0: vz = 0
		visible = age < 480 or (age / 4) % 2 == 0
		if age > 30 and Game.worn("magpie") and room == w.room and w.pl.st != "dead" and p.distance_to(w.pl.p) < NEAR:
			p = p.move_toward(w.pl.p, minf(0.5 + (age - 30) * 0.1, 3.5))
		if age > 600: remove()
		elif age > 12 and w.pl.st != "dead" and box().grow(3).intersects(w.pl.box()): take()

class Shot extends Actor:
	## Something a foe throws. Ends at walls and at the edge of the screen. The clapper knocks it back at the foes, a Toll
	## breaks it up.
	var kind := "spit"
	var dmg := 2
	var vel := Vector2.ZERO
	var by: Actor
	var age := 0
	static func fire(from: Foe, k: String, dir: Vector2, speed: float, high := 6.0) -> Shot:
		var o := Shot.new()
		o.kind = k
		o.dmg = from.dmg
		o.by = from
		o.room = from.room
		o.vel = dir.normalized() * speed
		o.z = high
		from.w.add(o, from.p + dir.normalized() * 8)
		Snd.sfx("spit" if k == "spit" else "shoot", -2.0)
		return o
	func setup() -> void:
		team = 2
		hw = 3; bh = 5; wide = 4; tall = 8; shade = 6
		skin("shot", kind)
	func tick() -> void:
		age += 1
		p += vel
		if w.blocked(box(), self) or age > 300: burst(); return
		if not Rect2(w.cam, w.vs).grow(8).has_point(mid()) or w.sl > 0: remove(); return
		if team == 2:
			var o := w.pl
			if absf(o.z - z) < 12 and box().grow(1).intersects(o.box()) and o.on_hit(Hit.new("shot", dmg, vel, 2.5, self)): burst()
		elif w.strike(body(), Hit.new("shot", 1, vel, 3.0, self)) > 0: burst()
	func on_hit(h: Hit) -> bool:
		if team != 2 or h.kind == "shot": return false
		if h.kind != "clapper": burst(); return true
		team = 1
		age = 0
		var back := (by.p - p).normalized() if is_instance_valid(by) and not by.gone else h.dir.normalized()
		vel = (back if back.dot(h.dir) > 0.3 else h.dir.normalized()) * vel.length() * 1.6
		Snd.vary("clang")
		w.puff("fx", "clang", mid())
		return true
	func on_toll(_from: Vector2) -> void:
		if team == 2: burst()
	func on_gust(way: Vector2) -> bool:       # turned round, as by the clapper but slower
		if team != 2: return false
		team = 1
		age = 0
		var back := (by.p - p).normalized() if is_instance_valid(by) and not by.gone else way
		vel = (back if back.dot(way) > 0.3 else way) * vel.length() * 1.3
		return true
	func burst() -> void:
		if gone: return
		w.puff("fx", "puff", mid())
		remove()

class Brinelurk extends Foe:
	## Sinks into the ground, where nothing reaches it, slides up to her and springs. After the spring it lies there, tired.
	var goal := Vector2.ZERO
	func think() -> void:
		match st:
			"roam":
				play("idle", dir.x < 0)
				roam()
				if sn > 30 and ready() and far() < 88:
					Snd.sfx("alert", -4.0)
					to("sink")
			"sink":
				touch = false
				play("low")
				if sn >= 16: to("glide")
			"glide":
				play("low")
				move(look().normalized() * 0.95)
				if not seen() or far() > 150: hurt_end()
				elif sn > 20 and far() < 34 or sn > 130: to("aim")
			"aim":                    # shakes on the spot: get away now
				play("low")
				pic.x = 1 if (sn / 2) % 2 == 0 else -1
				if sn == 14: goal = _away()
				if sn >= 24:
					pic.x = 0
					touch = true
					Snd.sfx("shoot", -4.0)
					to("spring")
			"spring":
				play("idle", goal.x < 0, 1)
				move(goal * 2.1)
				z = sin(sn / 18.0 * PI) * 9.0
				if sn >= 18: z = 0; touch = false; to("tired")
			"tired":                  # the weak moment
				play("idle", goal.x < 0, 0)
				if sn >= 55: touch = true; hurt_end()
	func guard(_h: Hit) -> bool: return st in ["glide", "aim"] or (st == "sink" and sn > 8)
	func hurt_end() -> void:
		z = 0
		touch = true
		super()
	func on_gust(way: Vector2) -> bool:       # goes over it while it is in the ground
		if st in ["sink", "glide", "aim"] or not super(way): return false
		if st == "spring": z = 0; touch = false; to("tired")
		return true
	func on_toll(from: Vector2) -> void:      # the ring drives it up out of the ground
		super(from)
		if st in ["sink", "glide", "aim"]:
			pic.x = 0
			play("idle")
			to("tired")

class Murmur extends Foe:
	## A scrap of whispering dark. Drifts after her through the air, swells up, then lunges in a straight line and hangs
	## there out of breath. A Toll silences it for a good while, also in the middle of swelling.
	var goal := Vector2.ZERO
	var rest := 0                 # ticks until it may lunge again
	func setup() -> void:
		super()
		fly = true
		z = 4
	func think() -> void:
		if rest > 0: rest -= 1
		z = 4 + sin(at * 0.08) * 2.0
		match st:
			"roam":
				play("idle", dir.x < 0)
				if ready() and far() < 96:
					Snd.sfx("murmur", -4.0)
					to("drift")
				else: roam()
			"drift":                  # comes on in slow curves, so that she sees it coming
				dir = _away()
				play("idle", dir.x < 0)
				move(dir.rotated(sin(sn * 0.05) * 0.8) * v * (1.2 if far() > 40 else 0.7))
				if not seen() or far() > 140: to("roam")
				elif rest == 0 and sn > 24 and far() < 52 and ready():
					Snd.sfx("alert", -4.0)
					to("swell")
			"swell":                  # the warning; it aims early, so a step to the side is enough
				play("atk", dir.x < 0, mini(sn / 9, 2))
				pic.x = 1 if (sn / 2) % 2 == 0 else -1
				if sn == 18: goal = _away()
				if sn >= 30:
					pic.x = 0
					Snd.sfx("shoot", -4.0)
					to("lunge")
			"lunge":
				play("atk", goal.x < 0, 3)
				if move(goal * 2.4) != Vector2.ZERO or sn >= 26: to("spent")
			"spent":                  # the weak moment
				play("idle", goal.x < 0, 0)
				z = 2
				touch = false
				if sn >= 50: hurt_end()
	func hurt_end() -> void:
		touch = true
		rest = 50
		to("drift")
	func on_gust(way: Vector2) -> bool:       # light: flies further and hangs there longer
		if not super(way): return false
		on_toll(p - way)
		numb = 45
		kv = way * 5.0
		return true
	func on_toll(from: Vector2) -> void:
		if st in ["die", "hurt"]: return
		super(from)
		numb = 90
		pic.x = 0
		touch = true
		rest = 30
		play("idle", dir.x < 0, 0)
		to("drift")

class Barnaclod extends Foe:
	## Sits fast on its rock. Shut, its shell turns every blow. It has to open to spit, and stays open a while after.
	## Its own stone, knocked back, hurts it too; a Toll makes it gape.
	const SHUT := 75
	func think() -> void:
		match st:
			"roam":
				play("idle", look().x < 0)
				if sn >= SHUT and ready() and far() < 130:
					Snd.sfx("alert", -4.0)
					to("open")
			"open":                   # the warning
				dir = _away()
				play("spit", dir.x < 0)
				pic.x = 1 if (sn / 2) % 2 == 0 else -1
				if sn >= 26:
					pic.x = 0
					Shot.fire(self, "spit", dir, 1.5)
					to("agape")
			"agape":                  # the weak moment
				play("spit", dir.x < 0)
				if sn >= 60: to("roam")
	func guard(_h: Hit) -> bool: return st == "roam" and numb == 0
	func on_hit(h: Hit) -> bool:
		var r := super(h)
		kv = Vector2.ZERO         # nothing moves it
		return r
	func on_gust(_way: Vector2) -> bool: return false      # rooted
	func on_toll(_from: Vector2) -> void:
		if st in ["die", "hurt"]: return
		numb = 80
		pic.x = 0
		play("spit", dir.x < 0)
		to("agape")

class Gloomgull extends Foe:
	## Circles too high to reach. Stops in the air and screams, then dives at the place where she stood; afterwards it sits
	## on the ground and gets its breath back. A Toll brings it down.
	const HIGH := 28.0
	const DIVE := 28              # ticks from the air to the ground
	var goal := Vector2.ZERO
	var turn := 1.0
	var rest := 30
	func setup() -> void:
		super()
		fly = true
		z = HIGH
		turn = 1.0 if Game.ri(0, 1) else -1.0
	func tick() -> void:
		if numb > 0 or st == "hurt": z = maxf(z - 2.0, 0.0)
		super()
	func think() -> void:
		match st:
			"roam":
				play("idle", dir.x < 0)
				z = move_toward(z, HIGH, 0.8)
				if rest > 0: rest -= 1
				if ready() and far() < 120:      # rings round her at some distance
					var a := _away()
					dir = (a.orthogonal() * turn + a * clampf((far() - 58.0) / 30.0, -1.0, 1.0)).normalized()
					if move(dir * v * 1.3) != Vector2.ZERO: turn = -turn
					if rest == 0 and z >= HIGH and far() < 90:
						Snd.sfx("alert", -4.0)
						to("hover")
				else: roam()
			"hover":                  # the warning
				play("idle", look().x < 0)
				pic.y = -absf(sin(sn * 0.35)) * 3.0
				if sn == 20: goal = w.pl.p
				if sn >= 26:
					pic.y = 0
					dir = (goal - p) / DIVE
					Snd.sfx("flap")
					to("dive")
			"dive":
				play("dive", dir.x < 0)
				move(dir)
				z = HIGH * (1.0 - minf(sn / float(DIVE), 1.0))
				if sn >= DIVE + 6: to("low")
			"low":                    # the weak moment
				touch = false
				z = 0
				play("idle", dir.x < 0, 0)
				if sn >= 60: hurt_end()
	func hurt_end() -> void:
		touch = true
		rest = 50
		to("roam")
	func on_hit(h: Hit) -> bool:
		if z > 14 and h.kind == "clapper": return false      # out of reach
		pic.y = 0
		return super(h)
	func on_gust(way: Vector2) -> bool:       # out of the air
		if st in ["die", "hurt"]: return false
		if z == 0: return super(way)
		on_toll(p - way * 8)
		kv = way * 3.0
		return true
	func on_toll(from: Vector2) -> void:
		if st in ["die", "hurt"]: return
		super(from)
		pic.y = 0
		play("idle", dir.x < 0, 0)
		to("low")

class Thimble extends Foe:
	## Its cap turns every blow. It rattles, then runs in a straight line. Three things put it on its back, where it can be
	## hurt: a wall in its way, the third blow of a combo, or a Toll.
	const OVER := 130             # ticks on its back
	var goal := Vector2.ZERO
	var over := 0                 # ticks left on its back
	var rest := 20
	func face() -> void: play("back" if dir.y < -0.5 else "idle", dir.x < 0)
	func think() -> void:
		if rest > 0: rest -= 1
		match st:
			"roam":
				face()
				if rest == 0 and ready() and far() < 100:
					Snd.sfx("rattle", -2.0)
					to("rattle")
				else: roam()
			"rattle":                 # the warning; it aims early, so a step to the side is enough
				if sn <= 20: goal = _away()
				dir = goal
				face()
				pic.x = 1 if (sn / 2) % 2 == 0 else -1
				if sn >= 28:
					pic.x = 0
					Snd.sfx("slide", -4.0)
					to("run")
			"run":
				face()
				if move(goal * 2.1) != Vector2.ZERO:
					w.shake(3, 1)
					topple(-goal * 1.6)
				elif sn >= 44: hurt_end()
			"over":                   # the weak moment
				over -= 1
				var up := sn if sn < 14 else 0       # a small leap while it turns
				z = sin(up * PI / 14) * 9.0
				play("die", goal.x < 0, 1 if sn < 7 else 2 + (sn / 8) % 2)      # cap down, kicking
				pic.x = (1 if (over / 2) % 2 == 0 else -1) if over < 26 else 0
				if over <= 0: hurt_end()
	func topple(push: Vector2) -> void:
		Snd.vary("clang")
		w.puff("fx", "clang", mid())
		pic.x = 0
		kv = push
		touch = false
		over = OVER
		to("over")
	func hurt_end() -> void:
		if over > 0:                  # still on its back
			to("over")
			sn = 14
			return
		z = 0
		pic.x = 0
		touch = true
		rest = 40
		to("roam")
	func guard(_h: Hit) -> bool: return over == 0
	func on_hit(h: Hit) -> bool:
		if st == "die": return false
		if over == 0 and h.big:
			topple(h.dir.normalized() * 2.5)
			return true
		var r := super(h)
		if st == "hurt":
			z = 0
			play("die", goal.x < 0, 3)
		return r
	func on_toll(from: Vector2) -> void:
		if st in ["die", "hurt"] or over > 0: return
		topple((p - from).normalized() * 1.8)

class Burrback extends Foe:
	## Curls up and rolls at her, bouncing off walls. A blow does not hurt the ball but sends it off the way she faces;
	## knocked away like that it hurts the other foes in its path. After its last bounce it sits there dizzy.
	const BOUNCES := 3
	const FAST := 2.0
	var goal := Vector2.ZERO      # the way it rolls
	var turns := 0                # bounces left
	var hers := false             # she knocked it away
	var met := {}                 # foes the ball has struck
	var free := 0                 # ticks since the last wall: on open ground the ball runs out before it leaves the view
	var rest := 30
	func think() -> void:
		if rest > 0: rest -= 1
		match st:
			"roam":
				play("idle", dir.x < 0)
				if rest == 0 and ready() and far() < 92:
					Snd.sfx("burr", -2.0)
					to("curl")
				else: roam()
			"curl":                   # the warning: a ball that turns on the spot
				if sn <= 20: goal = _away()
				dir = goal
				play("roll", goal.x < 0, (sn / 4) % 4)
				pic.x = 1 if (sn / 2) % 2 == 0 else -1
				if sn >= 30:
					pic.x = 0
					turns = BOUNCES
					free = 0
					hers = false
					Snd.sfx("slide", -6.0)
					to("roll")
			"roll": _roll()
			"dizzy":                  # the weak moment
				play("idle", dir.x < 0, 0)
				pic.x = [0, 1, 0, -1][(sn / 6) % 4]
				if sn >= 75: hurt_end()
	func _roll() -> void:
		play("roll", goal.x < 0, (sn / 3) % 4)
		var on := goal * (FAST * 1.5 if hers else FAST)
		if hers: _bowl()
		if st != "roll": return
		var hit := move(on)
		if hit != Vector2.ZERO:
			Snd.vary("bump", -4.0)
			w.puff("fx", "clang", mid())
			if hers or turns <= 0: stun(-goal); return
			turns -= 1
			free = 0
			if hit.x != 0: goal.x = -goal.x
			if hit.y != 0: goal.y = -goal.y
			dir = goal
		free += 1
		if sn >= 170 or free >= 70 or (hers and sn >= 60): stun(Vector2.ZERO)
	func _bowl() -> void:             # ninepins
		for a in w.acts.duplicate():
			if a is Foe and a != self and a.st != "die" and not met.has(a) and a.z < 14 and a.box().grow(2).intersects(box()):
				met[a] = true
				a.on_hit(Hit.new("shot", 2, goal, 4.0, self))
	func stun(push: Vector2) -> void:
		pic.x = 0
		kv = push * 1.2
		touch = false
		hers = false
		to("dizzy")
	func hurt_end() -> void:
		pic.x = 0
		touch = true
		hers = false
		rest = 45
		to("roam")
	func on_hit(h: Hit) -> bool:
		if st in ["curl", "roll"]:
			if hers and sn < 8: return false
			Snd.vary("bump")
			w.puff("fx", "clang", mid())
			pic.x = 0
			goal = h.dir.normalized() if h.dir != Vector2.ZERO else -goal
			dir = goal
			hers = true
			free = 0
			met = {}
			touch = false
			to("roll")
			return true
		return super(h)
	func on_gust(way: Vector2) -> bool:       # rolled up it is sent off, else shoved
		return on_hit(Hit.new("gust", 0, way, 0.0, w.pl)) if st in ["curl", "roll"] else super(way)
	func on_toll(_from: Vector2) -> void:
		if st in ["die", "hurt"]: return
		stun(Vector2.ZERO)            # it uncurls

class Clatterbat extends Foe:
	## Flits about within reach but slips out of the way of every blow. Then it clatters its wings on the spot and swoops
	## low through the place where she stood: that is when it can be struck, and while it catches its breath behind her.
	## A Toll brings it down.
	const HIGH := 16.0
	const SWOOP := 40             # ticks of the swoop, lowest in the middle
	var goal := Vector2.ZERO
	var rest := 40
	var slip := Vector2.ZERO
	func setup() -> void:
		super()
		fly = true
		z = HIGH
	func tick() -> void:
		if numb > 0 or st == "hurt": z = maxf(z - 1.5, 0.0)
		super()
	func think() -> void:
		match st:
			"roam":
				touch = true
				play("idle", dir.x < 0)
				z = move_toward(z, HIGH + sin(m_t() * 0.2) * 2.0, 0.8)
				if rest > 0: rest -= 1
				if ready() and far() < 110:      # zigzags round her
					if sn % 22 == 1:
						var a := _away()
						if far() < 40: a = -a
						dir = a.rotated(Game.r(0.5, 1.2) * (1.0 if (sn / 22) % 2 == 0 else -1.0))
					if move(dir * v) != Vector2.ZERO: dir = -dir
					if rest == 0 and far() < 84: to("clatter")
				else: roam()
			"slip":                   # out of the way of a blow
				play("idle", slip.x < 0, (sn / 2) % 4)
				z = move_toward(z, HIGH + 4.0, 1.0)
				move(slip * lerpf(3.0, 0.6, sn / 14.0))
				if sn >= 14:
					rest = mini(rest, 16)    # it has had its fun, the swoop comes soon
					to("roam")
			"clatter":                # the warning: it shakes on the spot
				play("idle", look().x < 0, (sn / 2) % 4)
				z = move_toward(z, HIGH + 4.0, 0.5)
				pic.x = 1 if (sn / 2) % 2 == 0 else -1
				if sn % 7 == 1: Snd.vary("clatter", -2.0)
				if sn <= 20: goal = _away()
				if sn >= 28:
					pic.x = 0
					dir = goal * clampf(far() * 2.0, 70.0, 130.0) / SWOOP     # she is about in the middle of its way
					Snd.sfx("flap")
					to("swoop")
			"swoop":
				play("idle", dir.x < 0, 0 if sn > 6 else 1)
				z = (HIGH + 4.0) * pow(absf(1.0 - 2.0 * sn / SWOOP), 1.5) if sn * 2 < SWOOP else 0.0
				var hit := move(dir)
				if sn >= SWOOP or hit != Vector2.ZERO: to("low")
			"low":                    # out of breath
				touch = false
				z = 2.0 + 2.0 * absf(sin(sn * 0.25))
				play("idle", dir.x < 0, (sn / 8) % 4)
				if sn >= 40: hurt_end()
	func m_t() -> int: return sn + int(home.x)
	func hurt_end() -> void:
		touch = true
		rest = 60
		to("roam")
	func on_hit(h: Hit) -> bool:
		if h.kind == "clapper" and st in ["roam", "slip", "clatter"] and numb == 0:
			if st == "slip": return false
			var side := h.dir.orthogonal() if h.dir != Vector2.ZERO else dir.orthogonal()
			if side.dot(p - w.pl.p) < 0: side = -side
			slip = (h.dir * 0.8 + side).normalized()
			pic.x = 0
			Snd.vary("flap", -4.0)
			to("slip")
			return false
		return super(h)
	func on_gust(way: Vector2) -> bool:       # out of the air
		if st in ["die", "hurt"]: return false
		if st == "low": return super(way)
		on_toll(p - way * 8)
		kv = way * 3.0
		return true
	func on_toll(from: Vector2) -> void:
		if st in ["die", "hurt"]: return
		pic.x = 0
		kv = (p - from).normalized() * 1.5
		to("low")
		sn = -20                  # longer than after a swoop

class Snarefern extends Foe:
	## Rooted. It ducks from every blow. When she comes close it trembles and snaps; a step back, and it has bitten the air
	## and is stuck with its jaws shut: then it can be struck. A Toll makes it snap at once.
	const REACH := 28.0
	const HEAD := 14              # rows of the picture that are the head
	var goal := Vector2.RIGHT
	var rest := 0
	var duck := 0
	func think() -> void:
		if rest > 0: rest -= 1
		if duck > 0: duck -= 1
		match st:
			"roam":
				_stand()
				if rest == 0 and duck == 0 and ready() and far() < 36: to("tremble")
			"tremble":                # the warning
				_stand()
				pic.x = 1 if (sn / 2) % 2 == 0 else -1
				if sn <= 20: goal = _away()
				if sn >= 24: _snap()
			"snap":
				pic = goal * [4.0, 9.0, 12.0, 12.0, 10.0, 8.0][mini(sn / 2, 5)]
				play("bite", goal.x < 0, 0 if sn < 7 else 1)
				if sn == 4 and _bitten():
					rest = 50
					to("chew")
				elif sn >= 12: to("stuck")
			"chew":                   # it had its bite: no opening this time
				pic = pic.move_toward(Vector2.ZERO, 1.0)
				play("idle", goal.x < 0)
				if sn >= 20: hurt_end()
			"stuck":
				touch = false
				play("bite", goal.x < 0, 1)
				pic = goal * 12.0 + Vector2([0, 1, 0, -1][(sn / 3) % 4] if sn > 30 else 0, 5)
				if sn >= 50: hurt_end()
	func _stand() -> void:
		if duck > 0: play("hurt", look().x < 0, 0)      # pressed flat to the ground
		else: play("idle", look().x < 0)
	func show_now() -> void:
		## the head reaches out, the leaves and the root stay
		super()
		if st in ["snap", "stuck", "chew"]: spr.region_rect.size.y = HEAD
		queue_redraw()
	func _draw() -> void:
		super()
		if not st in ["snap", "stuck", "chew"]: return
		var r := Art.frame(sheet, "idle", 0)
		draw_texture_rect_region(Art.tex(sheet), Rect2(-12, -24 + HEAD, 24, 24 - HEAD), Rect2(r.position + Vector2(0, HEAD), Vector2(24, 24 - HEAD)))
		var a := Vector2(0, -7)
		var b := pic.round() + Vector2(0, -24 + HEAD - 2)
		var n := int(a.distance_to(b)) + 1
		for k in 2:               # the neck, dark round it
			for i in n + 1:
				var q := a.lerp(b, float(i) / n).round()
				if k == 0: draw_rect(Rect2(q - Vector2(2, 2), Vector2(4, 4)), Color("103028"))
				else: draw_rect(Rect2(q - Vector2.ONE, Vector2(2, 2)), Color("388050"))
	func _snap() -> void:
		Snd.sfx("snap")
		to("snap")
	func _bitten() -> bool:
		## the jaws reach her, or iron Cob, who only makes it bite in vain
		if w.cob and _in_reach(w.cob.p): w.cob.on_hit(Hit.new("body", dmg, goal, 4.0, self))
		return _in_reach(w.pl.p) and w.pl.z < 10 and w.pl.on_hit(Hit.new("body", dmg, goal, 4.0, self))
	func _in_reach(q: Vector2) -> bool:
		return (q - p).dot(goal) > 0 and p.distance_to(q) <= REACH and absf((q - p).cross(goal)) < 12
	func hurt_end() -> void:
		touch = true
		pic = Vector2.ZERO
		rest = maxi(rest, 30)
		to("roam")
	func on_hit(h: Hit) -> bool:
		if st in ["roam", "tremble", "snap", "chew"]:
			duck = 14
			Snd.vary("straw", -6.0)
			return false
		var got := super(h)
		kv = Vector2.ZERO         # it has roots
		pic = Vector2.ZERO
		return got
	func on_gust(_way: Vector2) -> bool: return false      # rooted
	func on_toll(_from: Vector2) -> void:
		if st in ["die", "hurt", "stuck", "snap"]: return
		goal = _away()
		_snap()
		sn = 5                    # bites wildly, past her

class Draftmoth extends Foe:
	## Keeps its distance in the air; a blow only wafts it away. It fans up a gust that pushes her, into whatever lies behind
	## her, and then sinks to the ground, tired: there it can be struck. A Toll brings it down at once.
	const HIGH := 15.0
	var goal := Vector2.RIGHT
	var rest := 50
	func setup() -> void:
		super()
		fly = true
		z = HIGH
	func tick() -> void:
		if numb > 0 or st == "hurt": z = maxf(z - 1.5, 0.0)
		super()
	func think() -> void:
		if rest > 0: rest -= 1
		match st:
			"roam":
				touch = true
				play("idle", look().x < 0)
				z = move_toward(z, HIGH + sin((sn + home.x) * 0.12) * 2.5, 0.6)
				if ready() and far() < 130:
					var a := _away()
					var side := a.orthogonal() * (1.0 if (sn / 80) % 2 == 0 else -1.0)
					var k := -1.4 if far() < 52 else (1.0 if far() > 84 else 0.0)
					move((a * k + side * 0.8) * v)
					if rest == 0 and far() < 100: to("fan")
				else: roam()
			"fan":                    # the warning: it stands in the air and beats faster and faster
				play("idle", look().x < 0, [0, 1, 0, 2][(sn * (1 + sn / 10) / 4) % 4])
				z = move_toward(z, HIGH + 3.0, 0.5)
				if sn <= 20: goal = _away()
				if sn >= 28:
					Snd.sfx("wind_gust", -2.0)
					to("gust")
			"gust":
				play("idle", goal.x < 0, [0, 1, 0, 2][(sn / 2) % 4])
				move(-goal * 0.3)
				_blow()
				queue_redraw()
				if sn >= 40:
					to("tired")
					queue_redraw()
			"tired":
				touch = sn < 0
				z = move_toward(z, 1.0 + absf(sin(sn * 0.15)) * 1.5, 1.2)
				play("idle", goal.x < 0, [0, 1, 0, 2][(sn / 10) % 4])
				if sn >= 55: hurt_end()
	func _blow() -> void:
		var o := w.pl
		var l := (o.p - p).dot(goal)
		if l < 0 or l > 120 or absf((o.p - p).cross(goal)) > 22: return
		if o.busy() or o.st == "held" or o.z > 0: return
		o.move(goal * 1.5 * minf(1.0, sn / 6.0))
	func _draw() -> void:
		super()
		if st != "gust": return
		for i in 9:               # streaks of wind along its way
			var l := fmod(sn * 4.0 + i * 37.0, 120.0)
			var q := (goal * (10.0 + l) + goal.orthogonal() * ((i * 11) % 40 - 20.0) - Vector2(0, 6)).round()
			var c := Color(0.95, 0.97, 1.0, 0.75 if l < 80 else 0.4)
			for n in 7: draw_rect(Rect2((q + goal * n).round(), Vector2.ONE), c)
	func hurt_end() -> void:
		touch = true
		rest = 70
		to("roam")
	func on_hit(h: Hit) -> bool:
		if st in ["roam", "fan", "gust"] and numb == 0:
			kv = h.dir.normalized() * 3.0
			Snd.vary("flap", -8.0)
			if st == "gust": queue_redraw()
			return false
		return super(h)
	func on_gust(way: Vector2) -> bool:       # out of the air
		if st in ["die", "hurt"]: return false
		if st == "tired": return super(way)
		on_toll(p - way * 8)
		kv = way * 3.0
		return true
	func on_toll(from: Vector2) -> void:
		if st in ["die", "hurt"]: return
		kv = (p - from).normalized() * 1.5
		to("tired")
		sn = -20
		queue_redraw()

class Hushling extends Foe:
	## Thin as breath: blows go through it, and it does no harm. To reach for her it has to become solid, and stays so for a
	## moment after: then it can be struck. A Toll makes it solid too.
	const THIN := 0.45
	var goal := Vector2.RIGHT
	var rest := 40
	func setup() -> void:
		super()
		fly = true
		touch = false
		spr.modulate.a = THIN
	func solid_now() -> bool: return st in ["reach", "after", "hurt", "die"] or (st == "breath" and sn >= 12)
	func think() -> void:
		if rest > 0: rest -= 1
		z = 2.0 + sin((sn + home.x) * 0.08) * 1.5
		match st:
			"roam":
				touch = false
				play("idle", look().x < 0)
				spr.modulate.a = move_toward(spr.modulate.a, THIN, 0.03)
				if ready() and far() < 110:
					if far() > 26: move(_away() * v)
					if rest == 0 and far() < 56:
						Snd.sfx("breath")
						to("breath")
				else: roam()
			"breath":                 # the warning: it draws breath and gets solid
				play("idle", look().x < 0, 0)
				spr.modulate.a = minf(THIN + sn / 24.0, 1.0)
				if sn <= 20: goal = _away()
				pic = -goal * minf(sn / 8.0, 3.0)
				if sn >= 28:
					pic = Vector2.ZERO
					to("reach")
			"reach":
				touch = true
				play("idle", goal.x < 0, (sn / 3) % 4)
				if move(goal * 2.4 * (1.0 - sn / 40.0)) != Vector2.ZERO or sn >= 30: to("after")
			"after":
				touch = false
				play("idle", goal.x < 0, (sn / 10) % 4)
				if sn >= 45: hurt_end()
	func hurt_end() -> void:
		touch = false
		rest = 70
		pic = Vector2.ZERO
		to("roam")
	func on_hit(h: Hit) -> bool:
		if not solid_now():
			if h.kind == "clapper": spr.modulate.a = 0.2     # it closes again behind the clapper
			return false
		spr.modulate.a = 1.0
		return super(h)
	func on_gust(way: Vector2) -> bool:       # out of the air
		if st in ["die", "hurt"]: return false
		if st == "after": return super(way)
		on_toll(p - way * 8)
		kv = way * 3.0
		return true
	func on_toll(from: Vector2) -> void:
		if st in ["die", "hurt"]: return
		pic = Vector2.ZERO
		spr.modulate.a = 1.0
		kv = (p - from).normalized() * 1.5
		to("after")
		sn = -30
