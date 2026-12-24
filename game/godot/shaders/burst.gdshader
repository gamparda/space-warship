shader_type spatial;
// Something bursting in a vacuum, on a card that faces the camera. kind 0: a cloud of plasma that thins and cools; 1: a shell of light running outwards; 2: the glare of the first moment.
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never, fog_disabled;
instance uniform vec4 tint = vec4(1., .6, .3, 1.);
instance uniform vec4 what = vec4(0.);             // kind, age 0..1, seed, how far it is drawn in front of what it stands in (its own radius)
varying float rad;
float h(vec3 p) { p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float vn(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(h(i), h(i + vec3(1, 0, 0)), f.x), mix(h(i + vec3(0, 1, 0)), h(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(h(i + vec3(0, 0, 1)), h(i + vec3(1, 0, 1)), f.x), mix(h(i + vec3(0, 1, 1)), h(i + vec3(1)), f.x), f.y), f.z); }
#ifdef LITE
const int OCT = 2; const int STEPS = 3;
#else
const int OCT = 4; const int STEPS = 9;
#endif
float wisps(vec3 p) { float s = 0., a = .6; for (int i = 0; i < OCT; i++) { float n = 1. - abs(2. * vn(p) - 1.); s += a * n * n; p = p * 2.17 + vec3(3.1, 7.7, 1.3); a *= .5; } return s; }
void vertex() {
	rad = length(MODEL_MATRIX[0].xyz); vec3 c = (VIEW_MATRIX * vec4(MODEL_MATRIX[3].xyz, 1.)).xyz; vec3 v = c + vec3(VERTEX.xy * 2. * rad, 0.);
	vec4 p = PROJECTION_MATRIX * vec4(v, 1.); vec4 q = PROJECTION_MATRIX * vec4(v * (1. - clamp(rad * what.w / max(length(c), 1e-3), 0., .92)), 1.); p.z = q.z / q.w * p.w; POSITION = p;
}
void fragment() {
	vec2 u = (UV - .5) * 2.; float r = length(u), t = what.y; if (r > 1.) discard; vec3 o = vec3(0.);
	if (what.x < .5) {
		float seed = what.z * 17.3, z0 = sqrt(1. - r * r), sum = 0., warm = 0.;
		for (int i = 0; i < STEPS; i++) {
			float z = z0 * (1. - 2. * (float(i) + .5) / float(STEPS)); vec3 p = vec3(u, z); float l = length(p);
			float n = wisps(p / (.35 + .65 * l) * mix(2.6, 1.9, t) + seed), shell = smoothstep(1., .55 + .25 * t, l) * mix(1., smoothstep(.0, .75, l), t), d = max(0., n - mix(.10, .62, sqrt(t))) * shell;
			sum += d; warm += d * (1.15 - l);
		}
		float k = 2.0 * z0 / float(STEPS); sum *= k; warm = clamp(warm * k / max(sum, 1e-4), 0., 1.) * (1. - t * .75) + pow(1. - t, 6.) * .8;
		vec3 hot = mix(mix(tint.rgb * tint.rgb * .30, tint.rgb, smoothstep(.10, .45, warm)), vec3(1.), smoothstep(.62, 1.25, warm));
		o = hot * sum * tint.a * (pow(1. - t, 1.7) * 4. + .12 * (1. - t));
	} else if (what.x < 1.5) {
		vec3 n = vec3(u, sqrt(1. - r * r)); float w = .022, x = (r - .955) / w, e = exp(-x * x) * .55 * step(r, .955) + exp(-x * x * 9.) * step(.955, r) * .55 + .10 * pow(r, 5.) * step(r, .955);          // thin as a soap bubble: only its rim adds up
#ifndef LITE
		float q = wisps(n * 2.6 + what.z * 9.); e *= .15 + 1.5 * q * q;
#endif
		o = tint.rgb * tint.a * e * pow(1. - t, 2.6) * smoothstep(1., .985, r);
	} else {
		float a = atan(u.y, u.x) + what.z * 6.28, ray = pow(abs(cos(a * 2.)), 90.) + .35 * pow(abs(cos(a * 3. + 1.)), 60.); float f = pow(1. - t, 2.);
		o = mix(tint.rgb, vec3(1.), .5 * exp(-r * 9.)) * tint.a * f * (exp(-r * r * 90.) * 1.6 + max(0., .004 / (r * r + .004) - .0065) * .8 + ray * exp(-r * 6.) * .22) * smoothstep(1., .2, r);
	}
	ALBEDO = o;
}
