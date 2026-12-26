// Soot where it burned: laid from a box onto whatever stands in it, floor, racks and walls alike. Embers glow in it as long as it is hot.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, depth_test_disabled, cull_front, shadows_disabled;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;
uniform float burnt = 0.0;          // the most it has burned so far
uniform float heat = 0.0;
uniform float left = 1.0;           // washed off slowly
varying flat mat4 back; varying flat vec4 own;
void vertex() { back = inverse(MODEL_MATRIX); own = INSTANCE_CUSTOM; }
void fragment() {
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, textureLod(depth, SCREEN_UV, 0.0).r, 1.0); vec3 w = (INV_VIEW_MATRIX * vec4(v.xyz / v.w, 1.0)).xyz, p = (back * vec4(w, 1.0)).xyz * 2.0;
	float k = smoothstep(own.x, own.x + .3, burnt), r = length(vec3(p.x, (p.y + 1.0) * .5, p.z)); if (r > 1.0 || k <= 0.0) discard;
	float n = texture(noise, w.xz * .31 + w.y * .23 + own.z).r * .6 + texture(noise, w.zy * .9 + w.x * .7).r * .4, a = smoothstep(1.0, .45, r + (n - .45) * .95) * k * left * .93;
	float hot = smoothstep(.16, .0, abs(n - .47)) * smoothstep(own.x, own.x + .25, heat) * smoothstep(.75, .2, r) * step(p.y, -.55) * (.6 + .4 * sin(TIME * 2.3 + n * 40.0));
	ALBEDO = vec3(.006, .0055, .005) * a + vec3(1.3, .22, .02) * hot * a; ALPHA = a;
}
