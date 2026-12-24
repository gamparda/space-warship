// Running water: a thin clear thread, bright where it bends the light.
shader_type spatial;
render_mode blend_mix, cull_back, depth_draw_never, shadows_disabled;
uniform float open = 0.0; uniform sampler2D tex : repeat_enable, filter_linear_mipmap;
global uniform vec4 in_white;
void vertex() { float w = sin(VERTEX.y * 60.0 + TIME * 34.0) * .0007 + sin(VERTEX.y * 23.0 + TIME * 21.0) * .0006; VERTEX.xz *= 1.0 + w * 110.0; }
void fragment() { float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0), s = texture(tex, vec2(UV.x * .4, UV.y * .22 - TIME * 1.6)).r; ALBEDO = vec3(.8, .88, .92); ROUGHNESS = .04; SPECULAR = .6; EMISSION = vec3(.8, .9, 1.0) * in_white.a * (.05 + .20 * f + .25 * smoothstep(.55, .8, s)); ALPHA = open * clamp(.16 + .55 * f + .5 * smoothstep(.5, .85, s), 0.0, .9); }
