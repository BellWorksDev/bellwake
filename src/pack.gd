class_name Pack
extends Node2D
## The pack menu (Start): tools, lunch tin and things. One page is a list of rows; a row is a list of cells the cursor walks over.
## Pages are turned with L and R. Test: src/dev/t_pack.gd

const IN := [1.0, 0.6, 0.3, 0.1, 0.0]        # how far below the screen it is, by tick
const SIZE := Vector2(240, 160)              # the smallest screen; on a larger one it stands in the middle
const BACK := Color(0.10, 0.09, 0.19)
const COLS := 8
const X0 := 54.0                             # first slot
const PX := 22.0
const PY := 21.0
const Y0 := 18.0
const BOX := Rect2(4, 103, 232, 55)          # name and words of the chosen thing
const PAGES := ["pack"]
const TITLE := {"pack": "Pack"}
const TOOLS := 6
const BETTER := {"moorline": "iron_moorline", "bellows": "storm_bellows", "burstfish": "twin_burstfish"}      # in the place of the old one
const THINGS := ["map", "dorrit_list", "wool", "down", "ismere_log", "key_galeworks"]                          # flags that are things in her pack

var m: Main
var para: TalkBox              # lays out the words
var on := false
var off := false
var n := 0
var age := 0                   # ticks since the last press, for the cursor
var page := 0
var rows: Array = []           # {name, cells: [{kind id}], room: slots drawn, y}
var at := Vector2i.ZERO        # cell, row
var told := {}                 # the cell the words in the box are about

func _init(main: Main) -> void:
	m = main
	visible = false

func _ready() -> void:
	para = TalkBox.new(m)
	para.visible = false
	add_child(para)
	m.ticked.connect(tick)
	m.resized.connect(queue_redraw)

func can_open() -> bool:
	return not on and m.world != null and m.hold == 0 and not m.changing and not m.talk.busy and not m.defeat.on and Game.s.hp > 0

func open() -> void:
	on = true; off = false; n = 0; age = 0
	m.hold += 1
	Ctl.eat("start")
	Snd.sfx("menu_open", -6.0)
	page = 0
	turn(0, false)
	visible = true

func close() -> void:
	off = true; n = 0
	for a: String in ["a", "b", "start", "select"]: Ctl.eat(a)
	Snd.sfx("menu_back")

func turn(by: int, loud := true) -> void:
	page = posmod(page + by, PAGES.size())
	at = Vector2i.ZERO
	build()
	if page == 0 and rows:                   # begins on the tool in hand
		at = Vector2i(maxi(0, rows[0].cells.find_custom(func(c: Dictionary) -> bool: return c.id == Game.hand())), 0)
	_words()
	if loud: Snd.sfx("menu_move")

# ---- what is on a page ----

func build() -> void:
	rows = []
	match PAGES[page]:
		"pack":
			_row("Tools", "item", Game.s.items, TOOLS)
			_row("Lunch", "food", Game.s.tin, Game.tin_places())
			var l: Array = []
			if Game.s.clapper > 0: l.append(["clapper", "songsteel", "tongue"][clampi(Game.s.clapper, 1, 3) - 1])
			for id: String in Game.s.gear:
				if not id in l and not id in BETTER.values() and not id in ["clapper", "songsteel", "tongue"]: l.append(id)
			_row("Things", "gear", l + THINGS.filter(func(id: String) -> bool: return Game.flag(id)), 0)
	at.y = clampi(at.y, 0, maxi(rows.size() - 1, 0))
	for i in rows.size():                    # the row may be empty now: up to the next one with something in it
		if rows[at.y].cells: break
		at.y = posmod(at.y - 1, rows.size())
	at.x = clampi(at.x, 0, maxi(rows[at.y].cells.size() - 1, 0)) if rows else 0
	queue_redraw()

func _row(title: String, kind: String, ids: Array, room: int) -> void:
	## more than COLS go on in the next row. A row without a cell is left out, but the lunch tin is there even when it is empty
	if ids.is_empty() and (room == 0 or kind == "item"): return
	for i in range(0, maxi(ids.size(), 1), COLS):
		var y: float = Y0 if rows.is_empty() else rows[-1].y + PY
		rows.append({"name": title if i == 0 else "", "room": room, "y": y,
			"cells": ids.slice(i, i + COLS).map(func(id: String) -> Dictionary: return {"kind": kind, "id": id})})

func here() -> Dictionary: return rows[at.y].cells[at.x] if rows and rows[at.y].cells else {}

static func better(id: String) -> String:
	var b: String = BETTER.get(id, "")
	return b if b and Game.gear(b) else id

static func about(c: Dictionary) -> Dictionary: return Talk.data("items").get(better(c.id), {})

func _words() -> void:
	var c := here()
	told = c
	if c.is_empty(): para.lay("Nothing in it yet but some lint and a button."); return
	var d := about(c)
	if c.kind == "item" and Game.away(c.id): para.lay("Not here. You are on your own.")
	elif c.kind == "food": para.lay(d.short + ("" if Game.s.hp < Game.s.max else " You are well, so keep it for later."))
	else: para.lay(d.get("how", "") if d.get("how", "") else d.get("short", ""))

func verb() -> String:
	## what A does here ("" = nothing)
	var c := here()
	if c.get("kind", "") == "item" and not Game.away(c.id): return "" if c.id == Game.hand() else "Take in hand"
	if c.get("kind", "") == "food" and Game.s.hp < Game.s.max: return "Eat"
	return ""

func use() -> void:
	var c := here()
	if verb() == "": Snd.sfx("menu_no"); return
	match c.kind:
		"item":
			Game.s.item = c.id
			Snd.sfx("menu_ok")
		"food":
			Game.eat(c.id)                   # the chimes fill one by one, with their sound (Hud)
			Snd.sfx("menu_ok")
	Game.changed.emit()
	build(); _words()
	if c.kind == "food":                     # what it was like, under its own name, until she looks at something else
		told = c
		para.lay(about(c).get("get", ""))

