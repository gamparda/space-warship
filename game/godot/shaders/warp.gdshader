shader_type spatial;
// Distortion field: bends whatever is behind it, most at the rim.
render_mode unshaded, cull_back, shadows_disabled, depth_draw_never, fog_disabled;
uniform sampler2D scr : hint_screen_texture, filter_linear_mipmap, repeat_disable;
instance uniform float power = 0.0;
instance uniform float load = 0.0;
varying vec3 lp;
void vertex() { lp = VERTEX; }
void fragment() {
	float f = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), rim = 1.0 - f;
	float w = sin(lp.x * 26.0 - TIME * 2.6) * .5 + sin(lp.y * 31.0 + TIME * 2.1) * .3 + sin(lp.z * 23.0 - TIME * 1.7) * .3;
	vec2 n = normalize(NORMAL).xy; n.y = -n.y;
	float bend = (pow(rim, 3.0) * .16 + .0045 * w * rim) * power * (1.0 + load);
	vec2 u = SCREEN_UV - n * bend;
	vec3 c = vec3(textureLod(scr, u - n * bend * .10, 0.).r, textureLod(scr, u, 0.).g, textureLod(scr, u + n * bend * .10, 0.).b);
	float edge = smoothstep(.0, .10, f);
	c += mix(vec3(.16, .20, .75), vec3(1.3, .32, .16), load) * (pow(rim, 5.0) * .75 + pow(rim, 2.0) * .05 * (1. + w)) * power * edge;
	ALBEDO = c; ALPHA = smoothstep(0.0, .04, f) * clamp(power * 4.0, 0.0, 1.0);
}
