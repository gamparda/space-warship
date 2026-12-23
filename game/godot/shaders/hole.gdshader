shader_type spatial;
// A black hole: light is followed step by step round it, so the disc behind it stands up over the top and the sky bends. Unit: its own radius.
render_mode unshaded, depth_draw_never, cull_front, shadows_disabled, fog_disabled, blend_mix;
#include "noise.gdshaderinc"
uniform vec3 at = vec3(0., 0., -100.); uniform float inv_r = 1e-6; uniform vec3 axis = vec3(0., 1., 0.); uniform vec3 tint = vec3(1., .72, .42); uniform float clock = 0.; uniform float power = 1.; uniform float jet = 0.; uniform float heat = 0.;
uniform sampler2D milky : source_color, filter_linear_mipmap, repeat_enable; uniform sampler2D place : source_color, filter_linear, repeat_enable, hint_default_black; uniform mat3 gal; uniform float milk = 1.; uniform float place_k = 0.;
varying vec3 ray; varying vec3 mid; varying float px;
const float REACH = 26.; const float RIN = 2.7; const float ROUT = 11.;
void vertex() { mid = at - CAMERA_POSITION_WORLD * inv_r; px = 2. / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y); float d = length(mid), k = max(jet > 0. ? 150. : REACH * 1.05, d * .03); ray = mid + VERTEX * 2.04 * k; vec4 p = PROJECTION_MATRIX * vec4(mat3(VIEW_MATRIX) * ray, 1.); p.z = p.w * 1e-9; POSITION = p; }
vec3 far_sky(vec3 d) {
	vec3 g = gal * d, c = textureLod(milky, vec2(.5 - atan(g.y, g.x) / TAU, .5 + asin(clamp(g.z, -1., 1.)) / PI), 0.).rgb; c = pow(mix(vec3(dot(c, vec3(.3, .5, .2))), c, .45), vec3(1.3)) * .26 * milk;
	c += textureLod(place, vec2(atan(d.z, d.x) / TAU + .5, .5 - asin(clamp(d.y, -1., 1.)) / PI), 0.).rgb * place_k;
	vec3 q = d * 70., i = floor(q); float s = h1(i); vec3 o = i + .2 + .6 * vec3(h1(i + 7.1), h1(i + 3.7), h1(i + 9.2)); return c + step(.93, s) * smoothstep(.10, .0, length(q - o)) * (s - .92) * 22.;
}
vec4 disc(vec3 p, vec3 v) {                 // glowing gas: hotter within, brighter where it comes towards us
	float r = length(p); if (r < RIN || r > ROUT) return vec4(0.);
	vec3 e = p / r; float w = clock * .5, cw = cos(w), sw = sin(w); vec3 ex = normalize(cross(axis, abs(axis.x) < .8 ? vec3(1., 0., 0.) : vec3(0., 0., 1.))), ez = cross(axis, ex); vec2 q = vec2(dot(e, ex), dot(e, ez)); q = mat2(vec2(cw, sw), vec2(-sw, cw)) * q;
	float swirl = r * 1.1; vec2 q2 = mat2(vec2(cos(swirl), sin(swirl)), vec2(-sin(swirl), cos(swirl))) * q; float n = vn(vec3(q2 * 3.5, r * 2.6)) * .6 + vn(vec3(q2 * 9., r * 7.)) * .4;
	float t = (r - RIN) / (ROUT - RIN), body = smoothstep(0., .06, t) * pow(1. - t, 1.4) * (.25 + 1.5 * n * n); vec3 u = cross(axis, e) * sqrt(.5 / r); float g = 1. / max(.35, 1. + dot(u, v) * 1.25); g *= sqrt(max(.05, 1. - 1. / r));
	vec3 c = mix(mix(tint, vec3(.75, .87, 1.), clamp((1. - t * 1.7) * (.35 + .5 * heat), 0., 1.)), tint * vec3(1., .5, .28), smoothstep(.25, 1., t)); return vec4(c * body * pow(g, 3.) * 5.5, clamp(body * 1.6, 0., 1.));
}
float beam(vec3 C, vec3 D) {               // light thrown out along the axis
	float a = dot(D, axis), den = max(1e-4, 1. - a * a), dc = dot(C, D), da = dot(C, axis), t = (a * da - dc) / den; if (t < 0.) return 0.;
	float s = da + a * t, l = length(C + D * t - axis * s), w = .22 + abs(s) * .035; return xp(-l * l / (w * w)) * xp(-abs(s) / 34.) * smoothstep(1., 3.5, abs(s)) * (.7 + .5 * vn(vec3(abs(s) * .5 - clock * 3., 0., 3.))) * min(2.4, 1. / sqrt(den));
}
void fragment() {
	vec3 D = normalize(ray), C = -mid; float b = dot(D, mid), d = length(mid), imp = length(mid - D * b); vec3 c = vec3(0.); float al = 0.;
	if (imp < REACH && (b > 0. || d < REACH)) {
		vec3 x = C, v = D; if (d > REACH) x += D * (b - sqrt(REACH * REACH - imp * imp));
		float left = 1.; bool in_ = false;
		if ((b > 0. ? imp : d) > ROUT + 1.) {             // passes outside the disc: the bend is known without following it
			float s0 = dot(x, D) / length(x), s1 = sqrt(max(0., 1. - imp * imp / (REACH * REACH))), part = ((s1 - s1 * s1 * s1 / 3.) - (s0 - s0 * s0 * s0 / 3.)) * .75, m = max(imp, .05), a = part * (2. / m + 2.945 / (m * m));
			v = D * cos(a) + (mid - D * b) / m * sin(a);
		} else {
		vec3 hv = cross(x, v); float h2 = dot(hv, hv), side = dot(x, axis);
#ifdef LITE
		const int N = 30; const float ST = .22;
#else
		const int N = 80; const float ST = .095;
#endif
		for (int i = 0; i < N; i++) {
			float r = length(x); if (r < 1.02) { in_ = true; break; } if (r > REACH * 1.02 && dot(x, v) > 0.) break;
			float dt = clamp(r * ST, .05, 3.); if (abs(side) < dt * 1.2 && r < ROUT + 1.) dt = max(.06, min(dt, abs(side) * .8 + .08));
			v += -1.5 * h2 * x / (r * r * r * r * r) * dt; vec3 y = x + v * dt; float s2 = dot(y, axis);
			if (s2 * side < 0.) { vec4 g = disc(mix(x, y, side / (side - s2)), normalize(v)); c += left * g.rgb; left *= 1. - g.a * .85; if (left < .03) break; }
			x = y; side = s2;
		} }
		al = 1. - smoothstep(12., REACH * .96, imp); vec3 bg = in_ ? vec3(0.) : far_sky(normalize(v)); if (in_) al = 1.; c += left * bg; al = max(al, 1. - left);
		float tiny = clamp(px * d * 1.2 / 4., 0., 1.); al *= 1. - tiny * .9;
	}
	float ang = acos(clamp(b / d, -1., 1.)), far = smoothstep(200., 900., d); vec3 add = tint * power * far * (xp(-ang / (px * 1.6)) * 5. + xp(-ang * 260.) * .35 + xp(-ang * 70.) * .10) + (jet > 0. ? vec3(.40, .60, 1.) * beam(C, D) * jet : vec3(0.));
	float e = max(add.r, max(add.g, add.b)); float al2 = 1. - (1. - al) * (1. - clamp(e, 0., 1.)); ALBEDO = (c * al + add) / max(al2, 1e-3); ALPHA = clamp(al2, 0., 1.);
}
