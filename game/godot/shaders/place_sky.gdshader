shader_type canvas_item;
// What surrounds a far place, painted once on a map of the whole sky: the cloud we are in, or the galaxy we look at.
render_mode unshaded, blend_disabled;
#include "noise.gdshaderinc"
uniform int kind = 1; uniform float seed = 0.; uniform vec3 tint = vec3(1., .4, .5); uniform vec3 ahead = vec3(1., 0., 0.); uniform float expo = 1.5; uniform int steps = 56; uniform int octaves = 5;
float bell(float x) { return xp(-x * x); }
const mat3 TW = mat3(vec3(.36, .48, -.8), vec3(-.8, .6, 0.), vec3(.48, .64, .6));      // each finer layer lies askew to the one before, or the lattice shows
float fbm(vec3 p) { float s = 0., a = .5; for (int i = 0; i < octaves; i++) { s += a * vn(p); p = TW * p * 2.07 + vec3(5.3, 1.7, 3.1); a *= .5; } return s / .97; }
float ridge(vec3 p) { float s = 0., a = .5; for (int i = 0; i < octaves - 1; i++) { float n = 1. - abs(2. * vn(p) - 1.); s += a * n * n; p = TW * p * 2.13 + 4.1; a *= .5; } return s; }
vec2 ball(vec3 o, vec3 d, float R) { float b = dot(o, d), h = b * b - dot(o, o) + R * R; if (h < 0.) return vec2(-1.); h = sqrt(h); return vec2(max(0., -b - h), -b + h); }
void fragment() {
	float lo = (UV.x - .5) * TAU, la = (.5 - UV.y) * PI; vec3 d = vec3(cos(la) * cos(lo), sin(la), cos(la) * sin(lo)), f = normalize(ahead), u = normalize(cross(f, abs(f.y) < .9 ? vec3(0., 1., 0.) : vec3(1., 0., 0.))), w = cross(u, f); d = vec3(dot(d, u), dot(d, w), dot(d, f));      // now z points at the middle of the thing
	vec3 c = vec3(0.), S = fract(vec3(seed * .137, seed * .311, seed * .713)) * 37.; float left = 1., j = h1(vec3(FRAGCOORD.xy, seed));
	if (kind <= 4 || kind == 7) {
		float back = kind == 1 ? .78 : kind == 4 ? .95 : kind == 7 ? 2.6 : kind == 2 ? 2.15 : 1.75; vec3 o = vec3(0., 0., -back); vec2 t = ball(o, d, 1.35);
		if (t.y > 0.) { float dt = (t.y - t.x) / float(steps); for (int i = 0; i < steps; i++) {
			vec3 p = o + d * (t.x + (float(i) + j) * dt); float r = length(p), e = 0., k = 0.; vec3 q = vec3(0.);
			if (kind == 1) {
				vec3 g = p * 1.7 + S; vec3 m = vec3(vn(g * 1.3), vn(g * 1.3 + 7.), vn(g * 1.3 + 13.)) - .5; float n = fbm(g + m * 1.3) * .72 + ridge(g * 1.7 + m) * .42, n2 = fbm(g * 1.9 - m + 9.), hollow = smoothstep(.10, .45, r); float den = smoothstep(.60, .92, n + .10 - r * .20) * hollow; float lit = 1. / (.25 + r * r * 2.2);
				q = mix(tint * vec3(1., .75, .85), vec3(.25, .70, .85), clamp(xp(-r * 3.4) * 1.2 + (n2 - .5) * .7, 0., .8)); q = mix(q, vec3(1., .9, .8), xp(-r * 7.) * .7); e = den * den * lit * 5.5 + xp(-r * 5.) * .10; k = smoothstep(.50, .72, n2) * 5. * hollow + den * .8;
			} else if (kind == 2) {
				vec3 s = p * vec3(1., 1. + .25 * sin(seed), .85); float a = length(s), n = fbm(p * 3.2 + S), n2 = ridge(p * 5. + S); float in_ = bell((a - .50) / .13), out_ = bell((a - .80) / .11); e = in_ * (.15 + 1.6 * n * n) * 1.1 + out_ * n2 * n2 * 3.2 + bell((a - 1.1) / .16) * n * n * .5 + xp(-a * 4.) * .03; q = mix(tint, vec3(1., .36, .24), smoothstep(.55, .85, a)); k = e * .35;
			} else if (kind == 3) {
				float n = ridge(p * 2.6 + S + .5 * vec3(vn(p * 3.), vn(p * 3. + 5.), 0.)), shell = bell((r - .78) / .20) + .30 * xp(-r * r * 3.); float fil = pow(smoothstep(.42, .95, n), 2.2); e = fil * shell * 7. + xp(-r * 2.6) * .10; q = mix(tint, vec3(1., .42, .26), smoothstep(.35, .65, vn(p * 4. + S + 3.))); k = fil * shell * 1.2;
			} else if (kind == 4) {
				vec3 g = p * 1.6 + S; float n = fbm(g + .8 * vn(g * 2.)), wall = smoothstep(.2, 1.1, p.z); e = wall * (.25 + .5 * fbm(g * 1.4 + 5.)) * .62; q = tint; k = smoothstep(.47, .68, n - r * .08) * (1. - wall * .75) * 11.; e += smoothstep(.40, .50, n) * smoothstep(.56, .48, n) * .22;
			} else {
				vec3 s = p * vec3(1.05, 2.3, 1.5); s.y += .5 * sin(p.x * 2. + seed); float a = length(s), n = fbm(p * 3. + S), kn = smoothstep(.60, .72, fbm(p * 9. + S)); e = xp(-a * 2.8) * (.35 + n * 1.5) * 1.7; q = mix(mix(tint, vec3(1., .86, .68), xp(-a * 4.)), vec3(1., .38, .52), kn * .7); e *= 1. + kn * 1.6; k = smoothstep(.55, .75, fbm(p * 4. + S + 7.)) * xp(-a * 2.4) * 5.;
			}
			e *= smoothstep(1.33, .95, r); k *= smoothstep(1.33, .95, r); c += left * q * e * dt * 1.6; left *= xp(-k * dt); if (left < .02) break;
		} }
		if (kind == 2 || kind == 1) { float a = acos(clamp(d.z, -1., 1.)); c += left * vec3(.8, .9, 1.) * (xp(-a * 700.) * 3. + xp(-a * 90.) * .12); }
	} else if (kind == 5) {                   // a disc with arms, seen from above its rim
		float tilt = .42 + .42 * fract(seed * .137); vec3 n = normalize(vec3(.35 * sin(seed), cos(tilt), -sin(tilt))), e1 = normalize(cross(n, vec3(0., 0., 1.))), e2 = cross(n, e1), o = vec3(0., 0., -2.3); vec2 t = ball(o, d, 1.15);
		if (t.y > 0.) { float dt = (t.y - t.x) / float(steps * 2); for (int i = 0; i < steps * 2; i++) {
			vec3 p = o + d * (t.x + (float(i) + j) * dt); float h = dot(p, n), x = dot(p, e1), y = dot(p, e2), r = length(vec2(x, y)), a = atan(y, x), R = length(p); float thin = xp(-abs(h) / (.018 + .02 * r)); 
			float wind_ = 2. * a - 7.5 * log(max(r, .02)) + seed, nn = fbm(vec3(x, y, h) * 9. + S), arm = pow(.5 + .5 * cos(wind_ + (nn - .5) * 2.2), 2.6), dust = pow(.5 + .5 * cos(wind_ + .95 + (nn - .5) * 2.), 7.); float fade = xp(-r * 3.0) * smoothstep(1.02, .8, r), g = fbm(vec3(x, y, h * 3.) * 7. + S), kn = smoothstep(.70, .86, vn(vec3(x, y, 0.) * 34. + S)) * arm;
			vec3 q = tint * (arm * (.4 + g) * 2.6 + .30) + vec3(1., .34, .50) * kn * 1.6; c += left * (q * fade * thin * 9. + vec3(1., .82, .58) * (xp(-R * 13.) * 26. + xp(-R * 5.) * .7 * smoothstep(1.1, .6, R))) * dt; left *= xp(-dust * thin * fade * dt * 75.);
		} }
	} else if (kind == 6) { float b = d.z * 2.4, m = b > 0. ? length(vec3(0., 0., 2.4) - d * b) : 9.; vec3 q = d * b - vec3(0., 0., 2.4); m = b > 0. ? length(q * vec3(1., 1.25, 1.)) : 9.; c = tint * (.055 / (m * m * 3. + .03)) * smoothstep(1.5, .2, m); float lane = bell((q.y + q.x * .35) / .055) * smoothstep(.65, .1, abs(q.x)) * step(.5, fract(seed * .31)); c *= 1. - lane * (.5 + .5 * fbm(q * 9. + S)); }
	else if (kind == 8) { float n = fbm(d * 2.2 + S), s = ridge(d * vec3(2., 7., 2.) + S); c = tint * smoothstep(.42, .9, n) * (.12 + .5 * s) * smoothstep(-.6, .9, d.z) * .8; }
	else if (kind == 9) c = tint * (.004 + .016 * xp(-acos(clamp(d.z, -1., 1.)) * 1.3));
	if (kind >= 5) for (int i = 0; i < 2; i++) { float z = 13. + 15. * float(i); vec3 q = d * z + S, id = floor(q); float s = h1(id); if (s > .86) { vec3 o = id + .3 + .4 * vec3(h1(id + 3.), h1(id + 5.), h1(id + 8.)) - q; float a = s * 90.; o.xy = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * o.xy; o.x *= 2. + 2. * h1(id + 11.); c += mix(vec3(1., .8, .6), vec3(.7, .8, 1.), h1(id + 2.)) * xp(-dot(o, o) * 260.) * .16 * left; } }
	c = 1. - vec3(xp(-c.r * expo), xp(-c.g * expo), xp(-c.b * expo)); c = clamp(mix(vec3(dot(c, vec3(.3, .5, .2))), c, 1.35), 0., 1.); COLOR = vec4(pow(max(c + (j - .5) / 200., 0.), vec3(1. / 2.2)), 1.);
}
