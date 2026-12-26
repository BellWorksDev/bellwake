shader_type canvas_item;
render_mode unshaded;
// Last step, at full size: 15-bit colour, and the optional handheld-screen look.
uniform float lcd = 0.0;
uniform float scale = 4.0;
void fragment() {
	vec3 c = floor(texture(TEXTURE, UV).rgb * 31.0 + 0.5) / 31.0;
	if (lcd > 0.0) {
		vec2 q = fract(UV / TEXTURE_PIXEL_SIZE) * scale;
		float g = (q.x < 1.0 || q.y < 1.0) ? 1.0 - 0.28 * lcd : 1.0;
		c = mix(c, pow(c, vec3(1.15)) * vec3(1.0, 0.98, 0.94), lcd) * g;
	}
	COLOR = vec4(c, 1.0);
}
