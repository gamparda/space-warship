// Behind the windows of the bridge: takes the light of the dust in the room and lays it over the picture of the outside, which is another picture.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, cull_front, depth_draw_never, shadows_disabled;
void fragment() { ALBEDO = vec3(0.0); ALPHA = 0.0; PREMUL_ALPHA_FACTOR = 1.0; }
