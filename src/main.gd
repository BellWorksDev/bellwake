class_name Main
extends Node
## Owns the picture (low-resolution viewport, whole-number scale), the clock and what is running.

signal ticked                         # after every game tick; `await main.ticked` waits exactly one
signal resized

static var me: Main

var sv := SubViewport.new()
var out := TextureRect.new()
var ui := CanvasLayer.new()
var hud: Hud
var talk: Talk
var defeat: Defeat
var pack: Pack
var plan: MapView
var post: ShaderMaterial
var world: World
var scale := 4
var view := Vector2i(320, 180)
var speed := 1                        # ticks per 1/60 s; tests raise it
var t := 0
var hold := 0                         # > 0: the world stands still (menus, talk)
var changing := false

func _ready() -> void:
	me = self
	process_priority = 10
	sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	sv.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	sv.snap_2d_transforms_to_pixel = true
	sv.transparent_bg = true           # only so does what is drawn over a coloured figure in a grey place turn grey again (alpha back to 1)
	add_child(sv)
	var under := CanvasLayer.new()
	under.layer = -100
	sv.add_child(under)
	var void_ := ColorRect.new()
	void_.color = ProjectSettings.get_setting("rendering/environment/defaults/default_clear_color")
	void_.set_anchors_preset(Control.PRESET_FULL_RECT)
	void_.mouse_filter = Control.MOUSE_FILTER_IGNORE
	under.add_child(void_)
	var cl := CanvasLayer.new()
	cl.layer = 1
	sv.add_child(cl)
	var cr := ColorRect.new()
	cr.set_anchors_preset(Control.PRESET_FULL_RECT)
	cr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	post = ShaderMaterial.new()
	post.shader = load("res://shaders/post.gdshader")
	cr.material = post
	cl.add_child(cr)
	ui.layer = 2
	sv.add_child(ui)
	hud = Hud.new(self)
	ui.add_child(hud)
	talk = Talk.new(self)
	ui.add_child(talk)
	defeat = Defeat.new(self)
	ui.add_child(defeat)
	plan = MapView.new(self)
	ui.add_child(plan)
	pack = Pack.new(self)
	ui.add_child(pack)
	var back := ColorRect.new()
	back.color = Color.BLACK
	back.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(back)
	out.texture = sv.get_texture()
	out.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	out.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	out.material = ShaderMaterial.new()
	(out.material as ShaderMaterial).shader = load("res://shaders/out.gdshader")
	add_child(out)
	get_window().size_changed.connect(fit)
	fit()
	var a := OS.get_cmdline_user_args()
	if a.size() > 1 and a[0] == "test":
		var bot: Node = load("res://src/dev/%s.gd" % a[1]).new()
		bot.name = "Bot"
		add_child(bot)
		return
	begin()

func begin() -> void:
	## the program has started: on with the game played last, or a new one
	var n := Game.newest()
	if n < 0 or not go_on(n): new_game(maxi(n, 0))

func go_on(slot: int) -> bool:
	## a saved game: in the room it was saved in, at the spot where she came into it (blocks and foes stand anew there)
	if not Game.load_slot(slot): return false
	if not FileAccess.file_exists("res://data/maps/%s.txt" % Game.s.map): return false
	post.set_shader_parameter("fade_col", Color.BLACK)
	post.set_shader_parameter("fade", 1.0)
	start_map(Game.s.map, "", Vector2(Game.s.at[0], Game.s.at[1]), Vector2(Game.s.face[0], Game.s.face[1]))
	fade(0.0, 24)
	return true

func new_game(slot := 0) -> void:
	## black at once, the bedroom underneath (a scene needs a map), then the story; `start` begins by itself from its zone at the bed
	Game.fresh(slot)
	post.set_shader_parameter("fade_col", Color.BLACK)
	post.set_shader_parameter("fade", 1.0)
	start_map("saltry_workshop", "bed")
	talk.play_scene("prologue")

static func fit_view(win: Vector2i, zoom := 0) -> Array:
	## window size -> [scale, view size]
	var s := maxi(1, mini(win.x / 240, win.y / 160) - zoom)
	return [s, Vector2i(ceili(float(win.x) / s), ceili(float(win.y) / s))]

func fit() -> void:
	var win := get_window().size
	if DisplayServer.get_name() == "headless": win = Vector2i(1280, 720)   # a hidden run has a 64 x 64 window: nothing would be on screen
	if win.x < 2 or win.y < 2: return
	var f := fit_view(win, int(Game.opt.zoom))
	scale = f[0]
	view = f[1]
	sv.size = view
	out.size = Vector2(view * scale)
	out.position = Vector2.ZERO
	var m := out.material as ShaderMaterial
	m.set_shader_parameter("scale", float(scale))
	m.set_shader_parameter("lcd", float(Game.opt.lcd))
	if world:
		world.vs = Vector2(view)
		world.cam = world.aim()
	resized.emit()

func start_map(id: String, at := "", spot := Vector2.INF, face := Vector2.DOWN) -> void:
	if world: world.free()
	world = World.new()
	sv.add_child(world)
	sv.move_child(world, 0)
	world.open(id, Vector2(view), at if at else "start", spot)
	world.died.connect(defeat.begin)
	hud.reset()
	var d := world.place_dir(at if at else "start")
	if spot != Vector2.INF: world.pl.face = face
	elif d: world.pl.face = Vector2(World.DIRS[d])
	world.came_face = world.pl.face

func go(id: String, at := "", how := "", dir := Vector2.ZERO) -> void:
	## leave for another place, through black. With `how` (walk stairs edge hole) she is seen leaving in direction `dir` and
	## coming out on the other side; without it everything stands still
	if changing: return
	changing = true
	if how: world.pl.leave(how, dir)
	else: hold += 1
	await fade(1.0, 24 if how == "stairs" else 16)
	if how: hold += 1
	start_map(id, at)
	if how:
		world.pl.arrive(how, world.way(at))
		hold -= 1
	await fade(0.0, 16)
	if not how: hold -= 1
	changing = false

func fade(k: float, n := 20, c := Color.BLACK) -> void:
	var from: float = post.get_shader_parameter("fade") if post.get_shader_parameter("fade") != null else 0.0
	post.set_shader_parameter("fade_col", c)
	for i in n:
		if talk.skip: break
		post.set_shader_parameter("fade", lerpf(from, k, float(i + 1) / n))
		await ticked
	post.set_shader_parameter("fade", k)

func _physics_process(_d: float) -> void:
	for i in speed:
		if i >= speed: break      # a test stopped the clock for a picture
		tick()

func tick() -> void:
	t += 1
	Ctl.poll()
	if world:
		Game.s.time += 1
		if hold == 0: world.tick()
	ticked.emit()

func _process(_d: float) -> void:
	post.set_shader_parameter("t", fmod(t / 60.0, 1000.0))
	if world: world.show_now()
