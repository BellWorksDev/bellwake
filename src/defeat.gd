class_name Defeat
extends Node2D
## What happens when her last heart is gone: everything stops, the place turns dark around her, she sinks down, a few words and
## one button; then she stands up close by, with all her hearts. Nothing she found or solved is lost. Lives on Main.ui.

const DIM := [0.0, 0.3, 0.55, 0.75, 0.88]        # the dark comes in steps, as on the old machines
const BIG := "The bell goes quiet"
const EAT := 24                                   # ticks after the words before A counts: she was hitting it just now

var m: Main
var on := false
var n := 0                    # ticks since the words came up; -1 = not yet
var line := ""
var low := false              # the words below her instead of above
var k := 0                    # ticks since she fell

func _init(main: Main) -> void:
	m = main
	visible = false

func begin() -> void:
	if on: return
	on = true
	var w := m.world
	var spot := w.back()
	line = "Back to where you came in" if spot == w.came else "Back to just before the fight"
	Game.s.deaths += 1
	m.changing = true
	m.hold += 1
	low = w.pl.p.y - w.cam.y < m.view.y * 0.5
	n = -1
	k = 0
	Snd.music("", 0.2)
	w.pl.visible = true
	w.pl.spr.visible = true
	w.pl.z_index = 25
	while k < 70:
		await m.ticked
		k += 1
		w.dark = DIM[clampi((k - 14) / 7, 0, DIM.size() - 1)]
		w.veil.queue_redraw()
		if k == 14: Snd.jingle("j_gameover")
		if k == 34:
			w.pl.play("dead", false, 1)
			Snd.sfx("land", -6.0)
	visible = true
	n = 0
	while true:
		queue_redraw()
		await m.ticked
		n += 1
		if n > EAT and (Ctl.just.get("a", false) or Ctl.just.get("start", false)): break
	Ctl.eat("a")
	Ctl.eat("start")
	Snd.sfx("menu_ok")
	await m.fade(1.0, 12)
	visible = false
	Snd.hush()
	var face := w.came_face if spot == w.came else Vector2.UP
	Game.s.hp = Game.s.max
	m.start_map(w.map.id, "", spot, face)
	m.world.pl.inv = 60
	m.world.pl.pose("idle")
	Snd.sfx("chime", -6.0)
	await m.fade(0.0, 16)
	m.hold -= 1
	m.changing = false
	on = false

func _draw() -> void:
	var v := Vector2(m.view)
	var a := minf(float(n / 4) / 4.0, 1.0)
	var gold := Color(0.96, 0.8, 0.42, a)
	var sh := Color(0.09, 0.08, 0.17, a)
	var y := floorf(v.y * (0.62 if low else 0.07))
	draw_set_transform(Vector2(floorf(v.x / 2) - Art.width(BIG), y), 0, Vector2(2, 2))
	Art.text(self, Vector2.ZERO, BIG, gold, sh)
	draw_set_transform(Vector2.ZERO)
	Art.text(self, Vector2(floorf((v.x - Art.width(line)) / 2), y + 25), line, Color(1, 1, 1, a), sh)
	if n <= EAT: return
	var b := TalkBox.key("a")
	var x := floorf((v.x - Art.width(b) - 11 - Art.width("Go on")) / 2)
	m.talk.box.cap(self, Vector2(x, y + 40 + (1 if n / 24 % 2 else 0)), b)
	Art.text(self, Vector2(x + Art.width(b) + 11, y + 40), "Go on")
