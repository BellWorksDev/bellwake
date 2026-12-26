class_name MapView
extends Node2D
## The map of the place she is in, on `select`. Drawn from the real rooms, a few pixels a cell, on old paper: rooms she has been in; with
## the founder's plan all the others too, paler; with the bell needle every chest still shut and the boss. The world stands still
## meanwhile. Lives on Main.ui.

const INK := Color(0.30, 0.20, 0.16)
const FAINT := Color(0.62, 0.49, 0.36)
const FLOOR := Color(1.0, 0.96, 0.82)
const PATH := Color(0.90, 0.76, 0.53)
const OVER := [FLOOR, Color(0.55, 0.74, 0.83), Color(0.45, 0.36, 0.36), Color(0.88, 0.47, 0.28)]      # land, water, pit, lava
const PATHS := ["dirt", "cobble", "planks", "planksv"]
const PALE := Color(0.86, 0.75, 0.56)                # floor of a room known only from the plan
const BACK := Color(0.10, 0.09, 0.18)
const PANEL := 62.0                                  # width of the column on the right
const TOP := 17.0                                    # height of the line with the name, and of the one with the button
const IN := [1.0, 0.6, 0.3, 0.1, 0.0]                # it is pushed up from below in steps
const FINDS := ["founders_plan", "bell_needle", "bosskey"]

var m: Main
var on := false
var n := 0                    # ticks since it began to open, or to close
var off := false              # closing
var k := 2                    # pixels a cell
var base: ImageTexture        # all rooms that are shown
var cur: ImageTexture         # only the floor of the one she is in: it glows
var marks: Array = []         # [name on the sheet hud, cell]
var finds: Array = []         # what there is to find in this place at all

func _init(main: Main) -> void:
	m = main
	visible = false

func _ready() -> void:
	m.ticked.connect(tick)
	m.resized.connect(_fit)

func can_open() -> bool:
	return not on and m.world != null and m.hold == 0 and not m.changing and not m.talk.busy and not m.defeat.on and Game.s.hp > 0

func shown(r: Maps.Room) -> int:
	## 0 not at all, 1 only from the plan, 2 she has been there
	if Game.s.seen.has(m.world.map.id + "/" + r.name): return 2
	return 1 if Game.here("founders_plan") else 0

func tick() -> void:
	if not on:
		if Ctl.just.get("select", false) and can_open(): open()
		return
	n += 1
	if off:
		if n >= IN.size():
			on = false
			visible = false
			m.hold -= 1
	elif n >= IN.size():
		for a: String in ["select", "b", "a", "start"]:
			if Ctl.just.get(a, false):
				for c: String in ["select", "b", "a", "start"]: Ctl.eat(c)
				off = true
				n = 0
				Snd.sfx("menu_back")
				break
	queue_redraw()

func open() -> void:
	on = true; off = false
	n = 0
	m.hold += 1
	Ctl.eat("select")
	Snd.sfx("menu_open", -6.0)
	_look()
	_fit()
	visible = true
	queue_redraw()

func _look() -> void:
	## what there is to mark
	marks = []; finds = []
	var w := m.world
	for r in w.map.rooms:
		var s := shown(r)
		for e: Dictionary in r.ents:
			var id := w.key(e)
			var c := Vector2(e.x, e.y)
			match e.k:
				"chest":
					var got := Props.find(e)
					if got[1] in FINDS or got[0] == "key": finds.append(got[1])
					if Game.here("bell_needle") and not Game.s.mem.has(id) and not Props.has(got): marks.append(["mark_chest", c + Vector2(0.5, 0.0)])
				"boss":
					if Game.here("bell_needle") and not e.has("mini") and Game.when(e.get("if", "")): marks.append(["mark_boss", c])
				"lock":
					if s == 2 and not Game.s.mem.has(id): marks.append(["mark_door", c + Vector2(0.5, 0.0)])

func _area() -> Rect2:
	var v := Vector2(m.view)
	return Rect2(4, TOP, v.x - 10 - PANEL, v.y - TOP * 2)

func _fit() -> void:
	## as large as whole pixels a cell allow
	if not on: return
	var g := m.world.map.grid
	var a := _area().size - Vector2(8, 6)
	k = clampi(int(minf(a.x / g.w, a.y / g.h)), 1, 6)
	base = _paint(false)
	cur = _paint(true)
	queue_redraw()

