class_name Bellows
## The Bellows (B): a gust that flies the way she faces. It goes over pits and past things, ends at a wall, and each thing in
## its way answers once (`on_gust`).

const BREATH := 22                # ticks from one gust to the next

static func start(w: World) -> bool:
	if w.pl.st != "walk": return false
	w.pl.to("blow")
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
