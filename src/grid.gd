class_name Grid extends Node2D
## The ground: what every 16x16 cell is, how it looks (automatic edges), and whether you can stand on it.

const T := 16
static var META: Dictionary = {}
static var GN: PackedStringArray = []      # ground names; index = value in g
static var WN: PackedStringArray = [""]    # wall names; 0 = no wall
static var DN: PackedStringArray = [""]    # deco names; 0 = none
static var GI := {}
static var WI := {}
static var DI := {}
static var pri := PackedInt32Array()
static var soft := PackedByteArray()
static var over_kind := PackedByteArray()  # 0 land 1 water 2 pit 3 lava
static var fr: Array = []                  # fr[ground][over] = start id or 0
static var cut := PackedInt32Array()       # a corner bit of each ground, laid on the round corner of a higher one
static var arc: Array = []                 # arc[ground][0 on land, 1 on water or a drop] = its edge line there, or 0
static var gv: Array = []                  # variants
static var bloom := PackedInt32Array()     # how many of them, at the end, are flowers
static var wtop := PackedInt32Array()
static var wface := PackedInt32Array()
static var wtree := PackedByteArray()
static var dstart := PackedInt32Array()
static var patch := PackedByteArray()     # 1 = tall grass or wheat: drawn with edges, by its neighbours

var w := 0
var h := 0
var g := PackedByteArray()
var wl := PackedByteArray()
var d := PackedByteArray()
var f := PackedByteArray()     # F_* flags
var la := PackedByteArray()
var lb := PackedByteArray()
var ta: ImageTexture
var tb: ImageTexture
var mat: ShaderMaterial
var dirty := false
var was := {}                 # cell -> [ground, wall, deco, flags] before a `swap` changed it
var view := Rect2(0, 0, 320, 180)

const F_SOLID := 1     # something is standing here (placed by props)
const F_TIDE := 2      # tidal flat
const F_FLOAT := 4     # pontoon
const F_NOFOE := 8     # monsters keep out
const F_LOW := 16      # solid for walkers, but shots and lines pass over

static func setup() -> void:
	if not META.is_empty(): return
	META = JSON.parse_string(FileAccess.get_file_as_string("res://art/tiles.json"))
	var G: Dictionary = META.ground
	for k: String in G:
		GI[k] = GN.size(); GN.append(k)
		pri.append(int(G[k].pri)); soft.append(1 if G[k].soft else 0)
		over_kind.append(1 if k in ["deep", "shallow"] else 2 if k == "pit" else 3 if k == "lava" else 0)
		var v := PackedInt32Array()
		for i in G[k].v: v.append(int(i))
		gv.append(v); bloom.append(int(G[k].bloom))
	for k: String in G:
		var src: Dictionary = META.fringe.get(k, {})
		if src.is_empty() and not G[k].soft: src = META.fringe.hard
		var land := int(src.get("land", 0))
		fr.append(PackedInt32Array([land, int(src.get("water", land)), int(src.get("pit", land)), int(src.get("lava", land))]))
		cut.append(int(META.cut[k]))
		var ar: Array = META.arc.get(k, [0, 0])
		arc.append(PackedInt32Array([int(ar[0]), int(ar[1])]))
	wtop.append(0); wface.append(0); wtree.append(0); dstart.append(0); patch.append(0)
	for k: String in META.wall:
		WI[k] = WN.size(); WN.append(k)
		wtop.append(int(META.wall[k].top)); wface.append(int(META.wall[k].face)); wtree.append(1 if META.wall[k].tree else 0)
	for k: String in META.deco:
		DI[k] = DN.size(); DN.append(k); dstart.append(int(META.deco[k])); patch.append(1 if k in META.patch else 0)

func make(cw: int, ch: int) -> void:
	setup()
	w = cw; h = ch
	g.resize(w * h); wl.resize(w * h); d.resize(w * h); f.resize(w * h)
	la.resize(w * h * 16); lb.resize(w * h * 16)

func build() -> void:
	for y in h:
		for x in w: _cell(x, y)
	ta = ImageTexture.create_from_image(Image.create_from_data(w * 2, h * 2, false, Image.FORMAT_RGBA8, la))
	tb = ImageTexture.create_from_image(Image.create_from_data(w * 2, h * 2, false, Image.FORMAT_RGBA8, lb))
	mat = ShaderMaterial.new()
	mat.shader = load("res://shaders/terrain.gdshader")
	mat.set_shader_parameter("atlas", load("res://art/tiles.png"))
	mat.set_shader_parameter("ia", ta)
	mat.set_shader_parameter("ib", tb)
	mat.set_shader_parameter("anim_n", int(META.anim))
	mat.set_shader_parameter("size", Vector2i(w * 2, h * 2))
	material = mat

