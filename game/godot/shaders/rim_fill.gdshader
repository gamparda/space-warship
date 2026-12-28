shader_type spatial;
// Only leaves its shape in the stencil, so that the rim after it is drawn round the ship and not over it.
render_mode unshaded, blend_mix, cull_back, depth_test_disabled, depth_draw_never, shadows_disabled, fog_disabled;
stencil_mode write, compare_always, 7;
void fragment() { ALBEDO = vec3(0.); ALPHA = 0.; }
