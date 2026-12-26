shader_type spatial;
// A hull lost long ago or a minute ago: broken across, burnt through, dark; embers where it is fresh. The same meshes as the ships, seen from afar, so COLOR.a tells which part is what.
render_mode cull_disabled;
#include "noise.gdshaderinc"
uniform sampler2D tex_a : repeat_enable, filter_linear_mipmap; uniform float len = 300.; uniform float seed = 0.; uniform float cut = 0.; uniform float side = 1.; uniform float fresh = 0.; uniform vec3 livery = vec3(.35, .10, .03);
varying vec3 lp; varying vec3 ln; varying flat float id;
const float G[28] = {.20, .09, .0, .036, .55, .32, .10, .5, .022, .4, .1, .05, .03, .1, .1, .1, .1, .42, .075, .044, .034, .22, .07, .4, .1, .1, .1, .45};
void vertex() { lp = VERTEX; ln = NORMAL; id = floor(COLOR.a * 32.); }
void fragment() {
	float u = len / 300.; vec3 q = lp / len * 9. + seed; float n1 = vn(q), n2 = vn(q * 3.3 + 7.), n3 = vn(q * 11.); float edge = side * (lp.x - cut * len) / len * 9. + (n2 - .5) * 1.5 + (n3 - .5) * .7 + sin(lp.y / len * 40. + seed) * .12; float hole = .86 - (n1 * .55 + n2 * .32 + n3 * .13) * 1.06 - exp(-max(0., edge) * 1.6) * .22;
	float k = min(edge, hole * 3.); if (k < 0.) discard;
	vec3 w = pow(abs(normalize(ln)), vec3(6.)); vec3 t = lp / (26. * u); vec4 a = w.x > w.y && w.x > w.z ? texture(tex_a, t.zy) : w.y > w.z ? texture(tex_a, t.xz) : texture(tex_a, t.xy);
	int i = clamp(int(id + .1), 0, 27); vec3 c = i == 2 ? livery : vec3(G[i]) * vec3(1.02, 1., .96); c *= .55 + .7 * a.r; float soot = max(smoothstep(.62, .30, hole), smoothstep(.9, .1, edge)); c = mix(c, vec3(.013, .012, .012), .35 + .6 * soot); c = mix(c, vec3(.075, .04, .024), (1. - fresh) * .55 * smoothstep(.45, .8, a.r * .5 + n2 * .5));
	vec3 o = vec3(1., .25, .045) * smoothstep(.16, .02, k) * fresh * (.5 + .5 * sin(TIME * 2.3 + n1 * 30.)) * smoothstep(.4, .65, n2) * 4.;
	if (!FRONT_FACING) { vec3 g = abs(fract(lp / (15. * u)) - .5); float rib = smoothstep(.36, .44, max(max(g.x, g.y), g.z)); c = mix(vec3(.007), vec3(.035, .033, .031), rib); NORMAL = -NORMAL; o += vec3(1., .3, .07) * fresh * .35 * smoothstep(.55, .8, vn(q * 4. + vec3(0., TIME * .1, 0.))); }
	ALBEDO = c; ROUGHNESS = .72 + .25 * soot; METALLIC = .35 * (1. - soot); EMISSION = o;
}
