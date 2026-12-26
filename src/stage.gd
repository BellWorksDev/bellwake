class_name Stage
extends Node2D
## What happens on the stage while somebody talks or a scene plays: walking figures, the camera, bubbles, story pictures, cards,
## flashes, tints. The world itself stands still then (Main.hold), so this ticks what has to go on. Drawn above the fade, below the words.

const SPEED := {"slow": 0.6, "n": 1.1, "fast": 1.8}
const LIMIT := 420                  # ticks for one way; then she is simply put there
const BUBBLE := {"!": "ex", "?": "q", "...": "dots", "heart": "heart"}
const TINT := {"none": [0.0, Color(1, 1, 1)], "dusk": [0.0, Color(1.0, 0.82, 0.74)], "night": [0.1, Color(0.58, 0.64, 0.95)],
	"grey": [1.0, Color(1, 1, 1)], "murk": [0.4, Color(0.76, 0.86, 0.8)], "memory": [0.75, Color(1.0, 0.93, 0.78)]}

class Way:
	var a: Actor
	var pts: Array[Vector2] = []
	var v := 1.1
	var left := LIMIT

var m: Main
var t: Talk
var ways: Array[Way] = []
var extra: Array[Actor] = []        # people the scene brought along
var put_by: Array[Actor] = []       # things put away until the scene ends
var fading := {}                    # actor -> ticks left
var bubbles: Array = []             # [sprite, ticks]
var cam_to = null                   # null: Nell; an Actor or a Vector2
var cam_from := Vector2.ZERO
var cam_n := 0
var cam_i := 0
var story := ""                     # story picture on black
var story_a := 0.0
var story_v := 0.0
var white := 0
var white_n := 1
var white_c := Color.WHITE
var big := ""
var small := ""
var card_i := 0
var card_n := 0
var tint_i := 0
var tint_n := 0
var tint_from := []
var tint_to := []
var held: Sprite2D                  # what she holds up
var show_: Show                     # the effects of single scenes

func _init(talk: Talk) -> void:
	t = talk
	m = talk.m
	show_ = Show.new(self)

# --- figures

func turn(a: Actor, d: String) -> void:
	if a == m.world.pl:
		m.world.pl.face = Vector2(World.DIRS[d])
	elif a is Props.Person: a.dir = d
	rest(a)

func rest(a: Actor) -> void:
	if a == m.world.pl: m.world.pl.pose("idle")
	elif a is Props.Person: a.look()

func _step_pic(a: Actor, d: String) -> void:
	if a == m.world.pl:
		m.world.pl.face = Vector2(World.DIRS[d])
		m.world.pl.pose("walk")
	elif a is Props.Person:
		a.dir = d
		var n := "walk_" + ("r" if d == "l" else d)
		if not Art.has_anim(a.sheet, n): n = "walk"
		if Art.has_anim(a.sheet, n): a.play(n, d == "l")
		else: a.look()

static func dir_of(v: Vector2) -> String:
	if absf(v.x) > absf(v.y): return "r" if v.x > 0 else "l"
	return "d" if v.y > 0 else "u"

func where(k: String) -> Vector2:
	var a := t.act(k)
	return a.p if a else m.world.place(k)

func path(from: Vector2, to: Vector2, things: bool) -> Array[Vector2]:
	## over free cells, never diagonally; empty = no way
	var g := m.world.grid
	var a := Vector2i((from / 16.0).floor())
	var b := Vector2i((to / 16.0).floor())
	var shut := {}
	if things:
		for o in m.world.acts:
			if o.solid and not o.gone and not (o is Props.Person):
				var r := o.box()
				for y in range(floori(r.position.y / 16), floori((r.end.y - 0.1) / 16) + 1):
					for x in range(floori(r.position.x / 16), floori((r.end.x - 0.1) / 16) + 1): shut[Vector2i(x, y)] = true
	var came := {b: b}                          # searched from the goal, so the way comes out in order
	var q: Array[Vector2i] = [b]
	var i := 0
	while i < q.size() and not came.has(a) and i < 6000:
		var c := q[i]
		i += 1
		for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var n := c + d
			if came.has(n) or (n != a and (g.wall(n.x, n.y) or g.flag(n.x, n.y, Grid.F_SOLID) or shut.has(n))): continue
			came[n] = c
			q.append(n)
	var out: Array[Vector2] = []
	if not came.has(a): return out
	var c := a
	while c != b:
		c = came[c]
		out.append(Vector2(c) * 16 + Vector2(8, 13) if c != b else to)
	if out.is_empty(): out.append(to)
	return out

