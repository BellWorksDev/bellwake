class_name Fog
extends Node2D
## The Murk: every bank of fog in the place, drawn as one so that banks which touch flow together. World.fog; the thing on the map is Props.Murk.
## Flat steps of see-through and of colour, no smooth fading; the rim creeps. With the Vigil Lantern a clearing goes with her.

const MOST := 16
const CLEAR := 36.0                  # how far the lantern pushes it back
const CODE := "shader_type canvas_item;
uniform sampler2D noise : repeat_enable, filter_nearest;
uniform vec4 bank[16];
uniform vec4 clip[16];
uniform float thin[16];
uniform int n = 0;
uniform float t = 0.0;
uniform vec2 her;
uniform float hole = 0.0;
uniform float warm = 0.0;
uniform float surge = 0.0;
varying vec2 at;
void vertex() { at = VERTEX; }
float sd(vec2 q, vec4 r) {
	vec2 h = (r.zw - r.xy) * 0.5;
	float c = min(12.0, min(h.x, h.y));
	vec2 d = abs(q - (r.xy + r.zw) * 0.5) - h + c;
	return c - length(max(d, 0.0)) - min(max(d.x, d.y), 0.0);
}
void fragment() {
	vec2 q = floor(at) + 0.5;
	float d = -99.0;
	for (int i = 0; i < n; i++) {
		if (q.x < clip[i].x || q.y < clip[i].y || q.x > clip[i].z || q.y > clip[i].w) continue;
		d = max(d, sd(q, bank[i]) - thin[i]);
	}
	if (d < -24.0) discard;
	d += surge * 13.0 * max(0.0, 1.0 - distance(q, her) / 44.0);
	vec2 g = floor(q);
	float a = texture(noise, (g + floor(vec2(t * 0.11, t * 0.04))) / 128.0).r;
	float b = texture(noise, (g * vec2(1.0, 1.6) + floor(vec2(-t * 0.07, t * 0.05)) + 57.0) / 128.0).r;
	float s = d + (a + b - 1.0) * 17.0;
	float e = distance(q, her) - hole + (a - 0.5) * 14.0;
	float glow = 0.0;
	if (hole > 0.0) { glow = warm * step(e, 11.0) * step(0.0, s); s = min(s, e); }
	float al = s > 17.0 ? 0.94 : s > 9.0 ? 0.81 : s > 2.0 ? 0.56 : s > -5.0 ? 0.31 : 0.0;
	// lit from above, like the crowns of trees: light where a billow begins, shade under it
	float a2 = texture(noise, (g + vec2(-2.0, -5.0) + floor(vec2(t * 0.11, t * 0.04))) / 128.0).r;
	float b2 = texture(noise, ((g + vec2(-2.0, -5.0)) * vec2(1.0, 1.6) + floor(vec2(-t * 0.07, t * 0.05)) + 57.0) / 128.0).r;
	float v = (a - a2) * 1.3 + (b - b2) * 0.7 + (a + b - 1.0) * 0.12;
	vec3 c = v > 0.13 ? vec3(0.76, 0.82, 0.79) : v > 0.03 ? vec3(0.67, 0.74, 0.72) : v > -0.09 ? vec3(0.59, 0.66, 0.66) : vec3(0.52, 0.59, 0.61);
	c = mix(c, c * vec3(1.32, 1.12, 0.78), glow);
	COLOR = vec4(c, al);
}"

class Bank:
	var who: Actor
	var r := Rect2()                 # where it is
	var wide := Rect2()              # the same, drawn on past the edge of the place, so that it has no rim there
	var clip := Rect2()
	var k := 0.0                     # 0 not there, 1 full

var w: World
var banks: Array[Bank] = []
var hole := 0.0
var surge := 0.0                     # she walked against it: it swells toward her, 1 to 0
var mat := ShaderMaterial.new()

func setup(world: World) -> void:
	w = world
	z_index = 9                      # over every figure, under sparks and the dark
	var s := Shader.new()
	s.code = CODE
	mat.shader = s
	var f := FastNoiseLite.new()
	f.seed = 7
	f.frequency = 0.03
	f.fractal_octaves = 3
	mat.set_shader_parameter("noise", ImageTexture.create_from_image(f.get_seamless_image(128, 128)))
	material = mat

func put(who: Actor, r: Rect2, bounds: Rect2, now: bool) -> void:
	var b := Bank.new()
	b.who = who
	b.r = r
	b.k = 1.0 if now else 0.0
	var a := r.position
	var z := r.end
	var ca := a - Vector2(30, 30)
	var cz := z + Vector2(30, 30)
	if a.x <= bounds.position.x: ca.x = a.x; a.x -= 60
	if a.y <= bounds.position.y: ca.y = a.y; a.y -= 60
	if z.x >= bounds.end.x: cz.x = z.x; z.x += 60
	if z.y >= bounds.end.y: cz.y = z.y; z.y += 60
	b.wide = Rect2(a, z - a)
	b.clip = Rect2(ca, cz - ca)
	banks.append(b)

func inside(q: Vector2) -> bool:
	for b in banks: if b.k > 0.5 and b.r.has_point(q): return true
	return false

func tick() -> void:
	surge = maxf(0.0, surge - 1.0 / 50)
	if banks.is_empty(): return
	for b in banks.duplicate():
		var there: bool = is_instance_valid(b.who) and not b.who.gone
		b.k = move_toward(b.k, 1.0 if there else 0.0, 1.0 / 90)
		if b.k <= 0.0 and not there: banks.erase(b)
	var lamp := Game.gear("lantern")
	hole = move_toward(hole, CLEAR if lamp else (22.0 if inside(w.pl.p) else 0.0), 1.5)      # a scene may lead her in without it: she stays seen

func _process(_d: float) -> void:
	visible = not banks.is_empty()
	if not visible: return
	var v := Rect2(w.cam.floor(), w.vs).grow(40)
	var bs: Array[Vector4] = []
	var cs: Array[Vector4] = []
	var ts: Array[float] = []
	for b in banks:
		if bs.size() == MOST: break
		if not v.intersects(b.r): continue
		bs.append(Vector4(b.wide.position.x, b.wide.position.y, b.wide.end.x, b.wide.end.y))
		cs.append(Vector4(b.clip.position.x, b.clip.position.y, b.clip.end.x, b.clip.end.y))
		ts.append((1.0 - b.k) * (minf(b.wide.size.x, b.wide.size.y) / 2 + 24))
	var n := bs.size()
	bs.resize(MOST); cs.resize(MOST); ts.resize(MOST)
	mat.set_shader_parameter("bank", bs)
	mat.set_shader_parameter("clip", cs)
	mat.set_shader_parameter("thin", ts)
	mat.set_shader_parameter("n", n)
	mat.set_shader_parameter("t", float(w.t))
	mat.set_shader_parameter("her", w.pl.p.floor() - Vector2(0, 11))
	mat.set_shader_parameter("hole", hole)
	mat.set_shader_parameter("surge", sin(surge * PI))
	mat.set_shader_parameter("warm", 1.0 if Game.gear("lantern") else 0.0)
	queue_redraw()

func _draw() -> void:
	draw_rect(Rect2(w.cam.floor(), w.vs).grow(8), Color.WHITE)
