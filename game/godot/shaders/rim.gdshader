shader_type spatial;
// The outline of a ship, as wide on the screen near by as far away, seen through whatever stands before it.
render_mode unshaded, blend_mix, cull_disabled, depth_test_disabled, depth_draw_never, shadows_disabled, fog_disabled;
stencil_mode read, compare_not_equal, 7;
instance uniform vec4 tint : source_color = vec4(1.);
uniform float wide = 2.;
void vertex() {
	vec4 p = MODELVIEW_MATRIX * vec4(VERTEX, 1.); vec3 n = normalize(MODELVIEW_NORMAL_MATRIX * NORMAL); float d = -p.z * 2. / (PROJECTION_MATRIX[1][1] * VIEWPORT_SIZE.y) * wide;
	p.xy += normalize(n.xy + vec2(1e-5)) * d * smoothstep(0., .25, length(n.xy)); POSITION = PROJECTION_MATRIX * p;
}
void fragment() { ALBEDO = tint.rgb; ALPHA = tint.a; }