func go(who: String, mark: String, sp := "n") -> void:
	var wait := not who.begins_with("&")
	var a := t.act(who.trim_prefix("&"))
	if not a:
		push_error("scene: '%s' is not here to walk" % who)
		return
	var to := where(mark)
	for o in ways.duplicate(): if o.a == a: ways.erase(o)
	if t.skip:
		put(a, to)
		return
	var way := Way.new()
	way.a = a
	way.v = SPEED.get(sp, 1.1)
	way.pts = path(a.p, to, true)
	if way.pts.is_empty(): way.pts = path(a.p, to, false)
	if way.pts.is_empty(): way.pts = [to]
	var far := 0.0
	var q := a.p
	for x in way.pts: far += absf(x.x - q.x) + absf(x.y - q.y); q = x
	way.left = maxi(LIMIT, int(far / way.v * 1.3))
	ways.append(way)
	if wait:
		t.box.close()
		while way in ways: await m.ticked

func put(a: Actor, to: Vector2) -> void:
	a.p = to
	if a.solid: m.world.file(a)
	rest(a)

func _walk() -> void:
	for o in ways.duplicate():
		o.left -= 1
		if t.skip or o.left <= 0:
			ways.erase(o)
			put(o.a, o.pts[-1])
			continue
		var go_on: float = o.v
		while go_on > 0 and o.pts.size():
			var v: Vector2 = o.pts[0] - o.a.p
			if v == Vector2.ZERO:
				o.pts.pop_front()
				continue
			var ax := 0 if absf(v.x) > absf(v.y) else 1      # one axis after the other
			if o.a.an.begins_with("walk") and o.a.has_meta("ax") and v[o.a.get_meta("ax")] != 0: ax = o.a.get_meta("ax")
			o.a.set_meta("ax", ax)
			var s := minf(go_on, absf(v[ax]))
			o.a.p[ax] = o.pts[0][ax] if s == absf(v[ax]) else o.a.p[ax] + signf(v[ax]) * s
			go_on -= s
			var dv := Vector2.ZERO
			dv[ax] = v[ax]
			_step_pic(o.a, dir_of(dv))
		if o.a.solid: m.world.file(o.a)
		if o.pts.is_empty():
			ways.erase(o)
			rest(o.a)

func show_at(who: String, mark: String) -> void:
	var a := t.act(who)
	var to := m.world.place(mark)
	if not a:
		if not Talk.data("talk").has(who):
			push_error("scene: nobody called '%s'" % who)
			return
		a = Props.make("npc")
		a.e = {"k": "npc", "a": who, "x": int(to.x / 16), "y": int(to.y / 16)}
		a.room = m.world.room
		m.world.add(a, to)
		extra.append(a)
	if a is Props.Person: a.away = false
	fading.erase(a)
	put_by.erase(a)
	a.modulate.a = 1.0
	a.visible = true
	put(a, to)

func hide_one(who: String, how := "") -> void:
	var a := t.act(who)
	if not a: return                            # not here: just as well
	if not (a in put_by): put_by.append(a)
	if how == "fade" and not t.skip: fading[a] = 40
	else: a.visible = false

func hush(who: String, on: bool) -> void:
	var a := t.act(who)
	if not a: return
	if a.spr: a.spr.material = Art.grey_mat if on else null
	if a is Props.Person:
		a.grey = on
		a.look()
	elif not (a in put_by): put_by.append(a)

func anim(who: String, n: String) -> void:
	var a := t.act(who)
	if not a: return
	if n == "": rest(a)
	elif Art.has_anim(a.sheet, n): a.play(n); a.at = 0
	elif Art.has_anim(a.sheet, n + "_d"): a.play(n + "_d"); a.at = 0
	else: push_error("scene: %s has no picture '%s'" % [who, n])

func emote(who: String, s: String) -> void:
	var a := t.act(who)
	if not a or t.skip: return
	if not BUBBLE.has(s): push_error("scene: no bubble '%s'" % s)
	var b := Sprite2D.new()
	b.texture = Art.tex("bubble")
	b.region_enabled = true
	b.region_rect = Art.frame("bubble", BUBBLE.get(s, "ex"))
	b.centered = false
	b.z_index = 10
	b.offset = -Vector2(Art.S.bubble.ox, Art.S.bubble.oy + (int(Art.S[a.sheet].oy) if a.sheet else 24) - 2)
	a.add_child(b)
	bubbles.append([b, 50])
	t.box.close()
	await pause(36)

# --- getting things

