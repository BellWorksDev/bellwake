extends SceneTree
# godot --path . -s src/dev/shot.gd -- map x y w h out.png [bare]  (pixels; bare = without the things standing on it)
func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var sv := SubViewport.new()
	sv.size = Vector2i(int(a[3]), int(a[4]))
	sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(sv)
	var t0 := Time.get_ticks_msec()
	var m := Maps.load_map(a[0])
	var t1 := Time.get_ticks_msec()
	m.grid.build()
	print("load ", t1 - t0, " build ", Time.get_ticks_msec() - t1)
	sv.add_child(m.grid)
	m.grid.position = -Vector2(int(a[1]), int(a[2]))
	m.grid.show_view(Rect2(int(a[1]), int(a[2]), sv.size.x, sv.size.y))
	if not a.has("bare"): _things(m, sv)
	for i in 4: await process_frame
	sv.get_texture().get_image().save_png(a[5])
	quit()

func _things(m: Maps.Map, sv: Node) -> void:
	## every entity of the map with its first picture; those without one get a frame and their kind as text
	var S: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://art/sprites.json"))
	var ys := Node2D.new()
	ys.y_sort_enabled = true
	ys.position = m.grid.position
	sv.add_child(ys)
	for r in m.rooms:
		for e in r.ents:
			var d := Maps.kind(e.k)
			var o: Array = d.get("off", [8, 13])
			var l := Maps.look(e, S)
			if l[0]:
				var s: Dictionary = S[l[0]]
				var f: Variant = s.a[l[1]].f[0]
				var sp := Sprite2D.new()
				sp.centered = false
				sp.texture = load("res://art/spr/%s.png" % l[0])
				sp.region_enabled = true
				sp.region_rect = Rect2(int(f) % int(s.get("cols", 1)) * s.w, int(f) / int(s.get("cols", 1)) * s.h, s.w, s.h)
				sp.offset = -Vector2(s.ox, s.oy)
				sp.position = Vector2(e.x * 16 + o[0], e.y * 16 + o[1])
				if d.has("flat"): sp.z_index = -1
				ys.add_child(sp)
			else:
				var b := ReferenceRect.new()
				b.editor_only = false
				b.border_color = Color.YELLOW if d else Color.RED
				b.position = Vector2(e.x, e.y) * 16
				b.size = Vector2(Maps.v2(e.get("size", "1x1"))) * 16
				b.z_index = 5
				var t := Label.new()
				t.text = e.get("id", e.a if e.a else e.k)
				t.add_theme_font_size_override("font_size", 8)
				b.add_child(t)
				ys.add_child(b)
