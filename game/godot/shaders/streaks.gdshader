shader_type spatial;
// The stars while we fly past them: each one is drawn from where it stood a moment ago to where it stands now, so a line is exactly as long as our speed makes it.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec3 at_ly; uniform vec3 back;     // where we are; the way we came during the exposure, light years
uniform float gain = 1.; uniform float cut = .061; uniform vec3 axis = vec3(1., 0., 0.); uniform float pull = 0.;
uniform bool dust = false; uniform vec3 shift = vec3(0.); uniform float box = 1.; uniform vec3 tint = vec3(1.);      // grains between the stars: a box of them that repeats
varying vec3 col; varying vec2 u;
vec3 bend(vec3 d) { float l = max(length(d), 1e-12); vec3 n = d / l; float c = dot(n, axis), c2 = (c + pull) / (1. + pull * c); vec3 s = n - axis * c; return (axis * c2 + s * sqrt(max(0., 1. - c2 * c2) / max(1e-6, dot(s, s)))) * l; }
void vertex() {
	vec3 d; float f, w = 1.; u = UV; col = COLOR.rgb;
	if (dust) { vec3 q = fract(VERTEX - shift) - .5; d = q * box; float r = length(q) * 2.; f = smoothstep(1., .55, r) * smoothstep(.02, .12, r); w = .7 + 1.5 * smoothstep(.5, .05, r); col = tint * COLOR.rgb; }
	else { d = VERTEX - at_ly; float l = length(d), m = CUSTOM0.x + 5. * log(max(l, 1e-4) / 32.6156) / log(10.); f = pow(10., -.4 * (m - 6.)); if (l < cut || m > 8.2) f = 0.; f *= smoothstep(8.2, 7., m); w = clamp(pow(f, .24), .8, 4.); }
	vec3 a = mat3(VIEW_MATRIX) * bend(d + back), b = mat3(VIEW_MATRIX) * bend(d); float e = -.03 * max(length(a), length(b));      // both ends must be in front of the lens
	if (a.z > e && b.z > e) f = 0.; else if (a.z > e) a = mix(b, a, (e - b.z) / (a.z - b.z)); else if (b.z > e) b = mix(a, b, (e - a.z) / (b.z - a.z));
	vec4 A = PROJECTION_MATRIX * vec4(a, 1.), B = PROJECTION_MATRIX * vec4(b, 1.); vec2 V = VIEWPORT_SIZE * .5, pa = A.xy / A.w * V, pb = B.xy / B.w * V, s = pb - pa; float len = length(s); w *= VIEWPORT_SIZE.y / 900.;
	if (len < 1.5 || f <= 0.) POSITION = vec4(2., 2., 2., 1.);
	else {
		s /= len; vec2 p = mix(pa - s * w, pb + s * w, UV.x) + vec2(-s.y, s.x) * (UV.y * 2. - 1.) * (w + .7); POSITION = vec4(p / V, 1e-9, 1.);
		col *= gain * (dust ? f : min(f * .22, 5.) + .012) * pow(9. / (9. + len), dust ? .25 : .42);
	}
}
void fragment() { float y = clamp(u.y, 0., 1.) * 2. - 1., x = clamp(u.x, 1e-3, 1.); ALBEDO = max(col, vec3(0.)) * exp(-y * y * 3.) * x * sqrt(x) * smoothstep(1., .97, u.x); }