static func icon(kind: String, id: String) -> String:
	## its picture on the sheet `icon`; "none" where there is none
	var n: String = {"keep": "k_", "ribbon": "r_"}.get(kind, "") + id
	if kind == "shard": n = "shard"
	elif id.begins_with("key_"): n = "key"
	elif id == "clapper": n = "clapper1"
	elif id == "songsteel": n = "clapper2"
	return n if Art.has_anim("icon", n) else "none"

const PLAIN := {       # what items.json may still lack; its own words come first
	"key": {"get": "You found a *small key*! It fits any small lock in this place, and it breaks off in the first one."},
	"bosskey": {"get": "You found the *great key*! It is as long as your arm. There is one door here with a hole that big."},
}

func give(kind: String, id: String) -> void:
	## she holds it up: picture over her head, jingle, what it is and how to use it
	if kind == "brass":
		var n := int(float(id))                       # numbers in the text files come as 50.0
		Game.gain(kind, id, n)
		if t.skip: return
		Snd.sfx("brass")
		await t.say("You got *%d brass*." % n)
		return
	if not Game.gain(kind, id): return
	if t.skip: return
	var it: Dictionary = t.data("items").get(id, PLAIN.get(id, {}))
	var full: bool = kind == "shard" and int(Game.s.shards) % 4 == 0
	t.box.close()
	_hold_up(icon(kind, id))
	Snd.jingle("j_chime" if full else ("j_secret" if kind == "shard" else ("j_keepsake" if kind == "keep" else "j_item")))
	await pause(24)
	if full: await t.say("You found a *chime shard*! That makes four: you have one *chime* more now.")
	elif kind == "shard":
		var n := 4 - int(Game.s.shards) % 4
		await t.say("You found a *chime shard*! %s more and you have a new chime." % ["", "One", "Two", "Three"][n])
	else: await t.say(it.get("get", "You got *%s*!" % it.get("name", id)))
	if it.get("how", "") != "": await t.say(it.how)
	_put_down()

func give_back(id: String) -> void:
	## a keepsake goes home
	if id in Game.s.given: return
	Game.s.given.append(id)
	Game.changed.emit()
	if t.skip: return
	t.box.close()
	_hold_up(icon("keep", id))
	Snd.jingle("j_keepsake")
	await pause(70)
	_put_down()

func _hold_up(pic: String) -> void:
	_put_down()
	var a: Actor = m.world.pl
	a.play("up"); a.at = 0
	held = Sprite2D.new()
	held.texture = Art.tex("icon")
	held.region_enabled = true
	held.region_rect = Art.frame("icon", pic)
	held.centered = false
	held.z_index = 10
	held.offset = -Vector2(8, int(Art.S[a.sheet].oy) + 4)
	a.add_child(held)

func _put_down() -> void:
	if held and is_instance_valid(held):
		held.queue_free()
		if m.world and m.world.pl: rest(m.world.pl)
	held = null

func pause(n: int) -> void:
	for i in n:
		if t.skip: return
		await m.ticked

# --- camera

func cam(who: String, n := 40) -> void:
	var a := t.act(who)
	cam_to = null if who == "nell" else (a if a else m.world.place(who))
	cam_from = m.world.cam
	cam_n = n
	cam_i = 0
	t.box.close()
	await pause(n)

func _cam() -> void:
	var w := m.world
	if cam_to is Actor and not is_instance_valid(cam_to): cam_to = null
	var q: Vector2 = w.pl.p if cam_to == null else (cam_to.p if cam_to is Actor else cam_to)
	var c := w.look(q)
	if cam_i < cam_n and not t.skip:
		cam_i += 1
		c = cam_from.lerp(c, smoothstep(0.0, 1.0, float(cam_i) / cam_n))
	w.cam = c
	if w.scroll and w.t % 8 == 0: w._near()

# --- pictures over everything

func fx(n: String, who := "") -> void:
	if n.begins_with("story_"):
		story = n
		story_a = 1.0 if t.skip or story_a > 0 else 0.0
		story_v = 1.0 / 40
		t.box.close()
		await pause(40)
	else: await show_.play(n, who)

func story_out(n: int) -> void:
	story_v = -1.0 / maxi(1, n)

func flash(c) -> void:
	white_n = int(c) if c is float or c is int else 20
	white_c = Color.from_string(c, Color.WHITE) if c is String else Color.WHITE
	white = 0 if t.skip else white_n

