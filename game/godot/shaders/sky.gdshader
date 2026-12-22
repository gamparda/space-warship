shader_type sky;
uniform vec3 sun = vec3(-.46, .634, .613);
uniform vec3 planet = vec3(.62, -.52, -.59);
uniform float size = .42;
float h1(vec3 p) { p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
vec3 h3(vec3 p) { return vec3(h1(p), h1(p + 17.3), h1(p + 41.7)); }
float vn(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
	return mix(mix(mix(h1(i), h1(i + vec3(1, 0, 0)), f.x), mix(h1(i + vec3(0, 1, 0)), h1(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(h1(i + vec3(0, 0, 1)), h1(i + vec3(1, 0, 1)), f.x), mix(h1(i + vec3(0, 1, 1)), h1(i + vec3(1)), f.x), f.y), f.z); }
float fbm(vec3 p) { float s = 0., a = .5; for (int i = 0; i < 6; i++) { s += a * vn(p); p = p * 2.03 + 11.7; a *= .5; } return s; }
vec3 stars(vec3 d, float k, float dens, float sg) {
	vec3 p = d * k, i = floor(p), c = vec3(0.);
	vec3 r = h3(i); vec3 q = normalize(i + .2 + .6 * r); float a = length(cross(d, q)) * k;
	float b = step(1. - dens, h1(i + 5.)) * pow(h1(i + 9.), 7.);
	c += mix(vec3(1., .72, .5), vec3(.65, .8, 1.), h1(i + 2.)) * b * exp(-a * a / (k * k * sg * sg)) * 5.;
	return c;
}
void sky() {
	vec3 d = EYEDIR, c = vec3(0.); float sg = clamp(length(fwidth(EYEDIR)) * .62, .00012, .002);
	float band = exp(-pow(dot(d, normalize(vec3(.3, .75, -.55))) * 2.6, 2.));
	float neb = fbm(d * 3. + 4.), dust = fbm(d * 7. + 9.);
	c += band * mix(vec3(.012, .013, .020), vec3(.045, .034, .030), neb) * smoothstep(.25, .75, neb) * (1. - .8 * smoothstep(.45, .65, dust));
	if (!AT_CUBEMAP_PASS) c += (stars(d, 60., .10, sg) + stars(d, 150., .07 + .12 * band, sg) * .4 + stars(d, 260., .05 + .3 * band, sg) * .16) * min(1., pow(.00062 / sg, 1.6));      // a wider lens gathers no more light
	vec3 pd = normalize(planet); float b = dot(d, pd), R = sin(size), x = length(d - pd * b);
	if (b > 0.) {
		float rim = x / R;
		if (rim < 1.) {
			float z = sqrt(1. - rim * rim); vec3 n = normalize((d - pd * b) / R - pd * z);
			float day = dot(n, sun), lit = smoothstep(-.10, .45, day);
			float w = fbm(n * 3.2 + fbm(n * 5.) * .9), land = smoothstep(.50, .56, fbm(n * 2.1 + 20.)), cl = smoothstep(.46, .74, fbm(n * vec3(4., 9., 4.) + w * 2.));
			vec3 s = mix(vec3(.010, .035, .085), mix(vec3(.115, .085, .055), vec3(.045, .06, .032), w), land); s = mix(s, vec3(.62, .66, .70), cl * .85);
			c = s * lit * .62 + vec3(.05, .15, .36) * pow(1. - z, 3.) * smoothstep(-.25, .4, day) * 1.6;
			c += vec3(.6, .22, .06) * exp(-pow((day - .02) * 11., 2.)) * .10;
		} else { vec3 n = normalize(d - pd * b); c = c * 1. + vec3(.06, .18, .45) * exp(-(rim - 1.) * 95.) * smoothstep(-.35, .5, dot(n, sun)) * 1.0; }
	}
	float s = dot(d, sun);
	if (!AT_CUBEMAP_PASS) c += vec3(1., .95, .86) * (smoothstep(.99994, .99997, s) * 60. + pow(max(s, 0.), 2600.) * 1.6 + pow(max(s, 0.), 120.) * .035);
	COLOR = c;
}
