class_name Talk
extends Node2D
## Plays what is written in data/text: people talking (talk.json) and scenes (scenes.json). One runner for the steps of both
## (docs/WORLD.md "Steps"). The world stands still meanwhile (Main.hold).

signal ended

var m: Main
var box: TalkBox
var stage: Stage
var shop: Shop
var busy := 0                 # runs inside each other
var skip := false             # Start was held: everything at once
var scene := false
var held := 0
var me := ""                  # "self": the one spoken to
var tune := ""                # the music step played last in this scene
var moved := false            # the scene went to another map
var last := []                # words shown, for tests

func _init(main: Main) -> void: m = main

func _ready() -> void:
	stage = Stage.new(self)
	add_child(stage)
	shop = Shop.new(self)
	add_child(shop)
	box = TalkBox.new(m)
	add_child(box)
	m.ticked.connect(tick)

static func data(f: String) -> Dictionary:
	if f == "talk": return Maps._talk()
	if not _d.has(f): _d[f] = JSON.parse_string(FileAccess.get_file_as_string("res://data/text/%s.json" % f))
	return _d[f]
static var _d := {}
static var unbuilt: Array = []         # steps met that no code knows: a fault in every test (bot.gd)

func with(id: String) -> void:
	## the player speaks to somebody or reads something
	if busy: return
	var d: Dictionary = data("talk").get(id, {})
	for e: Dictionary in d.get("talk", []):
		if not Game.when(e.get("if", "")): continue
		var c: String = e.get("if", "")
		var st: Array = e.again if e.has("again") and Game.s.heard.get(id) == c else e.steps
		Game.s.heard[id] = c
		await _play(st, id)
		return
	push_error("talk: nothing to say for '%s'" % id)

func steps(st: Array) -> void:
	## a few steps the game itself asks for, such as a find
	if not busy: await _play(st, "")

func play_scene(id: String, once := "") -> void:
	## a scene of scenes.json; `once` = the key it is remembered under when it is over
	if busy: return
	if not data("scenes").has(id):
		push_error("no scene '%s'" % id)
		return
	scene = true
	moved = false
	tune = "-"
	await _play(data("scenes")[id].steps, "", once)

func _play(st: Array, id: String, once := "") -> void:
	busy += 1
	m.hold += 1
	me = id
	Snd.duck(true)
	if m.world: m.world.pl.hold(true)
	await run(st)
	box.close()
	Snd.duck(false)
	Ctl.eat("a"); Ctl.eat("b")
	stage.finish()
	if once: Game.s.mem[once] = 1
	if scene and moved and tune == "-": m.world.song()
	scene = false
	skip = false
	if m.world: m.world.pl.hold(false)
	m.hold -= 1
	busy -= 1
	ended.emit()

func tick() -> void:
	held = held + 1 if scene and Ctl.held.start else 0
	if held == 40 and not skip:
		skip = true
		if box.on and box.opts.is_empty(): box.step.emit()
	stage.tick()

func act(id: String) -> Actor:
	## the figure of a talk id in the world
	if not m.world: return null
	if id == "nell": return m.world.pl
	if id == "self": id = me
	for a in m.world.acts:
		if not a.gone and a.e.get("a", "") == id and a.e.get("k", "") in ["npc", "sign", "drawer"]: return a
	for a in m.world.acts:
		if not a.gone and (a.e.get("id", "") == id or a is Props.DeadLamp and "lamp_" + a.e.a == id): return a
	return null

func card(id: String, mood := "n") -> Dictionary:
	if id == "self": id = me
	var d: Dictionary = data("talk").get(id, {})
	if d.is_empty(): push_error("talk: nobody called '%s'" % id)
	return {"name": d.get("name", ""), "portrait": d.get("portrait", ""), "voice": d.get("voice", ""), "mood": mood,
		"hushed": d.get("hushed", "") != "" and Game.when(d.hushed), "at": act(id)}

func say(text: String, w := {}) -> void:
	last.append(text)
	if skip: return
	box.say(text, w)
	await box.step

func run(st: Array) -> void:
	for s: Array in st: await one(s)

func one(s: Array) -> void:
	match s[0]:
		"say": await say(s[3], card(s[1], s[2]))
		"tell": await say(s[1])
		"ask":
			skip = false
			last.append(s[3])
			box.say(s[3], card(s[1], s[2]), s[4].map(func(c: Array) -> String: return c[0]))
			await box.step
			box.opts = []
			await run(s[4][box.cur][1])
		"if": await run(s[2] if Game.when(s[1]) else (s[3] if s.size() > 3 else []))
		"set": Game.put(s[1])
		"act": if int(s[1]) > int(Game.s.act): Game.s.act = int(s[1]); Game.changed.emit()
		"add":
			if s[1] == "brass": Game.brass(int(s[2]))
			else: Game.s.bag[s[1]] = int(Game.s.bag.get(s[1], 0)) + int(s[2]); Game.changed.emit()
		"give": await stage.give(s[1], str(s[2]))
		"return": await stage.give_back(s[1])
		"heal": Game.heal(int(s[1]) if int(s[1]) else int(Game.s.max))
		"wait":
			box.close()
			for i in int(s[1]):
				if skip: break
				await m.ticked
		"call": await run(data("scenes")[s[1]].steps)
		"go": await stage.go(s[1], s[2], s[3] if s.size() > 3 else "n")
		"face":
			var a := act(s[1])
			if a: stage.turn(a, s[2] if World.DIRS.has(s[2]) else Stage.dir_of(stage.where(s[2]) - a.p))
		"anim": stage.anim(s[1], s[2])
		"emote": await stage.emote(s[1], s[2])
		"show": stage.show_at(s[1], s[2])
		"hide": stage.hide_one(s[1], s[2] if s.size() > 2 else "")
		"hush": stage.hush(s[1], true)
		"wake": stage.hush(s[1], false)
		"cam": await stage.cam(s[1], int(s[2]) if s.size() > 2 else 40)
		"shake": if not skip: m.world.shake(int(s[2]), int(s[1]))
		"flash": stage.flash(s[1])
		"tint": stage.tint(s[1], int(s[2]) if s.size() > 2 else 1)
		"card": await stage.card(s[1], s[2])
		"fx": await stage.fx(s[1], s[2] if s.size() > 2 else "")
		"tide": m.world.tide(s[1] == "high")
		"fade":
			box.close()
			var n := int(s[2]) if s.size() > 2 else 20
			if stage.story != "": stage.story_out(n)
			await m.fade(1.0 if s[1] == "out" else 0.0, n, {"white": Color.WHITE, "grey": Color(0.5, 0.52, 0.6)}.get(s[3] if s.size() > 3 else "black", Color.BLACK))
		"map":
			stage.new_map()
			moved = true
			m.start_map(s[1], s[2])
			m.world.pl.hold(true)
			stage.show_.on_map()
		"music":
			tune = s[1]
			Snd.music(m.world.map.o.get("music", "") if s[1] == "map" and m.world else s[1], float(s[2]) if s.size() > 2 else 0.6)
		"jingle": if not skip: Snd.jingle(s[1])
		"sfx": if not skip: Snd.sfx(s[1])
		"shop": await shop.open(s[1], float(s[2]) if s.size() > 2 else 1.0)
		_:
			unbuilt.append(str(s).left(80))
			push_error("step not built yet: %s" % str(s).left(80))
