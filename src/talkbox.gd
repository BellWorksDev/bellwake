class_name TalkBox
extends Node2D
## The box people talk in: up to 3 lines, name plate, portrait on its edge, choices. src/talk.gd decides what is said.

const W := 228.0
const H := 48.0
const ROOM := 208.0           # width of a line
const LH := 12.0
const SPEED := [0.4, 0.9, 99.0]        # letters per tick, by Game.opt.text
const PAUSE := {".": 9, "!": 9, "?": 9, "…": 12, ",": 4, ";": 4, ":": 4, "—": 6}
const INK := Color.WHITE
const HI := Color(1.0, 0.83, 0.35)
const PADN := {JOY_BUTTON_A: "A", JOY_BUTTON_B: "B", JOY_BUTTON_X: "X", JOY_BUTTON_Y: "Y", JOY_BUTTON_LEFT_SHOULDER: "LB",
	JOY_BUTTON_RIGHT_SHOULDER: "RB", JOY_BUTTON_START: "Start", JOY_BUTTON_BACK: "Back"}

signal step                    # the player went on, or chose

var m: Main
var on := false
var raw := ""
var g: Array[Dictionary] = []  # letters: c x l w hi wave key wait
var n := 0.0                   # how many are out
var hush := 0                  # ticks of pause left
var t := 0
var who := {}                  # name portrait mood voice hushed at (Actor or null)
var opts: Array = []
var cur := 0
var open_t := 0                # ticks the choices are open
var box := Rect2()
var pr := Rect2()              # the portrait
var top := false
var right := false
var fix := false               # stays at the bottom, portrait left (shops)
var still := false             # shows its words and takes no keys
var face: Node2D               # own node: grey needs a material

func _init(main: Main) -> void: m = main

func _ready() -> void:
	visible = false
	face = Node2D.new()
	face.draw.connect(_draw_face)
	add_child(face)
	m.ticked.connect(tick)
	m.resized.connect(_place)
	Ctl.device_changed.connect(func(_d: String) -> void: if on: lay(raw); queue_redraw())

func say(text: String, w := {}, choices := []) -> void:
	## shows one box; `await step` ends when the player goes on
	if not on: Snd.sfx("menu_open", -8.0)
	raw = text; who = w; opts = choices
	n = 0; cur = 0; open_t = 0; hush = 0
	on = true; visible = true
	lay(text)
	_place()

func close() -> void:
	on = false; visible = false; opts = []

func full() -> bool: return n >= g.size()

static func key(a: String) -> String:
	## the name of the button in use, for hints
	if a == "dir": return {"key": "Arrows", "pad": "Pad", "touch": "Stick"}[Ctl.device]
	if Ctl.device == "pad": return PADN.get(Ctl.pad[a][0], a.to_upper())
	if Ctl.device == "touch": return a.to_upper() if a.length() == 1 else a.capitalize()
	return OS.get_keycode_string(Ctl.keys[a][0])

func lay(text: String) -> void:
	## words into lines of ROOM pixels
	g.clear()
	var hi := false
	var wave := false
	var wait := 0
	var x := 0.0
	var line := 0
	var word: Array[Dictionary] = []
	var ww := 0.0
	var i := 0
	while i <= text.length():
		var c := text[i] if i < text.length() else " "
		if c == " " or c == "\n":
			if x > 0 and x + ww - 1 > ROOM: line += 1; x = 0
			for q in word: q.x += x; q.l = line; g.append(q)
			x += ww + 4
			if c == "\n": line += 1; x = 0
			word = []; ww = 0
		elif c == "*": hi = not hi
		elif c == "~": wave = not wave
		else:
			var d := {"c": c, "x": ww, "l": 0, "w": 0.0, "hi": hi, "wave": wave, "key": false, "wait": wait}
			if c == "{":
				var e := text.find("}", i)
				var k := text.substr(i + 1, e - i - 1)
				i = e + 1
				if k == "p": wait = 24; continue
				d.c = key(k); d.key = true
				d.w = Art.width(d.c) + 7.0
			else: d.w = Art.width(c) + 1.0
			wait = 0
			word.append(d); ww += d.w
			if d.key: continue
		i += 1

func lines() -> int: return g[-1].l + 1 if g.size() else 0

func _psize() -> Vector2:
	var p: String = who.get("portrait", "")
	return Vector2(Art.S[p].w, Art.S[p].h) if p and Art.has(p) else Vector2.ZERO

func _place() -> void:
	## box at the bottom, portrait left; elsewhere when that would hide Nell or the one speaking
	if not on: return
	var v := Vector2(m.view)
	var ps := _psize()
	var see: Array[Rect2] = []
	for a in [m.world.pl if m.world else null, who.get("at")]:
		if is_instance_valid(a) and a.spr and a.visible:
			see.append(Rect2(a.p.round() - m.world.cam.floor() - Vector2(9, 27), Vector2(18, 28)))
	var best := 1e9
	for k in (1 if fix else 4):
		var tp := k > 1
		var rt := k % 2 == 1
		var b := Rect2(floorf((v.x - W) / 2), 4 if tp else v.y - H - 4, W, H)
		var p := Rect2(b.end.x - ps.x - 6 if rt else b.position.x + 6, b.end.y if tp else b.position.y - ps.y, ps.x, ps.y)
		var cost := k * 40.0 + (30 if tp != top else 0) + (15 if rt != right else 0)
		for s in see: cost += b.intersection(s).get_area() + p.intersection(s).get_area() * 1.5
		if cost < best: best = cost; box = b; pr = p; who.top = tp; who.right = rt
	top = who.top; right = who.right
	face.material = Art.grey_mat if who.get("hushed", false) else null
	queue_redraw(); face.queue_redraw()

