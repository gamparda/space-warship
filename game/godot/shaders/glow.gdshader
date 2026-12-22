shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never, fog_disabled;
instance uniform vec4 tint = vec4(1.0, .7, .4, 1.0);
uniform bool line = false;
void vertex() { if (!line) MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * length(MODEL_MATRIX[0]), INV_VIEW_MATRIX[1] * length(MODEL_MATRIX[1]), INV_VIEW_MATRIX[2], MODEL_MATRIX[3]); }
void fragment() {
	if (line) { ALBEDO = tint.rgb * tint.a * pow(abs(dot(normalize(NORMAL), normalize(VIEW))), 2.); }
	else { float r = length(UV - .5) * 2.; ALBEDO = tint.rgb * tint.a * max(0., (exp(-r * r * 7.) * .5 + .05 / (r * r * 14. + .05)) - .004) * smoothstep(1., .15, r); }
}
