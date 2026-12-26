shader_type canvas_item;
// The gas round us, all the way round, painted into a small picture a strip at a time (arena.gd). rgb: its light, a: how thick it is that way.
render_mode unshaded, blend_disabled;
#include "noise.gdshaderinc"
uniform vec3 at = vec3(0.); uniform vec3 sun = vec3(1., 0., 0.); uniform vec3 c0 = vec3(.05, .10, .16); uniform vec3 c1 = vec3(.55, .20, .16); uniform vec3 c2 = vec3(.20, .55, .62); uniform vec4 star0 = vec4(2., .5, 1., 1.); uniform vec4 star1 = vec4(-2., -.6, 1.5, .7); uniform int steps = 26; uniform float seed = 0.;
uniform vec2 origin = vec2(0.); uniform vec2 full = vec2(1024., 512.);          // at: metres / 10,000
float fb(vec3 p) { float s = 0., a = .5; for (int i = 0; i < 5; i++) { s += a * vn(p); p = p * 2.13 + vec3(5.2, 1.3, 8.1); a *= .5; } return s; }
float dens(vec3 p) { vec3 w = vec3(vn(p * .55 + seed), vn(p * .55 + seed + 9.), vn(p * .55 + seed + 17.)) - .5; float n = fb(p * .58 + w * 1.9 + seed); return smoothstep(.40, .74, n); }
void fragment() {
	vec2 uv = (FRAGCOORD.xy) / full; float la = (uv.y - .5) * PI, lo = (uv.x - .5) * TAU; vec3 d = vec3(cos(la) * cos(lo), -sin(la), cos(la) * sin(lo));
	vec3 col = vec3(0.); float T = 1.; float t = .50 + .10 * h1(vec3(FRAGCOORD.xy, 1.)) ; float phase = .35 + .65 * pow(max(0., dot(d, sun)) , 3.); float sum = 0.;
	for (int i = 0; i < steps; i++) {
		float dt = .11 + t * .085; vec3 p = at + d * t; float n = dens(p);
		if (n > .002) {
			float sh = xp(-(dens(p + sun * .45) * 1.1 + dens(p + sun * 1.3) * .9)); vec3 e = c0 * .30 + mix(c1, c2, smoothstep(.30, .70, vn(p * .33 + 4. + seed))) * sh * sh * phase * 1.5;
			vec3 v = star0.xyz - p; e += vec3(1., .72, .50) * star0.w * .30 / (.10 + dot(v, v)); v = star1.xyz - p; e += vec3(.55, .75, 1.) * star1.w * .30 / (.10 + dot(v, v));
			float a = 1. - xp(-n * dt * 1.15); col += T * a * e; T *= 1. - a; sum += n * dt;
		}
		t += dt; if (T < .03) break;
	}
	col += T * (c0 * .30 + mix(c1, c2, .5 + .5 * d.y) * .05); col = col * col / (col + .16) * .92; COLOR = vec4(col, clamp(.45 + sum * .22, .3, 1.6));
}