func tick() -> void:
	if not on: return
	t += 1
	if still:
		queue_redraw(); face.queue_redraw()
		return
	var go: bool = Ctl.just.a or Ctl.just.b
	if not full():
		if go: n = g.size()
		elif hush > 0: hush -= 1
		else: _letters()
	elif opts.size() and open_t == 0: open_t = 1; Snd.sfx("menu_open", -6.0)
	elif opts.size():
		open_t += 1
		var o := cur
		if Ctl.rep("down"): cur = (cur + 1) % opts.size()
		if Ctl.rep("up"): cur = (cur + opts.size() - 1) % opts.size()
		if cur != o: Snd.sfx("menu_move")
		if go:
			if Ctl.just.b: cur = opts.size() - 1
			Snd.sfx("menu_back" if Ctl.just.b else "menu_ok")
			Ctl.eat("a"); Ctl.eat("b")
			step.emit()
	elif go:
		Ctl.eat("a"); Ctl.eat("b")
		step.emit()
	queue_redraw(); face.queue_redraw()

func _letters() -> void:
	var was := int(n)
	var to := minf(n + SPEED[clampi(int(Game.opt.text), 0, 2)], g.size())
	for i in range(was, int(to)):
		if i > was or n == was:
			if g[i].wait: hush = g[i].wait; g[i].wait = 0; n = i; return
		n = i + 1
		if i % 3 == 0 and who.get("voice", "") and not g[i].key: Snd.vary(who.voice, -6.0)
		if int(Game.opt.text) < 2 and PAUSE.has(g[i].c) and i + 1 < g.size() and (g[i + 1].l > g[i].l or g[i + 1].x > g[i].x + g[i].w + 1):
			hush = PAUSE[g[i].c]
			return
	n = to

func frame(ci: CanvasItem, r: Rect2, a: String) -> void:
	## a box of the sheet `frame`, any size: corners stay, edges and middle stretch
	var s := Art.frame("frame", a, 0)
	var tx := Art.tex("frame")
	var c := 8.0
	var xs := [0.0, c, r.size.x - c, r.size.x]
	var ys := [0.0, c, r.size.y - c, r.size.y]
	var ss := [0.0, c, 16.0, 24.0]
	for y in 3:
		for x in 3:
			ci.draw_texture_rect_region(tx, Rect2(r.position + Vector2(xs[x], ys[y]), Vector2(xs[x + 1] - xs[x], ys[y + 1] - ys[y])),
				Rect2(s.position + Vector2(ss[x], ss[y]), Vector2(ss[x + 1] - ss[x], ss[y + 1] - ss[y])))

func cap(ci: CanvasItem, at: Vector2, k: String) -> void:
	## a button with its name
	var w := Art.width(k) + 6.0
	ci.draw_rect(Rect2(at + Vector2(1, 0), Vector2(w - 2, 11)), Color(0.35, 0.36, 0.5))
	ci.draw_rect(Rect2(at + Vector2(0, 1), Vector2(w, 9)), Color(0.35, 0.36, 0.5))
	ci.draw_rect(Rect2(at + Vector2(1, 1), Vector2(w - 2, 8)), Color(0.93, 0.93, 0.98))
	Art.text(ci, at + Vector2(3, 0), k, Color(0.15, 0.14, 0.25), Color(0, 0, 0, 0))

func _draw_face() -> void:
	if pr.size.x == 0: return
	if top: frame(face, pr.grow_individual(4, 4, 4, 4), "talk")      # hangs under the box: needs a panel of its own
	var p: String = who.portrait
	var mood: String = who.get("mood", "n")
	if not Art.has_anim(p, mood): mood = "n"
	if not full() and hush == 0 and t % 14 < 7 and not who.get("hushed", false) and Art.has_anim(p, mood + "_t"): mood += "_t"
	face.draw_texture_rect_region(Art.tex(p), pr, Art.frame(p, mood, 0))

func _draw() -> void:
	if not on: return
	frame(self, box, "talk")
	var o := box.position + Vector2(10, 6)
	for i in int(n):
		var q := g[i]
		var at := o + Vector2(q.x, q.l * LH)
		if q.key: cap(self, at, q.c); continue
		if q.wave: at.y += roundf(sin(t * 0.12 + i * 0.8) * 1.4)
		Art.text(self, at, q.c, HI if q.hi else INK)
	var nm: String = who.get("name", "")
	if nm:
		var w := Art.width(nm) + 14.0
		var x := box.position.x + 6 + (pr.size.x + 2 if not right else 0.0)
		if right: x = box.end.x - 8 - pr.size.x - w
		var r := Rect2(x, box.end.y - 3 if top else box.position.y - 13, w, 16)
		frame(self, r, "paper")
		Art.text(self, r.position + Vector2(7, 4), nm, Color(0.22, 0.15, 0.16), Color(0, 0, 0, 0))
	if not full() or still: return
	if opts.is_empty():
		var e := box.end - Vector2(14, 9 - (t / 16) % 2)
		for k in 3: draw_rect(Rect2(e + Vector2(k, k), Vector2(5 - k * 2, 1)), HI)
	elif open_t > 0:
		var w := 0.0
		for c: String in opts: w = maxf(w, Art.width(c))
		var r := Rect2(0, 0, w + 32, opts.size() * 13 + 11)
		r.position.x = box.position.x + 4 if right else box.end.x - r.size.x - 4
		r.position.y = box.end.y + 14 if top else box.position.y - r.size.y - 2
		frame(self, r, "menu")
		for k in opts.size():
			Art.text(self, r.position + Vector2(20, 6 + k * 13), opts[k], HI if k == cur else INK)
		Art.draw(self, "hud", "cursor", (t / 12) % 2, r.position + Vector2(6, 5 + cur * 13))
