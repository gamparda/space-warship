shader_type spatial;
// The gas between us and everything else: whatever is far behind it goes, ships last of all as shadows. Gunfire lights it up from inside (light scattered on the way from a point: worked out, not stepped through).
render_mode unshaded, blend_premul_alpha, depth_draw_never, depth_test_disabled, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable; uniform sampler2D gas_a : filter_linear, repeat_enable; uniform sampler2D gas_b : filter_linear, repeat_enable; uniform float mixed = 0.;
uniform float near_ = 2500.; uniform float reach = 13000.; uniform float gain = 1.; uniform float clearing = .16;          // near_: up to here one sees well; reach: from there on two thirds are gone; clearing: how much of the sky still shines through
uniform vec4 fl[8]; uniform vec3 fc[8]; uniform int fn = 0;          // flashes: where, how wide; their light
varying vec3 ray;
void vertex() { POSITION = vec4(VERTEX.xy * 2., 1e-7, 1.); vec4 v = INV_PROJECTION_MATRIX * vec4(VERTEX.xy * 2., .5, 1.); ray = mat3(INV_VIEW_MATRIX) * (v.xyz / v.w); }
void fragment() {
	vec3 D = normalize(ray); float z = texture(depth_tex, SCREEN_UV).r; vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2. - 1., z, 1.); bool sky = z < 1e-7; float d = sky ? 9e4 : length(v.xyz / v.w);
	vec2 uv = vec2(atan(D.z, D.x) / TAU + .5, .5 - asin(clamp(D.y, -1., 1.)) / PI); vec4 g = mixed <= 0. ? textureLod(gas_a, uv, 0.) : mixed >= 1. ? textureLod(gas_b, uv, 0.) : mix(textureLod(gas_a, uv, 0.), textureLod(gas_b, uv, 0.), mixed);          // the other one may not have been painted yet: nothing times rubbish is still rubbish
	 float x = max(0., d - near_) / reach * g.a, al = 1. - exp(-x); if (sky) al = 1. - clearing * exp(-max(0., g.a - .55) * 5.);
	vec3 c = g.rgb * gain * al; vec3 eye = CAMERA_POSITION_WORLD;
	for (int i = 0; i < fn; i++) {
		vec3 F = fl[i].xyz - eye; float b = dot(F, D), h2 = max(0., dot(F, F) - b * b) + fl[i].w * fl[i].w, h = sqrt(h2); if (h > fl[i].w * 26.) continue;
		float s = (atan((d - b) / h) + atan(b / h)) / h * fl[i].w; c += fc[i] * s * (.2 + .8 * g.a * g.a) * exp(-length(F) / (reach * 1.7)) * min(1., 1.7 * fl[i].w / h) * smoothstep(26., 6., h / fl[i].w) * .42;
	}
	ALBEDO = c; ALPHA = al;
}
