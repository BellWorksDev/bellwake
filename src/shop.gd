class_name Shop
extends Node2D
## The window of a shop (data/text/shops.json, docs/WORLD.md): goods with their prices over the talk box, in which the owner says
## what the chosen thing is. `await open(id)` ends when the player leaves.

const ROW := 15.0
const W := 146.0
const DIM := Color(0.56, 0.56, 0.68)
const RED := Color(1.0, 0.5, 0.45)
const LEAVE := {"kind": "", "id": "", "price": 0}
const POOR := "That is *more brass* than you have."            # where the shop has no words of its own (`poor`, `full`)
const FULL := "You could not eat another bite. Every chime is *full*."
const HEAL := {"bun": 4, "roll": 4, "loaf": 8, "cheese": 8, "pie": 16}      # quarters of a chime

signal chose                   # cur, or the last row to leave

var t: Talk
var on := false                # the list takes the keys
var goods: Array = []          # the last one is LEAVE
var cur := 0
var top := 0                   # first row shown
var age := 0
var part := 1.0                # what the owner asks of the price
var owner_ := ""

func _init(talk: Talk) -> void: t = talk

func _ready() -> void:
	visible = false
	t.m.ticked.connect(tick)
	t.m.resized.connect(queue_redraw)

func price(g: Dictionary) -> int: return ceili(float(g.price) * part)

static func sold(g: Dictionary) -> bool:
	## all but food is sold once
	match g.kind:
		"", "food": return false
		"thing": return Game.flag(g.id)
	return g.id in Game.s[Cond.LISTS[g.kind]]

static func item(g: Dictionary) -> Dictionary: return Talk.data("items").get(g.id, {})

func open(id: String, share := 1.0) -> void:
	var d: Dictionary = Talk.data("shops").get(id, {})
	if d.is_empty():
		push_error("no shop '%s'" % id)
		return
	if t.skip: return
	part = share
	owner_ = d.owner
	cur = 0; top = 0
	var was: String = Snd.now
	Snd.music("shop")
	t.m.hud.ask = true
	while true:
		goods = d.goods.filter(func(g: Dictionary) -> bool: return Game.when(g.get("if", ""))) + [LEAVE]
		cur = mini(cur, goods.size() - 1)
		_show(true)
		await chose
		if cur == goods.size() - 1: break
		await _buy(goods[cur], d)
	_show(false)
	t.box.fix = false; t.box.still = false
	t.m.hud.ask = false
	Snd.music(was)

func _show(yes: bool) -> void:
	on = yes; visible = yes; age = 0
	if yes: _tell()
	queue_redraw()

func _tell() -> void:
	## the owner's words on the chosen thing, all at once
	t.box.fix = true; t.box.still = true
	var g: Dictionary = goods[cur]
	t.box.say(g.get("text", "Anything else?"), t.card(owner_))
	t.box.n = t.box.g.size()

func _buy(g: Dictionary, d: Dictionary) -> void:
	on = false
	t.box.still = false
	var p := price(g)
	if sold(g): _no(); return
	if p > int(Game.s.brass):
		_no()
		await t.say(d.get("poor", POOR), t.card(owner_))
		return
	var room: bool = g.kind == "food" and Game.tin_room()
	var need: bool = Game.s.hp < Game.s.max
	if g.kind == "food" and not need and not room:
		_no()
		await t.say(d.get("full", FULL), t.card(owner_))
		return
	t.box.say("*%s* for *%d brass*?" % [item(g).get("name", g.id), p], t.card(owner_),
		(["Eat it", "In the tin"] if room and need else ["In the tin"] if room else ["Buy it"]) + ["Not now"])
	await t.box.step
	var does: String = t.box.opts[t.box.cur]
	t.box.opts = []
	if does == "Not now": return
	Game.brass(-p)
	Snd.sfx("brass")
	if does == "In the tin":
		Game.s.tin.append(g.id)
		Game.changed.emit()
		Snd.sfx("menu_ok")
		await t.say("It goes in the *lunch tin*. That makes *%d of %d*." % [Game.s.tin.size(), Game.tin_places()])
	elif g.kind == "food":
		Game.heal(HEAL.get(g.id, 4))
		await t.say(item(g).get("get", "You ate it."))
	else:
		visible = false
		t.box.fix = false
		await t.stage.give(g.kind, g.id)
		t.box.fix = true
	await t.say(g.get("sold", "Thank you."), t.card(owner_, "happy"))

func _no() -> void: Snd.sfx("menu_no")

func rows() -> int: return clampi(int((t.box.box.position.y - 32) / ROW), 3, goods.size())

func tick() -> void:
	if visible: queue_redraw()
	if not on: return
	age += 1
	if age < 8: return              # whoever still presses A from the talk buys nothing
	var o := cur
	if Ctl.rep("down"): cur = (cur + 1) % goods.size()
	if Ctl.rep("up"): cur = (cur + goods.size() - 1) % goods.size()
	if cur != o:
		Snd.sfx("menu_move")
		_tell()
	elif Ctl.just.b or Ctl.just.a:
		var out: bool = Ctl.just.b or cur == goods.size() - 1
		if out: cur = goods.size() - 1
		if out or not sold(goods[cur]): Snd.sfx("menu_back" if out else "menu_ok")
		Ctl.eat("a"); Ctl.eat("b")
		on = false
		chose.emit()
	top = clampi(top, cur - rows() + 1, cur)

func _draw() -> void:
	if goods.is_empty(): return
	var b := t.box
	var n := rows()
	var r := Rect2(b.box.end.x - W, b.box.position.y - 2 - n * ROW - 10, W, n * ROW + 10)
	b.frame(self, r, "menu")
	for k in n:
		var g: Dictionary = goods[top + k]
		var y := r.position.y + 5 + k * ROW
		var me := top + k == cur
		if me: draw_rect(Rect2(r.position.x + 5, y, W - 10, ROW), Color(1, 1, 1, 0.13))
		if g.kind == "":
			Art.text(self, Vector2(r.position.x + 37, y + 3), "Leave", TalkBox.HI if me else TalkBox.INK)
		else:
			var gone := sold(g)
			var dear := price(g) > int(Game.s.brass)
			Art.draw(self, "icon", Stage.icon(g.kind, g.id), 0, Vector2(r.position.x + 18, y - 1), Color(1, 1, 1, 0.45) if gone else Color.WHITE)
			Art.text(self, Vector2(r.position.x + 37, y + 3), item(g).get("name", g.id), DIM if gone else (TalkBox.HI if me else TalkBox.INK))
			var s := "Sold" if gone else str(price(g))
			Art.text(self, Vector2(r.end.x - 9 - Art.width(s), y + 3), s, DIM if gone else (RED if dear else TalkBox.INK))
		if me: Art.draw(self, "hud", "cursor", (age / 12) % 2 if on else 0, Vector2(r.position.x + 6, y + 2))
	if top > 0: _more(Vector2(r.get_center().x, r.position.y + 1), -1)
	if top + n < goods.size(): _more(Vector2(r.get_center().x, r.end.y - 2), 1)

func _more(at: Vector2, way: int) -> void:
	for k in 3: draw_rect(Rect2(at + Vector2(k - 3, k * way), Vector2(6 - k * 2, 1)), TalkBox.HI)
