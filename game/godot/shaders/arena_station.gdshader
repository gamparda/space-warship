shader_type spatial;
// The harbour's skin (station.gdshader) for stations that get hurt: soot, breaches that glow at the rim, blocks of windows without power, and the rust of a station nobody looked after.
render_mode cull_disabled;
#include "noise.gdshaderinc"
uniform vec3 base : source_color = vec3(.42, .43, .44); uniform float rough = .62; uniform float metal = .55; uniform float windows = 0.; uniform vec3 glow : source_color = vec3(0.); uniform float cells = 0.;
uniform float hurt = 0.; uniform float age = 0.; uniform float unit = 1.;          // hurt: 0 sound .. 1 lost; age: 0 kept .. 1 abandoned; unit: how big a plate is next to the harbour's
varying vec3 p; varying vec3 n;
void vertex() { p = VERTEX; n = NORMAL; }
void fragment() {
	vec3 a = abs(n); float r = length(p.xz); float ang = atan(p.z, p.x); vec2 uv; if (a.y > .7) uv = p.xz; else if (r > 200. && dot(normalize(p.xz), n.xz) * dot(normalize(p.xz), n.xz) > .5) uv = vec2(ang * max(300., floor(r / 300.) * 300.), p.y); else uv = vec2(p.x + p.z, p.y);
	uv /= unit; float px = length(fwidth(uv)); vec2 g = uv / vec2(46., 23.); g.x += .5 * mod(floor(g.y), 2.); vec2 id = floor(g), f = fract(g); float s = h1(vec3(id, 7.)), fade = smoothstep(14., 3., px); vec2 e = min(f, 1. - f) * vec2(46., 23.); float seam = smoothstep(1.4, .4, min(e.x, e.y)) * fade;
	float d1 = vn(p * .006 / unit), d2 = vn(p * .03 / unit), dirt = d1 * .6 + d2 * .4; vec3 c = base * (.72 + .30 * mix(.5, s, fade) + .35 * (dirt - .5)) * (1. - .55 * seam);
	float rust = age * smoothstep(.42, .72, d2 * .6 + d1 * .4 + seam * .12 + (s - .5) * .16 * fade); c = mix(c, vec3(.115, .058, .030) * (.7 + .8 * d2), rust * .85); c *= 1. - .35 * age * smoothstep(.35, .75, 1. - d1);
	float ro = clamp(rough + (s - .5) * .18 * fade + rust * .3, .2, 1.), me = metal * (1. - rust * .8); vec3 o = glow; float dead = step(h1(floor(p / (150. * unit)) + 5.), max(hurt * 1.15, age * .9)); o *= 1. - dead * .97;
	if (windows > 0.) { vec2 w = uv / vec2(9., 13.), wi = floor(w), wf = fract(w); float on = step(1. - windows, h1(vec3(wi, 3.))) * step(.45, h1(vec3(floor(wi / vec2(9., 2.)), 5.))) * (1. - dead); float m = smoothstep(.18, .28, wf.x) * smoothstep(.82, .72, wf.x) * smoothstep(.30, .38, wf.y) * smoothstep(.70, .62, wf.y), k = smoothstep(7., 2., px); o += mix(vec3(1., .78, .48), vec3(.7, .85, 1.), step(.8, h1(vec3(wi, 9.)))) * on * mix(.16, m, k) * 2.2; }
	if (cells > 0.) { vec2 q = abs(fract(uv / 40.) - .5); c = mix(c, vec3(.10, .035, .02), smoothstep(.5, .46, max(q.x, q.y))); c *= 1. - age * .5 * step(.5, s); }
	if (hurt > .01) {
		float b = vn(p * .0016 / unit + 2.) * .60 + vn(p * .007 / unit + 3.) * .27 + vn(p * .035 / unit) * .13, th = .98 - hurt * .40, k = b - th; if (k > .055) discard; float hole = smoothstep(0., .012, k), soot = smoothstep(-.20, .0, k), rim = smoothstep(-.014, -.001, k) * (1. - hole);
		c = mix(c, vec3(.012), soot * .88); ro = mix(ro, .95, soot); me *= 1. - soot; o *= 1. - soot; float fl = .55 + .45 * sin(TIME * 5. + p.x * .02 + p.y * .031) * sin(TIME * 3.1 + p.z * .017);
		c *= 1. - hole * .8; vec2 gi = abs(fract(uv / vec2(31., 27.)) - .5); float ribs = smoothstep(.40, .46, max(gi.x, gi.y)); c += hole * ribs * .025 * fade;
		o += vec3(1., .26, .05) * (rim * 2.2 * fl * smoothstep(.35, .6, d2) + hole * (.015 + .5 * smoothstep(.55, .8, vn(p * .02 / unit + vec3(0., TIME * .18, 0.)))) * (.35 + .65 * fl)) * (1. - ribs * .7);
	}
	if (!FRONT_FACING) { c = vec3(.012); o = vec3(0.); NORMAL = -NORMAL; }
	ALBEDO = c; ROUGHNESS = ro; METALLIC = me; EMISSION = o;
}
