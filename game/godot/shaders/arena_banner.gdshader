shader_type spatial;
// A flag of light between the two arms of a buoy, in the colour of whoever put it there. UV.x from the mast outwards.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec3 tint = vec3(.2, .7, 1.); uniform float power = 1.; varying float wv;
void vertex() { float x = UV.x, a = TIME * 1.3 - x * 5.5 + MODEL_MATRIX[3].x * .01; wv = cos(a) * x; VERTEX.z += sin(a) * 9. * x + sin(a * 2.3 + 1.) * 2.5 * x; }
void fragment() {
	vec2 p = (UV - vec2(.42, .5)) * vec2(1.05, 1.); float px = fwidth(UV.y); float edge = smoothstep(0., .012 + px, UV.y) * smoothstep(0., .012 + px, 1. - UV.y); float notch = smoothstep(0., .02 + px, 1. - .16 + abs(UV.y - .5) * .32 - UV.x);
	float ring = smoothstep(.022 + px, .0, abs(length(p) - .25)), ch = smoothstep(.030 + px, .0, abs(p.y * .9 + abs(p.x) * .95 - .10)) * step(abs(p.x), .19) + smoothstep(.030 + px, .0, abs(p.y * .9 + abs(p.x) * .95 + .02)) * step(abs(p.x), .13), bar = smoothstep(.012 + px, .0, abs(abs(UV.y - .5) - .43)); float scan = mix(1., .72 + .28 * sin(UV.y * 520.), smoothstep(.004, .001, px));
	float body = .20 + .10 * wv + .06 * sin(UV.x * 26. - TIME * 2.); ALBEDO = tint * power * edge * notch * scan * (body * 1.5 + (ring + ch) * 1.25 + bar * .8) * (1. - .25 * UV.x);
}
