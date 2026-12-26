shader_type spatial;
// Gas drawn off towards the hole: ribbons that wind inwards, torn lengthways, hotter and whiter further in. UV.x: 0 outside .. 1 at the disc; UV.y across.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "noise.gdshaderinc"
uniform sampler2D tex_a : repeat_enable, filter_linear_mipmap; uniform vec3 tint = vec3(1., .5, .22); uniform float gain = 1.; uniform vec3 axis = vec3(0., 1., 0.); uniform vec3 hole = vec3(0.); uniform float clear = 1500.; varying vec3 w; varying float edge;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; edge = COLOR.r; }
void fragment() {
	float x = UV.x, y = UV.y * 2. - 1., v = TIME * (.010 + .02 * x); vec2 q = vec2(x * 5. - v, UV.y * .55 + edge * .37); float n = texture(tex_a, q).r, m = texture(tex_a, vec2(x * 13. - v * 2.6, UV.y * 1.9 + n * .25)).r, l = texture(tex_a, vec2(x * 24. - v * 5., UV.y * 6.)).r; float a = max(0., n * .9 + m * .6 + l * .25 - .78 - y * y * .35); a = a * a * 2.4 * smoothstep(1., .55, abs(y));
	vec3 e = normalize(w - hole), u = normalize(cross(axis, e)); vec3 V = normalize(w - CAMERA_POSITION_WORLD); float dop = clamp(1. - dot(u, V) * .55 * x, .35, 1.7); vec3 c = mix(tint * vec3(1., .55, .4), mix(tint, vec3(1., .93, .85), x), x); c = mix(c * vec3(1.15, .8, .6), c * vec3(.75, .95, 1.4), smoothstep(.7, 1.4, dop));
	float f = abs(dot(normalize(NORMAL), normalize(VIEW))); ALBEDO = c * a * gain * pow(dop, 2.) * (.10 + 1.5 * x * x) * smoothstep(0., .10, x) * smoothstep(1., .94, x) * smoothstep(.0, .22, f) * smoothstep(clear * .4, clear * 2.4, length(w - CAMERA_POSITION_WORLD));
}
