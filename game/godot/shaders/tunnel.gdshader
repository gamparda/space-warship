shader_type spatial;
// The way between two stars: streaks of light drawn out along the bow.
render_mode unshaded, blend_add, depth_draw_never, cull_front, shadows_disabled, fog_disabled;
uniform vec3 axis = vec3(1., 0., 0.); uniform float k = 0.; uniform float clock = 0.; uniform vec3 tint = vec3(.45, .62, 1.);
varying vec3 ray;
float h1(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
void vertex() { ray = VERTEX; vec4 p = PROJECTION_MATRIX * vec4(mat3(VIEW_MATRIX) * VERTEX * 100., 1.); p.z = p.w * 1e-9; POSITION = p; }
void fragment() {
	vec3 d = normalize(ray), a = normalize(axis), u = normalize(cross(a, abs(a.y) < .9 ? vec3(0., 1., 0.) : vec3(1., 0., 0.))), w = cross(a, u); float c = dot(d, a), r = length(d - a * c), g = atan(dot(d, w), dot(d, u)) / TAU + .5; float z = c / max(r, .02); vec3 o = vec3(0.);
	for (int i = 0; i < 4; i++) {
		float n = 90. + 70. * float(i), x = g * n, id = floor(x), s = h1(vec2(id, float(i) * 7.3)), l = .35 + s * .9, y = z * l * .35 + clock * (1.1 + 1.7 * s) + s * 19., e = fract(y), on = step(.62, h1(vec2(id, floor(y) + float(i) * 31.)));
		float q = abs(fract(x) - .5) * 2.; o += on * mix(tint, vec3(1., .93, .85), h1(vec2(id, 3.))) * exp(-q * q * 9.) * smoothstep(0., .12, e) * pow(1. - e, 2.) * (.35 + s) * 1.2;
	}
	float far = smoothstep(.02, .30, r); ALBEDO = (o * far * smoothstep(1.02, .75, abs(c) * .9 + .1) + tint * exp(-r * 7.) * step(0., c) * .55) * k;
}
