shader_type spatial;
// Passing motes, wrapped round the camera. Each mote keeps its place in the box; only the box moves.
render_mode unshaded, blend_add, cull_back, shadows_disabled, depth_draw_never, fog_disabled, skip_vertex_transform;
uniform vec3 off = vec3(0.0); uniform vec3 eye = vec3(0.0); uniform float unit = 1.0;
uniform mat3 streak = mat3(1.0);
uniform vec3 tint : source_color = vec3(.16, .18, .21);
void vertex() {
	vec3 q = mod(MODEL_MATRIX[3].xyz - off, vec3(900.0)); vec3 l = vec3(length(streak[0]), length(streak[1]), length(streak[2]));
	VERTEX *= mix(vec3(1.0), vec3(clamp(length(q - 450.0) / 240.0, 0.0, 1.0)), step(l, vec3(1.2 * min(l.x, min(l.y, l.z)))));          // a mote close by stays a speck, never a square
	VERTEX = (VIEW_MATRIX * vec4(streak * VERTEX + (q - 450.0) * unit + eye, 1.0)).xyz;
}
void fragment() { ALBEDO = tint; }
