extends SceneTree
# python tools/g.py --headless -s src/dev/t_core.gd    : checks Ctl, Snd and Game without a game running
var bad := 0
func ok(c: bool, n: String) -> void:
	print("ok   " if c else "FAIL ", n)
	if not c: bad += 1

func _key(k: int, on: bool) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k as Key
	e.pressed = on
	Input.parse_input_event(e)
	Input.flush_buffered_events()

func _initialize() -> void:
	await process_frame
	for n: String in ["Ctl", "Snd", "Game"]:
		if not root.has_node(n):
			print("FAIL no ", n); quit(1); return
	var c: Node = root.get_node("Ctl")
	var s: Node = root.get_node("Snd")
	var g: Node = root.get_node("Game")
	_key(KEY_RIGHT, true); c.poll()
	ok(c.held.right and c.just.right and c.dir() == Vector2.RIGHT, "arrow key walks right")
	c.poll()
	ok(c.held.right and not c.just.right and c.time.right == 2, "held key is pressed only once")
	_key(KEY_RIGHT, false); c.poll()
	ok(c.gone.right and not c.held.right, "release seen")
	_key(KEY_Z, true); _key(KEY_Z, false); c.poll()
	ok(c.just.a, "a tap shorter than a tick still counts")
	c.poll()
	ok(not c.held.a and c.gone.a, "and ends on the next tick")
	c.script_on = true; c.scr = {"up": true, "b": true}; c.poll()
	ok(c.dir() == Vector2.UP and c.just.b, "test script drives the buttons")
	c.scr = {}; c.poll(); c.script_on = false

	var miss := []
	var songs := 0
	for n: String in s.loops:
		if not FileAccess.file_exists("res://audio/music/%s.ogg" % n): continue      # an effect
		songs += 1
		var st: AudioStreamOggVorbis = s._stream(n)
		if st == null: miss.append(n)
		elif st.loop != s.loops[n].loop or absf(st.loop_offset - s.loops[n].loop_start) > 0.001: miss.append(n + " loop")
	ok(miss.is_empty(), "all %d pieces load with their loop points %s" % [songs, miss])
	s.music("title"); await process_frame
	ok(s.now == "title" and s._m.playing, "music starts")
	s.sfx("bell_mid")
	ok(s.last == ["bell_mid"], "effect plays")

	g.fresh(9)
	g.put("met_osk"); g.brass(25); g.heal(-3); g.s.items.append("cob")
	ok(g.save() and g.save(), "save written twice")
	g.fresh(9)
	ok(g.s.brass == 0 and g.load_slot(9), "save read back")
	ok(g.flag("met_osk") and g.s.brass == 25 and g.s.hp == 13 and g.item("cob"), "save holds what was put in")
	var f := FileAccess.open(g.path(9), FileAccess.WRITE); f.store_string("{broken"); f.close()
	ok(g.load_slot(9) and g.s.brass == 25, "a broken save falls back to the copy")
	g.save()
	var bak: Variant = JSON.parse_string(FileAccess.get_file_as_string(g.path(9) + ".bak"))
	ok(bak is Dictionary and int(bak.brass) == 25, "saving over a broken file keeps the good copy")
	for p: String in [g.path(9), g.path(9) + ".bak"]: DirAccess.remove_absolute(p)
	s.music("", 0.0); s._m.stop(); s._old.stop()
	print("bad ", bad)
	quit(1 if bad else 0)
