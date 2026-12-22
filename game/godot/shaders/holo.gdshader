shader_type spatial;
render_mode unshaded, blend_add, cull_back, shadows_disabled, depth_draw_never, fog_disabled;
instance uniform vec4 tint = vec4(.3, .7, 1.0, 1.0);
uniform float pitch = 40.0;
varying vec3 lp;
void vertex() { lp = VERTEX; }
void fragment() {
	float r = 1.0 - abs(dot(normalize(NORMAL), normalize(VIEW)));
	float s = .65 + .35 * sin(lp.x / pitch * 6.283 - TIME * 6.0), g = step(.04, fract(sin(floor(TIME * 14.0) + floor(lp.x / pitch * .2)) * 43758.5));
	ALBEDO = tint.rgb * (pow(r, 1.8) * .9 + .06) * s * g * tint.a;
}
