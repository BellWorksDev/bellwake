class_name Bot
extends Node
## Plays the real game by script. Extend it, write `play()`. Run: python tools/g.py -- test NAME [args]

var m: Main
var bad := 0
var n := 0
var w: World:
	get: return m.world
var pl: Player:
	get: return m.world.pl

func _ready() -> void:
	m = get_parent()
	Ctl.script_on = true
	Game.slot = 9
	Game.s.gear.append("clapper")
	Game.rng.seed = 7
	m.speed = 10
	await get_tree().process_frame
	await play()
	ok(Talk.unbuilt.is_empty(), "every step met is built %s" % [Talk.unbuilt])
	print("%d checks, bad %d, %d ticks" % [n, bad, m.t])
	get_tree().quit(1 if bad else 0)

func play() -> void: pass

func fresh() -> void:
	## a new game, but with the clapper: most tests need it
	Game.fresh(9)
	Game.s.gear.append("clapper")

func ok(c: bool, what: String) -> void:
	n += 1
	if not c: bad += 1
	print("ok   " if c else "BAD  ", what)

func wait(k := 1) -> void:
	for i in k: await m.ticked

func until(f: Callable, most := 600) -> bool:
	for i in most:
		if f.call(): return true
		await m.ticked
	return false

func press(a: String, k := 2) -> void:
	Ctl.scr[a] = true
	await wait(k)
	Ctl.scr[a] = false
	await wait(1)

func walk(d: String, k: int) -> void: await press(d, k)

func shot(path: String) -> void:
	## the finished picture as the player sees it; a run with --headless draws nothing, so it goes on without a picture
	if DisplayServer.get_name() == "headless": print("  no picture (headless): " + path.get_file()); return
	var s := m.speed
	m.speed = 0
	for i in 3: await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path)
	m.speed = s

func open(c: Vector2i) -> bool:
	var q := Vector2(c * 16) + Vector2(8, 12)
	return not w.blocked(pl.box(q), pl) and w.over(q - Vector2(0, 3)) == 0

func way(c: Vector2i) -> Dictionary:
	## the way over free cells from where she stands to c: each cell's next one; empty if there is none
	var a := Vector2i((pl.p - Vector2(0, 4)) / 16)
	var from := {c: c}
	var q: Array[Vector2i] = [c]
	var i := 0
	while i < q.size() and not from.has(a):
		var x := q[i]
		i += 1
		for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var y := x + d
			if not from.has(y) and w.grid.inside(y.x, y.y) and (y == a or open(y)):
				from[y] = x
				q.append(y)
	return from if from.has(a) else {}

func goto(c: Vector2i, most := 1500) -> bool:
	## finds a way and walks it with the pad
	var a := Vector2i((pl.p - Vector2(0, 4)) / 16)
	var from := way(c)
	if not from: return false
	while true:
		var to := Vector2(a * 16) + Vector2(8, 12)
		while (pl.p - to).abs() > Vector2(1.5, 1.5) or absf(pl.p.x - to.x) > 1.5 or absf(pl.p.y - to.y) > 1.5:
			most -= 1
			if most < 0: _stop(); return false
			Ctl.scr.left = pl.p.x > to.x + 1.0
			Ctl.scr.right = pl.p.x < to.x - 1.0
			Ctl.scr.up = pl.p.y > to.y + 1.0
			Ctl.scr.down = pl.p.y < to.y - 1.0
			await m.ticked
		if a == c: break
		a = from[a]
	_stop()
	await m.ticked
	return true

func _stop() -> void:
	for k: String in ["left", "right", "up", "down"]: Ctl.scr[k] = false
