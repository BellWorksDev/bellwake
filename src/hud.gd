class_name Hud
extends Node2D
## Health (chimes, top left), the chosen item with its button (top right), left of it brass (only while it matters)
## and keys. Lives on Main.ui.

const PER_ROW := 8
const STAY := 180             # ticks the brass stays after a change

var m: Main
var calm := 99               # ticks since the last scene
var hp := -1                  # what is shown now; it runs after the real number
var brass := -1
var lost := 0                 # ticks the lost part still flashes
var lost_from := 0
var gain := 0                 # ticks the chime just filled still hops
var show_b := 0
var slide := 0.0              # 0 brass away, 1 fully in
var beat := 0
var item := ""               # the item in the slot, "" without one
var pop := 0                  # ticks the picture still hops after a change
var ask := false              # menus and shops keep the brass in view

func _init(main: Main) -> void: m = main

func _ready() -> void:
	Game.changed.connect(_changed)
	m.ticked.connect(tick)
	m.resized.connect(queue_redraw)

func reset() -> void:         # a new place or a loaded game: nothing flashes
	hp = Game.s.hp
	brass = Game.s.brass
	item = Game.hand()
	lost = 0; gain = 0; show_b = 0; pop = 0
	queue_redraw()

func _changed() -> void:
	if hp < 0: reset(); return
	if Game.s.hp < hp:
		if lost == 0: lost_from = hp
		lost = 40
		hp = Game.s.hp
	if Game.s.brass != brass: show_b = STAY
	if Game.hand() != item:
		item = Game.hand()
		pop = 8
	queue_redraw()

func low() -> bool: return Game.s.hp > 0 and Game.s.hp <= 4

func tick() -> void:
	calm = 0 if m.talk and m.talk.scene else calm + 1
	visible = m.world != null and calm > 10 and m.world.dark == 0.0        # not in scenes, nor in the moment between two
	if not visible: return
	if hp < 0: reset()
	if lost > 0: lost -= 1
	if gain > 0: gain -= 1
	if pop > 0: pop -= 1
	if hp < Game.s.hp and m.t % 4 == 0:
		hp += 1
		if hp % 4 == 0 or hp == Game.s.hp: gain = 10; Snd.sfx("chime", -6.0)
	if brass != Game.s.brass and m.t % 2 == 0:
		var d: int = Game.s.brass - brass
		brass += signi(d) * maxi(1, absi(d) / 12)
		if m.t % 4 == 0: Snd.sfx("count", -8.0)
		show_b = STAY
	if show_b > 0 and not ask: show_b -= 1
	slide = move_toward(slide, 1.0 if ask or show_b > 0 else 0.0, 0.125)
	if low() and m.hold == 0:
		beat += 1
		if beat % 60 == 1: Snd.sfx("lowhealth")
	else: beat = 0
	queue_redraw()

func _img(sheet: String, a: String, i: int, at: Vector2, c := Color.WHITE) -> void:
	draw_texture_rect_region(Art.tex(sheet), Rect2(at, Vector2(12, 12)), Art.frame(sheet, a, i), c)

func _draw() -> void:
	if hp < 0: return
	var n: int = ceili(Game.s.max / 4.0)
	for i in n:
		var at := Vector2(6 + i % PER_ROW * 12, 5 + i / PER_ROW * 12)
		var q := clampi(hp - i * 4, 0, 4)
		if low() and q > 0 and beat % 60 < 8: at.y -= 1
		if gain > 5 and i == (hp - 1) / 4: at.y -= 2
		_img("hud", "chime", q, at)
		var was := clampi(lost_from - i * 4, 0, 4)
		if lost > 0 and was > q and (lost / 5) % 2 == 0:
			draw_set_transform(Vector2.ZERO)
			_img("hud", "chime", was, at, Color(1.0, 0.45, 0.4))
	var x := float(m.view.x) - 6.0
	if item and not ask:           # a shop needs the corner
		var at := Vector2(x - 22, 4)
		var b := TalkBox.key("b")
		m.talk.box.frame(self, Rect2(at, Vector2(24, 24)), "slot")
		Art.draw(self, "icon", item, 0, at + Vector2(4, 4 - (2 if pop > 3 else 0)))
		m.talk.box.cap(self, Vector2(minf(at.x + 12 - floorf((Art.width(b) + 6) / 2.0), x + 2 - Art.width(b) - 6), 25), b)
		x -= 27.0
	if slide > 0.0:
		var t := str(brass)
		var y := roundf(lerpf(-14.0, 5.0, slide))
		var tw := Art.width(t)
		_img("hud", "brass", 0, Vector2(x - tw - 14, y))
		Art.text(self, Vector2(x - tw, y + 1), t)
	var ky := 5.0 + roundf(14.0 * slide)
	if ask: return
	if Game.here("bosskey"):
		_img("hud", "bosskey", 0, Vector2(x - 12, ky))
		x -= 16.0
	var k := Game.keys()
	if k > 0:
		var t := str(k)
		_img("hud", "key", 0, Vector2(x - Art.width(t) - 14, ky))
		Art.text(self, Vector2(x - Art.width(t), ky + 1), t)
