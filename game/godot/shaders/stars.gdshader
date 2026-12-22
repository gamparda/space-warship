shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Every star from the catalogue as a point: its place, brightness and colour as seen from where we are.
uniform vec3 at_ly;                        // where we are, light years
uniform float gain = 1.;
uniform float streak = 0.;                 // in the tunnel the near ones draw out
varying vec3 col;
void vertex() {
	vec3 d = VERTEX - at_ly; float l = length(d); float m = CUSTOM0.x + 5. * log(max(l, 1e-4) / 32.6156) / log(10.);
	float f = pow(10., -.4 * (m - 6.)) * gain; col = COLOR.rgb;
	vec4 p = PROJECTION_MATRIX * vec4(mat3(VIEW_MATRIX) * (d / max(l, 1e-4)), 1.);
	float px = clamp(pow(f, .28) * 1.15, 1.2, 11.) * VIEWPORT_SIZE.y / 900.; POINT_SIZE = px * 2.2 + 1.;
	col = mix(vec3(dot(col, vec3(.333))), col, .8) * f * .16 * pow(2.4 / max(px, 2.4), .9);
	col = min(col, vec3(24.)); p.z = p.w * 1e-9; POSITION = l < .061 || m > 7.4 ? vec4(2., 2., 2., 1.) : p;
}
void fragment() { vec2 q = POINT_COORD * 2. - 1.; float r = dot(q, q); if (r > 1.) discard; ALBEDO = col * (exp(-r * 7.) + .035 * (1. - r)); }