# ---- keys ----

func tick() -> void:
	if not on:
		if Ctl.just.get("start", false) and can_open(): open()
		return
	n += 1; age += 1
	if off:
		if n >= IN.size():
			on = false; visible = false
			m.hold -= 1
	elif n >= IN.size(): _keys()
	queue_redraw()

func _keys() -> void:
	if Ctl.just.start or Ctl.just.b: close(); return
	if Ctl.just.a: age = 0; Ctl.eat("a"); use(); return
	if PAGES.size() > 1 and (Ctl.just.l or Ctl.just.r):
		age = 0
		turn(1 if Ctl.just.r else -1)
		return
	if rows.is_empty(): return
	var d := Vector2i(int(Ctl.rep("right")) - int(Ctl.rep("left")), int(Ctl.rep("down")) - int(Ctl.rep("up")))
	if d == Vector2i.ZERO: return
	var was := at
	if d.y:
		for i in rows.size():                # rows with nothing in them are passed over
			at.y = posmod(at.y + d.y, rows.size())
			if rows[at.y].cells: break
	if here().is_empty() and rows[at.y].cells.is_empty(): return
	var k: int = rows[at.y].cells.size()
	at.x = posmod(at.x + d.x, k) if d.x and not d.y else mini(at.x, k - 1)
	if at == was: return
	age = 0
	Snd.sfx("menu_move")
	_words()

# ---- picture ----

func _draw() -> void:
	if not on: return
	var v := Vector2(m.view)
	var s: float = IN[clampi(IN.size() - 1 - n if off else n, 0, IN.size() - 1)]
	draw_rect(Rect2(Vector2.ZERO, v), Color(BACK, 1.0 - s))
	var o := ((v - SIZE) / 2.0).floor() + Vector2(0, roundf(v.y * s))
	draw_set_transform(o)
	var b: TalkBox = m.talk.box
	Art.text(self, Vector2(8, 4), TITLE[PAGES[page]], TalkBox.HI)
	_hint(Vector2(SIZE.x - 6, 3), "start", "Close")
	for y in rows.size(): _draw_row(rows[y], y == at.y, b)
	b.frame(self, BOX, "talk")
	var c := here()
	if told: Art.text(self, BOX.position + Vector2(10, 6), about(told).get("name", told.id), TalkBox.HI)
	if verb(): _hint(BOX.position + Vector2(BOX.size.x - 9, 5), "a", verb())
	elif c.get("kind", "") == "item" and c.id == Game.hand(): _hint(BOX.position + Vector2(BOX.size.x - 9, 5), "b", "In hand")
	for q in para.g:
		var p := BOX.position + Vector2(10 + q.x, 18 + q.l * 11)
		if q.key: b.cap(self, p, q.c)
		else: Art.text(self, p, q.c, TalkBox.HI if q.hi else TalkBox.INK)

func _draw_row(r: Dictionary, me: bool, b: TalkBox) -> void:
	if r.name: Art.text(self, Vector2(8, r.y + 6), r.name, TalkBox.HI if me else TalkBox.INK)
	for x in maxi(r.cells.size(), r.room):
		var p := Vector2(X0 + x * PX, r.y)
		var c: Dictionary = r.cells[x] if x < r.cells.size() else {}
		b.frame(self, Rect2(p, Vector2(20, 20)), "slotb" if c and c.kind == "item" and c.id == Game.hand() else "slot")
		if c.is_empty(): continue
		var gone: bool = c.kind == "item" and Game.away(c.id)
		Art.draw(self, "icon", _icon(c), 0, p + Vector2(2, 2), Color(0.5, 0.5, 0.6, 0.5) if gone else Color.WHITE)
	if r.name == "Lunch": _chimes(Vector2(X0 + 4 * PX - 6, r.y - 2))
	if me and not r.cells.is_empty():
		var p := Vector2(X0 + at.x * PX, r.y) - Vector2.ONE * (1 + (age / 12) % 2)
		_corners(Rect2(p, Vector2.ONE * (22 + 2 * ((age / 12) % 2))))

func _chimes(p: Vector2) -> void:
	## her health beside the lunch tin, two lines of eight; it fills as the one in the corner of the screen does
	for i in ceili(Game.s.max / 4.0):
		var hop := 2 if m.hud.gain > 5 and i == (m.hud.hp - 1) / 4 else 0
		Art.draw(self, "hud", "chime", clampi(m.hud.hp - i * 4, 0, 4), p + Vector2(i % 8 * 12, i / 8 * 12 - hop))

func _icon(c: Dictionary) -> String:
	var a := Stage.icon(c.kind, better(c.id))
	return a if a != "none" else Stage.icon(c.kind, c.id)

func _corners(r: Rect2) -> void:
	## the cursor: four bright corners that breathe
	for k in 4:
		var q := Vector2(r.position.x if k % 2 == 0 else r.end.x, r.position.y if k < 2 else r.end.y)
		var w := Vector2(1 if k % 2 == 0 else -1, 1 if k < 2 else -1)
		draw_rect(Rect2(q, w * Vector2(6, 2)).abs(), TalkBox.HI)
		draw_rect(Rect2(q, w * Vector2(2, 6)).abs(), TalkBox.HI)

func _hint(right: Vector2, a: String, t: String) -> void:
	## button and word, ending at `right`
	var k := TalkBox.key(a)
	var w := Art.width(t)
	Art.text(self, right - Vector2(w, 0), t)
	m.talk.box.cap(self, right - Vector2(w + 4 + Art.width(k) + 6, 0), k)
