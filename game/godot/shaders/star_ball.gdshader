shader_type spatial;
// A sun: boiling disc with a darker limb, and the glow around it.
render_mode unshaded, depth_draw_never, cull_front, shadows_disabled, fog_disabled, blend_add;
uniform vec3 at = vec3(0., 0., -100.); uniform float inv_r = 1e-6; uniform vec3 tint = vec3(1.); uniform float halo = .05; uniform float power = 1.; uniform float clock = 0.;
varying vec3 ray; varying vec3 mid; varying float px;
float h1(vec3 p) { p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float vn(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(h1(i), h1(i + vec3(1, 0, 0)), f.x), mix(h1(i + vec3(0, 1, 0)), h1(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(h1(i + vec3(0, 0, 1)), h1(i + vec3(1, 0, 1)), f.x), mix(h1(i + vec3(0, 1, 1)), h1(i + vec3(1)), f.x), f.y), f.z); }
float fbm(vec3 p) { float s = 0., a = .5; for (int i = 0; i < 5; i++) { s += a * vn(p); p = p * 2.1 + 5.3; a *= .5; } return s; }
void vertex() { mid = at - CAMERA_POSITION_WORLD * inv_r; px = 2. / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y); float d = length(mid), k = max(1.6, d * halo * 1.2); ray = mid + VERTEX * 2.04 * k; vec4 p = PROJECTION_MATRIX * vec4(mat3(VIEW_MATRIX) * ray, 1.); p.z = p.w * 1e-9; POSITION = p; }
void fragment() {
	vec3 D = normalize(ray); float b = dot(D, mid), d = length(mid); vec3 q = mid - D * b; float r = length(q), ang = r / d, R = max(1. / d, px * 1.1), dim = min(1., pow(1. / d / R, .8)); vec3 c = vec3(0.);
	float cover = clamp((R - ang) / (px * .8) + .5, 0., 1.);
	if (cover > 0.) { float z = sqrt(max(0., 1. - r * r)); vec3 n = normalize(-q - D * z); float g = 1.; if (1. / d > px * 12.) g = .72 + .75 * fbm(n * 26. + clock) * (.7 + .6 * fbm(n * 4. - clock * .3)); c = tint * (.45 + .55 * z) * g * 11. * dim * cover; }
	float o = max(ang - 1. / d, 0.) / halo, near = max(ang - 1. / d, 0.) * d; c += mix(tint, vec3(1.), .55 * exp(-o * 14.)) * power * (exp(-o * 5.) * .30 + exp(-o * 17.) * 1.5 + exp(-o * 50.) * 7. + .5 * exp(-near * 5.) * step(px * 3., 1. / d)) * (1. - cover) * smoothstep(1., .7, o);
	ALBEDO = c;
}
