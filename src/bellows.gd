class_name Bellows
## The Bellows (B): a gust that flies the way she faces. It goes over pits and past things, ends at a wall, and each thing in
## its way answers once (`on_gust`). At the edge of a gap with a landing behind it, the blow goes into the ground instead and
## the kick throws her across (`leap`).

const BREATH := 22                # ticks from one gust to the next
const NEAR := 10                  # the gap must begin this close to her feet
const SPAN := 36                  # the widest gap: two cells ...
const STORM := 68                 # ... and four with the Storm Bellows
const NUDGE := 7                  # how far a landing may lie to the side
const FLY := 2.4                  # pixels a tick in the air

static func start(w: World) -> bool:
	if w.pl.st != "walk": return false
	var to := leap(w.pl)
	if to == Vector2.INF: w.pl.to("blow")
	else: w.pl.kick(to)
	return true

static func leap(pl: Player) -> Vector2:
	## where the kick would set her down, or INF: no gap at her feet, no landing in reach, or something in the way
	var d := pl.face
	var up := Vector2(0, 3)               # the floor is tested a little above her feet
	var edge := 1
	while pl.w.over(pl.p + d * edge - up) == 0:
		edge += 1
		if edge > NEAR: return Vector2.INF
	var span := STORM if Game.gear("storm_bellows") else SPAN
	var side := Vector2(d.y, d.x).abs()
	for far in range(edge + 1, edge + span + 1):
		if pl.w.over(pl.p + d * far - up) != 0: continue
		for k in NUDGE * 2 + 1:
			var off := (k + 1) / 2 * (1 if k % 2 else -1)         # 0, 1, -1, 2, -2 ...
			var q := pl.p + d * far + side * off
			if not pl.lands(q) or not pl.w.bounds.has_point(q): continue
			for more in 8:                    # a little in from the rim, where there is room
				if pl.lands(q + d): q += d
			return q if clear(pl, q) else Vector2.INF
	return Vector2.INF

static func clear(pl: Player, q: Vector2) -> bool:
	var n := ceili(pl.p.distance_to(q) / 2)
	for i in range(1, n + 1):
		if not pl.free_at(pl.p.lerp(q, float(i) / n)): return false
	return true

static func gust(pl: Player) -> void:
	var g := Gust.new()
	g.d = pl.face
	g.by = pl
	g.room = pl.room
	pl.w.add(g, pl.p + pl.face * 6)
	Snd.vary("bellows")

class Gust extends Actor:
	const AGE := 24
	const FAST := 4.2             # pixels a tick at first ...
	const SLOW := 1.6             # ... and at the end: 70 px in all
	var d := Vector2.DOWN
	var by: Actor
	var age := 0
	var seen := {}
	func setup() -> void:
		hw = 0; bh = 0; wide = 0; tall = 0
		skin("gust")
		z = 6.0
		z_index = 1
	func tick() -> void:
		age += 1
		var v := lerpf(FAST, SLOW, (age - 1.0) / (AGE - 1))
		var c := p - Vector2(0, 6)
		var half := Vector2(v * 0.5 + 5, 10) if d.x != 0 else Vector2(10, v * 0.5 + 5)
		w.blow(Rect2(c - half, half * 2), d, by, seen)
		p += d * v
		play("idle", d.x < 0, mini(age * 8 / AGE, 7))
		var x := floori(p.x / World.T)
		var y := floori((p.y - 3) / World.T)
		if age >= AGE or w.sl > 0 or w.grid.wall(x, y): remove()
