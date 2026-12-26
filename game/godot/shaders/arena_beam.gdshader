shader_type spatial;
// The beam of a searchlight, seen by the dust in it. A cone along +y, one long: y -.5 at the lamp.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec3 tint = vec3(.8, .9, 1.); instance uniform float power = 1.; varying vec3 lp;
void vertex() { lp = VERTEX; }
void fragment() { float f = abs(dot(normalize(NORMAL), normalize(VIEW))), t = lp.y + .5; float a = pow(f, 3.) * exp(-t * 4.2) * (1. - t) * (.82 + .18 * sin(t * 46. - TIME * .7)); ALBEDO = tint * a * power; }
