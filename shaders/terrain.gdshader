shader_type canvas_item;
render_mode unshaded;
// Draws the whole terrain with one rectangle: two index textures hold four 16-bit tile ids for every 8x8 square.
uniform sampler2D atlas : filter_nearest;
uniform sampler2D ia : filter_nearest;
uniform sampler2D ib : filter_nearest;
uniform int anim_n = 1;
uniform int anim_f = 0;
uniform ivec2 size = ivec2(1, 1);
uniform vec4 outside : source_color = vec4(0.03, 0.03, 0.06, 1.0);
varying vec2 wp;
void vertex() { wp = VERTEX; }
vec4 tile(int id, ivec2 p) {
	if (id <= anim_n) id += anim_f * anim_n;
	id -= 1;
	return texelFetch(atlas, ivec2((id % 32) * 8, (id / 32) * 8) + p, 0);
}
void fragment() {
	ivec2 p = ivec2(floor(wp));
	ivec2 c = ivec2(p.x >> 3, p.y >> 3);
	if (p.x < 0 || p.y < 0 || c.x >= size.x || c.y >= size.y) {
		COLOR = outside;
	} else {
		ivec2 q = p - c * 8;
		ivec4 a = ivec4(round(texelFetch(ia, c, 0) * 255.0));
		ivec4 b = ivec4(round(texelFetch(ib, c, 0) * 255.0));
		vec3 col = outside.rgb;
		int i0 = a.r + a.g * 256;
		int i1 = a.b + a.a * 256;
		int i2 = b.r + b.g * 256;
		int i3 = b.b + b.a * 256;
		if (i0 > 0) { vec4 t = tile(i0, q); col = mix(col, t.rgb, t.a); }
		if (i1 > 0) { vec4 t = tile(i1, q); col = mix(col, t.rgb, t.a); }
		if (i2 > 0) { vec4 t = tile(i2, q); col = mix(col, t.rgb, t.a); }
		if (i3 > 0) { vec4 t = tile(i3, q); col = mix(col, t.rgb, t.a); }
		COLOR = vec4(col, 1.0);
	}
}
