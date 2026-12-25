shader_type spatial;
// Missile trail: points stay where they were laid, the ribbon is turned to the camera here. UV: side, segment number.
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never, fog_disabled, skip_vertex_transform;
instance uniform vec3 tint = vec3(1.0);
instance uniform vec3 span = vec3(0.0, 1.0, 1.0);        // first segment, points, fatness
varying float a;
void vertex() {
	vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz, e = p - CAMERA_POSITION_WORLD; float k = (UV.y - span.x) / span.y; a = k * k * 1.6;
	p += normalize(cross(NORMAL, e)) * UV.x * max(1.2 * span.z, length(e) * .0009 * max(span.z, .8));
	VERTEX = (VIEW_MATRIX * vec4(p, 1.0)).xyz;
}
void fragment() { ALBEDO = tint * a; }
