shader_type spatial;
// Worlds nobody has seen up close: made from their kind, temperature and a number.
render_mode unshaded, depth_draw_never, cull_front, shadows_disabled, fog_disabled;
#include "planet.gdshaderinc"
uniform int kind = 0;                      // 0 rock 1 lava 2 ocean 3 desert 4 ice 5 veiled 6 gas 7 hot gas 8 ice giant
uniform vec3 c0 = vec3(.3); uniform vec3 c1 = vec3(.5); uniform vec3 c2 = vec3(.7); uniform float clock = 0.;
vec4 band(float r) { float x = (r - ring.x) / (ring.y - ring.x); float a = fbm(vec3(x * 26., seed, 3.), 4) * smoothstep(0., .05, x) * smoothstep(1., .93, x); a = smoothstep(.22, .7, a) * (1. - .85 * smoothstep(.02, .0, abs(x - .62))); return vec4(ring_col * (.6 + .5 * fbm(vec3(x * 70., 2., seed), 3)), a * .9); }
float crater(vec3 p) {
	vec3 i = floor(p - .5), f = p - i; float h = 0.;
	for (int k = 0; k < 8; k++) { vec3 g = vec3(float(k & 1), float((k >> 1) & 1), float(k >> 2)); float s = h1(i + g + 3.); if (s < .3) continue; vec3 o = g + .25 + .5 * vec3(h1(i + g), h1(i + g + 7.), h1(i + g + 13.)) - f; float r = .18 + .34 * h1(i + g + 21.), d = length(o) / r; if (d < 1.4) h += ((smoothstep(.0, .85, d) - 1.) * .8 + exp(-pow((d - 1.) * 5., 2.)) * .30) * r; }
	return h;
}
float land(vec3 p, int n) { vec3 w = vec3(fbm(p * 1.7 + seed, 3), fbm(p * 1.7 + seed + 9., 3), fbm(p * 1.7 + seed + 21., 3)); return fbm(p * 1.9 + w * 1.5 + seed * .37, n); }
float height(vec3 p, int n) {
	float h = land(p, n);
	if (kind == 0 || kind == 4 || kind == 1) { h = h * .5 + crater(p * 4. + seed) * .22 + crater(p * 11. + seed) * .10 + (n > 6 ? crater(p * 34. + seed) * .035 : 0.); }
	return h;
}
vec3 skin(vec3 n, vec3 m, vec3 view, float foot, out float shine) {
	shine = 0.; int oct = int(clamp(3. - log2(max(foot, 1e-5)) , 4., 10.)); float dm = dot(m, sun); vec3 c, glow = vec3(0.); float lit = max(dm, 0.); 
	if (kind >= 6) {                                        // bands that shear past each other, with eddies and a storm or two
		float la = n.y, tw = fbm(vec3(n.x * 3., la * 9., n.z * 3.) + seed, 5) - .5, fl = fbm(vec3(n.x * 9., la * 34., n.z * 9.) + tw * 5. + seed, oct) - .5; float w = kind == 8 ? .35 : 1.;
		float b = fbm(vec3(la * 7. * (kind == 8 ? .5 : 1.) + tw * .55 * w + fl * .16, seed, 1.), 4); c = mix(c0, c1, smoothstep(.3, .62, b)); c = mix(c, c2, smoothstep(.55, .78, fbm(vec3(la * 16. + tw * .8 + fl * .3, seed + 5., 1.), 3)) * .7 * w); c *= 1. + fl * .35 * w;
		vec3 s = normalize(vec3(cos(seed), -.35 + .5 * fract(seed * .37), sin(seed))); float sd = length((n - s) * vec3(1., 2.1, 1.)); if (kind != 8) c = mix(c, c2 * vec3(1.05, .72, .55), smoothstep(.16, .10, sd) * .75);
		if (kind == 7) glow = vec3(1., .22, .04) * smoothstep(.45, .8, b) * .35 * smoothstep(.3, -.3, dm); lit = smoothstep(-.1, .85, dm) * .95;
	} else if (kind == 5) { vec3 w = vec3(fbm(n * vec3(2., 5., 2.) + seed, 4)); float k = fbm(n * vec3(2.4, 7., 2.4) + w * 1.6 + seed, oct); c = mix(c0, c1, smoothstep(.3, .7, k)); lit = smoothstep(-.12, .8, dm) * .95; }
	else {
		float e = max(foot * 1.3, .0012), h = height(n, oct); vec3 t = normalize(cross(n, abs(n.y) < .9 ? vec3(0, 1, 0) : vec3(1, 0, 0))), u = cross(n, t); float relief = kind == 2 ? .9 : 1.0;
		vec3 g = (t * (height(n + t * e, oct) - h) + u * (height(n + u * e, oct) - h)) / e; vec3 k = n - g * .10 * relief; float sea = kind == 2 ? smoothstep(.523, .515, h) : 0.; k = mix(k, n, sea);
		vec3 wn = normalize(transpose(spin) * k); lit = max(dot(wn, sun), 0.) * smoothstep(-.06, .12, dm); float v = fbm(n * 6. + seed, oct), x = smoothstep(.25, .75, h * .7 + v * .4);
		c = mix(c0, c1, x); c = mix(c, c2, smoothstep(.5, .68, v) * .6);
		if (kind == 1) { float r = abs(fbm(n * 5. + seed + land(n, 4) * 2., oct) - .5); glow = vec3(1.6, .34, .05) * smoothstep(.035, .0, r) * (.5 + .8 * vn(n * 14.)) + vec3(.5, .06, .01) * smoothstep(.12, .0, r) * .4; }
		if (kind == 4) { float r = abs(fbm(n * 7. + seed, oct) - .5); c = mix(c, c0 * .7, smoothstep(.02, .0, r) * .55); }
		if (kind == 2) {
			float ice = smoothstep(.78, .86, abs(n.y) + (v - .5) * .22); vec3 deep = vec3(.006, .022, .05), shoal = vec3(.015, .062, .085); c = mix(c, mix(shoal, deep, smoothstep(.52, .485, h)), sea); c = mix(c, vec3(.75, .8, .85), ice);
			vec3 hv = normalize(sun + view); lit += sea * (1. - ice) * (pow(max(dot(m, hv), 0.), 120.) * 9.);
		}
		if (kind == 3) c = mix(c, vec3(.8, .8, .82), smoothstep(.90, .96, abs(n.y) + (v - .5) * .2) * .8);
	}
	if (kind == 2 || (kind == 3 && thick > 0.)) { vec3 w = vec3(fbm(n * 3. + seed + 40., 4), fbm(n * 3. + seed + 55., 4), 0.); float cl = smoothstep(.52, .74, fbm(n * vec3(3.5, 7., 3.5) + w * 2.4 + vec3(clock, 0., 0.) + seed, oct)) * (kind == 2 ? .95 : .25); vec3 r = c * light * lit * (1. - .35 * cl); return mix(r, vec3(.9, .93, .97) * light * smoothstep(-.06, .7, dm) * .9, cl) + c * light2 * max(dot(m, sun2), 0.); }
	return c * light * lit + glow + c * light2 * max(dot(m, sun2), 0.) + c * light * .003;
}
#include "planet_end.gdshaderinc"
