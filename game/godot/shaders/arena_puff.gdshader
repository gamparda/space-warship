shader_type spatial;
// Billows close by: they slide past one another, which is what gives the gas its depth. A box of them that repeats, moved past the ship.
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D tex_a : repeat_enable, filter_linear_mipmap; uniform vec3 off = vec3(0.); uniform float box = 30000.; uniform vec3 c0 = vec3(.03, .05, .08); uniform vec3 c1 = vec3(.4, .2, .15); uniform vec3 sun = vec3(1., 0., 0.); uniform float gain = 1.; uniform float clear = 900.;
uniform vec4 fl[8]; uniform vec3 fc[8]; uniform int fn = 0;
varying vec2 u; varying float fade; varying float rnd; varying vec3 lit; varying vec2 sd;
void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz, q = (fract(at / box + off / box) - .5) * box; float s = length(MODEL_MATRIX[0].xyz), d = distance(q, CAMERA_POSITION_WORLD); rnd = fract(at.x * .0137 + at.z * .0071); u = VERTEX.xy * 2.;
	fade = smoothstep(box * .5, box * .33, length(q)) * smoothstep(s * .45, s * 1.5, d) * smoothstep(clear, clear * 1.8, d); float a = rnd * 6.28; vec2 e = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * VERTEX.xy * s * 2.; sd = (transpose(mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a)))) * (mat3(VIEW_MATRIX) * sun).xy);
	lit = vec3(0.); vec3 w = q + mat3(INV_VIEW_MATRIX) * vec3(e, 0.); for (int i = 0; i < fn; i++) { vec3 f = fl[i].xyz - w; float r = fl[i].w * 2.2; lit += fc[i] * r * r / (r * r + dot(f, f)); }
	vec4 p = PROJECTION_MATRIX * (VIEW_MATRIX * vec4(q, 1.) + vec4(e, 0., 0.)); if (fade < .003) p = vec4(2., 2., 2., 1.); POSITION = p;
}
void fragment() {
	float r = length(u); if (r > 1.) discard; vec2 p = u * .19 + rnd * 7.; float w = texture(tex_a, p + TIME * .0006).r, n = texture(tex_a, p * 2. + w * .35).r, m = texture(tex_a, p * 6. + .3).r, n2 = texture(tex_a, p * 2. + w * .35 + sd * .06).r;
	float d = max(0., n * 1.25 + m * .22 - .36 - r * .55), a = clamp(d * d * 2.2, 0., .5) * smoothstep(1., .4, r) * fade; float k = clamp(.55 + (n - n2) * 1.5, 0., 1.6);
	ALBEDO = (c0 * .45 + c1 * k * k * (.22 + .4 * rnd) + lit * .5) * a * gain; ALPHA = a;
}
