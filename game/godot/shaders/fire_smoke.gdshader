// Smoke lying under a ceiling: the way of a look through it is added up, as far as the first solid thing. A box is drawn from behind, so it works from within too.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, depth_test_disabled, cull_front, shadows_disabled;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
#ifndef FAST
uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;
#endif
uniform vec3 lo = vec3(-1.0); uniform vec3 hi = vec3(1.0);          // the box, in its own axes
uniform float low = 2.0;          // how far down it hangs
uniform float thick = 0.0;
uniform vec4 from = vec4(0.0);    // where it comes from; w: how far it reaches, 0 everywhere
uniform float glow = 0.0;         // of the fire
uniform float tint = 1.0;         // how much of the lamps' light there is
uniform int steps = 6;
global uniform vec4 in_white; global uniform vec4 in_red;
varying vec3 q; varying flat vec3 eye;
void vertex() { q = VERTEX; eye = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz; }
void fragment() {
	vec3 d = normalize(q - eye), a = vec3(lo.x, low - .45, lo.z), inv = 1.0 / (d + vec3(1e-5)), t0 = (a - eye) * inv, t1 = (hi - eye) * inv, n0 = min(t0, t1), n1 = max(t0, t1); float s = max(max(n0.x, n0.y), max(n0.z, 0.0)), e = min(n1.x, min(n1.y, n1.z));
#ifndef FAST
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, textureLod(depth, SCREEN_UV, 0.0).r, 1.0); e = min(e, length(v.xyz / v.w));
#endif
	if (e <= s) discard;
	float st = (e - s) / float(steps), through = 1.0; vec3 light = vec3(0.0), lamps = in_white.rgb * in_white.a * .030 * tint + in_red.rgb * in_red.a * .035;
	float j = fract(52.98 * fract(dot(FRAGCOORD.xy, vec2(.0671, .00584)))) * .5 + .25;
	for (int i = 0; i < steps; i++) {
		vec3 p = eye + d * (s + st * (float(i) + j)); vec2 w = p.xz * .085 + vec2(TIME * .011, TIME * -.017); float n = textureLod(noise, w + p.y * .05, 0.0).r, m = textureLod(noise, w * 2.7 - TIME * .012 + p.y * .13, 0.0).r;
		float o = smoothstep(-.45, 1.0, p.y - low + (n - .5) * 1.3) * (.25 + 1.5 * n * m * 2.0), r2 = dot(p - from.xyz, p - from.xyz); if (from.w > 0.0) o *= exp(-r2 / (from.w * from.w));
		float x = exp(-o * thick * st); light += through * (1.0 - x) * (lamps * (.6 + .7 * m) + vec3(1.0, .30, .055) * glow / (1.2 + r2 * .55) + .003); through *= x;
	}
	ALBEDO = light; ALPHA = 1.0 - through;
}
