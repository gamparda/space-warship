shader_type spatial;                                                   // the black behind the joints of the panels
render_mode unshaded, cull_disabled, shadows_disabled;

void vertex() {                                                        // seen from behind it steps back 4 cm along the line of sight, where a painted wall in the same place wins; on the picture it does not move
	vec3 p = (MODELVIEW_MATRIX * vec4(VERTEX, 1.)).xyz;
	if (dot(p, MODELVIEW_NORMAL_MATRIX * NORMAL) > 0.) VERTEX = (inverse(MODELVIEW_MATRIX) * vec4(p * (1. + .04 / max(length(p), .04)), 1.)).xyz;
}
void fragment() { ALBEDO = vec3(0.); }
