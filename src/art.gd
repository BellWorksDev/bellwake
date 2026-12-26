extends Node
## Sprite sheets and small drawing helpers. Sheets come from art/sprites.json (made by tools/art).

var S: Dictionary = {}
var _tex := {}
var flash_mat: ShaderMaterial
var grey_mat: ShaderMaterial
var keep_mat: ShaderMaterial          # marks its pixels (alpha 0) so that a grey place spares them, see post.gdshader
var add_mat: CanvasItemMaterial

func _enter_tree() -> void:
	S = JSON.parse_string(FileAccess.get_file_as_string("res://art/sprites.json"))
	flash_mat = _mk("COLOR = vec4(mix(COLOR.rgb, vec3(1.0, 0.97, 0.88), 0.85), COLOR.a);")
	grey_mat = _mk("float l = dot(COLOR.rgb, vec3(0.3, 0.55, 0.15)); COLOR = vec4(mix(vec3(l), vec3(0.55, 0.58, 0.68), 0.35), COLOR.a);")
	keep_mat = _mk("if (COLOR.a < 0.5) discard; COLOR.a = 0.0;", ", blend_disabled")
	add_mat = CanvasItemMaterial.new()
	add_mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD

func _mk(code: String, mode := "") -> ShaderMaterial:
	var s := Shader.new()
	s.code = "shader_type canvas_item;\nrender_mode unshaded%s;\nvoid fragment() { %s }" % [mode, code]
	var m := ShaderMaterial.new()
	m.shader = s
	return m

func tex(n: String) -> Texture2D:
	if not _tex.has(n): _tex[n] = load("res://art/spr/%s.png" % n)
	return _tex[n]

func has(n: String) -> bool: return S.has(n)
func has_anim(n: String, a: String) -> bool: return S.has(n) and S[n].a.has(a)

func frame(n: String, a: String, i := 0) -> Rect2:
	var s: Dictionary = S[n]
	var fs: Array = s.a[a].f if s.a.has(a) else [0]
	var k := int(fs[i % fs.size()])
	return Rect2((k % int(s.cols)) * int(s.w), (k / int(s.cols)) * int(s.h), int(s.w), int(s.h))

func frame_t(n: String, a: String, t: float) -> Rect2:
	var s: Dictionary = S[n]
	return frame(n, a, int(t * float(s.a[a].fps)) if s.a.has(a) else 0)

func draw(ci: CanvasItem, n: String, a: String, i: int, p: Vector2, mod := Color.WHITE) -> void:
	var r := frame(n, a, i)
	ci.draw_texture_rect_region(tex(n), Rect2(p - Vector2(S[n].ox, S[n].oy), r.size), r, mod)

# --- words: the pixel font, drawn from inside a node's _draw

var _f := {}

func font() -> Dictionary:
	if _f.is_empty(): _f = JSON.parse_string(FileAccess.get_file_as_string("res://art/font.json"))
	return _f

func width(t: String) -> int:
	var n := 0
	for c in t: n += 4 if c == " " else int(font().g.get(c, font().g["?"])[1]) + 1
	return maxi(n - 1, 0)

func text(ci: CanvasItem, at: Vector2, t: String, c := Color.WHITE, sh := Color(0.09, 0.08, 0.17)) -> void:
	## at = top left; sh = shadow (transparent for none)
	var f := font()
	if not _tex.has("_font"): _tex["_font"] = load("res://art/font.png")
	for k in 2:
		if k == 0 and sh.a == 0: continue
		var x := at.x
		for ch in t:
			if ch == " ": x += 4; continue
			var g: Array = f.g.get(ch, f.g["?"])
			var src := Rect2(int(g[0]) % int(f.cols) * f.cw, int(g[0]) / int(f.cols) * f.ch, g[1], f.ch)
			for o: Vector2 in ([Vector2(1, 0), Vector2(0, 1), Vector2(1, 1)] if k == 0 else [Vector2.ZERO]):
				ci.draw_texture_rect_region(_tex["_font"], Rect2(Vector2(x, at.y) + o, src.size), src, sh if k == 0 else c)
			x += int(g[1]) + 1
