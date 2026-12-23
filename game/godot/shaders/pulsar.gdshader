shader_type spatial;
// A neutron star: a white-hot ball the size of a town, and two beams that sweep round with it.
render_mode unshaded, depth_draw_never, cull_front, shadows_disabled, fog_disabled, blend_add;
#include "noise.gdshaderinc"
uniform vec3 at = vec3(0., 0., -100.); uniform float inv_r = 1e-6; uniform vec3 axis = vec3(0., 1., 0.); uniform vec3 tint = vec3(.62, .78, 1.); uniform float clock = 0.; uniform float power = 1.; uniform float turn = 0.; uniform float beams = 1.; uniform float wind = 0.;
varying vec3 ray; varying vec3 mid; varying float px;
void vertex() { mid = at - CAMERA_POSITION_WORLD * inv_r; px = 2. / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y); float d = length(mid), k = max(beams > 0. ? 620. : 30., d * .06); ray = mid + VERTEX * 2.04 * k; vec4 p = PROJECTION_MATRIX * vec4(mat3(VIEW_MATRIX) * ray, 1.); p.z = p.w * 1e-9; POSITION = p; }
void fragment() {
	vec3 D = normalize(ray), C = -mid; float b = dot(D, mid), d = length(mid), r = length(mid - D * b), ang = acos(clamp(b / d, -1., 1.)); vec3 c = vec3(0.);
	vec3 ex = normalize(cross(axis, abs(axis.x) < .8 ? vec3(1., 0., 0.) : vec3(0., 0., 1.))), ez = cross(axis, ex), pole = normalize(axis * .80 + (ex * cos(turn) + ez * sin(turn)) * .60);
	if (r < 1. && b > 0.) { float z = sqrt(1. - r * r); vec3 n = normalize(C + D * (b - z)); float spot = smoothstep(.86, .99, abs(dot(n, pole))); c += (tint * (.5 + .5 * z) * (1.3 + .5 * vn(n * 9.)) + vec3(1., .95, .9) * spot * 5.) * 2.2; }
	float near = b > 0. ? max(r - 1., 0.) : 99.; c += tint * (xp(-near * 1.1) * .8 * step(1., r) + xp(-near * .16) * .10) * step(px * 2., 1. / d); c += tint * power * (xp(-ang / (px * 1.8)) * 5. + xp(-ang * 160.) * .4 + xp(-ang * 45.) * .10) * smoothstep(60., 500., d);
	if (beams > 0.) {
		float a = dot(D, pole), den = max(1e-4, 1. - a * a), dc = dot(C, D), da = dot(C, pole), t = (a * da - dc) / den;
		if (t > 0.) { float s = da + a * t, l = length(C + D * t - pole * s), w = .35 + abs(s) * .055, q = l / w; c += mix(tint, vec3(1.), .25) * beams * (xp(-q * q) * .55 + xp(-q * q * 9.) * .9) * xp(-abs(s) / 150.) * smoothstep(.6, 2.5, abs(s)) * min(2.2, 1. / sqrt(den)) * (.9 + .2 * vn(vec3(abs(s) * .12 - clock * 6., 1., 2.))); }
	}
	if (wind > 0.) { float dn = dot(D, axis), h = -dot(C, axis) / (abs(dn) < 1e-4 ? 1e-4 : dn); if (h > 0.) { vec3 p = C + D * h; float q = length(p); c += vec3(.45, .6, 1.) * wind * (xp(-(q - 170.) * (q - 170.) / 676.) + .6 * xp(-(q - 90.) * (q - 90.) / 144.)) * (.4 + .9 * vn(vec3(p.xz * .05, clock * .4))) * .22 * smoothstep(.02, .30, abs(dn)) * smoothstep(.10, .45, abs(dot(C, axis)) / d); } }
	ALBEDO = min(c, vec3(30.));
}