func tint(n: String, k: int) -> void:
	var g = m.post.get_shader_parameter("grey")
	var c = m.post.get_shader_parameter("tint")
	tint_from = [float(g) if g != null else 0.0, Color(c.x, c.y, c.z) if c is Vector3 else (c if c is Color else Color.WHITE)]
	tint_to = TINT[n]
	tint_n = maxi(1, k)
	tint_i = 0

func card(b: String, s: String) -> void:
	if t.skip: return
	t.box.close()
	big = b; small = s
	card_n = 190
	card_i = 0
	while card_i < card_n:
		await m.ticked
		if t.skip: break
		if card_i > 40 and card_i < card_n - 25 and Ctl.just.get("a", false): card_i = card_n - 25
	big = ""

func tick() -> void:
	## every tick, also between scenes (a flash or a tint may run on)
	if white > 0: white -= 1
	if card_i < card_n: card_i += 1
	if story != "":
		story_a = clampf(story_a + story_v, 0.0, 1.0)
		if story_v < 0 and (story_a == 0.0 or t.skip): story = ""; story_a = 0.0
	if tint_i < tint_n:
		tint_i = tint_n if t.skip else tint_i + 1
		var k := float(tint_i) / tint_n
		m.post.set_shader_parameter("grey", lerpf(tint_from[0], tint_to[0], k))
		m.post.set_shader_parameter("tint", tint_from[1].lerp(tint_to[1], k))
	for b in bubbles.duplicate():
		b[1] -= 1
		if b[1] <= 0 or t.skip:
			if is_instance_valid(b[0]): b[0].queue_free()
			bubbles.erase(b)
	queue_redraw()
	var w := m.world
	if not t.busy or not w: return
	w.t += 1
	if w.quake > 0: w.quake -= 1
	for a in w.acts:
		if not a.gone and a.team != 2: a.at += 1
	_walk()
	show_.tick()
	for a: Actor in fading.keys():
		fading[a] -= 1
		a.modulate.a = fading[a] / 40.0
		if fading[a] <= 0 or t.skip:
			a.visible = false
			a.modulate.a = 1.0
			fading.erase(a)
	var r := w.map.room_at(w.pl.p)
	if r and r != w.room: w.enter(r, false)
	_cam()

func new_map() -> void:
	## the figures of the old map are gone with it
	ways.clear(); extra.clear(); put_by.clear(); fading.clear(); bubbles.clear()
	held = null
	cam_to = null
	cam_n = 0
	show_.new_map()

func finish() -> void:
	## the conversation or scene is over: everybody is again where the story says
	for o in ways: put(o.a, o.pts[-1])
	ways.clear()
	show_.finish()
	for a in extra: if is_instance_valid(a): a.gone = true
	extra.clear()
	_put_down()
	for a in fading: a.modulate.a = 1.0
	fading.clear()
	for a in put_by:
		if not is_instance_valid(a): continue
		a.visible = true
		if a.spr and not (a is Props.Person): a.spr.material = null
	put_by.clear()
	cam_to = null
	cam_n = 0
	if story_v >= 0 and story != "": story_out(20)

func _draw() -> void:
	var v := Rect2(Vector2.ZERO, Vector2(m.view))
	if story != "":
		draw_rect(v, Color(0, 0, 0, story_a))
		if Art.S.has(story):
			var r := Art.frame_t(story, Art.S[story].a.keys()[0], m.t / 60.0)
			draw_texture_rect_region(Art.tex(story), Rect2(((v.size - r.size) / 2).floor(), r.size), r, Color(1, 1, 1, story_a))
	if big != "":
		var a := clampf(minf(card_i / 20.0, (card_n - card_i) / 20.0), 0.0, 1.0)
		var y := floorf(v.size.y / 2) - 20
		draw_rect(v, Color(0.03, 0.03, 0.09, 0.8 * a))
		var gold := Color(0.96, 0.8, 0.42, a)
		var half := maxf(Art.width(big), Art.width(small) * 0.5) + 14
		for k in [-10, 46]: draw_rect(Rect2(floorf(v.size.x / 2) - half, y + k, half * 2, 1), gold)
		draw_set_transform(Vector2(floorf(v.size.x / 2) - Art.width(big), y), 0, Vector2(2, 2))
		Art.text(self, Vector2.ZERO, big, gold, Color(0.09, 0.08, 0.17, a))
		draw_set_transform(Vector2.ZERO)
		Art.text(self, Vector2(floorf((v.size.x - Art.width(small)) / 2), y + 28), small, Color(1, 1, 1, a), Color(0.09, 0.08, 0.17, a))
	if white > 0: draw_rect(v, Color(white_c, float(white) / white_n))
