shader_type canvas_item;
render_mode unshaded;
// The low-resolution picture under the menus: colour moods, fades, blocks, waves.
uniform sampler2D scr : hint_screen_texture, filter_nearest, repeat_disable;
uniform float fade = 0.0;
uniform vec4 fade_col : source_color = vec4(0.0, 0.0, 0.0, 1.0);
uniform float mosaic = 1.0;
uniform float grey = 0.0;
uniform float place = 0.0; // this place is grey (grey= on the map); what Art.keep_mat drew has alpha 0 and keeps its colour
uniform vec4 tint : source_color = vec4(1.0);
uniform float wave = 0.0;
uniform float t = 0.0;
void fragment() {
	vec2 size = 1.0 / SCREEN_PIXEL_SIZE;
	vec2 px = floor(SCREEN_UV * size);
	if (mosaic > 1.0) px = floor(px / mosaic) * mosaic + floor(mosaic * 0.5);
	if (wave > 0.0) px.x += floor(sin(px.y * 0.13 + t * 3.0) * wave + 0.5);
	vec4 s = texture(scr, (px + 0.5) / size);
	vec3 c = s.rgb;
	if (s.a > 0.5) c = mix(c, mix(vec3(dot(c, vec3(0.3, 0.55, 0.15))), vec3(0.55, 0.58, 0.68), 0.2), place);
	float l = dot(c, vec3(0.3, 0.55, 0.15));
	c = mix(c, mix(vec3(l), vec3(0.55, 0.58, 0.68), 0.2), grey) * tint.rgb;
	COLOR = vec4(mix(c, fade_col.rgb, floor(fade * 16.0 + 0.5) / 16.0), 1.0);
}
