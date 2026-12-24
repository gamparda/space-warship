shader_type sky;
// The glow of the Milky Way; stars, planets and suns are drawn on top of it. Reflections get a simple version of the nearest planet and the sun.
uniform sampler2D milky : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D place : source_color, filter_linear, repeat_enable, hint_default_black; uniform float place_k = 0.; uniform float milk = 1.;      // the cloud or galaxy of a far place
uniform mat3 gal;                          // view direction -> galactic axes
uniform vec3 sun = vec3(-.46, .634, .613);
uniform vec3 sun_tint = vec3(1., .95, .86);
uniform vec3 planet = vec3(0., -1., 0.);
uniform float size = 0.;                   // angular radius, 0: nothing near
uniform vec3 tint = vec3(.12, .2, .35);
void sky() {
	vec3 g = gal * EYEDIR; vec2 uv = vec2(.5 - atan(g.y, g.x) / TAU, .5 + asin(clamp(g.z, -1., 1.)) / PI);     // the picture has galactic south at the top
	vec3 c = textureLod(milky, uv, 0.).rgb; float w = dot(c, vec3(.3, .5, .2)); c = mix(vec3(w) * vec3(1.06, 1., .93), c, .45); COLOR = pow(c, vec3(1.3)) * .26 * milk;
	if (place_k > 0.) { vec3 d = EYEDIR; vec3 q = textureLod(place, vec2(atan(d.z, d.x) / TAU + .5, .5 - asin(clamp(d.y, -1., 1.)) / PI), 0.).rgb; q = q * sqrt(q) * 1.25; COLOR = COLOR * (1. - .6 * max(q.r, max(q.g, q.b))) + q * place_k; }
	if (AT_CUBEMAP_PASS) {
		vec3 d = EYEDIR, p = normalize(planet); float b = dot(d, p), a = acos(clamp(b, -1., 1.));
		if (size > 0. && a < size) { vec3 q = normalize(d - p * b + vec3(1e-6)); float x = sin(a) / sin(size), z = sqrt(max(0., 1. - x * x)); vec3 n = normalize(q * x - p * z); COLOR = tint * smoothstep(-.1, .5, dot(n, sun)); }
		else COLOR += sun_tint * (smoothstep(.9994, .9999, dot(d, sun)) * 30. + pow(max(dot(d, sun), 0.), 200.) * .05);
	}
}
