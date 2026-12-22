shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never, fog_disabled;
instance uniform float power = 0.0;
instance uniform float gain = .95;
instance uniform vec3 tint = vec3(.35, .6, 1.0);
void fragment() {
	float t = clamp(UV.y * 2., 0., 1.), side = pow(abs(dot(normalize(NORMAL), normalize(VIEW))), 2.4);
	float dia = .75 + .25 * sin(t * 70. - TIME * 60.) * exp(-t * 7.);
	float i = side * pow(1. - t, 1.9) * dia * (0.92 + .08 * sin(TIME * 93.));
	ALBEDO = mix(tint, vec3(1.), .45 * exp(-t * 12.)) * i * power * gain;
}