func _draw() -> void:
	draw_rect(view, Color.WHITE)

func show_view(r: Rect2) -> void:
	if r != view:
		view = r
		queue_redraw()

func flush() -> void:
	if dirty and ta:
		dirty = false
		ta.update(Image.create_from_data(w * 2, h * 2, false, Image.FORMAT_RGBA8, la))
		tb.update(Image.create_from_data(w * 2, h * 2, false, Image.FORMAT_RGBA8, lb))

static func hsh(x: int, y: int) -> int:
	var n := (x * 374761393 + y * 668265263) & 0x7fffffff
	n = ((n ^ (n >> 13)) * 1274126177) & 0x7fffffff
	return (n ^ (n >> 16)) & 0x7fffffff

## flowers grow in loose groups, about every second 8 x 7 field has one
static func _sown(x: int, y: int, hs: int) -> bool:
	var by := y / 7
	var xx := x + (by % 3) * 3
	var c := hsh(xx / 8 + 911, by + 377)
	if c % 100 > 58: return false
	var dx := xx % 8 - 2 - (c >> 7) % 4
	var dy := y % 7 - 2 - (c >> 11) % 3
	var r := dx * dx + dy * dy * 2
	return r < 3 + (c >> 15) % 6 and (hs >> 16) % 10 < 7

func _wall(x: int, y: int) -> int:
	if x < 0 or y < 0 or x >= w or y >= h: return 255
	return wl[y * w + x]

## how a cell shows its wall: -1 no wall, 0 lower half of the front, 1 upper half, 2 the top. A lower number stands further back.
func _mode(x: int, y: int) -> int:
	if _wall(x, y) == 0: return -1
	return 0 if _wall(x, y + 1) == 0 else 1 if _wall(x, y + 2) == 0 else 2

## the wall tile of quarter q of a cell in mode m; s = edge state of a top (0 to 4), an odd one ends at the side
func _wtile(x: int, y: int, m: int, q: int, s: int) -> int:
	var k := _wall(x, y)
	if m == 2: return wtop[k] + s * 4 + q
	var row := 16 if q < 2 and _wall(x, y - 1) == 0 else (8 if m == 0 else 0) + (q >> 1) * 4
	return wface[k] + row + (q & 1) * 2 + (s & 1)

func _put(a: PackedByteArray, i: int, id: int) -> void:
	a[i] = id & 255; a[i + 1] = id >> 8

