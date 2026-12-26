extends SceneTree
# godot --path . -s src/dev/shot.gd -- map x y w h out.png  (pixels)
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
	for i in 4: await process_frame
	sv.get_texture().get_image().save_png(a[5])
	quit()