func _paint(only: bool) -> ImageTexture:
	## one pixel of room all round for the ink of the outer walls
	var g := m.world.map.grid
	var im := Image.create_empty(g.w * k + 2, g.h * k + 2, false, Image.FORMAT_RGBA8)
	for r in m.world.map.rooms:
		var s := shown(r)
		if s == 0 or (only and r != m.world.room): continue
		for y in range(r.rect.position.y, r.rect.end.y):
			for x in range(r.rect.position.x, r.rect.end.x):
				if g.wall(x, y): continue
				var at := Vector2i(x * k + 1, y * k + 1)
				var c := Color.WHITE
				if not only:
					var gr: int = g.g[y * g.w + x]
					c = OVER[Grid.over_kind[gr]]
					if c == FLOOR and Grid.GN[gr] in PATHS: c = PATH
					if s == 1: c = PALE
				im.fill_rect(Rect2i(at, Vector2i(k, k)), c)
				if only: continue
				var ink := INK if s == 2 else FAINT
				if g.wall(x, y - 1): im.fill_rect(Rect2i(at.x - 1, at.y - 1, k + 2, 1), ink)
				if g.wall(x, y + 1): im.fill_rect(Rect2i(at.x - 1, at.y + k, k + 2, 1), ink)
				if g.wall(x - 1, y): im.fill_rect(Rect2i(at.x - 1, at.y, 1, k), ink)
				if g.wall(x + 1, y): im.fill_rect(Rect2i(at.x + k, at.y, 1, k), ink)
	return ImageTexture.create_from_image(im)

func _mark(a: String, at: Vector2) -> void:
	draw_texture_rect_region(Art.tex("hud"), Rect2(at.round() - Vector2(6, 6), Vector2(12, 12)), Art.frame_t("hud", a, m.t / 60.0))

func _draw() -> void:
	if not on or base == null: return
	var v := Vector2(m.view)
	var s: float = IN[clampi(IN.size() - 1 - n if off else n, 0, IN.size() - 1)]
	draw_rect(Rect2(Vector2.ZERO, v), Color(BACK, 1.0 - s))
	draw_set_transform(Vector2(0, roundf(v.y * s)))
	var box: TalkBox = m.talk.box
	var w := m.world
	Art.text(self, Vector2(8, 3), str(w.room.o.get("title", w.map.o.get("title", ""))), TalkBox.HI)
	var a := _area()
	box.frame(self, a, "paper")
	var size := Vector2(base.get_size())
	var o := (a.position + (a.size - size) / 2.0).round()
	draw_texture(base, o)
	draw_texture(cur, o, Color(1.0, 0.72, 0.2, 0.55 if m.t % 40 < 26 else 0.25))
	o += Vector2.ONE
	for q: Array in marks: _mark(q[0], o + (q[1] + Vector2(0.5, 0.5)) * k)
	_mark("mark_nell", o + w.pl.p / Grid.T * k - Vector2(0, 2))
	_side(Vector2(v.x - PANEL - 2, TOP), box)
	var t := TalkBox.key("select")
	var tw := Art.width("Close")
	Art.text(self, Vector2(v.x - 8 - tw, v.y - 14), "Close")
	box.cap(self, Vector2(v.x - 8 - tw - 5 - Art.width(t) - 6, v.y - 14), t)

func _side(at: Vector2, box: TalkBox) -> void:
	## what she has found here, an empty slot for what is still to be found; below it what the marks mean
	var y := at.y
	if finds.size():
		var i := 0
		for id: String in FINDS + ["key"]:
			if not id in finds: continue
			var p := Vector2(at.x + 2 + i % 2 * 28, y + i / 2 * 28)
			box.frame(self, Rect2(p, Vector2(26, 26)), "slot")
			if id == "key":
				if Game.keys() > 0:
					Art.draw(self, "icon", "key", 0, p + Vector2(3, 5))
					Art.text(self, p + Vector2(23 - Art.width(str(Game.keys())), 14), str(Game.keys()))
			elif Game.here(id): Art.draw(self, "icon", id, 0, p + Vector2(5, 5))
			i += 1
		y += (i + 1) / 2 * 28 + 4
	var l := [["mark_nell", "Nell"]]
	for q: Array in [["mark_door", "Locked"], ["mark_chest", "Chest"], ["mark_boss", "Danger"]]:
		if marks.any(func(z: Array) -> bool: return z[0] == q[0]): l.append(q)
	for q: Array in l:
		_mark(q[0], Vector2(at.x + 8, y + 6))
		Art.text(self, Vector2(at.x + 18, y + 1), q[1])
		y += 13