func _cell(x: int, y: int) -> void:
	var i := y * w + x
	var k := g[i]
	var vs: PackedInt32Array = gv[k]
	var hs := hsh(x, y)
	var nb := bloom[k]
	var np := vs.size() - nb
	var base := vs[0] if np < 2 or hs % 100 < 45 else vs[1 + (hs >> 8) % (np - 1)]
	if nb and _sown(x, y, hs): base = vs[np + (hs >> 8) % nb]
	var ov := over_kind[k]
	var p0 := pri[k]
	var xm := maxi(x - 1, 0); var xp := mini(x + 1, w - 1)
	var ym := maxi(y - 1, 0) * w; var yp := mini(y + 1, h - 1) * w
	var y0 := y * w
	var wk := wl[i]
	var st := _mode(x, y)
	var back := wk != 0 and _wall(x, y - 1) == 0
	var dk := d[i]
	var sh := 0
	if dk == 0 and wk == 0 and ov == 0:
		var sl := x > 0 and _wall(x - 1, y) != 0
		if y > 0 and _wall(x, y - 1) != 0: sh = 3 if sl else 1 if x == 0 or _wall(x - 1, y - 1) != 0 else 4
		elif sl: sh = 2
	for q in 4:
		var qx := q & 1
		var qy := q >> 1
		var o := ((y * 2 + qy) * w * 2 + x * 2 + qx) * 4
		var hx := xp if qx else xm
		var vy := yp if qy else ym
		var a := g[y0 + hx]
		var b := g[vy + x]
		var c := g[vy + hx]
		var f0 := 0; var f1 := 0; var p1 := -1; var f2 := 0; var p2 := -1      # up to three higher grounds, lowest first
		if a != k or b != k or c != k:
			for n: int in [a, b, c]:
				var pn := pri[n]
				if pn <= p0 or pn == p1 or pn == p2: continue
				if fr[n][ov] == 0: continue
				var state := (1 if a == n else 0) + (2 if b == n else 0)
				if state == 0: state = 4
				elif state < 3 and c != n: state += 4      # beside an outer corner
				var id: int = fr[n][ov] + (state - 1) * 4 + q
				if pn > p2: f0 = f1; f1 = f2; p1 = p2; f2 = id; p2 = pn
				elif pn > p1: f0 = f1; f1 = id; p1 = pn
				else: f0 = id
			if f1 == 0 and f2 == 0 and arc[k][0] and pri[a] < p0 and pri[b] < p0 and pri[c] < p0:
				var lo := a if pri[a] >= pri[b] else b
				f1 = cut[lo] + q if over_kind[lo] == 0 or qy == 0 else 0
				f2 = arc[k][1 if over_kind[lo] else 0] + q
		var t := 0
		if st >= 0:
			var nx := x + (1 if qx else -1)
			var nm := _mode(nx, y)
			var s := (1 if nm < st else 0) + (2 if back and qy == 0 else 0)       # the neighbour stands further back or is open
			if s == 0 and qy == 0 and _wall(nx, y - 1) == 0: s = 4
			if nm >= 0 and nm < st: f2 = _wtile(nx, y, nm, q, 2 if qy == 0 and _wall(nx, y - 1) == 0 else 0)       # show that wall behind the rounded side
			t = _wtile(x, y, st, q, s)
		elif sh: t = dstart[DI.shadow] + (sh - 1) * 4 + q
		elif dk and patch[dk]:
			var eh := d[y0 + hx] != dk
			var ev := d[vy + x] != dk
			var s := (1 if eh else 0) + (2 if ev else 0)
			if s == 0 and d[vy + hx] != dk: s = 4
			t = dstart[dk] + (hs >> 5 & 1) * 20 + s * 4 + q
		elif dk: t = dstart[dk] + q
		elif f0: t = f2; f2 = f1; f1 = f0      # three grounds meet: the free top layer takes the highest
		_put(la, o, base + q)
		_put(la, o + 2, f1)
		_put(lb, o, f2)
		_put(lb, o + 2, t)

func redo(x: int, y: int) -> void:
	for yy in range(maxi(y - 2, 0), mini(y + 2, h)):
		for xx in range(maxi(x - 1, 0), mini(x + 2, w)): _cell(xx, yy)
	dirty = true

func inside(x: int, y: int) -> bool: return x >= 0 and y >= 0 and x < w and y < h
func ground(x: int, y: int) -> String: return GN[g[y * w + x]] if inside(x, y) else ""
func deco(x: int, y: int) -> String: return DN[d[y * w + x]] if inside(x, y) else ""
func wall(x: int, y: int) -> bool: return not inside(x, y) or wl[y * w + x] != 0
func flag(x: int, y: int, m: int) -> bool: return inside(x, y) and (f[y * w + x] & m) != 0
func set_flag(x: int, y: int, m: int, on := true) -> void:
	if inside(x, y): f[y * w + x] = (f[y * w + x] | m) if on else (f[y * w + x] & ~m)
func set_ground(x: int, y: int, k: String) -> void:
	if inside(x, y) and g[y * w + x] != GI[k]: g[y * w + x] = GI[k]; redo(x, y)
func set_wall(x: int, y: int, k: String) -> void:
	if inside(x, y): wl[y * w + x] = WI.get(k, 0); redo(x, y)
func set_deco(x: int, y: int, k: String) -> void:
	if inside(x, y): d[y * w + x] = DI.get(k, 0); redo(x, y)

func set_tide(high: bool) -> void:
	var any := false
	for i in w * h:
		if f[i] & (F_TIDE | F_FLOAT):
			any = true
			g[i] = GI[("deep" if high else "wet") if f[i] & F_TIDE else ("planks" if high else "deep")]
	if not any: return
	for y in h:
		for x in w:
			for yy in range(maxi(y - 1, 0), mini(y + 2, h)):
				if f[yy * w + x] & 6 or (x > 0 and f[yy * w + x - 1] & 6) or (x < w - 1 and f[yy * w + x + 1] & 6):
					_cell(x, y); break
	dirty = true
