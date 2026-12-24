shader_type spatial;
// Wisps of a nebula close by. They drift past, so the cloud has depth.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D tex_a : repeat_enable, filter_linear_mipmap; uniform vec3 off = vec3(0.); uniform float box = 60000.; uniform float amount = 0.; uniform vec3 tint = vec3(1., .4, .5);
varying vec2 u; varying float fade; varying float rnd;
void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz, q = (fract(at / box - off) - .5) * box; vec3 c = q - CAMERA_POSITION_WORLD * .0; float r = length(q), s = length(MODEL_MATRIX[0].xyz); rnd = fract(at.x * .0137 + at.z * .0071); u = VERTEX.xy * 2.;
	fade = smoothstep(box * .5, box * .34, r) * smoothstep(s * .7, s * 1.9, distance(q, CAMERA_POSITION_WORLD)); float a = rnd * 6.28 + TIME * .004 * (rnd - .5); vec2 e = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * VERTEX.xy * s * 2.;
	vec4 p = PROJECTION_MATRIX * (VIEW_MATRIX * vec4(q, 1.) + vec4(e, 0., 0.)); if (fade < .003) p = vec4(2., 2., 2., 1.); POSITION = p;
}
void fragment() {
	float r = length(u); vec2 p = u * .16 + rnd * 7.; float n = texture(tex_a, p * 2. + texture(tex_a, p).r * .35).r, m = texture(tex_a, p * 5. + .3).r; float d = max(0., n * 1.3 + m * .4 - .38 - r * .6); ALBEDO = tint * d * d * smoothstep(1., .35, r) * fade * amount * (.6 + .8 * rnd);
}
