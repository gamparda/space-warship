shader_type spatial;
// Boulders and ice that surround us: a box of them that repeats, moved past the ship.
uniform sampler2D tex_a : repeat_enable, filter_linear_mipmap; uniform vec3 off = vec3(0.); uniform float box = 26000.; uniform float amount = 0.; uniform float clear = 900.; uniform vec3 base = vec3(.13, .12, .11); uniform float gloss = 0.;
varying vec3 lp; varying float rnd; varying float sz;
vec3 spin(vec3 v, vec3 k, float a) { return v * cos(a) + cross(k, v) * sin(a) + k * dot(k, v) * (1. - cos(a)); }
void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz, q = (fract(at / box - off) - .5) * box; float r = length(q), s = length(MODEL_MATRIX[0].xyz); rnd = fract(at.x * .0137 + at.z * .0071); sz = s;
	s *= smoothstep(box * .5, box * .40, r) * smoothstep(clear * .8 + s, clear * 1.4 + s * 1.6, r) * smoothstep(rnd, rnd + .1, amount * 1.1); vec3 k = normalize(vec3(sin(at.x), cos(at.y), sin(at.z + 1.))); float a = TIME * (.02 + .12 * rnd) * 60. / (30. + sz) + at.y;
	lp = VERTEX; mat3 M = mat3(normalize(MODEL_MATRIX[0].xyz), normalize(MODEL_MATRIX[1].xyz), normalize(MODEL_MATRIX[2].xyz)); vec3 v = spin(M * (VERTEX * vec3(1., .72 + .4 * rnd, .8)) * s, k, a) + q, n = spin(M * NORMAL, k, a); mat4 I = inverse(MODEL_MATRIX);
	VERTEX = (I * vec4(v, 1.)).xyz; NORMAL = transpose(mat3(MODEL_MATRIX)) * n;
}
void fragment() {
	vec3 w = pow(abs(normalize(lp)), vec3(4.)); w /= w.x + w.y + w.z; vec4 a = texture(tex_a, lp.zy * .9 + rnd) * w.x + texture(tex_a, lp.xz * .9 + rnd) * w.y + texture(tex_a, lp.xy * .9 + rnd) * w.z; vec4 b = texture(tex_a, lp.zy * 5.) * w.x + texture(tex_a, lp.xz * 5.) * w.y + texture(tex_a, lp.xy * 5.) * w.z;
	ALBEDO = base * (.45 + .9 * a.r + .5 * b.a) * (.75 + .5 * rnd); ROUGHNESS = mix(.95, .35 + .4 * a.g, gloss); SPECULAR = .3; vec3 vn = normalize(NORMAL + (vec3(b.a, b.r, b.g) - .5) * .55); NORMAL = vn;
}
