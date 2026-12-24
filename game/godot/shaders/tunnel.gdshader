shader_type spatial;
// Space being folded: the way ahead gathers into pleats that crowd together, then the ship goes through them and light draws out along the bow.
render_mode unshaded, blend_add, depth_draw_never, cull_front, shadows_disabled, fog_disabled;
uniform vec3 axis = vec3(1., 0., 0.); uniform float k = 0.; uniform float fold = 0.; uniform float level = 2.; uniform float flow = 0.; uniform float clock = 0.; uniform float veil = .07;      // veil: how much of the folds is seen once the stars themselves are streaming past
varying vec3 ray;
float h1(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
void vertex() { ray = VERTEX; vec4 p = PROJECTION_MATRIX * vec4(mat3(VIEW_MATRIX) * VERTEX * 100., 1.); p.z = p.w * 1e-9; POSITION = p; }
void fragment() {
	vec3 d = normalize(ray), a = normalize(axis), u = normalize(cross(a, abs(a.y) < .9 ? vec3(0., 1., 0.) : vec3(1., 0., 0.))), w = cross(a, u); float c = dot(d, a), r = length(d - a * c), g = atan(dot(d, w), dot(d, u)) / TAU + .5, z = c / max(r, .015); vec3 o = vec3(0.);
	float hard = (level - 1.) / 4.; vec3 cool = mix(vec3(.36, .60, 1.), vec3(.66, .36, 1.), smoothstep(0., .6, hard)); cool = mix(cool, vec3(1., .26, .30), smoothstep(.6, 1., hard)); float far = smoothstep(.02, .26, r), ahead = step(0., c);
	// the pleats: rings on a tube round our course. The nearer to the fold the closer they stand
	float gap = mix(2.6, .55, fold), s = z / gap + flow, tri = abs(fract(s) - .5) * 2., wd = max(fwidth(z) / gap, .004), crease = smoothstep(wd * 1.6 + .05, wd * .3, 1. - tri), slope = (fract(s) < .5 ? .10 : .02) * (.6 + .6 * tri); float ring = floor(s), wob = h1(vec2(ring, 5.));
	float seam = abs(fract(g * 16. + .5 * step(.5, fract(ring * .5))) - .5) * 2.; float lines = smoothstep(.93, 1., seam) * .22; float fade = exp(-abs(z) * mix(.30, .16, fold)) * far;
	o += cool * (crease * (.55 + .8 * wob) + slope + lines * (1. - crease)) * fade * fold * mix(.40, 1., k) * (c > 0. ? 1. : .55);
	if (k > .003) {
		float beat = fract(clock * (.45 + .35 * hard)), at = mix(9., -2., beat); o += mix(cool, vec3(1.), .4) * exp(-pow((z - at) / (.25 + .10 * abs(at)), 2.)) * .25 * k * far;                      // a great fold goes by
		o += cool * exp(-r * 7.) * ahead * .10 * k;
	}
	o += mix(cool, vec3(1.), .5) * ahead * (exp(-r * mix(60., 16., fold)) * .8) * fold * fold * (1. - .85 * k); ALBEDO = o * mix(1., veil, k);
}
