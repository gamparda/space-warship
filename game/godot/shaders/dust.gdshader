shader_type spatial;
// Passing motes, wrapped round the camera. Each mote keeps its place in the box; only the box moves.
render_mode unshaded, blend_add, cull_back, shadows_disabled, depth_draw_never, fog_disabled, skip_vertex_transform;
uniform vec3 off = vec3(0.0); uniform vec3 eye = vec3(0.0); uniform float unit = 1.0;
uniform mat3 streak = mat3(1.0);
uniform vec3 tint : source_color = vec3(.16, .18, .21);
void vertex() { vec3 q = mod(MODEL_MATRIX[3].xyz - off, vec3(900.0)); VERTEX = (VIEW_MATRIX * vec4(streak * VERTEX + (q - 450.0) * unit + eye, 1.0)).xyz; }
void fragment() { ALBEDO = tint; }
