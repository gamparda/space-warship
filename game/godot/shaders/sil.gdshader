shader_type canvas_item;
// Our ship from the side as a hologram: how thick it is, what has been shot away, how hot it runs.
uniform float heat = 0.; uniform float field = 0.; uniform float alive = 1.; uniform vec2 px = vec2(60., 29.);
void fragment() {
	vec2 e = 1. / px; vec4 t = texture(TEXTURE, UV); float a = smoothstep(.08, .22, t.r); vec2 q = .8 * e;
	float l = smoothstep(.08, .22, texture(TEXTURE, UV + vec2(q.x, 0.)).r), r = smoothstep(.08, .22, texture(TEXTURE, UV - vec2(q.x, 0.)).r), u = smoothstep(.08, .22, texture(TEXTURE, UV + vec2(0., q.y)).r), d = smoothstep(.08, .22, texture(TEXTURE, UV - vec2(0., q.y)).r);
	float edge = clamp(abs(l - r) + abs(u - d), 0., 1.) * a, lost = smoothstep(.04, .55, t.g), scan = .82 + .18 * sin(UV.y * 260. - TIME * 3.), sweep = smoothstep(.06, 0., abs(fract(UV.x - TIME * .18) - .5));
	vec3 c = mix(vec3(.62, .86, .95), vec3(1., .28, .20), lost); c = mix(c, vec3(1., .52, .22), smoothstep(.45, 1., heat) * .85 * (1. - lost));
	float k = a * (.10 + .30 * t.r) * scan + edge * .55 + a * lost * .40 * (.7 + .3 * sin(TIME * 5.)) + a * sweep * .10; c = mix(c, vec3(.62, .55, 1.), field * edge * .8);
	k = clamp(k, 0., .95) * mix(.4, 1., alive); float al = max(k, a * .55); c *= k / max(al, 1e-3);
	COLOR = vec4(c, al) * vec4(1., 1., 1., COLOR.a);
}
