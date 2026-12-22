shader_type spatial;
// Energy running round an inertia coil; white-blue while borrowing, red when the debt is high.
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never, fog_disabled;
instance uniform float power = 0.0;
instance uniform float debt = 0.0;
instance uniform float dir = 1.0;
void fragment() {
	float a = UV.x * 6.2832, side = pow(abs(dot(normalize(NORMAL), normalize(VIEW))), 1.5);
	float s = pow(.5 + .5 * sin(a * 3.0 + dir * TIME * 9.0), 4.0) + .5 * pow(.5 + .5 * sin(a * 11.0 - dir * TIME * 17.0), 8.0);
	ALBEDO = mix(vec3(.4, .62, 1.6), vec3(1.7, .25, .08), smoothstep(.35, 1.0, debt)) * (s * 1.6 + .12) * side * power;
}
