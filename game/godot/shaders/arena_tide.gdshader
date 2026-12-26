shader_type spatial;
// Rock and wreckage on the way into the hole, each on its own winding path; worked out here, so nothing has to be moved. INSTANCE_CUSTOM: x where on the way, y which arm and how far beside it, z height, w pace.
render_mode world_vertex_coords;
uniform sampler2D tex_a : repeat_enable, filter_linear_mipmap; uniform vec3 hole = vec3(0.); uniform vec3 ex = vec3(1., 0., 0.); uniform vec3 ey = vec3(0., 1., 0.); uniform vec3 ez = vec3(0., 0., 1.); uniform float r0 = 90000.; uniform float r1 = 24000.; uniform float wind = 2.6; uniform float arms = 3.; uniform float clear = 900.; uniform vec3 base : source_color = vec3(.30, .28, .26);
varying vec3 lp; varying vec3 ln; varying float hot; varying float dop; varying float rnd;
vec3 spin(vec3 v, vec3 k, float a) { return v * cos(a) + cross(k, v) * sin(a) + k * dot(k, v) * (1. - cos(a)); }
void vertex() {
	vec3 c = MODEL_MATRIX[3].xyz; float s = length(MODEL_MATRIX[0].xyz); rnd = fract(INSTANCE_CUSTOM.x * 57.3); float t = fract(INSTANCE_CUSTOM.x + TIME * .0016 * (.6 + INSTANCE_CUSTOM.w)), r = r0 * pow(r1 / r0, t), arm = floor(INSTANCE_CUSTOM.y * arms) / arms * 6.2832, side = fract(INSTANCE_CUSTOM.y * arms) - .5, a = arm + wind * log(r0 / r) + side * (.62 - .15 * t);
	vec3 e = ex * cos(a) + ez * sin(a); vec3 q = hole + e * r * (1. + side * .10) + ey * (INSTANCE_CUSTOM.z - .5) * r * .11, u = normalize(cross(ey, e)); lp = (inverse(MODEL_MATRIX) * vec4(VERTEX, 1.)).xyz; ln = NORMAL;
	float d = length(q), k = smoothstep(clear, clear * 1.6 + s, d) * smoothstep(0., .03, t) * smoothstep(1., .93, t); vec3 V = q - CAMERA_POSITION_WORLD, H = hole - CAMERA_POSITION_WORLD; if (dot(V, V) > dot(H, H)) k *= smoothstep(.30, .42, length(cross(normalize(V), normalize(H))));          // what is behind it would have to be bent round it: left out
	vec3 x = normalize(vec3(sin(rnd * 90.), cos(rnd * 50.), sin(rnd * 31.))); float w = TIME * (.05 + rnd * .22) + rnd * 6.; vec3 v = spin(VERTEX - c, x, w); v += u * dot(v, u) * t * t * 1.2; VERTEX = q + v * k * (1. - .8 * t); NORMAL = spin(NORMAL, x, w); hot = smoothstep(.55, 1., t); dop = -dot(u, normalize(V)) * (.3 + .7 * t);
}
void fragment() {
	vec3 w = abs(normalize(ln)); vec4 a = w.x > w.y && w.x > w.z ? texture(tex_a, lp.zy * .8 + rnd) : w.y > w.z ? texture(tex_a, lp.xz * .8 + rnd) : texture(tex_a, lp.xy * .8 + rnd); vec3 c = base * (.45 + .9 * a.r + .4 * (a.a - .5)); c *= mix(vec3(1.), dop > 0. ? vec3(.72, .92, 1.45) : vec3(1.35, .78, .55), clamp(abs(dop) * 1.3, 0., 1.)) * (1. + .5 * dop);
	ALBEDO = c; ROUGHNESS = .9; EMISSION = vec3(1., .30, .07) * hot * hot * (.25 + 1.5 * a.g * a.g) * (1. + .8 * dop);
}
