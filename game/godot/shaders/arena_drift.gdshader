shader_type spatial;
// Things adrift, many at a time: containers, scrap, plates. Each turns about itself. COLOR: its paint; INSTANCE_CUSTOM: x phase, y turns, z how worn, w how far it wanders. Nothing here can be hit, so it draws aside near our ship.
render_mode world_vertex_coords;
#include "noise.gdshaderinc"
uniform sampler2D tex_a : repeat_enable, filter_linear_mipmap; uniform float clear = 900.; uniform vec3 base : source_color = vec3(.5); uniform float metal = .4; uniform float unit = 30.; uniform float burnt = 0.; uniform vec3 at = vec3(0.); uniform vec3 glow = vec3(0.);          // at: where the middle of the field is
varying vec3 lp; varying vec3 ln; varying vec3 paint; varying float worn; varying float ph;
vec3 spin(vec3 v, vec3 k, float a) { return v * cos(a) + cross(k, v) * sin(a) + k * dot(k, v) * (1. - cos(a)); }
void vertex() {
	vec3 c = MODEL_MATRIX[3].xyz, q = c - at, k = normalize(vec3(sin(q.x * .37), cos(q.y * .71), sin(q.z * .53 + 1.))); ph = INSTANCE_CUSTOM.x; float a = TIME * INSTANCE_CUSTOM.y + ph * 6.28; vec3 w = vec3(sin(TIME * .05 + ph * 40.), cos(TIME * .043 + ph * 70.), sin(TIME * .037 + ph * 90.)) * INSTANCE_CUSTOM.w;
	lp = (inverse(MODEL_MATRIX) * vec4(VERTEX, 1.)).xyz; ln = transpose(mat3(MODEL_MATRIX)) * NORMAL; float s = smoothstep(clear * .8, clear * 1.3, length(c)); VERTEX = c + w + spin(VERTEX - c, k, a) * s; NORMAL = spin(NORMAL, k, a); paint = COLOR.rgb; worn = INSTANCE_CUSTOM.z;
}
void fragment() {
	vec3 w = pow(abs(normalize(ln)), vec3(6.)); vec3 q = lp / unit + ph * 3.; vec4 a = w.x > w.y && w.x > w.z ? texture(tex_a, q.zy) : w.y > w.z ? texture(tex_a, q.xz) : texture(tex_a, q.xy);
	float r = smoothstep(.62 - worn * .35, .78 - worn * .25, a.r * .55 + a.b * .45); vec3 c = base * paint * (.62 + .55 * a.r + .25 * (a.a - .5)); c = mix(c, vec3(.10, .055, .032) * (.6 + a.g), r * .8);
	float soot = burnt * smoothstep(.35, .7, vn(lp / unit * 1.7 + ph * 20.)); ALBEDO = c * (1. - .85 * soot); ROUGHNESS = clamp(.48 + .3 * r + .3 * soot + .2 * (a.g - .5), .2, 1.); METALLIC = metal * (1. - r) * (1. - soot);
	EMISSION = glow * paint + vec3(1., .22, .04) * burnt * smoothstep(.70, .82, vn(lp / unit * 2.3 + ph * 31.)) * step(.72, ph) * 1.4 * (.7 + .3 * sin(TIME * 4. + ph * 50.));
}
